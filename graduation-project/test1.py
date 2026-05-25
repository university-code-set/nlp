# 意图识别核心：
# 1. 理解用户此刻真正想看什么。
# 2. 在模糊、简短、缺上下文的情况下，依然能准确判断属于哪一类，并理解其具体指向。
# 3. 隐式意图识别：用户反复拖动进度条、快进/快退、暂停后退出，可能暗示对当前内容不感兴趣或希望跳转到关键片段。

# 输入给大模型的信息：
# 1. 当前视频所处的片段以及当前片段的观看比例：表示用户现在所处的视频片段，观看比例反映用户的观看时长。
# 2. 该视频的所有片段信息：视频会被切分为多个小片段，片段的元数据包括：当前片段的摘要、当前片段的在该视频中的起止时间。
# 3. 用户的模糊意图：表示当前用户的查询。
# 4. 用户观看视频的行为数据：最近访问的片段序列{segment_history: [{"segment_id": 1, "progress": 0.77}]}、进入当前片段的方式（"auto", "click"）


# from collections import defaultdict

# from nn import embed_text
# from databases.vector_db import video_collections


# collection = video_collections.get_collection("science")

# query = "什么是多巴胺耐受?"
# video_id = 3

# query_embeddings1 = embed_text(query, require_query=True)
# query_embeddings2 = embed_text(query)

# k = 3

# summary_results = collection.query(
#     query_embeddings1,
#     where={"$and": [{"video_id": video_id}, {"segment_type": "summary"}]},
#     n_results=k
# )
# question_results = collection.query(
#     query_embeddings2,
#     where={"$and": [{"video_id": video_id}, {"segment_type": "question"}]},
#     n_results=k * 3
# )

# segment_scores = defaultdict(lambda: {"summary_score": 0, "max_question_score": 0})

# # 处理 summary 结果
# for metadata, dist in zip(summary_results["metadatas"][0], summary_results["distances"][0]):
#     seg_id = int(metadata["segment_id"])
#     segment_scores[seg_id]["summary_score"] = 1 - dist

# # 处理 question 结果：对每个 segment，取最高 question 相似度
# for metadata, dist in zip(question_results["metadatas"][0], question_results["distances"][0]):
#     seg_id = int(metadata["segment_id"])
#     sim = 1 - dist
#     if sim > segment_scores[seg_id]["max_question_score"]:
#         segment_scores[seg_id]["max_question_score"] = sim

# final_scores = {}
# for seg_id, scores in segment_scores.items():
#     s_score = scores["summary_score"]
#     q_score = scores["max_question_score"]
    
#     final_score = 0.4 * s_score + 0.6 * q_score

#     final_scores[seg_id] = final_score

# print(final_scores)


# import json
# from openai import OpenAI


# client = OpenAI(
#     api_key="sk-46214dd09dcf406f8e86ebc2dc6f1d4f",
#     base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
#     timeout=3600
# )

# system_prompt = """
# # 背景
# 现在我正在做一个视频片段检索系统，我需要将一个视频划分为多个片段，然后为每个片段生成一个片段摘要（总结）。
# 在系统运行的时候，用户会输入一个查询，到时候会将用户的查询与片段摘要都转为向量表示，然后匹配出最相似的片段。
# 此外，为了提高查询的准确率，我还会根据这个片段的摘要来猜测用户可能会问什么问题，到时候也需要将这个问题保存起来以提高检索的准确率。

# # 角色
# 你是一个视频片段总结助手，你需要根据视频内容来将它分为多个小片段，并为这些片段做一个总结，然后为这个片段提出3~5个问题。

# # 要求
# - 片段总结（摘要），尽可能的能详细描述这个片段的内容，100字以内。
# - 片段问题：
# 1. 生成的问题必须要与摘要内容相关。
# 2. 问题的结尾标点符号是一个中文的问号，不能存在多个问号。
# 3. 生成的问题尽可能的简洁明确，每个问题应该只描述一个对象，不能存在描述多个对象的情况。
# 4. 对于每个片段摘要，你需要尽可能的猜测用户会针对这个片段提问什么，也就是说你需要从用户的角度来思考，并给生成最合适的问题。

# # 片段问题生成例子
# 假设有一个视频片段：在1989年圣诞节假期，感到空虚的龟叔决定创造一门新语言。他的目标是设计一个语法比C更简洁、可读性比Shell更好的解释型语言。这门语言被命名为Python。视频澄清，名字并非源于大蟒蛇，而是来源于龟叔喜欢的英国喜剧节目。
# 你需要为这个片段提出3至5个问题，例如到时候用户可能会提问：
# 1. Python诞生于哪一年？
# 2. Python的设计目标是什么？
# 3. Python的名字是怎么来的？
# 这些问题必须简洁明且清晰，一个问题不能够过于复杂。

# # 输出格式
# 你需要返回一个JSON对象，并且不能使用Markdown来包裹：
# {
#     "duration": "整个视频时长（单位是秒，整数）",
#     "segments": [
#         {
#             "start_time": "片段开始时间（整数）", 
#             "end_time": "片段结束时间（整数）", 
#             "summary": "该片段的总结",
#             "questions": ["该片段提出的问题1", "该片段提出的问题2", ...]
#         }
#     ]
# }
# """

# messages = [
#     {"role": "system", "content": system_prompt},
#     {
#         "role": "user",
#         "content": [
#             {
#                 "type": "video_url",
#                 "video_url": {
#                     "url": "https://upos-sz-estgoss.bilivideo.com/upgcxcode/42/73/31193827342/31193827342-1-192.mp4?e=ig8euxZM2rNcNbRVhwdVhwdlhWdVhwdVhoNvNC8BqJIzNbfq9rVEuxTEnE8L5F6VnEsSTx0vkX8fqJeYTj_lta53NCM=&nbs=1&uipk=5&trid=d6a4b5644ac3481e81da8b89037a1b0h&mid=0&deadline=1762145373&platform=html5&og=ali&oi=2018263300&gen=playurlv3&os=estgoss&upsig=1f3150136811c7b455f0345e73d2343f&uparams=e,nbs,uipk,trid,mid,deadline,platform,og,oi,gen,os&bvc=vod&nettype=0&bw=441049&agrr=0&buvid=&build=0&dl=0&f=h_0_0&orderid=0,1"
#                     # "url": "https://upos-sz-estgoss.bilivideo.com/upgcxcode/25/02/33291240225/33291240225-1-192.mp4?e=ig8euxZM2rNcNbRVhwdVhwdlhWdVhwdVhoNvNC8BqJIzNbfq9rVEuxTEnE8L5F6VnEsSTx0vkX8fqJeYTj_lta53NCM=&mid=3546912105957521&deadline=1762146577&nbs=1&uipk=5&oi=2018263300&platform=html5&os=estgoss&og=ali&trid=cb7712586474468cb014ce09ab221bbT&gen=playurlv3&upsig=4f08d6629b729907effe275ca87abdec&uparams=e,mid,deadline,nbs,uipk,oi,platform,os,og,trid,gen&bvc=vod&nettype=0&bw=387551&build=0&dl=0&f=T_0_0&mobi_app=&agrr=0&buvid=&orderid=0,1"
#                 }
#             },
#             {
#                 "type": "text",
#                 "text": "请帮我处理这个视频并生成相关的内容"
#             }
#         ]
#     }
# ]

# completion = client.chat.completions.create(
#     model="qwen3-vl-plus",
#     messages=messages,
#     extra_body={
#         "enable_thinking": False,
#         # "mm_processor_kwargs": {"fps": 2, "do_sample_frames": True}
#     },
# )

# print(completion)


# 后面还会讲吗？
from databases.sql_db import get_video_segments

print(get_video_segments(1))


# 0-30秒：主要讲解了RAG的基本原理，并介绍了它的基本运行流程。
# 30-60秒：主要讲解了Transformer的实现思路，并介绍了Transformer的运行流程。
# 60-90秒：片段介绍了ReAct的原理，并介绍了如何基于ReAct来构建一个Aagent。
# 90-120秒：主要讲解了词嵌入的技术，并介绍了有什么方式可以实现词嵌入。
