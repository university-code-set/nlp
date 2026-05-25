from torch.utils.data import DataLoader,random_split
from languageds import TranslationDs
import torch
import torch.nn as nn
import torch.optim as optim
from model import Encoder,Decoder,Seq2Seq
import config
from tqdm import tqdm
tds=TranslationDs()
trainDs,testDs=random_split(tds,lengths=[0.7,0.3])

def collate_fn(batch):
    #可以对batch中的数据按照句子的长度先排序，目的是为了在传入循环神经网络之前打包数据
    batch=sorted(batch,key=lambda item:item[2],reverse=True)
    x, y, x_length, y_length = list(zip(*batch))
    x=torch.tensor(list(x),dtype=torch.long)
    y=torch.tensor(list(y),dtype=torch.long)
    x_length=torch.tensor(list(x_length),dtype=torch.long)
    return x,y,x_length,y_length

#encoder=Encoder()
#decoder=Decoder()
#trainLoader=DataLoader(testDs,batch_size=8,shuffle=True,collate_fn=collate_fn)
#for index,( x,y,x_length,y_length) in enumerate(trainLoader):
#    encoder_hidden_state=encoder(x,x_length)
#    out=decoder(y,encoder_hidden_state)
#    print()
#    break

model=Seq2Seq()
optimizer=optim.Adam(model.parameters(),lr=1e-3)
critier=nn.NLLLoss()
trainLoader=DataLoader(testDs,batch_size=8,shuffle=True,collate_fn=collate_fn)
epoches_loss=[]
for epoch in tqdm(range(config.epoches)):
    loss_every_epoch=0
    for index,( x,y,x_length,y_length) in enumerate(trainLoader):
        logits,output_ids=model(x,x_length,y)
        loss=critier(logits.reshape(-1,logits.shape[2]),y.reshape(-1))  # y:shape:8,21   logits:8,21,30957
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        loss_every_epoch+=loss.data.item()
    epoches_loss.append(loss_every_epoch)

print(epoches_loss)