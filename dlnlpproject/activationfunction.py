import torch.nn.functional as F
import torch
import torch.nn as nn
# t1=torch.tensor([1,2,3,4])
# t1=torch.linspace(-10,10,1) #表示从start 10 到 end 10 生成 steps 1个数
t1=torch.tensor(range(-10,10),dtype=torch.float)
output=F.sigmoid(t1)
print(output)

print(torch.sigmoid(t1))

sigmoid=nn.Sigmoid()
print(sigmoid(t1)) #调用类Sigmoid的__call__方法, __call__方法调用的是Sigmoid定义的forward()方法

# class Student:
#     def __init__(self):
#         pass
#     def __call__(self, *args, **kwargs):
#         print("hello")
#
# stu=Student()
# stu()
print(torch.tanh(t1))
print(torch.relu(t1))
print(F.leaky_relu(t1))

l=torch.tensor([1,1],dtype=torch.float)
y=torch.full([2], 2,dtype=torch.float)
print(l.shape)
print(y.shape)
print(l - y)
print(F.mse_loss(l, y))


