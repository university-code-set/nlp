import numpy as np
import torch

torch.random.manual_seed(10)
t1=torch.randn(4,8,5,10)
# t2=torch.randn(8,1,1)
t2=torch.randn(8,1,10)
# t2=torch.randn(8,5,5) #无法广播，因为最后的一维不是1
t3=t1+t2
print(t3.shape)

t3=torch.rand(2,3)
t4=torch.rand(3,2)
# print(t3 * t4)
print(t3 @ t4)  #内积,线性代数上的矩阵运算
img=torch.rand(5,3,24,24) #[batch_size,channels,height,width]
weight=torch.rand(5,3,24,64)
layer=img@weight
# layer=torch.multiply(img,weight)
print(layer.shape)
# t5=torch.rand(24,24)
# t6=torch.rand(24,64)
# result=torch.mm(t5,t6)  #torch.mm功能 与 @相同
# print(result.shape)
# t5=torch.rand(24,24)
# t6=torch.rand(24,24)

# t5=torch.full([24,24],10,dtype=torch.int)
# t6=torch.ones(24,24,dtype=torch.int)
# result=torch.multiply(t5,t6)  #*与multiply相同
# print(result.shape)
# print(result)



t5=torch.rand(8,24,24)
t6=torch.rand(8,24,64)
# result=torch.mm(t5,t6)  #torch.mm只能对matrix进行运算
result=torch.bmm(t5,t6) #torch.bmm只能用于batch matrix的运算，第一个维度是batch_size
print(result.shape)

#总结 *,multiply 进行的是element-wise运算,可能会进行广播
# @可以进行mm,bmm运算，当然也可以进行更高维度的计算,mm只能进行二维的matrix运算,bmm只能进行三维的运算
# *,@,bmm

t7=torch.rand(3,5)
print(t7)
print(torch.max(t7))
# values,indices=torch.max(t7,dim=0,keepdim=True)
values,indices=torch.max(t7,dim=1)
print(values)
print(indices)

print(torch.sum(t7))
print(t7.mean(dim=0))

print(torch.argmax(t7, dim=0))
print(torch.argmin(t7, dim=1))

#max,min,sum如果有参数dim，则会返回元组(values,indices)，如果没有参数dim，则直接返回在所有的数据上求的值
#如果只需要统计数值所在的索引，则可以只用torch.argmax,torch.magmin
#dim的设置，你是需要那个维度消失，就可以设置为相应的维度,当然，可以设置keepdim=True保留该维度。

#添加维度数
print(t7[:, :].shape) #[3,5]
t8=t7[None,:, :,None,None]  #[1,3,5,1,1]
print(t8.shape)
#
t9=torch.unsqueeze(t7,dim=0)
print(t9.unsqueeze_(dim=-1).shape )   #unsqueeze(),unsqueeze_()也是tensor中的一个实例方法,unsqueeze_会更改tensor本身
print(t9.shape)

t10=torch.squeeze(t9) #squeeze只会把所有维数是1的维度挤掉(删除)
print(t10.shape)
t9.squeeze_(dim=0)
print(t9.shape)



