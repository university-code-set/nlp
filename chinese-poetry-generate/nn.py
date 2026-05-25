from functools import lru_cache

from transformers import BertTokenizer, GPT2LMHeadModel


GPT2_MODEL_PATH = "./pretrained-models/gpt2-chinese-cluecorpussmall"


@lru_cache()
def load_gpt2_model() -> tuple[BertTokenizer, GPT2LMHeadModel]:
    tokenizer = BertTokenizer.from_pretrained(GPT2_MODEL_PATH)
    model = GPT2LMHeadModel.from_pretrained(GPT2_MODEL_PATH)
    # 添加特殊标志位
    tokenizer.add_special_tokens({'additional_special_tokens': ['[line]']})
    model.resize_token_embeddings(len(tokenizer))
    return tokenizer, model
