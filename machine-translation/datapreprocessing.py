from functools import lru_cache

import torch
from torch.utils.data import Dataset


@lru_cache()
def load_data():
    english_sentences = []
    franch_sentences = []

    for line in open("./dataset/eng-fra.txt", 'r', encoding='utf8'):
        line = line.strip()
        english_sentence, franch_sentence = line.split('\t')

        english_sentences.append(english_sentence.split())
        franch_sentences.append(franch_sentence.split())
        
    return english_sentences, franch_sentences


def set_word2id(sentences):
        word2id = {"UNK": 0, "PAD": 1, "BOS": 2, "EOS": 3}
        for sentence in sentences:
            for word in sentence:
                word2id.setdefault(word, len(word2id))
        return word2id


def set_id2word(word2id):
    return {v: k for k, v in word2id.items()}


@lru_cache()
def load_word_dict():
    english_sentences, franch_sentences = load_data()

    word2id_eng = set_word2id(english_sentences)
    word2id_fra = set_word2id(franch_sentences)
    id2word_eng = set_id2word(word2id_eng)
    id2word_fra = set_id2word(word2id_fra)

    return word2id_eng, id2word_eng, word2id_fra, id2word_fra


class WordSet:
    def __init__(self):
        self.word2id_eng, self.id2word_eng,self.word2id_fra, self.id2word_fra = load_word_dict()

    def transform(self, sentence, max_len=15, is_eng=True):
        """
        句子转ID列表
        ['I', 'Love', 'You'] -> [5, 2, 0]
        """
        sentence = sentence[:]
        n = len(sentence)
        if n < max_len:
            sentence.extend(["PAD"] * (max_len - n))
        if n > max_len:
            sentence = sentence[:max_len]
        word2id = self.word2id_eng if is_eng else self.word2id_fra
        return [word2id.get(word, 0) for word in sentence]

    def invert_transform(self, ids):
        pass


class TranslationDataset(Dataset):
    def __init__(self, eng_sentences, fra_sentences, max_len=15):
        self.eng_sentences = eng_sentences
        self.fra_sentences = fra_sentences
        self.wordset = WordSet()
        self.max_len = max_len
    
    def __len__(self):
        return len(self.eng_sentences)

    def __getitem__(self, index):
        eng_sentence = self.eng_sentences[index]
        fra_sentence = self.fra_sentences[index]
        # 将句子转为 id 的列表
        eng_ids = self.wordset.transform(eng_sentence, max_len=self.max_len)
        fra_ids = self.wordset.transform(fra_sentence, max_len=self.max_len, is_eng=False)
        eng_ids = torch.tensor(eng_ids, dtype=torch.long)
        fra_ids = torch.tensor(fra_ids, dtype=torch.long)
        # 句子原始的长度
        org_eng_len = torch.tensor(len(eng_sentence), dtype=torch.long)
        org_fra_len = torch.tensor(len(fra_sentence), dtype=torch.long)
        return eng_ids, fra_ids, org_eng_len, org_fra_len


if __name__ == "__main__":
    # ws = WordSet()
    # print(ws.transform(["666", "Love", "you", "me", "you"]))
    word2id_eng, id2word_eng, word2id_fra, id2word_fra = load_word_dict()
    print(len(word2id_eng))
    print(len(word2id_fra))
