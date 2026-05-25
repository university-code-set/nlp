import torch.nn as nn
from torch.nn.modules import Module


class Encoder(Module):
    def __init__(self, num_embeddings, embedding_dim=50):
        super().__init__()
        self.embedding = nn.Embedding(num_embeddings, embedding_dim, 1)
        self.gru = nn.GRU(embedding_dim, 128, 2, batch_first=True, bidirectional=True)
    
    def forward(self, X):
        out = self.embedding(X)
        return self.gru(out)


class Decoder(Module):
    def __init__(self, num_embeddings, embedding_dim=50):
        super().__init__()
        self.embedding = nn.Embedding(num_embeddings, embedding_dim, 1)
        self.gru = nn.GRU(embedding_dim, 128, 2, batch_first=True, bidirectional=True)
        self.fc = nn.Linear(128 * 2, 41082)  # 如果是双向的 GRU，那么输入维度需要 * 2
    
    def forward(self, X, hx=None):
        out = self.embedding(X)
        output, _ = self.gru(out, hx)
        return self.fc(output)


class Seq2Seq(Module):
    def __init__(self, num_embeddings_eng, num_embeddings_fra):
        super().__init__()
        self.encoder = Encoder(num_embeddings_eng)
        self.decoder = Decoder(num_embeddings_fra)

    def forward(self, X, y):
        _, hn = self.encoder(X)
        return self.decoder(y, hn)
