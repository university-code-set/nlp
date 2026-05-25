from util import Word2Id
class WordSet:
    def __init__(self):
        self.word2id=Word2Id()
        self.word2id.createWord2Id()

    def transform(self,sentence,eos=False,max_len=100,language='eng'):
        """
        把句子转为数字id
        :param sentence: [word1,word2,...]
        :param eos:  是否句子需要结束符EOS，Decoder目标句子中使用,如果eos为真，则句子的长度变成max_len+1，否则句子的长度就是max_len
        :param max_len:句子的最大的长度
        :param language:对那一种语言的句子进行操作
        :return: 数字的序列[2,4,5,65,6,8]
        """
        if max_len<len(sentence):
            sentence=sentence[:max_len]
        len_sentence=len(sentence)
        if eos:
            sentence.append('EOS')
        if len_sentence<max_len:
            sentence=sentence+['PAD']*(max_len-len_sentence)
        if language=='eng':
            return [self.word2id.word2idforeng.get(word,0) for word in sentence]
        else:
            return [self.word2id.word2idforfran.get(word,self.word2id.word2idforfran['UNK']
                                                    ) for word in sentence]
    def inverseTransform(self,ids,language='eng'):
        """
        把数字序列转为文字
        :param ids: [2,4,5,5,....]
        :param language: 句子的类型
        :return: 文字序列[word1,word2,....]
        """
        if language=='eng':
            return [self.word2id.id2wordforeng.get(id) for id in ids]
        else:
            return [self.word2id.id2wordforfran.get(id) for id in ids]

if __name__ == '__main__':
    ws=WordSet()
    print(ws.transform('go away.'.split(), eos=False, max_len=6, language='eng'))