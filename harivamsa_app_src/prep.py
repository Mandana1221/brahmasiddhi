"""GRETIL の hv_appau.htm（付録第一、行番号つき）から sanskrit.tsv.gz を作る。 usage: python3 prep.py hv_appau.htm
列: 篇  章（奥書で区切る）  詩節（はじめの行番号）  話者  本文の行。異本の異本（**）は除く。"""
import re,html,collections,gzip,sys,os
r=html.unescape(open(sys.argv[1],encoding='utf-8',errors='replace').read())
r=re.sub(r'<br[^>]*>\n?','\n',r);r=re.sub(r'<[^>]+>','',r);L=r.split('\n')
L=[l.replace('\u00a0',' ').rstrip() for l in L[[i for i,l in enumerate(L) if l.startswith('[h: HV (CE) appendix 1,')][0]:]]
FIX={('29',655):None}
out=[];sec=None;part=1;spk='';half=[];cur=[];ln=0;pr=0
def clean(t): return re.sub(r'\s+',' ',t.replace('$',' ').replace('--','-')).strip()
def flush():
    """cur: [(行番号,[文字列…])…] を2行ずつ（端数は3行）に分ける"""
    global cur,spk
    while cur:
        k=len(cur) if len(cur)<=3 else 2
        g=cur[:k];cur=cur[k:]
        for _,ts in g:
            for t in ts: out.append((sec,part,str(g[0][0]),spk,t))
        spk=''
newpart=False
for l in L:
    s=l.strip()
    if not s or '**HV_App' in l or 'HV_App.I,18.270*26A' in l: continue
    m=re.search(r'\s*(\|\|\*|\*\|\||[/|@$]*)\s*(?<!\*)HV_App\.I,(\w+?)\.(\d+)(\w*)\s*(\S*)\s*$',s)
    if m:
        if m[2]!=sec: flush();sec=m[2];part=1;spk='';newpart=False
        t=s[:m.start()].strip();ln=int(m[3]);pr=0
        if t.startswith('{'): flush();spk=t.strip('{}').strip();continue
        if newpart: part+=1;newpart=False
        t=re.sub(r'^[@|/$ ]+|[@|/$ ]+$','',t)
        half.append(clean(t))
        if not half[0:1] or m[5]=='@': 
            hn=ln if len(half)==1 else hn
            continue
        cur.append((hn if len(half)>1 else ln,half));half=[]
        if m[5] in('//','||'): flush()
    elif re.match(r'\[(k: )?\(?[Cc]olophon',s): flush();newpart=True
    elif s.startswith('[h'): flush();newpart=False
    elif s.startswith('{') and not l.startswith('  '): flush();spk=s.strip('{}').strip()
    elif s.startswith('||*'):
        if newpart: part+=1;newpart=False
        flush();pr+=1;out.append((sec,part,f'{ln}{"abcdefgh"[pr-1]}',spk,clean(s.strip('|*'))));spk=''
assert not half;flush()
with gzip.open(os.path.dirname(os.path.abspath(__file__))+'/sanskrit.tsv.gz','wt',encoding='utf-8') as f:
    for x in out: f.write('\t'.join(map(str,x))+'\n')
S=collections.OrderedDict()
for a,b,n,sp,t in out: S.setdefault((a,b),collections.OrderedDict()).setdefault(n,[]).append(t)
print(len(S),'章',sum(map(len,S.values())),'詩節',sum(len(v) for d in S.values() for v in d.values()),'行')
print(' '.join(f'{a}_{b}:{len(d)}' for (a,b),d in S.items()))
