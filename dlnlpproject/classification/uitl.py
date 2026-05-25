import string
sentences=[]
labels=[]
def clearSentence(sentence):
    return ''.join([c.lower() for c in sentence
             if c not in string.punctuation and c not in string.digits])
def clear():
    file=open("./data/SMSSpamCollection","r",encoding="utf-8")
    line=file.readline()
    while line:
        label,sentence=line.strip().split("\t") #["ham",""]
        labels.append(label)
        line=clearSentence(sentence)
        sentences.append(line.split())
        line = file.readline()
clear()
# print(sentences)
# print(labels)
class Wordset:
    def __init__(self,sentences):
        self.ws=set([word for sentence in sentences for word in sentence])
        self.word2id={"UNK":0,'PAD':1}
        for word in self.ws:
            self.word2id[word]=len(self.word2id)
    def transform(self,sentence,maxlen=100): #[free,entry,in,a wkly, comop]
        if len(sentence)>=maxlen:
            sentence=sentence[0:maxlen]
        else:
            sentence.extend(['PAD']*(maxlen-len(sentence)))
        return [self.word2id.get(word,self.word2id['UNK']) for word in sentence]

wordset=Wordset(sentences)
if __name__ == '__main__':
    print()
    sentence=clearSentence('aaaaadddddd Free entry in 34  a wkly comp').split()  #--> 8 5 1 100 56 98
    print(wordset.transform(sentence, 20))
                                         #word2id['free']=8  word2id['entry']

