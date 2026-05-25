import torch
print(torch.__version__) #查看torch的版本
print(torch.cuda.is_available()) #查看torch是否有gpu支持
#从python列表数据创建tensor
t1=torch.tensor([1.0,2,3])
print(t1.dtype)
print(t1)
device="cuda" if torch.cuda.is_available() else 'cpu'  #cuda表示gpu
t2=torch.tensor([1,2,3],dtype=torch.float,device=device)
print(t2.dtype)
print(t2)
#从numpy中读取数据
import numpy as np
narray=np.array([
    [1,2,3],
    [4,5,6]
])
t3=torch.tensor(narray,dtype=torch.long,device=device)
print(t3.dtype)
print(t3)

print(type(t3))

# t4=torch.LongTensor(t3)
# print(t4)

print(t3.dim())#查看tensor的维度
print(t1.dim())

print(t3.shape)  #查看tensor的每个维度的大小 重点
print(t1.shape)

import random
def setseed(seed):
    torch.random.manual_seed(seed) #设置torch生成数据的随机种子
    np.random.seed(seed) #设置numpy生成数据的随机种子
    random.seed(seed)  #设置python生成数据的随机种子
    torch.cuda.manual_seed(seed)  #设置torch gpu生成数据的随机种子
setseed(10)
print(random.random())
print(np.random.random(10))
# np.random.randn()
t4=torch.rand(3,5) #生成uniform distribution的数值
print(t4)
print(t4.shape)
t5=torch.randn(3,5) #生成normal distribution的数值
print(t5)
t6=torch.ones(10,dtype=torch.long)
print(t6)
print(t6.type())
t7=torch.zeros(10)
print(t7)
t8=torch.fill(t7,10)
print(t8)
img=torch.rand(3,64,64)
noise=torch.randn_like(img)
print(noise.shape)
newimg=img+noise
print(newimg.shape)

print((1+t7)*0.5)

a=torch.ones(2,2)
b=torch.rand(2,2)
print(a)
print(b)
print(a * b) #+,-,*,/进行的是element-wise的运算
c=torch.rand(1,1)
print(c)
print(a + c)
d=torch.rand(1)
print(d)
print(a + d)

c=torch.rand(3,1,1)
e=torch.rand(3,5,6)
print(e)
print(e + c)




