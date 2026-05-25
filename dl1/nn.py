import torch
import torch.nn as nn
from torch.nn.utils.rnn import pack_padded_sequence, pad_packed_sequence

import settings


class Encoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.embedding = nn.Embedding(
            settings.NUM_EMBEDDINGS,
            settings.EMBEDDING_DIM,
            settings.PADDING_IDX
        )
        self.lstm = nn.LSTM(settings.EMBEDDING_DIM, 256, 2, batch_first=True, bidirectional=True)

    def forward(self, X, X_lens):  # noqa
        X = self.embedding(X)
        X = pack_padded_sequence(X, X_lens, batch_first=True, enforce_sorted=False)
        out, (hn, cn) = self.lstm(X)
        out = pad_packed_sequence(out, True)
        return out[0], hn, cn


class Decoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.embedding = nn.Embedding(
            settings.NUM_EMBEDDINGS,
            settings.EMBEDDING_DIM,
            settings.PADDING_IDX
        )
        self.lstm = nn.LSTM(settings.EMBEDDING_DIM, 256, 2, batch_first=True, bidirectional=True)
        self.fc = nn.Linear(256 * 2, 286)

    def forward(self, y, hn, cn):
        y = self.embedding(y)
        out, (hn, _) = self.lstm(y, (hn, cn))
        return self.fc(out)


class Seq2Seq(nn.Module):
    def __init__(self):
        super().__init__()
        self.encoder = Encoder()
        self.decoder = Decoder()

    def forward(self, X, y, X_lens):
        out, hn, cn = self.encoder(X, X_lens)
        out = self.decoder(y, hn, cn)
        return out
