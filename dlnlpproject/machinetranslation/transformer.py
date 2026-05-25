import math
import torch.nn as nn
import torch
class Embedding(nn.Module):
    def __init__(self,number_word,d_model):
        super().__init__()
        self.d_model=d_model
        self.embedding=nn.Embedding(num_embeddings=number_word,embedding_dim=d_model,padding_idx=0)
    def forward(self,tokens):
        """
        :param tokens: 文本相应的数字id序列, shape: [batch_size,seq_len]
        :return: 向量,shape: [batch_size,seq_len,dim]
        """
        return self.embedding(tokens)*math.sqrt(self.d_model)

class PositionalEmbedding(nn.Module):
    def __init__(self,d_model=32,max_seq_len=5000):
        super().__init__()
        self.PE=torch.zeros((max_seq_len,d_model),requires_grad=False) #PE shape: max_seq_len,d_model =>  5000,32
        # _2i=torch.tensor(range(0,d_model,2),dtype=torch.long)
        _2i=torch.arange(0,d_model,2)
        # div_item=torch.pow(10000,_2i)
        div_item=torch.exp(_2i/d_model*math.log(10000))
        position=torch.arange(0,max_seq_len) #5000
        position=position.unsqueeze(-1)  #5000*1
        position=position*_2i    # 5000*16
        self.PE[:,0:max_seq_len:2]= torch.sin(position)
        self.PE[:,1:max_seq_len:2]=torch.cos(position)
    def forward(self,input): #input:shape batch_size,seq_len,dim
        return input+ self.PE[0:input.shape[1],:]

def makemask(size):
    shape=(1,size,size)
    mask=torch.triu(torch.ones(shape,dtype=torch.bool),diagonal=1)
    return mask

def scaledDpAttention(q,k,v,mask=None):
    #q,k,v的shape: batch_size,head,seq_len,d_k  3,2,6,16
    d_k=q.shape[3]
    scores=torch.matmul(q,k.transpose(2,3)) / math.sqrt(d_k)  #q :3,2,6,16  k:3,2,6,16 --> 3,2,6,6
    if mask is not None:
        scores=torch.masked_fill(scores,mask,value=0)
    atten=torch.softmax(scores,dim=-1) #atten shape:3,2,6,6
    return torch.matmul(atten,v)  #atten shape:3,2,6,6, 3,2,6,16 -->3,2,6,16

class MulitHeadAttention(nn.Module):
    def __init__(self,head,embedding_dim):
        super().__init__()
        self.head=head
        self.d_k=embedding_dim//self.head
        self.embedding_dim=embedding_dim
        self.wq=nn.Linear(in_features=embedding_dim,out_features=embedding_dim,bias=False)
        self.wk=nn.Linear(in_features=embedding_dim,out_features=embedding_dim,bias=False)
        self.wv=nn.Linear(in_features=embedding_dim,out_features=embedding_dim,bias=False)
        self.wout=nn.Linear(in_features=embedding_dim,out_features=embedding_dim,bias=False)
    def forward(self,q,k,v,mask=None): #q,k,v一般是相同 , batch_size,seq_len,embedding_dim
        batch_size=q.shape[0]
        q=self.wq(q) #batch_size,seq_len,embedding_dim   --> batch_size,head,seq_len,embedding_dim//2
        k=self.wq(k) #batch_size,seq_len,embedding_dim  --> batch_size,head,seq_len,embedding_dim//2
        v=self.wq(v) #batch_size,seq_len,embedding_dim  --> batch_size,head,seq_len,embedding_dim//2
        q = q.reshape(batch_size,-1,self.head,self.d_k).transpose(1,2)  #3,6,32 -->3,6,2,16 -->  3,2,6,16
        k = k.reshape(batch_size, -1, self.head, self.d_k).transpose(1, 2)   #3,6,32 -->3,6,2,16 -->  3,2,6,16
        v = v.reshape(batch_size, -1, self.head, self.d_k).transpose(1, 2)  #3,6,32 -->3,6,2,16 -->  3,2,6,16
        x=scaledDpAttention(q,k,v,mask)  #3,2,6,16
        x=x.transpose(1,2).reshape(batch_size,-1,self.embedding_dim)  #3,6,2,16 -->3,6,32
        return self.wout(x)

tokens=torch.tensor(torch.randint(0,100,(3,6)),dtype=torch.long)
emb=Embedding(100,32)
input=emb(tokens)
print(input.shape)

PE=PositionalEmbedding()
input=PE(input)
print(input.shape)
print()
mha=MulitHeadAttention(2,32)
# mha(input,input,input)
mask=makemask(6) #6是序列的长度
mha(input,input,input,mask)

nn.TransformerEncoderLayer