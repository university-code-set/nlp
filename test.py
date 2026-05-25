# targets = []

# for filename in os.listdir(DATASET_ROOT):
#     poetries = json.load(open(os.path.join(DATASET_ROOT, filename), 'r', encoding='utf-8'))
#     for poetry in poetries:
#         paragraphs = poetry['paragraphs']
#         if not (len(paragraphs) == 2 and len(paragraphs[0]) == 16):
#             continue
#         for i in range(len(paragraphs)):
#             paragraphs[i] = simplify(paragraphs[i])
#         poetry['paragraphs'] = paragraphs
#         poetry['author'] = simplify(poetry['author'])
#         poetry['title'] = simplify(poetry['title'])
#         poetry.pop('id')
#         targets.append(poetry)

# json.dump(targets, open(os.path.join(DATASET_ROOT, 'poetries_tang_7.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

# import json

# from utils import extract_tags, is_stop_word


# poetries = json.load(open('./dataset/poetries.json', 'r', encoding='utf-8'))
# results = []

# for poetry in poetries:
#     paragraphs = poetry['paragraphs']
#     paragraphs = " ".join(paragraphs)
#     new_paragraphs = []

#     words = ""
#     for word in paragraphs:
#         if not is_stop_word(word) and word != ' ':
#             words += word
#         if len(words) == 7:
#             new_paragraphs.append(words)
#             words = ""

#     new_paragraphs = " ".join(new_paragraphs)

#     poetry['paragraphs'] = new_paragraphs
#     poetry['tags'] = extract_tags(new_paragraphs)
#     results.append(poetry)

# json.dump(results, open('./dataset/poetries1.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)


# import matplotlib.pyplot as plt

# plt.plot(a)
# plt.title("Loss curve")
# plt.xlabel("Batch")
# plt.ylabel("Loss")
# plt.show()


# from nltk.translate.bleu_score import sentence_bleu

# reference = [['春眠', '不觉晓', '处处', '闻啼鸟']]
# candidate = ['春眠', '不觉晓', '处处', '闻啼鸟']

# score = sentence_bleu(reference, candidate, weights=(0.5, 0.5))
# print(score)
