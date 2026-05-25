from functools import lru_cache

import httpx
import torch
from transformers import (
    BertTokenizer, 
    BertForSequenceClassification, 
    BertTokenizerFast, 
    BertModel
)
from sentence_transformers import SentenceTransformer

from data_preprocessing import setup_seed


setup_seed()


@lru_cache()
def load_bert_model(model_path: str = './pretrained-models/bert-base-chinese') -> tuple[BertForSequenceClassification, BertTokenizer]:
    tokenizer = BertTokenizer.from_pretrained(model_path)
    model = BertForSequenceClassification.from_pretrained(model_path, num_labels=4)
    return model, tokenizer


@lru_cache()
def classify_intention(intention: str) -> int:
    model, tokenizer = load_bert_model("./pretrained-models/classification-bert")
    model.eval()
    inputs = tokenizer(
        intention, 
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=16
    )
    outputs = model(**inputs)
    logits = outputs.logits
    return torch.argmax(torch.softmax(logits, dim=-1), dim=-1).item()


def load_sentence_bert_model(model_path: str = './pretrained-models/sentence-bert') -> tuple[BertModel, BertTokenizerFast]:
    """
    效果不好，不建议使用：
    - cosine_similarity(['今天天气真好', "今天天气不好"]) -> 0.89850044
    - cosine_similarity(['我喜欢你', "我讨厌你"]) -> 1.0000002
    """
    tokenizer = BertTokenizerFast.from_pretrained(model_path)
    model = BertModel.from_pretrained(model_path)
    return model, tokenizer


def load_paraphrase_multilingual_minilm_model(
    model_path: str = './pretrained-models/paraphrase-multilingual-MiniLM-L12-v2',
    device: str = 'cpu',
    **kwargs
):
    return SentenceTransformer(model_path, device=device, **kwargs)


@lru_cache()
def load_bge_model(
    model_path: str = './pretrained-models/bge-base-zh-v1.5',
    device: str = 'cpu',
    **kwargs
):
    return SentenceTransformer(model_path, device=device, **kwargs)


@lru_cache()
def embed_text(text: str, require_query: bool = False, **kwargs):
    model = load_bge_model(**kwargs)
    if require_query:
        text = "为这个句子生成表示以用于检索相关文章：" + text
    return model.encode([text], normalize_embeddings=True).tolist()


def embed_text_by_qwen3(inputs: list[str], model: str = "qwen3-embed", require_query: bool = False):
    instruction = 'Given a web search query, retrieve relevant passages that answer the query'
    query_template = f'Instruct: {instruction}\nQuery: %s'
    if require_query:
        inputs = [query_template % i for i in inputs]
    url = "http://localhost:11434/api/embed"
    data = {
        "model": model,
        "input": inputs
    }
    response = httpx.post(url, json=data, timeout=60)
    return response.json()["embeddings"]


if __name__ == '__main__':
    model = load_paraphrase_multilingual_minilm_model()
    print(model.tokenize(["令人惊讶的是，这些受过训练的老鼠的幼崽及其后代，尽管从未接触过父亲或这种水果香味，也会被苯乙酮的气味惊吓到，并拥有与父亲相同的额外神经元。"]))
