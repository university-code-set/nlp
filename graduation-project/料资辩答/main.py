import json
import os
from typing import Optional
from collections import defaultdict

from fastapi import FastAPI, HTTPException, Response, Request
from fastapi.middleware.cors import CORSMiddleware

from databases.sql_db import get_connection as get_db_connection, get_video_segments, get_video
from databases.vector_db import video_collections
from nn import embed_text, classify_intention
from llm import llm_client
from middlewares import ResponseTimeMiddleware


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(ResponseTimeMiddleware)


@app.get("/api/videos")
def get_videos(video_type: Optional[str] = None):
    """
    Get all videos, optionally filtered by type
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if video_type and video_type != "all":
        sql = "SELECT * FROM videos WHERE type = ?"
        cursor.execute(sql, (video_type,))
    else:
        sql = "SELECT * FROM videos"
        cursor.execute(sql)
    
    videos_data = cursor.fetchall()
    
    videos = []
    for video_data in videos_data:
        video_id, title, duration, video_type, url, thumbnail = video_data

        duration_str = f"{int(duration)//3600:02d}:{(int(duration)%3600)//60:02d}:{int(duration)%60:02d}"

        segments = get_video_segments(video_id, connection=conn)

        videos.append({
            "id": video_id,
            "title": title,
            "duration": duration,
            "category": video_type,
            "url": url,
            "segments": segments,
            "duration_str": duration_str,
            "thumbnail": thumbnail
        })
    
    cursor.close()
    conn.close()
    return videos


@app.get("/api/videos/{video_id}")
def get_video_(video_id: int):
    """
    Get a specific video by ID
    """
    conn = get_db_connection()
    
    video_data = get_video(video_id, conn)
    
    if not video_data:
        raise HTTPException(status_code=404, detail="Video not found")
    
    video_id, title, duration, video_type, url = video_data
    
    # Convert duration to HH:MM:SS format
    duration_str = f"{int(duration)//3600:02d}:{(int(duration)%3600)//60:02d}:{int(duration)%60:02d}"
    segments = get_video_segments(video_id, connection=conn)
    
    result = {
        "id": video_id,
        "title": title,
        "duration": duration,
        "category": video_type,
        "url": url,
        "segments": segments,
        "duration_str": duration_str,
        "thumbnail": f"/api/thumbnail/{video_id}"
    }
    
    conn.close()
    return result


@app.get("/api/categories")
def get_categories():
    """
    Get all available video categories
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    sql = "SELECT DISTINCT type FROM videos"
    cursor.execute(sql)
    types = cursor.fetchall()
    
    categories = [{"id": "all", "name": "全部"}]
    for video_type in types:
        type_name = video_type[0]
        categories.append({
            "id": type_name.lower().replace(" ", "-"),
            "name": type_name
        })
    
    cursor.close()
    conn.close()
    return categories


@app.get("/api/videos/stream/{video_id}")
async def stream_video(request: Request, video_id: int):
    """
    Stream video by ID from the videos directory with support for range requests
    """
    # Validate video_id exists in database
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT url FROM videos WHERE id = ?", (video_id,))
    result = cursor.fetchone()
    
    if not result:
        raise HTTPException(status_code=404, detail="Video not found")
    
    # Map video_id to actual video files in the databases/videos directory
    # For this example, we'll assume video_id 1 maps to science1.mp4, etc.
    video = get_video(video_id, conn)
    video_path = video[4]
    conn.close()
    
    if not os.path.exists(video_path):
        raise HTTPException(status_code=404, detail=f"Video file not found: {video_path}")
    
    # Get file size for range request handling
    file_size = os.path.getsize(video_path)
    
    # Handle range requests for video streaming
    range_header = request.headers.get('range')
    start = 0
    length = file_size
    
    if range_header:
        # Parse range header (format: "bytes=start-end")
        try:
            ranges = range_header.replace('bytes=', '').split('-')
            start = int(ranges[0]) if ranges[0] else 0
            end = int(ranges[1]) if ranges[1] else file_size - 1
            length = end - start + 1
        except ValueError:
            raise HTTPException(status_code=416, detail="Range not satisfiable")
    else:
        # For simplicity, serving the whole file when no range is specified
        start = 0
        length = file_size
    
    # Open and read the requested range of the file
    with open(video_path, 'rb') as video_file:
        video_file.seek(start)
        video_bytes = video_file.read(length)
    
    # Set up response headers
    headers = {
        "Content-Range": f"bytes {start}-{start + length - 1}/{file_size}",
        "Accept-Ranges": "bytes",
        "Content-Length": str(len(video_bytes))
    }
    
    status_code = 206 if range_header else 200  # 206 for partial content
    
    return Response(
        content=video_bytes,
        status_code=status_code,
        media_type="video/mp4",
        headers=headers
    )


@app.post("/api/video-behavior")
def receive_video_behavior(data: dict):
    """
    期望格式：
    {
        "video_id": 1,
        "segment_id": 2,
        "access_method": "auto",
        "video_type": "science",
        "current_segment_progress": 0.5,
        "history": [
            {"segment_id": 1, "progress": 0.77},
            ...
        ],
        "query": "用户的查询"
    }
    """
    query = data.get("query")
    segment_id = data.get("segment_id")
    video_id = data.get("video_id")
    video_type = data.get("video_type")

    intention_type = classify_intention(query)
    video_segments = get_video_segments(video_id)

    # 上一段、下一段、重复播放
    if intention_type != 3:
        if intention_type == 2:  # 重复播放
            return {"segments": [{"segment_id": segment_id}]}

        if intention_type == 0:  # 上一段
            target_segment_id = segment_id - 1
        elif intention_type == 1:  # 下一段
            target_segment_id = segment_id + 1

        for segment in video_segments:
            if segment["id"] == target_segment_id:
                return {"segments": [{"segment_id": target_segment_id}]}
        # 找不到上一段或者下一段，说明当前片段是第一段或者最后一段，此时直接返回当前片段
        return {"segments": [{"segment_id": segment_id}]}
    
    # 查询片段
    collection = video_collections.get_collection(video_type)
    query_embeddings1 = embed_text(query, require_query=True)
    query_embeddings2 = embed_text(query)

    k = 3

    summary_results = collection.query(
        query_embeddings1,
        where={"$and": [{"video_id": video_id}, {"segment_type": "summary"}]},
        n_results=k
    )
    question_results = collection.query(
        query_embeddings2,
        where={"$and": [{"video_id": video_id}, {"segment_type": "question"}]},
        n_results=k * 3
    )

    segment_scores = defaultdict(lambda: {"summary_score": 0, "max_question_score": 0})

    # 处理 summary 结果
    for metadata, dist in zip(summary_results["metadatas"][0], summary_results["distances"][0]):
        seg_id = int(metadata["segment_id"])
        segment_scores[seg_id]["summary_score"] = 1 - dist

    # 处理 question 结果：对每个 segment，取最高 question 相似度
    for metadata, dist in zip(question_results["metadatas"][0], question_results["distances"][0]):
        seg_id = int(metadata["segment_id"])
        sim = 1 - dist
        if sim > segment_scores[seg_id]["max_question_score"]:
            segment_scores[seg_id]["max_question_score"] = sim

    max_score_segment_id, max_score = 0, 0
    for seg_id, scores in segment_scores.items():
        s_score = scores["summary_score"]
        q_score = scores["max_question_score"]
        final_score = 0.4 * s_score + 0.6 * q_score
        if final_score > max_score:
            max_score = final_score
            max_score_segment_id = seg_id

    print(max_score_segment_id, max_score)
    # 明确的意图，则返回该片段
    if max_score > 0.6:
        return {"segments": [{"segment_id": max_score_segment_id}]}

    # 模糊意图，由大模型来揣摩用户的意图，并返回3个最相关的片段
    video_segments = [
        {
            "id": segment["id"], 
            "start_time": segment["start_time"], 
            "end_time": segment["end_time"], 
            "summary": segment["summary"]
        } 
        for segment in video_segments
    ]
    message = f"""
    以下是所有的已知信息：
        1. 当前视频所处片段：{segment_id}
        2. 当前片段的观看进度：{data.get("current_segment_progress")}
        3. 当前视频的所有片段信息：{video_segments}
        4. 用户的模糊意图：{query}
        5. 用户观看片段历史: {data.get("history")}
        6. 进入该片段的方式：{data.get("access_method")}
    请你帮我揣测一下用户的意图，并返回3个最相关的片段。
    """
    print(message)

    result = ""
    for content in llm_client.stream(message):
        result += content
    segments = json.loads(result)

    print()
    print(segments)
    return segments


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(app)
