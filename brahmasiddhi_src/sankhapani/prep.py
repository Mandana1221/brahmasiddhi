"""commentary OCR -> cu.json : units {i,pg,t,m(mula unit)}; prints stats"""
import re,json,bisect,difflib
from indic_transliteration import sanscript as sc
L=open('../src/ocr.txt',encoding='utf-8').read().split('\n')[12808:20005]
pages={};cur=None
for l in L:
    m=re.match(r'^\s*(\d+)\s*ページ',l)
    if m: cur=int(m[1])-332; pages[cur]=[]
    elif cur and l.strip(): pages[cur].append(l.strip())
HD=re.compile(r'^(ब्रह्म\S{0,6}द्धि\S?व्याख्या.*|शङ्खपाणि\S* ?।?|(ब्रह्म|तर्क|नियोग|सिद्धि)\s?काण्ड\S?|[0-9०-९]{1,3}[A]?|ओम्|\d+A)$')
PM=re.compile(r'\s*(?:[PFEI]\s*[.,]?\s*\d{1,3}\s*[-–., ]+\s*\d{0,2}\b\.?|\bI ?12-14)\s*')
txt='';marks=[];pgpos=[]
for p in range(1,301):
    ls=pages[p];k=0
    while k<4 and ls and k<len(ls):
        if HD.match(ls[k]): ls.pop(k)
        else: k+=1
    while ls and HD.match(ls[-1]): ls.pop()
    pgpos.append(len(txt))
    for l in ls:
        while True:
            m=PM.search(l)
            if not m: break
            n=re.findall(r'\d+',m[0]); marks.append((len(txt)+m.start(),int(n[0]),int(n[1]) if len(n)>1 else 0)); l=l[:m.start()]+('\x01' if m.end()<len(l) and m.start() else '')+l[m.end():]
        l=re.sub(r'(?<=[\u0900-\u097f])- ?\x01 ?','',l).replace('\x01',' '); l=re.sub(' +',' ',l).strip()
        if re.search(r'[\u0900-\u097f]-$',l): txt+=l[:-1]
        else: txt+=l+('⏎' if re.search('[।॥]$',l) else ' ')

# ---- restore lost visarga/anusvara, only when the completed word is well attested and the bare one is not
import collections
M0=json.load(open('../w/units.json')); mv=sc.transliterate(' '.join(re.sub(r'\[[^\]]*\]|mbs_\S+',' ',u['t']) for u in M0).replace("'",'ऽ').lower(),sc.IAST,sc.DEVANAGARI)
W=re.compile(r'[\u0900-\u0963\u0970-\u097f]+'); VC=collections.Counter(W.findall(mv)); CC=collections.Counter(W.findall(txt)); lg=[]
def good(w): return VC[w]*3+CC[w]
def rep(m):
    w=m[0]
    if len(w)<3 or VC[w] or CC[w]>3: return w
    nx=txt[m.end():m.end()+2].lstrip(' ')[:1]; o=None
    pre=txt[max(0,m.start()-1):m.start()]
    if nx and nx in ',;।?—' or nx in 'कखचछतथपफशषसटठ':
        if re.search(r'[\u0905-\u0939\u093f-\u094b]$',w) and good(w+'ः')>=3: o=w+'ः'
    if o is None and nx and nx in 'कखगघचछजझटठडढतथदधनपफबभमयरलवशषसह' and re.search(r'[\u0905-\u0939\u093e\u0940]$',w) and good(w+'ं')>=3: o=w+'ं'
    if o is None:
        c=[w[:k]+x+w[k:] for k in range(1,len(w)) for x in 'ंः' if w[k-1] not in 'ंः्' and w[k] not in '्ािीुूृेैोौंः']
        c=[x for x in c if good(x)>=5]
        if len(c)==1 and len(w)>=4: o=c[0]
    if o: lg.append(w+'>'+o); return o
    return w
new='';last=0;dl=[]
for m in W.finditer(txt):
    r=rep(m); new+=txt[last:m.start()]+r; last=m.end()
    if r!=m[0]: dl.append((m.start(),len(r)-len(m[0])))
txt_new=new+txt[last:]
import itertools
dp=[d[0] for d in dl]; cs=[0]+list(itertools.accumulate(d[1] for d in dl)); sh=lambda p:p+cs[bisect.bisect_left(dp,p)]
marks=[(sh(a),b,c) for a,b,c in marks]; pgpos=[sh(p) for p in pgpos]; txt=txt_new
open('restored.txt','w').write('\n'.join(lg)); print('restored',len(lg))
# sentence units
U=[];s=0
for m in re.finditer(r'[।॥?](?:[ ⏎”’"\']*)|(?<=[^ ]);(?: |⏎)',txt):
    e=m.end()
    if m[0][0]==';' and e-s<110: continue
    if re.fullmatch(r'[\s।॥⏎\d०-९]*',txt[s:e]): 
        if U: U[-1]['e']=e; s=e; continue
    U.append(dict(s=s,e=e)); s=e
if s<len(txt): U.append(dict(s=s,e=len(txt)))
for i,u in enumerate(U,1):
    u['i']=i; u['t']=re.sub(r' +',' ',txt[u['s']:u['e']]).strip(); u['pg']=bisect.bisect_right(pgpos,u['s']+1); u['pe']=bisect.bisect_right(pgpos,max(u['s'],u['e']-2))
mk=[m[0] for m in marks]
def mp(pos):
    k=bisect.bisect_right(mk,pos)-1; return marks[max(k,0)][1]
GLOB=[(r'इत्यर्थ(?= ?[।;,])','इत्यर्थः'),(r'(इति|ति) भाव(?= ?[।;,])',r'\1 भावः'),(r'विग्रह(?= ?[।;,])','विग्रहः'),(r'(?<=[\u0900-\u097f])-(?=[\u0900-\u097f])',''),(r'(?<=[कखगघचछजटडतथदधनपफबभमयरलवशषसहक्षाीुूेो])\. (?=[\u0900-\u097f])','ः '),(r'— (?=[\u0900-\u097f])','—'),(r'\bसत्यं मस्त','सत्यमस्त'),(r' +([,;।])',r'\1')]
NOV=re.compile(r'(?:[ेी]त|्यत|न्न|त्थ|गच्छ|कर्म|जन्म|ब्रह्म|[ेै]न|ेण|स्य|ाय|्य|त्र|ह|[एैे]व|इव|ेव|व|^च|ञ्च|श्च|चा?|^न|ान्न|नाम|अथ|अद्य|कदाचन|चन|इत|एक|द्व|त्रय|पञ्च|सप्त|अष्ट|नव|दश|जात|पुन|विद्म|कुरु|आस|ध्व|भव|पश्य|विद्ध|मम|तव)$')
def paus(t):
    def f(m):
        w=m[1]; return w+('' if NOV.search(w) else 'ः')+m[2]
    t=re.sub(r'(?<![\u0900-\u097f])([\u0900-\u097f]{3,}[\u0915-\u0939])( ?[,;।॥?])',f,t)
    t=re.sub(r'(?<![\u0900-\u097f])((?:[\u0900-\u097f]*[ऽ्])?(?:अत|तत|यत|कुत|स्वत|वस्तुत|तत्त्वत|परमार्थत|पुन|पूर्वत))(?= ?[,;।?]| [कखपफशषसचछतटथ])',r'\1ः',t)
    t=re.sub(r'(?<![\u0900-\u097f])(कि)(?= )','किं',t)
    for a,b in (('इदानी ','इदानीं '),('दु ख','दुःख'),('दु खं','दुःखं'),('अन्त कर','अन्तःकर'),('न्त कर','न्तःकर'),('नि श्रे','निःश्रे'),('शिर पाद','शिरःपाद'),('मुक्त भवति','मुक्तं भवति'),('दुक्त भवति','दुक्तं भवति'),('तच्वत','तत्त्वत'),('तत्वत','तत्त्वत'),('सिद्धेद','सिद्धेद')): t=t.replace(a,b)
    return t
for u in U:
    u['t']=paus(u['t'])
    for a,b in GLOB: u['t']=re.sub(a,b,u['t'])
    u['t']=u['t'].replace('।',' ।').replace('॥',' ॥').replace('  ',' ').strip()
# ---- align
M=json.load(open('../w/units.json')); nz=lambda d:re.sub(r'[^\u0900-\u097f]','',d).replace('ँ','ं')
fx={}
for l in open('../w/fix.txt',encoding='utf-8'):
    if '|' in l: a,b=l.rstrip('\n').split('|',1); fx[int(a)]=b
mt='';mpos=[];mpg=[]
for u in M:
    t=fx.get(u['i'],u['t']); t=re.sub(r'\[[^\]]*\]|mbs_\S+|\([^()]*\)',' ',t)
    mpos.append(len(mt)); mpg.append(u['pg']); mt+=nz(sc.transliterate(t.replace("'",'ऽ').lower(),sc.IAST,sc.DEVANAGARI))
C=[]
for u in U:
    for m in re.finditer(r'(?:^|[—;।,] ?|\s)([\u0900-\u097f ’‘“”ऽ]{2,60}?)(?:त्यादि\S*|ेति|ीति|मिति|ति)\s?(?=[।;,?—]|$| )',u['t']):
        q=nz(m[1].split('—')[-1]); q=q[-22:]
        for cut in range(0,max(1,len(q)-4)):
            x=q[cut:]; 
            if len(x)<5: break
            hits=[k.start() for k in re.finditer(re.escape(x),mt)]
            pn=mp(u['s']); hits=[h for h in hits if abs(mpg[bisect.bisect_right(mpos,h)-1]-pn)<=1]
            if hits:
                for h in hits[:6]: C.append((u['i'],h,len(x)*(3 if '—' in u['t'][max(0,m.start(1)-2):m.start(1)+1] else 1)))
                break
# weighted increasing chain
C.sort(); best=[];
import functools
n=len(C);B=[0]*n;F=[-1]*n
for a in range(n):
    B[a]=C[a][2]
    for b in range(max(0,a-400),a):
        if C[b][1]<=C[a][1]+30 and C[b][0]<=C[a][0] and B[b]+C[a][2]>B[a]: B[a]=B[b]+C[a][2];F[a]=b
a=max(range(n),key=lambda k:B[k]);ch=[]
while a>=0: ch.append(C[a]);a=F[a]
ch.reverse(); an={}
for i,h,l in ch: an.setdefault(i,bisect.bisect_right(mpos,h))
cur=1;gap=0;mxg=0
for u in U:
    if u['i'] in an: cur=max(cur,an[u['i']]);gap=0;u['k']=1
    else: gap+=1;mxg=max(mxg,gap)
    u['m']=cur
for u in U: del u['s'],u['e']
json.dump(U,open('cu.json','w'),ensure_ascii=False)
print('units',len(U),'marks',len(marks),'cands',n,'anchored',len(an),'maxgap',mxg,'chars',sum(len(u['t']) for u in U))
off=[u for u in U if u.get('k')]
import statistics
print('len max',max(len(u['t']) for u in U))
