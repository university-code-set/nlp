import os

import torch
from torch.optim import AdamW
from torch.utils.data import DataLoader
from sklearn.model_selection import train_test_split

from nn import load_gpt2_model
from data_preprocessig import load_poetries, PoetryDataset
from utils import setup_seed


# 设置随机种子
setup_seed(666)

device = "cuda" if torch.cuda.is_available() else "cpu"
epochs = 6

poetries = load_poetries()

train_poetries, test_poetries = train_test_split(poetries, train_size=0.7, test_size=0.3)

train_dataset = PoetryDataset(train_poetries)
test_dataset = PoetryDataset(test_poetries)

train_dataloader = DataLoader(train_dataset, 16, True)
test_dataloader = DataLoader(test_dataset, 8)

_, gpt2_model = load_gpt2_model()
gpt2_model.to(device)

optimizer = AdamW(gpt2_model.parameters(), lr=5e-5)

losses = []
for _ in range(epochs):
    for tag_ids, attention_masks, poetry_ids in train_dataloader:
        tag_ids = tag_ids.to(device)
        attention_masks = attention_masks.to(device)
        poetry_ids = poetry_ids.to(device)

        output = gpt2_model(tag_ids, attention_mask=attention_masks, labels=poetry_ids)
        loss = output.loss
        
        loss.backward()
        optimizer.step()
        optimizer.zero_grad()
        loss = loss.item()
        losses.append(loss)
    if os.path.exists('./stop.txt'):
        break

print(losses)
torch.save(gpt2_model.state_dict(), "./pretrained-models/poetry-gpt2.pth")
