import random
import json
from functools import lru_cache

import torch
from torch.utils.data import DataLoader, TensorDataset
import numpy
from sklearn.model_selection import train_test_split


def setup_seed(seed=666):
    """固定随机种子"""
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    numpy.random.seed(seed)
    random.seed(seed)
    torch.backends.cudnn.deterministic = True


@lru_cache()
def load_data(test_size=0.2):
    """
    Returns: train_texts, val_texts, train_labels, val_labels
    """
    label2id = {
        "prev": 0,
        "next": 1,
        "repeat": 2,
        "query": 3,
    }

    intentions = json.load(open('intentions.json', encoding="utf8"))

    texts = []
    labels = []

    for intent, utterances in intentions.items():
        label_id = label2id[intent]
        for text in utterances:
            texts.append(text.strip())  # 去除首尾空格
            labels.append(label_id)

    return train_test_split(
        texts, labels,
        test_size=test_size,
        stratify=labels,  # 保证每类比例一致
    )


def create_dataloader(inputs: dict, labels, batch_size=8):
    input_ids = inputs['input_ids']
    attention_mask = inputs['attention_mask']
    dataset = TensorDataset(input_ids, attention_mask, torch.tensor(labels))
    return DataLoader(dataset, batch_size=batch_size, shuffle=True)


if __name__ == '__main__':
    load_data()
