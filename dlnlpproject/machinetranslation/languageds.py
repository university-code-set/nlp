from torch.utils.data import Dataset
from wordset import WordSet
import config
class TranslationDs(Dataset):
    def __init__(self):
        self.data=[]
        self.wordset=WordSet()
        file=open("./data/eng-fra.txt","r",encoding='utf8')
        for line in file:
            self.data.append(line.strip().split("\t"))

    def __len__(self):
        return len(self.data)

    def __getitem__(self, index):
        eng_sentence,fra_sentence=self.data[index]
        eng_sentence=eng_sentence.lower().split()
        fra_sentence=fra_sentence.lower().split()
        x_length=config.max_len if len(eng_sentence)>config.max_len else len(eng_sentence)
        y_length=config.max_len if len(fra_sentence)>config.max_len else len(fra_sentence)
        x=self.wordset.transform(eng_sentence,max_len=config.max_len,eos=False,language='eng')
        y=self.wordset.transform(fra_sentence,max_len=config.max_len,eos=True,language='fra')
        return x,y,x_length,y_length

if __name__ == '__main__':
    tds=TranslationDs()
    print(tds[100])