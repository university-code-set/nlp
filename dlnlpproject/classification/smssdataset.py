#基于Dataset类构建的自定义的数据集可以使用pytorch的Dataloader成批的获取数据集
#希望数据集是打乱的,Dataloader就具有相应的功能
from torch.utils.data import Dataset
# class NumberDataset(Dataset):
#     def __init__(self):
#         self.data=list(range(99))  #数据集包含的所有的数据
#     def __len__(self): #返回数据集的长度
#         return len(self.data)
#     def __getitem__(self, index): #通过index索引值获取self.data中的数据
#         return self.data[index]
#
# nd=NumberDataset()
# print(len(nd))  #调用NumberDataset中的__len__函数
# print(nd[5])   #调用NumberDataset中的__getitem__函数,5传给函数中的index
# print(nd[5:10])#调用NumberDataset中的__getitem__函数,5,6,7,8,9分别传给函数中的index，可以像列表一样访问
#
# traingset=nd[0:int(len(nd)*0.8)]
# testset=nd[int(len(nd)*0.8):]
from uitl import clearSentence,wordset
class SMSSpamDs(Dataset):
    def __init__(self,file):
        super().__init__()
        self.x=[]
        self.y=[]
        #读取文件数据
        file = open(file, "r", encoding="utf-8")
        line = file.readline()
        while line:
            label, sentence = line.strip().split("\t")  # ["ham",""]
            self.y.append(label)
            line = clearSentence(sentence)
            self.x.append(line.split())
            line = file.readline()
    def __len__(self):
        return len(self.y)
    def __getitem__(self, index):
        return wordset.transform(self.x[index],maxlen=50),\
            1 if self.y[index]=='ham' else 0
if __name__ == '__main__':
    ds=SMSSpamDs("./data/SMSSpamCollection")
    print(ds[11])
    # print(ds[11:20])