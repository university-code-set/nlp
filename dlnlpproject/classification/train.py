from torch.utils.data import DataLoader,random_split
import torch
from model import MLP
import torch.nn as nn
import torch.optim as optim
import tqdm
import datetime
#构建数据集(实例)
from smssdataset import SMSSpamDs
ds=SMSSpamDs("./data/SMSSpamCollection")
#划分数据集
trainset,validateset,testset=random_split(dataset=ds, lengths=[0.7, 0.2, 0.1])
#构建加载数据集的DataLoader的实例
def collate_fn(batch):
    return list(zip(*batch))
mlp=MLP(50,100,50,2)
#定义loss
crietion=nn.CrossEntropyLoss()
#定义优化器
optimizer=optim.Adam(params=mlp.parameters(),lr=0.0001)
trainloader=DataLoader(dataset=trainset,batch_size=32,shuffle=True,collate_fn=collate_fn)
validatesetloader=DataLoader(dataset=validateset,batch_size=32,shuffle=False,collate_fn=collate_fn)
epoches=20
epoches_loss=[]
accuris=[]
for epoch in tqdm.tqdm(range(epoches)):
    epoch_loss=0
    mlp.train() #mlp模型用于训练
    for x,y in trainloader:
        x=torch.tensor(list(x),dtype=torch.long)
        predit=mlp(x)
        # print(len(x))
        target=torch.tensor(list(y),dtype=torch.long)
        loss = crietion(predit, target)
        epoch_loss+=loss.item()
        optimizer.zero_grad() #清0梯度
        loss.backward() #反向计算梯度
        optimizer.step() #更新模型参数
    epoches_loss.append(epoch_loss)
    #测试
    # with torch.no_grad():
    #     for x, y in validatesetloader:
    #         x = torch.tensor(list(x), dtype=torch.long)
    #         predit = mlp(x)
    if (epoch+1)%5==0: #每5轮就测试一次结果
        mlp.eval() #mlp模型用于测试，所有的计算结果不会影响原来的训练模型的状态
        bestAccury=0
        accury=0
        for x, y in validatesetloader:
            x = torch.tensor(list(x), dtype=torch.long)
            y=torch.tensor(list(y),dtype=torch.long)
            predit = mlp(x).argmax(dim=1)
            accury+=torch.eq(predit,y).sum().item()
        accury=accury / len(validateset)
        if accury>bestAccury:
            bestAccury=accury
            #保存模型
            torch.save(mlp.state_dict(),f"./model_state/model{epoch}.pkl")
        accuris.append(accury)
print(epoches_loss)
print(accuris)
