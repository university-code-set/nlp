from sklearn.model_selection import train_test_split
import torch.nn as nn
from torch.optim import Adam
from torch.utils.data import DataLoader

from datapreprocessing import load_data, TranslationDataset
from nn import Seq2Seq


english_sentences, franch_sentences = load_data()
results = train_test_split(english_sentences, franch_sentences, train_size=0.7, test_size=0.3)
eng_train, eng_test, fra_train, fra_test = results

train_dataset = TranslationDataset(eng_train, fra_train)
train_dataloader = DataLoader(train_dataset, batch_size=16, shuffle=True)
test_dataset = TranslationDataset(eng_test, fra_test)

model = Seq2Seq(25169, 41082)
optimizer = Adam(model.parameters())
criterion = nn.CrossEntropyLoss()

losses = []
for X_batch, y_batch, X_lens, y_lens in train_dataloader:
    output = model(X_batch, y_batch)
    loss = criterion(output.reshape(-1, 41082), y_batch.reshape(-1))
    loss.backward()
    optimizer.step()
    optimizer.zero_grad()
    losses.append(loss.item())

print(losses)


# import torch
# import torch.nn as nn


# X = torch.randint(0, 200, (3, 15))

# embedding = nn.Embedding(200, 100)
# lstm = nn.LSTM(100, 256, 3, batch_first=True, bidirectional=False)

# out = embedding(X)
# output, (hn, _) = lstm(out)

# print(output.size())
# print(hn.size())

# import torch
# import torch.nn as nn

# criterion = nn.CrossEntropyLoss()
# x = torch.rand(3, 15, 300)
# y = torch.randint(0, 300, (3, 15))
# print(criterion(x.reshape(-1, 300), y.reshape(-1)))
