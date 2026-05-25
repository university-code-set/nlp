import torch
from sklearn.model_selection import train_test_split
from torch.utils.data import DataLoader
from torch.optim import Adam

import settings
from datapreprocessing import load_data, Chatbotds
from nn import Seq2Seq


_, _, data = load_data()
train_data, test_data = train_test_split(data, train_size=settings.TRAIN_RATE, test_size=settings.TEST_RETE)

train_dataset = Chatbotds(train_data)
test_dataset = Chatbotds(test_data)

train_dataloader = DataLoader(train_dataset, batch_size=4, shuffle=True)
test_dataloader = DataLoader(test_dataset, batch_size=4)

model = Seq2Seq()
criterion = torch.nn.CrossEntropyLoss()
optimizer = Adam(model.parameters())
epochs = 1

losses = []
for _ in range(epochs):
    for X_batch, y_batch, X_lens, y_lens in train_dataloader:
        out = model(X_batch, y_batch, X_lens)
        out = out.permute(0, 2, 1)
        loss = criterion(out, y_batch)
        loss.backward()
        optimizer.step()
        optimizer.zero_grad()
        losses.append(loss.item())

print(losses)
