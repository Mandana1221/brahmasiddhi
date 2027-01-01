"""底本テキストの読みこみ、文への区切り、翻字"""
import re
DEV=None  # build.py が引数から入れる
V=dict(zip('अआइईउऊऋॠऌएऐओऔ',['a','ā','i','ī','u','ū','ṛ','ṝ','ḷ','e','ai','o','au']))
M=dict(zip('ािीुूृॄॢेैोौ',['ā','i','ī','u','ū','ṛ','ṝ','ḷ','e','ai','o','au']))
C=dict(zip('कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ','k kh g gh ṅ c ch j jh ñ ṭ ṭh ḍ ḍh ṇ t th d dh n p ph b bh m y r l v ś ṣ s h ḷ'.split()))
O={'ं':'ṃ','ः':'ḥ','ँ':'m̐','ऽ':"'",'।':'|','॥':'||'}
O.update({chr(0x966+i):str(i) for i in range(10)})
def iast(s):
    o=[];i=0
    while i<len(s):
        c=s[i]
        if c in C:
            o.append(C[c]);n=s[i+1] if i+1<len(s) else ''
            if n in M: o.append(M[n]);i+=1
            elif n=='्': i+=1
            else: o.append('a')
        elif c in V:o.append(V[c])
        else:o.append(O.get(c,'' if c in '\u200c\u200d' else c))
        i+=1
    return ''.join(o)
def sections():
    t=open(DEV,encoding='utf-8-sig').read(); S={}
    for m in re.finditer(r'^## (\d+-\d+) (.*?)\n(.*?)(?=^## |\Z)',t,re.M|re.S): S[m[1]]=(m[2].strip(),m[3].strip())
    return S
def sents(body):
    """list of (sentence, parabreak_before)"""
    out=[]
    for p in [q for q in body.split('\n') if q.strip()]:
        parts=re.findall(r'.+?(?:॥[^॥]{0,8}॥|॥|।(?:\s*।)?|$)(?=\s|$)|.+$',p.strip())
        first=True
        for x in parts:
            if x.strip(): out.append((x.strip(),first)); first=False
    return out
