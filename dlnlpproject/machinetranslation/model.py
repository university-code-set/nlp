import torch
import torch.nn as nn
from torch.nn.utils.rnn import pack_padded_sequence,pad_packed_sequence
import config
import random
class Encoder(nn.Module):
    def __init__(self,input_size=config.encoder_input_size,
                 hidden_size=config.encoder_hidden_size):
        super().__init__()
        self.emb=nn.Embedding(num_embeddings=config.number_embedding_eng,
                     embedding_dim=config.embedding_dim_eng,padding_idx=1)
        self.gru=nn.GRU(input_size=input_size,hidden_size=hidden_size,
                         num_layers=config.encoder_number_layers,batch_first=True,
                         bidirectional=config.encoder_bidirectional)
    def forward(self,x,x_length):
        x=self.emb(x) #batch_size,max_len,dim  2,20,50
        # 如果数据已有序，enforce_sorted可以设置为True（即不用设置，因为默认是True）
        x=pack_padded_sequence(x,lengths=x_length,batch_first=True,enforce_sorted=False)
        out_packed,h_n=self.gru(x)  # h_n:bidirectional*number_layers,batch_size,hidden_size
        out,length=pad_packed_sequence(out_packed,batch_first=True)
        return h_n,out
class Attention(nn.Module):
    def __init__(self,type="dot"):
        super().__init__()
        self.type=type
        # self.W=nn.Parameter(torch.randn(config.encoder_hidden_size,
        #                                 config.encoder_hidden_size))
        if type=="dot":
            self.W=nn.Linear(in_features=config.encoder_hidden_size,
                             out_features=config.encoder_hidden_size,bias=False)
        else:
            self.W=nn.Linear(in_features=config.encoder_hidden_size+config.decoder_hidden_size,
                             out_features=config.decoder_hidden_size,bias=False)
            self.V=nn.Linear(in_features=config.decoder_hidden_size,
                             out_features=1,bias=False)
    def forward(self,hs,ht):
        """
        计算attention
        :param hs: shape:batch_size,seq_len,hidden_size,8,20,128
        :param ht: shape:batch_size,1,hidden_size, 8,1,128
        :return:
        """
        if self.type=="general":
            #ht W  hs   w: 8,20,128 @ 128*128
            score=self.W(hs) @ ht.permute(0,2,1)
            a = torch.softmax(score.squeeze(), dim=-1)
            # ct = hs.transpose(1, 2) @ a.unsqueeze(-1)  # 8,128,1
            # ct = ct.transpose(1, 2)  # 8,1,128
            # return torch.concat((ht, ct), dim=-1)
        elif self.type=="concat":
            ht=torch.repeat_interleave(ht,hs.shape[1],dim=1)
            score=self.V( self.W(torch.concat((hs,ht),dim=-1)) )  #8,20,256-->8,20,128  -->8,20,1
            a = torch.softmax(score.squeeze(), dim=-1)  # ,8,20
            # ct = hs.transpose(1, 2) @ a.unsqueeze(-1)  # 8,128,1
            # ct = ct.transpose(1, 2)  # 8,1,128
            # return torch.concat((ht, ct), dim=-1)
        else:
            #ht hs
            #ht:8,1,128 -> 8,128,1   8,20,128
            score=hs@ht.permute(0,2,1)  #8,20,1
            a=torch.softmax(score.squeeze(),dim=-1) #,8,20
            # ct=hs.transpose(1,2)@a.unsqueeze(-1)  #8,128,1
            # ct=ct.transpose(1,2)  #8,1,128
            # return torch.concat((ht,ct),dim=-1)
        return a
if __name__ == '__main__':
    attention=Attention(type='concat')
    hs=torch.randn(8,20,128)
    ht=torch.randn(8,1,128)
    # out=attention(hs,ht)
    out=attention(hs,ht)
    print()
class Decoder(nn.Module):
    def __init__(self,input_size=config.decoder_input_size,
                 hidden_size=config.decoder_hidden_size,
                 output_size=config.number_embedding_fra):
        super().__init__()
        self.attention=Attention("concat")
        self.emb=nn.Embedding(num_embeddings=config.number_embedding_fra,
                              embedding_dim=config.embedding_dim_fra,padding_idx=1)
        self.gru=nn.GRU(input_size=input_size,hidden_size=hidden_size,batch_first=True)
        self.fc=nn.Linear(in_features=2*hidden_size,out_features=output_size)
    def forward(self,y,encoder_hidden_state,hs): #hs是encoder的输出，注意不是encoder的隐藏状态
        #y :  batch_size,max_seq
        #y.shape[0]  #batch_size
        input=torch.ones(y.shape[0],1,dtype=torch.long)*3  #表示输入句子的开始 3表示BOS
        hidden_state_decoder=encoder_hidden_state  #把encoder_hiddden_state作为decoder的初始状态
        logit_output=torch.zeros(y.shape[0],config.max_len+1,config.number_embedding_fra)
        output_ids=torch.zeros(y.shape[0],config.max_len+1,1,dtype=torch.long)
        teacher_forcing_ratio=0.6
        current_teacher_forcing_ration=random.random()
        #保存神经网络的输出，用于损失函数计算,logit_output:   8,21,30989
        for i in range(config.max_len+1):
            input=self.emb(input)
            output,hidden_state_decoder=self.gru(input,hx=hidden_state_decoder)  #batch_size,1,128

            #加入Attention
            a=self.attention(hs,output)
            ct=hs.transpose(1,2)@a.unsqueeze(-1)  #8,128,1
            ct=ct.transpose(1,2)  #8,1,128
            output=torch.concat((ht,ct),dim=-1) #8,1,256

            output=self.fc(output)  #batch_size,1,30989  存?
            out=torch.log_softmax(output,dim=-1)         #存?为了不重复计算，存这里的向量较好
            out=out.squeeze()  #batch_size,30989
            logit_output[:,i,:]=out
            input=torch.topk(out,k=1,dim=-1) # torch.argmax
            output_ids[:, i, :] = input[1]
            input=y[:,i].unsqueeze(-1) if current_teacher_forcing_ration>teacher_forcing_ratio else input[1]

        return logit_output,output_ids #logit_output用于计算loss,output_ids是预测的结果

class Seq2Seq(nn.Module):
    def __init__(self):
        super().__init__()
        self.encoder=Encoder()
        self.decoder=Decoder()
    def forward(self,x,x_length,y):
        encoder_hidden_state,encoder_out=self.encoder(x,x_length)
        out=self.decoder(y,encoder_hidden_state,encoder_out)
        return out