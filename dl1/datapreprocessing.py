import json
import os
from functools import lru_cache

import jieba
import torch
from torch.utils.data import Dataset

import settings


@lru_cache()
def load_conversations():
    with open(os.path.join(settings.DATASET_ROOT, 'conversations.corpus.json'), 'r', encoding='utf8') as fp:
        return json.load(fp)['conversations']


@lru_cache()
def load_data():
    """
    清理并加载数据
    return: 词到 id 的映射、id 到词的映射、总数据集列表 [(x1, y1), (x2, y2), ...]
    """
    conversations = load_conversations()
    word2id = {"PAD": settings.PADDING_IDX, "UNK": settings.UNKNOWN_IDX}
    data = []
    for conversation in conversations:
        # 构建词到 id 的映射
        for sentence in conversation:
            for word in jieba.cut(sentence):
                word2id.setdefault(word, len(word2id))
        # 构建 x、y 数据集
        if len(conversation) % 2 != 0:  # 奇数轮对话，截断最后一句话
            conversation = conversation[:-1]
        for i in range(0, len(conversation), 2):
            data.append((conversation[i], conversation[i + 1]))
    # 构建 id 到词的映射
    id2word = {v: k for k, v in word2id.items()}
    return word2id, id2word, data


class WordSet:
    """
    构建词集合工具类，保存 词映射数字的词典 以及 将词序列转为固定长度的数字序列 的方法
    """
    def __init__(self):
        self.word2id, self.id2word, _ = load_data()

    def transform(self, sentence):
        """
        将词序列转为固定长度的数字序列
        """
        sentence_len = len(sentence)
        if sentence_len > settings.MAX_SENTENCE_LEN:  # 大于最大长度，截断
            sentence = sentence[:settings.MAX_SENTENCE_LEN]
        elif sentence_len < settings.MAX_SENTENCE_LEN:  # 小于最小长度，打补丁
            sentence.extend([self.id2word[settings.PADDING_IDX]] * (settings.MAX_SENTENCE_LEN - sentence_len))
        return [self.word2id.get(word, settings.UNKNOWN_IDX) for word in sentence]


class Chatbotds(Dataset):
    """
    创建数据集合 Chatbotds 类，用于读取conversations.corpus.json文件的内容用于训练（注意：您要分析问答内容的先后顺序）
    """

    def __init__(self, data):
        self.data = data  # 这里的 data 是训练集或测试集，由外部传入
        self.ws = WordSet()

    def __len__(self):
        return len(self.data)

    def __getitem__(self, item):
        x, y = self.data[item]
        x = jieba.lcut(x)
        y = jieba.lcut(y)
        # x 的真实长度
        x_len = settings.MAX_SENTENCE_LEN if len(x) > settings.MAX_SENTENCE_LEN else len(x)
        # y 的真实长度
        y_len = settings.MAX_SENTENCE_LEN if len(y) > settings.MAX_SENTENCE_LEN else len(y)
        x = torch.tensor(self.ws.transform(x), dtype=torch.long)
        y = torch.tensor(self.ws.transform(y), dtype=torch.long)
        return x, y, torch.tensor(x_len), torch.tensor(y_len)
