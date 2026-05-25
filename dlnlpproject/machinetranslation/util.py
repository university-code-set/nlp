# from nltk import word_tokenize
import jieba
import pickle
class Word2Id:
    def __init__(self):
        self.engwords = []
        self.frawords = []
        self.word2idforeng = {'UNK':0,'PAD':1,'EOS':2,'BOS':3}
        self.word2idforfran = {'UNK':0,'PAD':1,'EOS':2,'BOS':3}
        self.id2wordforeng={}
        self.id2wordforfran={}
    def createWord2Id(self):
        file=open("./data/eng-fra.txt","r",encoding="utf8")
        for line in file:
            eng,fra=line.strip().split("\t")
            self.engwords.append(eng.lower().split())
            self.frawords.append(fra.lower().split())
            # engwords.append(jieba.lcut(eng.lower()))
            # frawords.append(jieba.lcut(fra.lower()))
        for word in (set([word for sentence in self.engwords for word in sentence])):
            self.word2idforeng[word]=len(self.word2idforeng)
        for word in (set([word for sentence in self.frawords for word in sentence])):
            self.word2idforfran[word] = len(self.word2idforfran)
        self.id2wordforeng=dict(zip(self.word2idforeng.values(), self.word2idforeng.keys()))
        self.id2wordforfran=dict(zip(self.word2idforfran.values(), self.word2idforfran.keys()))
if __name__ == '__main__':
    word2id=Word2Id()
    word2id.createWord2Id()
    print()

