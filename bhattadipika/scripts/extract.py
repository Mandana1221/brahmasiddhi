import re, pickle, difflib, collections, json
from kh2deva import VOW, CON
RAW_ALL = open('/root/.claude/uploads/03403653-1d83-5ea7-8c74-f7d51081cba3/e0f6b7a3-Bhattadipika.tex', encoding='utf-8').read()
start = RAW_ALL.index('AdhyAya 1, AdhikaraNa 1:')
import sys
RAW = RAW_ALL[start:] if len(sys.argv)<2 else open(sys.argv[1]).read()
MINB = 4 if len(sys.argv)<3 else int(sys.argv[2])
# KH -> deva letters with source index (letters only, for alignment)
def deva_map(s):
    out=[]; src=[]; i=0; n=len(s); prev=False
    while i<n:
        m=None
        if s.startswith('kL',i):
            out+=['क','ॢ']; src+=[i,i+1]; i+=2; prev=False; continue
        for k,d in CON:
            if s.startswith(k,i): m=('c',k,d); break
        if not m:
            for k,ind,mat in VOW:
                if s.startswith(k,i): m=('v',k,ind,mat); break
        if m and m[0]=='c':
            if prev: out.append('्'); src.append(i)
            out.append(m[2]); src.append(i); i+=len(m[1]); prev=True; continue
        if m and m[0]=='v':
            ch = m[3] if prev else m[2]
            if ch: out.append(ch); src.append(i)
            i+=len(m[1]); prev=False; continue
        if prev: out.append('्'); src.append(i-1); prev=False
        if s[i]=='M': out.append('ं'); src.append(i)
        elif s[i]=='H': out.append('ः'); src.append(i)
        i+=1
    if prev: out.append('्'); src.append(n-1)
    return ''.join(out), src
GN, GSRC = deva_map(RAW)
LET = re.compile('[\u0900-\u0903\u0905-\u0939\u093e-\u094d\u0960-\u0963\u0950]')
def norm(s):
    idx=[]; ch=[]
    for i,c in enumerate(s):
        if LET.match(c): ch.append(c); idx.append(i)
    return ''.join(ch), idx
K=10
index=collections.defaultdict(list)
for i in range(len(GN)-K): index[GN[i:i+K]].append(i)
def locate(a):
    votes=collections.Counter()
    for j in range(0,len(a)-K,3):
        occ=index.get(a[j:j+K])
        if occ and len(occ)<=3:
            for o in occ: votes[(o-j)//50]+=1
    if not votes: return None
    (b,c),=votes.most_common(1)
    return b*50, c/max(1,(len(a)-K)//3)
L = pickle.load(open('labeled_proof.pkl','rb'))
mula = bytearray(len(GN))
stats=collections.Counter()
for x in L:
    if x[0] not in ('D','S'): continue
    a,_ = norm(x[1])
    if len(a)<12: continue
    loc = locate(a) if len(a)>=25 else None
    if not loc or loc[1]<(0.1 if MINB==4 else 0.05): stats['nofind']+=1; continue
    st=max(0,loc[0]-200); b=GN[st:st+len(a)+600]
    sm=difflib.SequenceMatcher(None,a,b,autojunk=False)
    blocks=[blk for blk in sm.get_matching_blocks() if blk.size>=MINB]
    if not blocks: continue
    stats['found']+=1
    # mark matched blocks and small gaps between consecutive blocks
    prev=None
    for blk in blocks:
        s0=st+blk.b; e0=s0+blk.size
        for k in range(s0,e0): mula[k]=1
        if prev is not None:
            ga = blk.a-prev[0]; gb = s0-prev[1]
            if gb <= max(12, ga+8):
                for k in range(prev[1],s0): mula[k]=1
        prev=(blk.a+blk.size, e0)
print(stats, sum(mula), len(GN))
# raw mula mask
rm = bytearray(len(RAW))
for k,v in enumerate(mula):
    if v: rm[GSRC[k]]=1
# extend raw mask over the inside of each run (spaces, punctuation between marked letters)
marked=[i for i,v in enumerate(rm) if v]
runs=[]; 
for i in marked:
    if runs and i-runs[-1][1] <= 6 and '\n\n' not in RAW[runs[-1][1]:i]: runs[-1][1]=i+1
    else: runs.append([i,i+1])
pickle.dump((RAW,runs),open('mula_runs.pkl' if MINB==4 else 'mula_runs2.pkl','wb'))
print(len(runs), sum(e-s for s,e in runs), len(RAW))
