import math

import torch.nn as nn
import torch
import torch.nn.functional as F
#自定义神经网络是继承nn.Module基础类
# class MLP(nn.Module):
#     def __init__(self): #定义神经网络中基本构件
#         super(MLP,self).__init__()
#         self.emb=nn.Embedding(num_embeddings=10000,embedding_dim=50,padding_idx=1)
#         #定义参数W
#         self.W1=nn.Parameter(torch.randn(50,100))
#         self.W2 = nn.Parameter(torch.randn(5000, 2))
#         #定义参数b
#         self.b1=nn.Parameter(torch.zeros(100))
#         self.b2 = nn.Parameter(torch.zeros(2))
#
#     def forward(self,x): #神经网络 把 x 传到神经网络中每一层进行计算 ,x [batch_size,setences_length]
#         x=self.emb(x)  #在emb中查找x(lookup)相对应的向量 x [batch_size,setences_length,dim]
#         hidden = F.sigmoid(x @ self.W1 + self.b1) #3,50,100
#         hidden=hidden.reshape(hidden.shape[0],-1) #3,5000
#         y = F.sigmoid(hidden @ self.W2 + self.b2)  #3,2  而不是3,50,2
#         return y
#
# if __name__ == '__main__':
#     mlp=MLP()
#     x=torch.tensor([[1,4,6,8,9],[0,1,4,5,6],[8,100,300,5,9]],dtype=torch.long)  #3*5
#     mlp(x)  #就会调用forward(x)函数
# class MLP(nn.Module):
#     def __init__(self,in_features,hidden_size,sentence_length,out_features): #定义神经网络中基本构件
#         super(MLP,self).__init__()
#         self.emb=nn.Embedding(num_embeddings=10000,embedding_dim=50,padding_idx=1)
#         self.l1=nn.Linear(in_features=in_features,out_features=hidden_size)
#         self.l2=nn.Linear(in_features=hidden_size,out_features=hidden_size)
#         self.l3=nn.Linear(in_features=hidden_size,out_features=hidden_size)
#         self.l4=nn.Linear(in_features=hidden_size,out_features=hidden_size)
#         self.out=nn.Linear(in_features=hidden_size*sentence_length,out_features=out_features)
#     def forward(self,x): #神经网络 把 x 传到神经网络中每一层进行计算 ,x [batch_size,setences_length]
#         x=self.emb(x)  #在emb中查找x(lookup)相对应的向量 x [batch_size,setences_length,dim]
#         x=torch.sigmoid(self.l1(x))
#         x=torch.sigmoid(self.l2(x))
#         x=torch.sigmoid(self.l3(x))
#         x=torch.sigmoid(self.l4(x))
#         x=x.reshape(x.shape[0],-1)
#         y=torch.sigmoid(self.out(x))
#         return y
class MLP(nn.Module):
    def __init__(self,in_features,hidden_size,sentence_length,out_features): #定义神经网络中基本构件
        super(MLP,self).__init__()
        self.emb=nn.Embedding(num_embeddings=10000,embedding_dim=50,padding_idx=1)
        self.hidden=nn.Sequential(
            nn.Linear(in_features=in_features, out_features=hidden_size),
            nn.Sigmoid(),
            nn.Linear(in_features=hidden_size, out_features=hidden_size),
            nn.Sigmoid(),
            nn.Linear(in_features=hidden_size, out_features=hidden_size),
            nn.Sigmoid(),
            nn.Linear(in_features=hidden_size, out_features=hidden_size),
            nn.Sigmoid(),
        )
        self.out=nn.Linear(in_features=hidden_size*sentence_length,out_features=out_features)
    def forward(self,x): #神经网络 把 x 传到神经网络中每一层进行计算 ,x [batch_size,setences_length]
        x=self.emb(x)  #在emb中查找x(lookup)相对应的向量 x [batch_size,setences_length,dim]
        x=self.hidden(x)
        x=x.reshape(x.shape[0],-1)
        y=torch.sigmoid(self.out(x))
        return y

# class GradientModel(nn.Module):
#     def __init__(self):
#         super().__init__()
#         self.net=nn.ModuleList([nn.Linear(256,256,bias=False) for i in range(100)])
#     def forward(self,x):
#         for index,layer in enumerate(self.net):
#             x=layer(x)
#             print(index,x.std())
#     def initial(self):
#         for model in self.modules():
#             if isinstance(model,nn.Linear):
#                 # print(model)
#                 # nn.init.normal_(model.weight.data) #对Linear网络中的weight数据进行初始化
#                 nn.init.normal_(model.weight.data,std=math.sqrt(1.0/256)) #对Linear网络中的weight数据进行初始化

# class GradientModel(nn.Module):
#     def __init__(self):
#         super().__init__()
#         self.net=nn.ModuleList([nn.Linear(256,256,bias=False) for i in range(100)])
#     def forward(self,x):
#         for index,layer in enumerate(self.net):
#             x=torch.tanh(layer(x)) #-1,1
#             print(index,x.std())
#     def initial(self):
#         for model in self.modules():
#             if isinstance(model,nn.Linear):
#                 # a=math.sqrt(6/(256+256))
#                 # tanh_gain=nn.init.calculate_gain('tanh')
#                 # a=a*tanh_gain
#                 # nn.init.uniform_(model.weight.data,-a,a)
#                 tanh_gain = nn.init.calculate_gain('tanh')
#                 nn.init.xavier_uniform_(model.weight.data,gain=tanh_gain)

class GradientModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.net=nn.ModuleList([nn.Linear(256,256,bias=False) for i in range(100)])
    def forward(self,x):
        for index,layer in enumerate(self.net):
            x=torch.relu(layer(x)) #-1,1
            print(index,x.std())
    def initial(self):
        for model in self.modules():
            if isinstance(model,nn.Linear):
                # nn.init.normal_(model.weight.data)
                # nn.init.normal_(model.weight.data,std=math.sqrt(2/256))
                nn.init.kaiming_normal_(model.weight.data)





import random
if __name__ == '__main__':
    # mlp=MLP(50,100,50,2)
    # print(mlp)
    # x=torch.tensor([[random.randint(0,100) for i in range(50)]],dtype=torch.long)
    # print(mlp(x))
    # gm=GradientModel()
    # gm(1223)
    # gm.initial()
    # gm(torch.randn(1,256))

    # rnn=nn.RNN(input_size=50,hidden_size=3,num_layers=1,batch_first=True)
    # x=torch.randn(2,5,50)  #batch_size,seq_len,dim       seq_len,batch_size,dim
    # output, h_n=rnn(x) #nn.RNN中forward()
    # print(output.shape)  #batch_size,seq_len,output_dim  2,5,3
    # print(h_n.shape)     #layers,batch_size,output_dim  1,2,3
    # print(output)
    # print(h_n)
    # print(output[:,4,:])

    # rnn=nn.RNN(input_size=50,hidden_size=3,num_layers=3,batch_first=True)
    # x=torch.randn(2,5,50)  #batch_size,seq_len,dim       seq_len,batch_size,dim
    # output, h_n=rnn(x) #nn.RNN中forward()
    # print(output.shape)  #batch_size,seq_len,output_dim  2,5,3
    # print(h_n.shape)     #layers,batch_size,output_dim  3,2,3
    # print(output)
    # print(h_n)
    # print("-------------------------")
    # print(output[:,4,:])
    # print(h_n[-1,:,:])

    # rnn=nn.RNN(input_size=50,hidden_size=3,num_layers=1,batch_first=True,bidirectional=True)
    # x=torch.randn(2,5,50)  #batch_size,seq_len,dim       seq_len,batch_size,dim
    # output, h_n=rnn(x) #nn.RNN中forward()
    # print(output.shape)  #batch_size,seq_len,output_dim*2  2,5,3*2
    # print(h_n.shape)     #2*layers,batch_size,output_dim  2*1,2,3
    # print(output)
    # print(h_n)

    # rnn=nn.RNN(input_size=50,hidden_size=3,num_layers=3,batch_first=True,bidirectional=True)
    # x=torch.randn(2,5,50)  #batch_size,seq_len,dim       seq_len,batch_size,dim
    # output, h_n=rnn(x) #nn.RNN中forward()
    # print(output.shape)  #batch_size,seq_len,output_dim*2  2,5,3*2
    # print(h_n.shape)     #2*layers,batch_size,output_dim  2*1,2,3
    # print(output)
    # print(h_n)

    # lstm=nn.LSTM(input_size=50,hidden_size=3,num_layers=2,batch_first=True,bidirectional=True)
    # x = torch.randn(2, 5, 50)
    # # output, (h_n, c_n)=lstm(x) #调用LSTM中的forward
    # #定义LSTM的初始化状态
    # h_zeros = torch.zeros(2 * 2,2, 3) #shape:number_layers*number_directional,batch_size,hidden_size
    # c_zeros = torch.zeros(2 * 2,2, 3)
    # h0 = (h_zeros, c_zeros)
    # output, (h_n, _)=lstm(x,h0) #除了把x输给LSTM，还对LSTM的状态进行初始化
    # print(output.shape)
    # print(h_n.shape)
    # print(c_n.shape)
    gru=nn.GRU(input_size=50,hidden_size=3,num_layers=2,batch_first=True,bidirectional=True)
    x = torch.randn(2, 5, 50)
    #定义LSTM的初始化状态
    h0 = torch.zeros(2 * 2,2, 3) #shape:number_layers*number_directional,batch_size,hidden_size
    output, h_n,=gru(x,h0) #除了把x输给LSTM，还对LSTM的状态进行初始化
    print(output.shape)
    print(h_n.shape)
