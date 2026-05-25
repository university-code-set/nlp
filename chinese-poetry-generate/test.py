import torch
from transformers import TextGenerationPipeline

from nn import load_gpt2_model
from utils import setup_seed


setup_seed(666)
tokenizer, model = load_gpt2_model()
model.load_state_dict(torch.load('./pretrained-models/poetry-gpt2.pth'))
text_generator = TextGenerationPipeline(model, tokenizer)   

# tags = ["沉默", "泥泞", "曲折", "伤口", "未梦"]
# 蝶茧轻断风杨柳
# 烟深半夜簷头黄
# 泥泞不多伤口水
# 唯有蟾蜍说病非

# tags = ["银鞍照白马"]
# 一枝冷梅残桂稀
# 碧影飘摇倚银鞍
# 斜日堆香寒笋烂
# 飞风为报金波殷

# tags = ["落日", "约定", "泪眼"]
# 池边斜日堕云微
# 高歌一曲落伤心
# 一纸约定寄君来
# 唯欠辛勤向月垂

# tags = ["春天", "花开", "啼鸟", "思念"]
# 春日美景 + 情感寄托
# 花开花落思念难
# 春天啼鸟尚迟迟
# 春来还向郊园里
# 万里南行一思念

# tags = ["秋风", "孤舟", "月落", "离愁"]
# 秋夜孤寂 + 离别之情
# 楚天渐近海莺啼
# 独立山边宿黄叶
# 飘空见月落孤舟
# 更向西村头青冥

tags = ["边关", "黄沙", "马蹄", "征战"]
# 边塞豪情 + 英勇将士
# 戍旗飞起战尘飞
# 岸西百里无烟云
# 兀兀公布听军声
# 白日边关未定踪


keywords = "，".join(tags)
prompt = keywords + "："

outputs = text_generator(
    prompt, 
    max_length=48, 
    do_sample=True,
    temperature=0.9,
    top_k=50,
    repetition_penalty=1.2,
    num_return_sequences=5,
)
for output in outputs:
    generated_text = output['generated_text']
    results = generated_text.rsplit('：', 1)[-1]
    poetry = "".join(results.split())
    print(poetry[:7])
    print(poetry[7: 14])
    print(poetry[14: 21])
    print(poetry[21: 28])
    print("-" * 14)

# import matplotlib.pyplot as plt
# import math

# with open("loss.txt", "r", encoding="utf8") as f:
#     losses = eval(f.read())

# perplexities = [math.exp(loss) for loss in losses]

# plt.plot(perplexities)
# plt.xlabel("Batch")
# plt.ylabel("Perplexity")
# plt.title("Perplexities")
# plt.show()

# import bert_score

# cands = ["小城无主者多悲 离乱吏家亦有亲 不知岁月迁谁次 一旦年幼便乡村"]
# refs = ["鬓眉雪色犹嗜酒 言辞淳朴古人风 乡村年少生离乱 见话先朝如梦中"]

# P, R, F1 = bert_score.score(
#     cands, 
#     refs, 
#     model_type="./pretrained-models/bert-base-chinese", 
#     verbose=True,
#     device='cpu',
#     num_layers=8
# )
# print(F1)
# print(f"System level F1 score: {F1.mean():.3f}")


# # Perplexity 评价指标
# import math
# import torch
# from torch.utils.data import DataLoader
# from sklearn.model_selection import train_test_split

# from nn import load_gpt2_model
# from data_preprocessig import load_poetries, PoetryDataset
# from utils import setup_seed


# setup_seed(666)
# poetries = load_poetries()

# _, test_poetries = train_test_split(poetries, train_size=0.7, test_size=0.3)

# test_dataset = PoetryDataset(test_poetries)

# test_dataloader = DataLoader(test_dataset, 1)

# _, gpt2_model = load_gpt2_model()
# gpt2_model.load_state_dict(torch.load('./pretrained-models/poetry-gpt2.pth'))

# losses = []
# for tag_ids, attention_masks, poetry_ids in test_dataloader:
#     with torch.no_grad():
#         output = gpt2_model(tag_ids, attention_mask=attention_masks, labels=poetry_ids)
#     loss = output.loss
#     losses.append(loss.item())

# print(losses)
# print(math.exp(sum(losses) / len(losses)))
# # 219.1254928099504


# # BERTScore指标
# import torch
# import bert_score
# from sklearn.model_selection import train_test_split
# from transformers import TextGenerationPipeline

# from data_preprocessig import load_poetries
# from nn import load_gpt2_model
# from utils import setup_seed

# setup_seed(666)
# tokenizer, model = load_gpt2_model()
# model.load_state_dict(torch.load('./pretrained-models/poetry-gpt2.pth'))
# text_generator = TextGenerationPipeline(model, tokenizer)   

# poetries = load_poetries()
# _, test_poetries = train_test_split(poetries, train_size=0.7, test_size=0.3)

# condidates = []
# references = []
# for poetry in test_poetries:

#     tags = "，".join(poetry['tags'])
#     prompt = tags + '：'

#     # 生成诗句
#     output = text_generator(
#         prompt, 
#         max_length=48, 
#         do_sample=True,
#         temperature=0.9,
#         top_k=50,
#         repetition_penalty=1.2,
#     )

#     generated_text = output[0]['generated_text']
#     results = generated_text.rsplit('：', 1)[-1]
#     generated_poem = "".join(results.split())[:28]  # 截取前 28 字
#     reference_poem = "".join(poetry["paragraphs"].split())
#     condidates.append(generated_poem)
#     references.append(reference_poem)

# print(condidates)
# print(references)

# P, R, F1 = bert_score.score(
#     condidates, 
#     references, 
#     model_type="./pretrained-models/bert-base-chinese", 
#     verbose=True,
#     device='cpu',
#     num_layers=8
# )

# print(F1.tolist())
# print(F1.mean())
# # 0.6384
