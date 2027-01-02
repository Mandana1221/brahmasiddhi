import re,json,difflib
from indic_transliteration import sanscript as ss
S='/tmp/claude-0/s/443718226756/scratchpad/'
U=json.load(open(S+'w/units.json'))
L=open(S+'src/ocr.txt').read().split('\n')[2123:6685]
pages={};cur=1
for l in L:
    m=re.match(r'(\d+)ページ',l)
    if m: cur=int(m[1])-90;continue
    pages.setdefault(cur,[]).append(l)
body={};notes={}
def isnote(l): 
    return bool(re.match(r'\s*[\d०-९*]{1,2}\s*\S',l)) and bool(re.search(r'[A-Za-z]',l))
for p,ls in pages.items():
    b=[];n=[]
    st=False
    for l in ls:
        if re.fullmatch(r'\s*([\d०-९]+|ब्रह्मसिद्धिः\.?|\S*काण्डः\S*|ओम्.*|)\s*',l): continue
        if isnote(l) or (st and re.search('[A-Za-z]{2}|—\s*[ABC]',l)): n.append(l.strip());st=True
        elif re.search(r'—\s*[ABC]\b',l): n.append(l.strip())
        else: b.append(l)
    body[p]=b;notes[p]=n
json.dump(notes,open(S+'w/notes.json','w'),ensure_ascii=False)
def norm(s):
    s=re.sub(r'\[kks_\d+\]?|mbs_[\d.]+|&#?\w+;','',s)
    s=s.replace('ṃ','M')
    s=re.sub(r'[^a-zāīūṛṝḷṅñṭḍṇśṣḥM]','',s)
    s=re.sub(r'[ṅñṇnm](?=[kgcjṭḍtdpb])','M',s)
    s=re.sub(r'(?<=r)([kgcjṭḍtdpbyvmnṇśṣ])\1',r'\1',s)
    return s
A='';am=[]
for u in U:
    x=norm(u['t'].lower()); A+=x; am+= [u['i']]*len(x)
B='';bm=[]
for p in sorted(body):
    tx=ss.transliterate(re.sub(r'[-‐]\s*\n','','\n'.join(body[p])),ss.DEVANAGARI,ss.IAST)
    x=norm(tx.lower());B+=x;bm+=[p]*len(x)
print(len(A),len(B))
# chunked diff by page
out={}
sa=0;sb=0
import bisect
pa={}
for p in range(1,160):
    pass
# unit start positions by page
def diff(a0,a1,b0,b1):
    sm=difflib.SequenceMatcher(None,A[a0:a1],B[b0:b1],False)
    return [(t,a0+i1,a0+i2,b0+j1,b0+j2) for t,i1,i2,j1,j2 in sm.get_opcodes()]
# anchor walk
i=j=0;ops=[]
while i<len(A) and j<len(B):
    w=4000
    o=diff(i,min(len(A),i+w),j,min(len(B),j+w))
    last=max((k for k,x in enumerate(o) if x[0]=='equal' and x[2]-x[1]>=25),default=None)
    if last is None: print('lost',i,j,A[i:i+60],B[j:j+60]);break
    if i+w>=len(A): last=len(o)-1
    ops+=o[:last+1]
    i,j=o[last][2],o[last][4]
    
n=0
for t,a,b,c,d in ops:
    if t=='equal' : continue
    x,y=A[a:b],B[c:d]
    u=am[min(a,len(am)-1)]
    out.setdefault(u,[]).append((A[max(0,a-5):a]+'<'+x+'>'+A[b:b+4], y)); n+=1
json.dump(out,open(S+'w/diff.json','w'),ensure_ascii=False)
print(n,'diffs')
print(sum(len(v) for v in notes.values()))
