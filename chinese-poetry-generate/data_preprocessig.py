import os
import json
from functools import lru_cache, partial

import torch
from torch.utils.data import Dataset

from nn import load_gpt2_model


DATASET_ROOT = './dataset'
POETRIES_PATH = os.path.join(DATASET_ROOT, 'poetries.json')


@lru_cache()
def load_poetries():
    """加载诗歌数据集"""
    return json.load(open(POETRIES_PATH, 'r', encoding='utf-8'))


class WordSet:
    def __init__(self):
        tokenizer, _ = load_gpt2_model()
        self.tokenizer = partial(
            tokenizer, 
            padding="max_length", 
            truncation=True, 
            add_special_tokens=False
        )
        self.pad_token_id = tokenizer.pad_token_id
        self.split_token = "[line]"

    def transform(self, poetry: dict, poetry_max_len=32, tag_max_len=16):
        """
        Args:
            poetry: 古诗内容
            poetry_max_len: 诗歌的最大长度限制（28 + 4）
            tag_max_len: 标签的最大长度（逗号的个数 + 冒号 + 标签本身的长度）

        Returns:
            full_input_ids: 标签 + 古诗词的 ID 列表
            full_attention_mask_ids: 注意力掩码 ID 列表
            final_labels_ids: 经过处理的标签 + 古诗词的 ID 列表
        """
        tags = "，".join(poetry['tags']) + '：'
        paragraphs = poetry['paragraphs']
        # 处理前："蓬头穉子学垂纶 侧坐莓苔草映身 路人借问遥招手 怕得鱼惊不应人"
        # 处理后："[line]蓬头穉子学垂纶[line]侧坐莓苔草映身[line]路人借问遥招手[line]怕得鱼惊不应人"
        processed_paragraphs = []
        for sentence in paragraphs.split(maxsplit=3):
            processed_paragraphs.extend([self.split_token, sentence])
        processed_paragraphs = "".join(processed_paragraphs)

        inputs = self.tokenizer(tags, max_length=tag_max_len)
        labels = self.tokenizer(processed_paragraphs, max_length=poetry_max_len)

        input_ids = inputs["input_ids"]
        intput_attention_mask_ids = inputs["attention_mask"]
        label_ids = labels["input_ids"]
        label_attention_mask_ids = labels["attention_mask"]

        full_input_ids = input_ids + label_ids
        full_attention_mask_ids = intput_attention_mask_ids + label_attention_mask_ids

        final_labels_ids = [-100] * len(input_ids) + label_ids  # 忽略 tag 的 loss
        # 忽略 pad token 的 loss
        for i in range(len(final_labels_ids)):
            if final_labels_ids[i] == self.pad_token_id:
                final_labels_ids[i] = -100

        return full_input_ids, full_attention_mask_ids, final_labels_ids


@lru_cache()
def get_word_set():
    """获取全局 WordSet 实例"""
    return WordSet()


class PoetryDataset(Dataset):
    def __init__(self, poetries):
        self.ws = get_word_set()
        self.poetries = poetries

    def __len__(self):
        return len(self.poetries)

    def __getitem__(self, idx):
        poetry = self.poetries[idx]
        full_input_ids, full_attention_mask_ids, final_labels_ids = self.ws.transform(poetry)
        return (
            torch.tensor(full_input_ids), 
            torch.tensor(full_attention_mask_ids), 
            torch.tensor(final_labels_ids)
        )


if  __name__ == "__main__":
    from torch.utils.data import DataLoader

    poetries = load_poetries()
    print(len(poetries))  # 10602

    # dataset = PoetryDataset(poetries[:100])
    # print(dataset[90])

    # print(dataset[0][0].shape)
    # print(dataset[0][1].shape)
    # print(dataset[0][2].shape)

    # dataloader = DataLoader(dataset, batch_size=8)

    # for batch in dataloader:
    #     tag_ids, attention_masks, poetry_ids = batch
    #     print(tag_ids.shape)
    #     print(attention_masks.shape)
    #     print(poetry_ids.shape)
    #     break
