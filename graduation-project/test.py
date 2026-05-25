# import json
# import time
# from openai import OpenAI
# from databases.sql_db import get_connection, get_video_segments, create_video_segments


# API_KEY = "sk-66783e197184d19412b9abfd3ac2ca6ec63167e7fbe4314cce31ca4df1057936"
# BASE_URL = "https://api.qnaigc.com/v1"

# client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

# system_prompt = """
# # 任务
# 我会提供给你一个摘要文本，你需要针对这个文本提出3-5问题。
# 例如有一段摘要文本：
# 视频指出，在1989年圣诞节假期，感到空虚的龟叔决定创造一门新语言。他的目标是设计一个语法比C更简洁、可读性比Shell更好的解释型语言。这门语言被命名为Python。视频澄清，名字并非源于大蟒蛇，而是来源于龟叔喜欢的英国喜剧节目。
# 针对这个文本生成问题，例如：Python诞生于哪一年？
# # 要求
# 1. 生成的问题必须要与摘要内容相关。
# 2. 问题的结尾标点符号是一个中文的问号，不能存在多个问号。
# 3. 生成的问题尽可能的简洁明确，不能太复杂，因为这个问题是用于向量检索的。
# # 返回格式
# 你需要返回一个JSON对象，并且不能使用Markdown来包裹：
# 例如：
# {
#     "questions": [question1, question2, question3, ...]
# }
# """

# def gen(message: str):
#     response = client.chat.completions.create(
#         model="deepseek-v3.1",
#         messages=[
#             {"role": "system", "content": system_prompt},
#             {"role": "user", "content": message},
#         ],
#         extra_body={"enable_thinking": False},
#         response_format={"type": "json_object"},
#     )

#     return json.loads(response.choices[0].message.content)["questions"]

# connection = get_connection()
# video_segments = get_video_segments(5, connection=connection)

# for video_segment in video_segments:
#     segment_id = video_segment["id"]
#     summary = video_segment["summary"]
#     start_time = video_segment["start_time"]
#     end_time = video_segment["end_time"]
#     video_id = video_segment["video_id"]

#     segments = []
#     try:
#         for question in gen(summary):
#             segments.append({
#                 "summary": question,
#                 "start_time": start_time,
#                 "end_time": end_time,
#                 "type": "question"
#             })
#         create_video_segments(connection, video_id, segments)
#     except Exception as e:
#         print(segment_id, e)
#     else:
#         print(summary)

#     time.sleep(3)

# connection.close()


# # 创建数据
# from openai import OpenAI
# from nn import load_bge_model
# from databases.sql_db import get_connection, get_video_segments
# from databases.vector_db import video_collections


# client = OpenAI(
#     api_key="sk-46214dd09dcf406f8e86ebc2dc6f1d4f", 
#     base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
# )

# def embed_text(inputs: list[str]):
#     embeddings = []
#     # 每10条数据为一批
#     for i in range(0, len(inputs), 10):
#         completion = client.embeddings.create(
#             model="text-embedding-v4",
#             input=inputs[i: i + 10]
#         )
#         for embedding in completion.data:
#             embeddings.append(embedding.embedding)
#     return embeddings


# # model = load_bge_model()
# collection = video_collections.get_collection("course")
# print(collection.count())
# connection = get_connection()

# video_id = 12
# question_segments = get_video_segments(video_id, "question", connection)
# summary_segments = get_video_segments(video_id, "summary", connection)

# summaries = []
# metadatas = []
# ids = []

# for segment in question_segments:
#     summaries.append(segment["summary"])
#     metadatas.append({
#         "video_id": segment["video_id"], 
#         "segment_type": "question",
#         "segment_id": segment["id"]
#     })
#     ids.append(str(segment["content_id"]))

# for segment in summary_segments:
#     summaries.append(segment["summary"])
#     metadatas.append({
#         "video_id": segment["video_id"], 
#         "segment_type": "summary",
#         "segment_id": segment["id"]
#     })
#     ids.append(str(segment["content_id"]))

# connection.close()

# # embeddings = model.encode(summaries, normalize_embeddings=True).tolist()
# embeddings = embed_text(summaries)
# collection.add(
#     ids,
#     embeddings=embeddings,
#     metadatas=metadatas,
# )
# print(collection.count())

# test_case = {
#     "query": "",  # 用户的查询
#     "segment_ids": [1],  # 正确的片段ID，数组长度为1时是确切意图，否则是模糊意图
#     "video_id": 1,  # 片段所属视频ID
#     # 用户交互上下文信息，识别模糊意图时传递给大模型
#     # - 确切意图时该值为空字典
#     # - 模糊意图时该值为用户交互上下文信息
#     "context": {
#         "segement_id": 1,  # 当前视频所处片段ID
#         "progress": 0.5,  # 当前片段的播放进度
#         "segments": [],  # 当前视频的所有片段信息，不需要填充，到时候会从数据库中查询出来
#         "history": [{"segment_id": 1, "progress": 0.5}],  # 用户的浏览历史列表
#         "access_method": "auto"  # 进入当前片段的方式，auto表示视频自动播放进入，click表示用户点击进入
#     }
# }


# import json
# from collections import defaultdict

# from databases.sql_db import get_connection, get_video
# from databases.vector_db import video_collections
# from nn import embed_text


# test_cases = json.load(open("test_cases.json", "r", encoding="utf-8"))["test_cases"]
# # test_cases = [{"video_id": 8, "query": "那个分步骤做的流程叫啥？想不起来了"}]
# connection = get_connection()

# rights = 0

# print(f"query,criterion,prediction,score")
# for test_case in test_cases:
#     video_id = test_case["video_id"]
#     query = test_case["query"]

#     video = get_video(video_id, connection)
#     collection = video_collections.get_collection(video[3])

#     query_embeddings1 = embed_text(query, require_query=True)
#     query_embeddings2 = embed_text(query)

#     k = 3

#     summary_results = collection.query(
#         query_embeddings1,
#         where={"$and": [{"video_id": video_id}, {"segment_type": "summary"}]},
#         n_results=k
#     )
#     question_results = collection.query(
#         query_embeddings2,
#         where={"$and": [{"video_id": video_id}, {"segment_type": "question"}]},
#         n_results=k * 3
#     )

#     segment_scores = defaultdict(lambda: {"summary_score": 0, "max_question_score": 0})

#     # 处理 summary 结果
#     for metadata, dist in zip(summary_results["metadatas"][0], summary_results["distances"][0]):
#         seg_id = int(metadata["segment_id"])
#         segment_scores[seg_id]["summary_score"] = 1 - dist

#     # 处理 question 结果：对每个 segment，取最高 question 相似度
#     for metadata, dist in zip(question_results["metadatas"][0], question_results["distances"][0]):
#         seg_id = int(metadata["segment_id"])
#         sim = 1 - dist
#         if sim > segment_scores[seg_id]["max_question_score"]:
#             segment_scores[seg_id]["max_question_score"] = sim

#     max_score_segment_id, max_score = 0, 0
#     for seg_id, scores in segment_scores.items():
#         s_score = scores["summary_score"]
#         q_score = scores["max_question_score"]
#         final_score = 0.4 * s_score + 0.6 * q_score
#         if final_score > max_score:
#             max_score = final_score
#             max_score_segment_id = seg_id

#     right_segment_id = test_case['segment_ids'][-1]

#     if max_score > 0.7 and right_segment_id == max_score_segment_id:
#         rights += 1

#     print(f"{query},{right_segment_id},{max_score_segment_id},{max_score}")

# connection.close()
# print(f"准确率：{rights / len(test_cases)}")


# log_str = """"""

# log_list = log_str.split("\n")
# total = len(log_list)
# right = 0
# threshold = 0.55
# for log in log_list:
#     query, criterion, prediction, score = log.split(",")
#     score = float(score)
#     # if score >= threshold:
#     if score >= threshold and criterion == prediction:
#         right += 1

# print(right)
# print(right / total)

# import random
# import json
# import time

# from databases.sql_db import get_connection, get_video_segments
# from llm import llm_client


# test_cases = json.load(open("vague_test_cases.json", "r", encoding="utf-8"))["test_cases"]
# connection = get_connection()

# message_template = """以下是所有的已知信息：
#     1. 当前视频所处片段：{}
#     2. 当前片段的观看进度：{}
#     3. 当前视频的所有片段信息：{}
#     4. 用户的模糊意图：{}
#     5. 用户观看片段历史: {}
#     6. 进入该片段的方式：{}
# 正确的片段有{}个，请你帮我揣测一下用户的意图，并返回这{}个片段。"""

# # message_template = """以下是所有的已知信息：
# #     1. 当前视频的所有片段信息：{}
# #     2. 用户的模糊意图：{}
# # 请正确的片段有{}个，请你帮我揣测一下用户的意图，并返回这{}个片段。"""

# count = 0
# for test_case in test_cases:
#     video_segments = get_video_segments(test_case["video_id"], connection=connection)
#     video_segments = [
#         {
#             "id": segment["id"], 
#             "start_time": segment["start_time"], 
#             "end_time": segment["end_time"], 
#             "summary": segment["summary"]
#         } 
#         for segment in video_segments
#     ]

#     query = test_case["query"]
#     right_segment_ids = test_case["segment_ids"]

#     message = message_template.format(
#         test_case["context"]["segment_id"],
#         test_case["context"]["progress"],
#         video_segments,
#         query,
#         test_case["context"]["history"],
#         test_case["context"]["access_method"],
#         len(right_segment_ids),
#         len(right_segment_ids)
#     )
#     # message = message_template.format(video_segments, query, len(right_segment_ids), len(right_segment_ids))

#     predict_segment_ids = list(map(lambda x: x["segment_id"], llm_client.chat(message)["segments"]))

#     print(f"{query}|{predict_segment_ids}|{right_segment_ids}")

#     count += 1

#     time.sleep(random.randint(0, 3))

# connection.close()


import numpy as np

logs = """

"""

logs = logs.split("\n")

exact_matches = []
element_accuracies = []

for log in logs:
    if log.strip() == "":
        continue
    query, prediction, criterion = log.split("|")
    pred: list = set(eval(prediction))
    truth: list = set(eval(criterion))

    correct_elements = len(pred & truth)
    element_accuracy = correct_elements / len(truth)
    
    is_exact_match = correct_elements == len(truth)

    exact_matches.append(is_exact_match)
    element_accuracies.append(element_accuracy)

result = {
    'exact_match_accuracy': np.mean(exact_matches),
    'element_accuracy': np.mean(element_accuracies),
    'std_element_accuracy': np.std(element_accuracies),
    'perfect_matches': sum(exact_matches)
}

print(result)
