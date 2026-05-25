import re
import string
from typing import List, Tuple, Dict

import pandas
from nltk.tokenize import word_tokenize
from nltk.stem.wordnet import WordNetLemmatizer
from nltk.tag import pos_tag


def data_clean(sentences: pandas.Series) -> List[List[Tuple[str, str]]]:
    """
    1. 去除特殊符号、去除数字。
    2. 对每个句子分词并转换为小写。
    3. 为每个单词标注词性。

    返回一个列表，列表里面对应每个句子的单词列表，列表里面是具体的单词和这个单词的词性。
    """
    escape = re.escape(string.punctuation + string.digits)
    regex = re.compile(f'[{escape}]')
    cleaned = []
    for sentence in sentences:
        tokenized_sentence = word_tokenize(regex.sub('', sentence).lower())
        cleaned.append(pos_tag(tokenized_sentence))
    return cleaned


def lemmatize(sentences: List[List[Tuple[str, str]]]) -> List[List[str]]:
    """
    词形还原：
    looking -> look
    leaves -> leaf
    """
    lemmatizer = WordNetLemmatizer()
    lemmatized = []
    types_set = {'a', 'v', 'n', 'r'}  # 类型集合

    for sentence in sentences:
        curr_sentence = [] 
        for word, tag in sentence:
            _tag = tag[0].lower()
            if _tag == 'j':
                _tag = 'a'

            res = lemmatizer.lemmatize(word, _tag) if _tag in types_set else word

            curr_sentence.append(res)

        lemmatized.append(curr_sentence)
    return lemmatized


def stem(sentences: List[List[Tuple[str, str]]]) -> List[List[str]]:
    """
    词干提取：cats -> cat
    效果不好
    """
    # from nltk.stem.porter import PorterStemmer
    from nltk.stem.snowball import SnowballStemmer

    stemmer = SnowballStemmer('english')
    res = []
    for sentence in sentences:
        curr = []
        for word in sentence:
            curr.append(stemmer.stem(word[0]))
        res.append(curr)
    return res


def word2id(sentences: List[List[str]]) -> Dict[str, int]:
    """单词到ID"""
    word2id_dict = {}
    _id = 0
    for sentence in sentences:
        for word in sentence:
            if word not in word2id_dict:
                word2id_dict[word] = _id
                _id += 1
    return word2id_dict


def id2word(word2id_dict: Dict[str, int]) -> Dict[int, str]:
    """ID到单词"""
    return {_id: word for word, _id in word2id_dict.items()}


if __name__ == '__main__':
    df = pandas.read_csv('yelp.csv', delimiter=',')
    sentences = df['text']
    
    # print(stem(data_clean(sentences)))
    sentences = lemmatize(data_clean(sentences))
    word2id_dict = word2id(sentences)
    id2word_dict = id2word(word2id_dict)

    print(word2id_dict)
    print()
    print(id2word_dict)
    