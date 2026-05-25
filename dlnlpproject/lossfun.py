import torch
import torch.nn.functional as F

# y=torch.tensor([2.0,1.0,0.1])
y=torch.tensor([2.0,2.0,2.0])
# p=F.softmax(y)
p=torch.softmax(y,dim=0) #重要的函数
logp=torch.log(p)
print(p)
print(logp)
print(-torch.sum((p * logp)))

p=torch.tensor([1.0,0.0,0.0,0.0,0.0])
q1=torch.tensor([0.4,0.3,0.05,0.05,0.2])
q2=torch.tensor([0.98,0.01,0.0000001,0.0000001,0.01])
print(-((p * torch.log(q1)).sum()))
print(-((p * torch.log(q2)).sum()))

torch.manual_seed(10)
logits=torch.rand(5)
print('-'*100)
print(logits)
target=torch.tensor([1.0,0.0,0.0,0.0,0.0])
import torch.nn.functional as F
print(F.cross_entropy(logits,target))  #不需要将预测值转为概率值,即在计算交叉熵时，函数的内部会自动将预测值转为概率值

import torch.nn as nn
loss=nn.CrossEntropyLoss()  #*****
print(loss(logits, target))

x=torch.tensor()
