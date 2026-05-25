import sqlite3


def get_connection(check_same_thread=False):
    return sqlite3.connect("./databases/videodb.sqlite3", check_same_thread=check_same_thread)


def init_database(connection: sqlite3.Connection):
    cursor = connection.cursor()
    sql = """
        create table if not exists videos(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title varchar(50) not null,
            duration int not null,
            type varchar(10) not null,
            url varchar(255) not null,
            thumbnail varchar(255) default ''
        );
        create table if not exists video_segments(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            start_time int not null,
            end_time int not null,
            video_id int not null,
        );
        create table if not exists segment_contents(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            segment_id int not null,
            content text,
            type varchar(10) default 'summary'
        );
    """
    cursor.executescript(sql)
    cursor.close()


def create_video(connection: sqlite3.Connection, title: str, duration: int, type: str, url: str, thumbnail: str) -> int:
    cursor = connection.cursor()
    sql = "insert into videos(title, duration, type, url, thumbnail) values(?, ?, ?, ?, ?);"
    result = cursor.execute(sql, (title, duration, type, url, thumbnail))
    lastrowid = result.lastrowid
    connection.commit()
    cursor.close()
    return lastrowid


def create_video_segments(connection: sqlite3.Connection, video_id: int, segments: list[dict]):
    sql = "insert into video_segments(start_time, end_time, video_id) values(?, ?, ?);"
    cursor = connection.cursor()
    segment_ids = []
    for segment in segments:
        cursor.execute(sql, (segment["start_time"], segment["end_time"], video_id))
        segment_ids.append(cursor.lastrowid)
    connection.commit()
    cursor.close()
    return segment_ids


def create_segment_contents(connection: sqlite3.Connection, segment_id: int, contents: list[dict]):
    sql = "insert into segment_contents(segment_id, content, type) values(?, ?, ?);"
    cursor = connection.cursor()
    cursor.executemany(sql, [(segment_id, content["content"], content["type"]) for content in contents])
    connection.commit()
    cursor.close()


def create_video_with_segments_and_contents(
    connection: sqlite3.Connection, 
    title: str, 
    duration: int, 
    type: str, 
    url: str,
    thumbnail: str,
    segments: list[dict]
) -> int:
    """
    segments = [
        {
            "start_time": 0,
            "end_time": 10,
            "contents": [
                {"content": "这是第一段的摘要", "type": "summary"},
                {"content": "关于这个摘要提出的问题", "type": "question"}
            ]
        },
        # 更多片段...
    ]
    """
    video_id = create_video(connection, title, duration, type, url, thumbnail)
    segment_ids = create_video_segments(connection, video_id, segments)
    for i, segment in enumerate(segments):
        if "contents" in segment:
            create_segment_contents(connection, segment_ids[i], segment["contents"])
    return video_id


def get_video_segments(video_id: int, segment_type: str = "summary", connection: sqlite3.Connection = None):
    conn = connection or get_connection()
    cursor = conn.cursor()

    segment_sql = "SELECT id, start_time, end_time, video_id FROM video_segments WHERE video_id = ?"
    cursor.execute(segment_sql, (video_id,))
    segments_data = cursor.fetchall()
    
    segments = []
    for segment_data in segments_data:
        seg_id, start_time, end_time, _ = segment_data
        
        content_sql = "SELECT id, content FROM segment_contents WHERE segment_id = ? AND type = ?"
        cursor.execute(content_sql, (seg_id, segment_type))
        
        for content in cursor.fetchall():
            start_str = f"{int(start_time)//3600:02d}:{(int(start_time)%3600)//60:02d}:{int(start_time)%60:02d}"
            end_str = f"{int(end_time)//3600:02d}:{(int(end_time)%3600)//60:02d}:{int(end_time)%60:02d}"
            
            segment = {
                "id": seg_id,
                "start_time": start_time,
                "end_time": end_time,
                "video_id": video_id,
                "startTime": start_str,
                "endTime": end_str,
                "summary": content[1],
                "content_id": content[0]
            }

            segments.append(segment)
    
    cursor.close()
    return segments


def get_video(video_id: int, connection: sqlite3.Connection = None):
    conn = connection or get_connection()
    cursor = conn.cursor()

    sql = "SELECT id, title, duration, type, url, thumbnail FROM videos WHERE id = ?"
    cursor.execute(sql, (video_id,))
    video_data = cursor.fetchone()

    cursor.close()
    return video_data