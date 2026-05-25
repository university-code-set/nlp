import torch

out = torch.rand((4, 15, 286))
res = torch.argmax(out, dim=-1)
print(res)
print(res.shape)
