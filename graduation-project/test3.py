# from databases.sql_db import connection


# def row_factory(cursor, row):
#     d = {}
#     for idx, col in enumerate(cursor.description):
#         d[col[0]] = row[idx]
#     return d

# connection.row_factory = row_factory
# cursor = connection.cursor()
# sql = "select * from video_segments where video_id = 1"
# results = cursor.execute(sql)
# for result in results:
#     print(result)
# connection.close()


# import json
# from databases.sql_db import create_video_segments, create_segment_contents, get_connection

# json_str = """

# """

# video_id = 12
# offset = 1082 - 16
# json_data = json.loads(json_str)
# segments = []

# for segment in json_data["segments"]:
#     d = {"start_time": segment["start_time"] + offset, "end_time": segment["end_time"] + offset}
#     contents = [{"content": segment["summary"], "type": "summary"}]
#     for question in segment["questions"]:
#         contents.append({"content": question, "type": "question"})
#     d["contents"] = contents
#     segments.append(d)

# connection = get_connection()
# segment_ids = create_video_segments(connection, video_id, segments)
# for i, segment in enumerate(segments):
#     if "contents" in segment:
#         create_segment_contents(connection, segment_ids[i], segment["contents"])

# connection.close()


# from databases.sql_db import get_connection, get_video_segments


# connection = get_connection()
# video_id = 12

# video_summaries = get_video_segments(video_id, "summary", connection)

# for summary in video_summaries:
#     summary.pop("endTime")
#     summary.pop("startTime")
#     summary.pop("video_id")
#     summary.pop("content_id")

# print(video_summaries)

# connection.close()


# from openai import OpenAI


# client = OpenAI(api_key="sk-46214dd09dcf406f8e86ebc2dc6f1d4f", base_url="https://dashscope.aliyuncs.com/compatible-mode/v1")

# inputs = [
#     "衣服的质量杠杠的，很漂亮，不枉我等了这么久啊，喜欢，以后还来这里买"
# ]

# def embed_text(inputs: list[str]):
#     embeddings = []
#     for i in range(0, len(inputs), 10):
#         completion = client.embeddings.create(
#             model="text-embedding-v4",
#             input=inputs[i: i + 10]
#         )
#         for embedding in completion.data:
#             embeddings.append(embedding.embedding)
#     return embeddings

# embeddings = embed_text(inputs)
# print(embeddings)
# print(len(embeddings))


# import matplotlib.pyplot as plt
# import numpy as np


# bge = [(79, 0.63), (91, 0.72), (103, 0.81), (111, 0.88)]
# qwen_0_6b = [(87, 0.69), (94, 0.74), (101, 0.8), (104, 0.82)]
# qwen_8b = [(98, 0.77), (106, 0.84), (108, 0.85), (109, 0.86)]

# bge.reverse()
# qwen_0_6b.reverse()
# qwen_8b.reverse()

# # 阈值
# thresholds = [0.7, 0.65, 0.6, 0.55]
# thresholds.reverse()

# # 提取正确样本数
# bge_counts = [item[0] for item in bge]
# qwen_0_6b_counts = [item[0] for item in qwen_0_6b]
# qwen_8b_counts = [item[0] for item in qwen_8b]

# # 提取准确率
# bge_acc = [item[1] for item in bge]
# qwen_0_6b_acc = [item[1] for item in qwen_0_6b]
# qwen_8b_acc = [item[1] for item in qwen_8b]

# # 设置图形
# fig, ax = plt.subplots(figsize=(12, 8))

# # 设置条形图的宽度和位置
# bar_width = 0.25
# x_pos = np.arange(len(thresholds))

# # 创建条形图
# bars1 = ax.bar(x_pos - bar_width, bge_counts, bar_width, label='BGE-base-zh-v1.5', color='skyblue')
# bars2 = ax.bar(x_pos, qwen_0_6b_counts, bar_width, label='Qwen3-Embedding-0.6B', color='lightcoral')
# bars3 = ax.bar(x_pos + bar_width, qwen_8b_counts, bar_width, label='Qwen3-Embedding-8B', color='lightgreen')

# # 设置坐标轴标签和标题
# ax.set_xlabel('Thresholds', fontsize=12)
# ax.set_ylabel('Correct Count', fontsize=12)
# ax.set_title('Model Performance Across Different Thresholds\n(Total Samples: 126)', fontsize=14, fontweight='bold')
# ax.set_xticks(x_pos)
# ax.set_xticklabels(thresholds)
# ax.legend()

# # 在条形图上方添加准确率标签
# def add_accuracy_labels(bars, accuracies):
#     for bar, acc in zip(bars, accuracies):
#         height = bar.get_height()
#         ax.text(bar.get_x() + bar.get_width()/2., height + 1,
#                 f'{acc:.2f}', ha='center', va='bottom', fontsize=9)

# add_accuracy_labels(bars1, bge_acc)
# add_accuracy_labels(bars2, qwen_0_6b_acc)
# add_accuracy_labels(bars3, qwen_8b_acc)

# # 设置y轴范围，确保标签可见
# ax.set_ylim(0, max(qwen_8b_counts) + 10)

# # 添加网格线以便更好地读取数值
# ax.grid(axis='y', alpha=0.3)

# # 调整布局
# plt.tight_layout()

# # 显示图形
# plt.show()


# import matplotlib.pyplot as plt

# # 无阈值限制下的数据
# models = ['BGE-base-zh-v1.5', 'Qwen3-Embedding-0.6B', 'Qwen3-Embedding-8B']
# correct_counts = [113, 104, 109]
# total_samples = 126

# # 计算准确率
# accuracies = [count / total_samples for count in correct_counts]

# # 设置图形
# fig, ax = plt.subplots(figsize=(10, 8))

# # 创建条形图
# bars = ax.bar(models, correct_counts, color=['skyblue', 'lightcoral', 'lightgreen'])

# # 设置坐标轴标签和标题
# ax.set_xlabel('Models', fontsize=12)
# ax.set_ylabel('Correct Count', fontsize=12)
# ax.set_title(f'Model Performance Without Threshold\n(Total Samples: {total_samples})', fontsize=14, fontweight='bold')

# # 在条形图上方添加准确率标签
# for bar, acc in zip(bars, accuracies):
#     height = bar.get_height()
#     ax.text(bar.get_x() + bar.get_width()/2., height + 1,
#             f'{acc:.3f}', ha='center', va='bottom', fontsize=11, fontweight='bold')

# # 设置y轴范围，确保标签可见
# ax.set_ylim(0, max(correct_counts) + 10)

# # 添加网格线以便更好地读取数值
# ax.grid(axis='y', alpha=0.3)

# # 在条形内部添加样本数标签（可选）
# for bar, count in zip(bars, correct_counts):
#     height = bar.get_height()
#     ax.text(bar.get_x() + bar.get_width()/2., height/2,
#             f'{count}', ha='center', va='center', fontsize=11, 
#             fontweight='bold', color='white')

# # 调整布局
# plt.tight_layout()

# # 显示图形
# plt.show()


# import matplotlib.pyplot as plt
# import numpy as np

# thresholds = [0.55, 0.6, 0.65, 0.7]
# bge = [(123, 111), (113, 103), (98, 91), (84, 79)]
# qwen_0_6b = [(125, 104), (122, 101), (114, 94), (104, 87)]
# qwen_8b = [(125, 109), (122, 108), (120, 106), (110, 98)]

# # 提取数据
# models_data = {
#     'BGE-base-zh-v1.5': bge,
#     'Qwen3-Embedding-0.6B': qwen_0_6b,
#     'Qwen3-Embedding-8B': qwen_8b
# }

# # 创建子图
# fig, axes = plt.subplots(1, 3, figsize=(18, 6))
# fig.suptitle('Model Performance: GE threshold Samples vs Correct Samples Across Thresholds', fontsize=16, fontweight='bold')

# colors = ['skyblue', 'lightcoral', 'lightgreen']

# for idx, (model_name, data) in enumerate(models_data.items()):
#     ax = axes[idx]
#     x_pos = np.arange(len(thresholds))
#     bar_width = 0.35
    
#     total_samples = [item[0] for item in data]
#     correct_samples = [item[1] for item in data]
    
#     # 绘制条形图
#     bars_total = ax.bar(x_pos - bar_width/2, total_samples, bar_width, 
#                        label='GE threshold Samples', alpha=0.7, color=colors[idx])
#     bars_correct = ax.bar(x_pos + bar_width/2, correct_samples, bar_width, 
#                          label='Correct Samples', alpha=1.0, color=colors[idx])
    
#     # 添加数值标签和准确率
#     for i, (total, correct) in enumerate(data):
#         accuracy = correct / total
        
#         # 在条形上方添加准确率
#         # ax.text(i, max(total, correct) + 2, f'{accuracy:.3f}', 
#         #         ha='center', va='bottom', fontsize=10, fontweight='bold')
        
#         # 在条形内部添加样本数（可选）
#         ax.text(i - bar_width/2, total/2, f'{total}', 
#                 ha='center', va='center', fontsize=9, fontweight='bold', color='white')
#         ax.text(i + bar_width/2, correct/2, f'{correct}', 
#                 ha='center', va='center', fontsize=9, fontweight='bold', color='white')
    
#     # 设置子图属性
#     ax.set_title(model_name, fontsize=12, fontweight='bold')
#     ax.set_xlabel('Threshold')
#     ax.set_ylabel('Sample Count')
#     ax.set_xticks(x_pos)
#     ax.set_xticklabels(thresholds)
#     ax.legend()
#     ax.set_ylim(0, 140)
#     ax.grid(axis='y', alpha=0.3)

# plt.tight_layout()
# plt.subplots_adjust(top=0.85)
# plt.show()


# import matplotlib.pyplot as plt
# import numpy as np


# data = {
#     "ChatGLM-4.6": {
#         "accuracy": 0.805,
#         "perfect_matches": 60
#     },
#     "Qwen3-Max": {
#         "accuracy": 0.843,
#         "perfect_matches": 67
#     },
#     "Kimi-K2": {
#         "accuracy": 0.785,
#         "perfect_matches": 56
#     },
#     "DeepSeek-V3.2-exp": {
#         "accuracy": 0.82,
#         "perfect_matches": 62
#     }
# }

# # 提取数据
# models = list(data.keys())
# accuracies = [data[model]["accuracy"] for model in models]
# perfect_matches = [data[model]["perfect_matches"] for model in models]

# # 创建图形和子图
# fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# # 设置颜色
# colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']

# # 绘制准确率条形图
# bars1 = ax1.bar(models, accuracies, color=colors, alpha=0.8, edgecolor='black', linewidth=0.5)
# ax1.set_title('Compare For Accuracy', fontsize=14, fontweight='bold', pad=20)
# ax1.set_ylabel('Accuracy', fontsize=12)
# ax1.set_ylim(0.75, 0.87)
# ax1.grid(axis='y', alpha=0.3, linestyle='--')

# # 在准确率条形上添加数值标签
# for bar, accuracy in zip(bars1, accuracies):
#     height = bar.get_height()
#     ax1.text(bar.get_x() + bar.get_width()/2., height + 0.005,
#              f'{accuracy:.3f}', ha='center', va='bottom', fontweight='bold')

# # 绘制完美匹配数条形图
# bars2 = ax2.bar(models, perfect_matches, color=colors, alpha=0.8, edgecolor='black', linewidth=0.5)
# ax2.set_title('Compare For Perfect Matches', fontsize=14, fontweight='bold', pad=20)
# ax2.set_ylabel('Perfect Matches', fontsize=12)
# ax2.set_ylim(50, 72)
# ax2.grid(axis='y', alpha=0.3, linestyle='--')

# # 在完美匹配条形上添加数值标签
# for bar, matches in zip(bars2, perfect_matches):
#     height = bar.get_height()
#     ax2.text(bar.get_x() + bar.get_width()/2., height + 0.5,
#              f'{matches}', ha='center', va='bottom', fontweight='bold')

# # 旋转x轴标签以避免重叠
# for ax in [ax1, ax2]:
#     ax.tick_params(axis='x', rotation=45)
#     ax.tick_params(axis='both', which='major', labelsize=10)

# # 调整布局
# plt.tight_layout()

# # 显示图形
# plt.show()


# # 有序数组中查询指定数的上下界

# # 现一个在有序数组中查找目标值起始和结束位置的算法，时间复杂度为 O(log n)

# # 给你一个按照非递减顺序排列的整数数组 nums，和一个目标值 target。请你找出给定目标值在数组中的开始位置和结束位置
# # 如果数组中不存在目标值 target，返回 [-1，-1]。
# # 你必须设计并实现时间复杂度为 0(log n)的算法解决此问题,
# # 示例 1:
# # 输入:nums =[5,7,7,8,8,10],target = 8
# # 输出:[3,4]
# # 示例 2:
# # 输入:nums =[5,7,7,8,8,10]，target = 6
# # 输出:[-1,-1]
# # 示例 3:
# # 输入:nums=[]，target=0
# # 输出:[-1,-1]


# def solution(nums, target):
#     def find_left():
#         left, right = 0, len(nums) - 1
#         while left <= right:
#             mid = (left + right) // 2
#             if nums[mid] < target:
#                 left = mid + 1
#             else:
#                 right = mid - 1
#         return left

#     def find_right():
#         left, right = 0, len(nums) - 1
#         while left <= right:
#             mid = (left + right) // 2
#             if nums[mid] > target:
#                 right = mid - 1
#             else:
#                 left = mid + 1
#         return right

#     left = find_left()

#     # 是否存在
#     if left >= len(nums) or nums[left] != target:
#         return [-1, -1]

#     right = find_right()

#     return [left, right]


# nums =[]
# target = 6

# print(solution(nums, target))


import heapq

class ListNode:
    def __init__(self, val):
        self.val = val
        self.next = None


def solution(lists: list[ListNode]):
    dummy = ListNode(None)
    curr = dummy
    heap = []

    # 创建一个最小堆
    for i, node in enumerate(lists):
        if not node:
            continue
        heapq.heappush(heap, (node.val, i, node))

    while heap:
        val, i, node = heapq.heappop(heap)
        curr.next = ListNode(val)
        curr = curr.next

        # 处理node的子节点
        if node.next:
            heapq.heappush(heap, (node.next.val, i, node.next))
    
    return dummy.next


p1 = ListNode(1)
p1.next = ListNode(3)
p1.next.next = ListNode(4)

p2 = ListNode(1)
p2.next = ListNode(4)
p2.next.next = ListNode(5)

p3 = ListNode(2)
p3.next = ListNode(6)

lists = [p1, p2, p3]

ans = solution(lists)

while ans:
    print(ans.val)
    ans = ans.next
