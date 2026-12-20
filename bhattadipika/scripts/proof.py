import re, pickle, difflib, collections, json, sys
from kh2deva import deva
G_RAW = open('/root/.claude/uploads/03403653-1d83-5ea7-8c74-f7d51081cba3/e0f6b7a3-Bhattadipika.tex', encoding='utf-8').read()
G_RAW = G_RAW.split('AdhyAya 1, AdhikaraNa 1:',1)[1]
G = deva(G_RAW)
LET = re.compile('[\u0900-\u0903\u0905-\u0939\u093e-\u094d\u0960-\u0963\u0950]')
def norm(s):
    idx=[]; chars=[]
    for i,c in enumerate(s):
        if LET.match(c): chars.append(c); idx.append(i)
    return ''.join(chars), idx
GN, GI = norm(G)
K=10
index=collections.defaultdict(list)
for i in range(0,len(GN)-K):
    index[GN[i:i+K]].append(i)
def locate(a):
    votes=collections.Counter()
    for j in range(0,len(a)-K,3):
        occ=index.get(a[j:j+K])
        if occ and len(occ)<=3:
            for o in occ: votes[(o-j)//50]+=1
    if not votes: return None
    (b,c),=votes.most_common(1)
    nk=max(1,(len(a)-K)//3)
    return b*50, c/nk

L = pickle.load(open('labeled.pkl','rb'))
COVER = {(1,2),(1,3),(1,4),(2,1),(2,2),(2,3),(2,4),(3,1),(3,2),(3,3)}
# 1. split SB colophon + following text
L2=[]; cur=None
for x in L:
    if x[0]=='PADA': cur=x[1]
    if x[0] in ('V','D'):
        m=re.match(r'^(इति (?:सारबोधिन्यां|जैमिनिसूत्रवृत्तौ)[^.,]{0,90}?[.,])\s*(\S.{40,})$', x[1], re.S)
        if m:
            pa=dict(x[2]); pa2=dict(x[2]); pa2.pop('startpage',None)
            pa['fns']=[]
            L2.append(('V',m.group(1),pa,None))
            L2.append((x[0],m.group(2),pa2,x[3]))
            continue
    L2.append(x)
L=L2
def score(t):
    a,_=norm(t)
    if len(a)<25: return None
    loc=locate(a)
    return loc[1] if loc else 0.0
# 2. relabel
relog=[]
cur=None
for n,x in enumerate(L):
    if x[0]=='PADA': cur=x[1]
    if cur not in COVER or x[0] not in ('V','D'): continue
    t=x[1]
    if re.match(r'^इति ', t): continue
    sc=score(t)
    if sc is None: continue
    nums=re.findall(r'॥\s*[०-९]{1,3}\s*॥', t)
    if len(nums)>=2 and len(t)<160 and (sc<0.15 or x[0]=='V'):
        L[n]=('S',t,x[2],None); relog.append((x[2]['page'],x[0].replace('V','SB')+'->SU',sc,t[:60])); continue
    if x[0]=='D' and sc<0.05 and len(t)>=60:
        L[n]=('V',t,x[2],None); relog.append((x[2]['page'],'D->SB',sc,t[:60]))
    elif x[0]=='V' and sc>=0.3:
        L[n]=('D',t,x[2],None); relog.append((x[2]['page'],'SB->D',sc,t[:60]))
# 3. corrections
NAS=re.compile(r'[ङञणनम]्(?=[क-ह])')
def canon(s):
    s=NAS.sub('ं',s)
    s=re.sub(r'म्$','ं',s)
    s=re.sub(r'([सशष])्\1','ः\\1',s)
    s=re.sub(r'र्([क-ह])्\1',r'र्\1',s)
    s=re.sub(r'([क-ह])्\1्(?=[यरलव])',r'\1्',s)
    s=re.sub(r'द्(?=[क-ह])','त्',s); s=re.sub(r'ग्(?=[क-ह])','क्',s); s=re.sub(r'ड्(?=[क-ह])','ट्',s); s=re.sub(r'ब्(?=[क-ह])','प्',s)
    s=s.replace('ज्ज','त्ज').replace('च्च','त्च').replace('ल्ल','त्ल').replace('न्न','त्न')
    return s
corr=[]; review=[]
ON=''.join(norm(x[1])[0]+'#' for x in L if x[0] in ('D','V','S'))
W=5
cur=None
for n,x in enumerate(L):
    if x[0]=='PADA': cur=x[1]
    if cur not in COVER or x[0] not in ('D','S'): continue
    txt=x[1]; a,ai=norm(txt)
    if len(a)<25: continue
    loc=locate(a)
    if not loc or loc[1]<0.15: continue
    st=max(0,loc[0]-150); b=GN[st:st+len(a)+400]
    sm=difflib.SequenceMatcher(None,a,b,autojunk=False)
    edits=[]
    for op,i1,i2,j1,j2 in sm.get_opcodes():
        if op=='equal' or i1<W or i2>len(a)-W: continue
        ah,bh=a[i1:i2],b[j1:j2]
        if max(len(ah),len(bh))>4: 
            continue
        lo=ai[max(0,i1-2)]; hi=ai[min(len(ai)-1,i2+1)]
        if re.search(r'[^\u0900-\u097F]|[।॥ऽ०-९]', txt[lo:hi+1].replace('\u200c','')):
            continue
        wa=a[i1-W:i1]+ah+a[i2:i2+W]; wb=a[i1-W:i1]+bh+a[i2:i2+W]
        if canon(wa)==canon(wb): continue
        ca=GN.count(wa); cb=GN.count(wb); ob=ON.count(wb)
        page=x[2]['page']
        rec=(page,cur,txt[max(0,ai[i1]-15):ai[min(len(ai)-1,i2)]+15].replace('\n',' '),ah,bh,wa,wb,ca,cb,ob)
        small = re.fullmatch(r'(?:[\u093e-\u094c\u0962\u0963ंःँ]|्[क-ह]?|[क-ह]्)', ah or bh) is not None
        if re.search('[अ-औ]', ah+bh):
            continue
        if op in ('insert','delete'):
            ok = small and ca==0 and cb>=3 and ob>=2
        else:
            ok = ca==0 and ((cb>=2 and ob>=1 and len(ah)<=3 and len(bh)<=3) or (len(ah)==1 and len(bh)==1 and cb>=1 and GN.count(a[i1-3:i1]+ah+a[i2:i2+3])==0 and (cb>=2 or GN.count(a[i1-3:i1]+bh+a[i2:i2+3])>=2)))
        if ok:
            edits.append((i1,i2,bh)); corr.append(rec)
        elif ca==0:
            review.append(rec)
    if edits:
        t=txt
        for i1,i2,bh in sorted(edits,reverse=True):
            if i2>i1:
                t=t[:ai[i1]]+bh+t[ai[i2-1]+1:]
            else:
                t=t[:ai[i1]]+bh+t[ai[i1]:]
        L[n]=(x[0],t,x[2],x[3])
pickle.dump(L,open('labeled_proof.pkl','wb'))
json.dump({'relabel':relog,'corr':corr,'review':review},open('proof_log.json','w'),ensure_ascii=False)
print('relabel',collections.Counter(r[1] for r in relog),'corr',len(corr),'review',len(review))

