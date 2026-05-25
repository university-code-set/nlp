# from collections import defaultdict, Counter
#
# import pandas as pd
# import numpy as np
#
#
# def data_prev_process(path: str) -> list[list[tuple[str, str]]]:
#     """数据预处理"""
#     df = pd.read_csv(path, encoding='ISO-8859-1')
#
#     # 数据预处理
#     _sentences = []
#     _sentence = []
#
#     for index, row in df.iterrows():
#         if row['Word'] == '.':
#             if _sentence:
#                 _sentences.append(_sentence)
#                 _sentence = []
#             continue
#         _sentence.append((row['Word'], row['POS']))
#
#     if _sentence:  # 处理最后一个句子
#         _sentences.append(_sentence)
#
#     return _sentences
#
#
# def count() -> tuple[Counter, Counter]:
#     """统计标签和词的数量"""
#     tags = []
#     words = []
#     for sentence in sentences:
#         for _word, _tag in sentence:
#             tags.append(_tag)
#             words.append(_word)
#     return Counter(tags), Counter(words)
#
#
# def init_matrix() -> tuple[np.ndarray, np.ndarray, np.ndarray, list[str], list[str]]:
#     """初始化A, B, PI矩阵"""
#     _tag_set = list(tag_count.keys())
#     _word_set = list(word_count.keys())
#
#     _A = np.zeros((len(_tag_set), len(_tag_set)))
#     _B = np.zeros((len(_tag_set), len(_word_set)))
#     _PI = np.zeros(len(_tag_set))
#
#     return _A, _B, _PI, _tag_set, _word_set
#
#
# def calculate_probabilities():
#     """分别计算初始概率、转移概率、观测概率"""
#     # 计算初始概率PI
#     start_tag_counts = Counter(sentence[0][1] for sentence in sentences)
#     for tag, count in start_tag_counts.items():
#         PI[tag_to_index[tag]] = count / len(sentences)
#
#     # 计算转移概率A
#     transition_counts = defaultdict(lambda: defaultdict(int))
#     for sentence in sentences:
#         for i in range(len(sentence) - 1):
#             current_tag = sentence[i][1]
#             next_tag = sentence[i + 1][1]
#             transition_counts[current_tag][next_tag] += 1
#
#     for current_tag, next_tag_counts in transition_counts.items():
#         current_tag_index = tag_to_index[current_tag]
#         total_count = sum(next_tag_counts.values())
#         for next_tag, count in next_tag_counts.items():
#             next_tag_index = tag_to_index[next_tag]
#             A[current_tag_index][next_tag_index] = count / total_count
#
#     # 计算观测概率B
#     emission_counts = defaultdict(lambda: defaultdict(int))
#     for sentence in sentences:
#         for word, tag in sentence:
#             emission_counts[tag][word] += 1
#
#     for tag, word_counts in emission_counts.items():
#         tag_index = tag_to_index[tag]
#         total_count = sum(word_counts.values())
#         for word, count in word_counts.items():
#             word_index = word_to_index[word]
#             B[tag_index][word_index] = count / total_count
#
#
# def viterbi(sentence):
#     """Viterbi算法"""
#     n = len(sentence)
#     m = len(tag_to_index)
#
#     V = np.zeros((n, m))
#     backpointer = np.zeros((n, m), dtype=int)
#
#     for j in range(m):
#         word_index = word_to_index.get(sentence[0], -1)
#         if word_index != -1:
#             V[0, j] = PI[j] * B[j, word_index]
#         else:
#             V[0, j] = PI[j]
#
#     for t in range(1, n):
#         for j in range(m):
#             word_index = word_to_index.get(sentence[t], -1)
#             if word_index != -1:
#                 V[t, j] = max(V[t - 1, k] * A[k, j] * B[j, word_index] for k in range(m))
#                 backpointer[t, j] = np.argmax([V[t - 1, k] * A[k, j] for k in range(m)])
#             else:
#                 V[t, j] = max(V[t - 1, k] * A[k, j] for k in range(m))
#                 backpointer[t, j] = np.argmax([V[t - 1, k] * A[k, j] for k in range(m)])
#
#     best_path = np.zeros(n, dtype=int)
#     best_path[n - 1] = np.argmax(V[n - 1, :])
#     for t in range(n - 2, -1, -1):
#         best_path[t] = backpointer[t + 1, best_path[t + 1]]
#
#     return [list(tag_to_index.keys())[index] for index in best_path]
#
#
# def test(target_sentence: str):
#     sentence_list = target_sentence.split()
#     pos_tags = viterbi(sentence_list)
#     print(list(zip(sentence_list, pos_tags)))
#
#
# if __name__ == '__main__':
#     sentences = data_prev_process('./ner_dataset.csv')
#     tag_count, word_count = count()
#     A, B, PI, tag_set, word_set = init_matrix()
#     # 创建词性和词的索引映射
#     tag_to_index = {tag: i for i, tag in enumerate(tag_set)}
#     word_to_index = {word: i for i, word in enumerate(word_set)}
#     calculate_probabilities()
#
#     # 对句子进行词性标注
#     test("featuring re-export of imported consumer goods to neighboring countries")

import pandas
import numpy


df = pandas.read_csv('./HMM/ner_dataset.csv', encoding='ISO-8859-1')
word2id = {}
tag2id = {}
id2tag = {}

for word, tag in zip(df['Word'], df['POS']):
    tag = tag.strip()
    if word not in word2id:
        word2id[word] = len(word2id)
    if tag not in tag2id:
        tag2id[tag] = len(tag2id)
        id2tag[len(id2tag)] = tag

m, n = len(word2id), len(tag2id)
A = numpy.zeros((n, n), float)
B = numpy.zeros((n, m), float)
PI = numpy.zeros((n,), float)

pre_tag = ''
for word, tag in zip(df['Word'], df['POS']):
    tag = tag.strip()
    B[tag2id[tag], word2id[word]] += 1
    if not pre_tag:
        PI[tag2id[tag]] += 1
    else:
        A[tag2id[pre_tag], tag2id[tag]] += 1
    if word == '.':
        pre_tag = ''
    else:
        pre_tag = tag

PI /= numpy.sum(PI)
for idx in range(n):
    A[idx, :] /= numpy.sum(A[idx, :])
    B[idx, :] /= numpy.sum(B[idx, :])


def log(v):
    if v > 0:
        return numpy.log(v)
    else:
        return numpy.log(0.000001)


def viterbi(sentence):
    words = sentence.split()
    dp = numpy.zeros((len(words), n))
    for i in range(n):
        dp[0, i] = log(PI[i]) + log(B[i, word2id[words[0]]])
    for i in range(1, len(words)):
        for j in range(n):
            dp[i, j] = max([dp[i - 1, k] + log(A[k, j]) + log(B[j, word2id[words[i]]])
                            for k in range(n)])
    for i in range(len(words)):
        print(id2tag[numpy.argmax(dp[i, :])])  # noqa


viterbi('featuring re-export of imported consumer goods to neighboring countries')
