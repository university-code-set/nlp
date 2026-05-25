from functools import lru_cache

import numpy
import torch
import random
import jieba.analyse as analyse
from opencc import OpenCC


STOP_WORDS = set("，。！？、；：“”（）《》【】")


@lru_cache()
def create_opencc():
    return OpenCC('t2s')


def simplify(text: str) -> str:
    """将繁体中文转换为简体中文"""
    cc = create_opencc()
    return cc.convert(text)


def is_stop_word(word: str) -> bool:
    """判断一个词是否是停用词"""
    if len(word) != 1:
        return False
    return word in STOP_WORDS


def extract_tags(poem, topK=5):
    """通过 TF-IDF 的方式提取诗句中的关键词"""
    return analyse.extract_tags(poem, topK=topK, allowPOS=('ns', 'n', 'vn', 'v', 'a'))


def setup_seed(seed):
    """固定随机种子"""
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    numpy.random.seed(seed)
    random.seed(seed)
    torch.backends.cudnn.deterministic = True


if __name__ == "__main__":
    print(simplify('和令狐相公尋白閣老見留小飲因贈'))
