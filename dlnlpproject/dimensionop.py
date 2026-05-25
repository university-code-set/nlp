import torch
torch.manual_seed(10)
t1=torch.randn(4,3,3,3)
print(t1.shape)
print(t1)
# t2=t1.reshape((4,3*3*3))
t2=t1.reshape((4,-1)) #当数值为-1时，系统会自动计算该维度上的大小
print(t2.shape)
# print(t2)

t3=t2.view(4,3,9).view(2,2,3,3,-1)
print(t3.shape)

t4=torch.rand(4,5)
print(t4.t().shape)
t5=torch.rand(16,100,40)
print(t5.transpose(0, 1).shape)
print(torch.transpose(t5, 1, 2).transpose(0,1).shape)
print(t5.permute(2,1,0).shape)  # [40,100,16]
print(t5.permute(1,2,0).shape)  # [100,40,16]
print(t5.is_contiguous()) #判断tensor t5内存是否连续
print(t5.permute(2,1,0).is_contiguous()) #判断tensor t5在进行permute后，内存是否连续,结果是不连续
print(t5.transpose(0, 1).is_contiguous())#判断tensor t5在进行transpose后，内存是否连续,结果是不连续

print(t5.permute(2,1,0).reshape(40,-1).shape)
print(t5.permute(2,1,0).contiguous().view(40,-1).shape)  # [40,100,16]-->[40,1600] permute会使得内存不连续
print(t5.transpose(0, 1).contiguous().view(100,-1).shape) #[100,16,40]-->[100,640] transpose会使得内存不连续

entitys=torch.rand(10,200,dtype=torch.float)
texts=torch.rand(10,100,dtype=torch.float)
t6=torch.cat([entitys,texts],dim=1)   #[10,300]  #会在指定的（参数dim设置的值）维度上进行连接，不会增加维度
print(t6.shape)

entitys=torch.rand(10,200,dtype=torch.float)
texts=torch.rand(10,200,dtype=torch.float)
t7=torch.stack([entitys,texts],dim=1) #会在指定的（参数dim设置的值）维度上进行叠加，会新增一个维度
print(t7.shape)

print(t7.device)
device="cuda" if torch.cuda.is_available() else "cpu"
t7.to(device)
t7.cpu() #把t7的数据放到cpu上
