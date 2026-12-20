import re, json, sys, collections
UP = '/root/.claude/uploads/03403653-1d83-5ea7-8c74-f7d51081cba3/'
files = {
 'RSS':'4944865f-011-034Bhatta_Dipika_Part_1_81-100__121-160__181-200__221-340__361-376.txt',
 'A':'7ebf2819-1-100_mitra-ocr61-80.txt','B':'f469caad-101-200_mitra-ocr21-60__81-100.txt',
 'C':'ff588210-201-300_mitra-ocr21-60.txt','G1':'58d66a8e-221-260.txt','G2':'abceb9e6-301-_mitra-ocr.txt','G3':'0aeddd0e-121-160.txt','G4':'10ae7778-181-200.txt'}
SEQ={'G1':201}
DEV=re.compile('[\u0900-\u097F]'); DIG=str.maketrans('०१२३४५६७८९','0123456789')
HDR=re.compile(r'(पिकासहित|पिकासाहित|मीमांसादर्शन|मिमांसादर्शन)')
def keep(l):
    s=l.strip()
    if not s or 'OCR' in s or 'Gemini' in s: return False
    if re.fullmatch(r'[0-9०-९]{1,3}',s): return True
    return bool(DEV.search(s))
def numhead(c):
    for i,l in enumerate(c[:4]):
        s=l.strip().translate(DIG)
        if re.fullmatch(r'\d{1,3}',s): return int(s)
    return None
allp=collections.defaultdict(list)
for name,fn in files.items():
    raw=open(UP+fn,encoding='utf-8').read().split('\n')
    chunks=[]; cur=None; key=None
    for l in raw:
        s=l.strip()
        mg4=re.match(r'^（紙面 (\d+)）$',s)
        if mg4:
            if cur is not None: chunks.append((key,cur))
            key=('given',int(mg4.group(1))); cur=[]; continue
        mg3=re.match(r'^(\d+)ページ（PDF (\d+)枚目',s)
        if mg3:
            if cur is not None: chunks.append((key,cur))
            key=('given',100+int(mg3.group(2))); cur=[]; continue
        m=re.match(r'^(\d+)ページ目（誌面 (\d+)）$',s) or re.match(r'^(\d+)ページ$',s) or re.match(r'^Page (\d+)$',s)
        if m:
            if cur is not None: chunks.append((key,cur))
            key=('given',int(m.group(2))) if m.lastindex==2 else ('pdf',int(m.group(1)))
            cur=[]; continue
        if re.match(r'^(バッチ|\d+〜\d+ページ目)',s):
            if cur is not None: chunks.append((key,cur))
            key=('none',0); cur=[]; continue
        if cur is None: cur=[]; key=('none',0)
        if keep(l): cur.append(l.rstrip())
    if cur is not None: chunks.append((key,cur))
    # split 'none' chunks by headers
    out=[]
    for key,c in chunks:
        if key[0]!='none': out.append((key,c)); continue
        starts=[]
        for i,l in enumerate(c):
            if HDR.search(l) and len(l.strip())<40:
                s=i
                if i>0 and (re.fullmatch(r'\s*[0-9०-९]{1,3}\s*',c[i-1]) or re.match(r'\s*(अधि|आधि|अधी|अभि|आध)',c[i-1])): s=i-1
                if not starts or s-starts[-1]>=5: starts.append(s)
            elif re.fullmatch(r'\s*(1[5-9][0-9]|2[0-4][0-9])\s*',l) and name in SEQ:
                if not starts or i-starts[-1]>=5: starts.append(i)
        if not starts: continue
        for a,b in zip(starts,starts[1:]+[len(c)]):
            out.append((('hdr',0),c[a:b]))
    # assign printed numbers
    pdf=[(k,c) for k,c in out if k[0]=='pdf']
    offs=collections.Counter()
    for k,c in pdf:
        n=numhead(c)
        if n: offs[n-k[1]]+=1
    for k,c in out:
        if k[0]=='given': p=k[1]
        elif k[0]=='pdf':
            o=offs.most_common(1)[0][0]
            p=k[1]+o if k[1]+o>=1 and not (o==-20 and k[1]<=20) else None
        else:
            p=numhead(c)
            if name in SEQ:
                i=[j for j,(kk,cc) in enumerate(out) if cc is c][0]
                print(name,i,SEQ[name]+i,numhead(c),c[:3],file=sys.stderr)
                p=SEQ[name]+i

        if p is None or p<1 or not c: 
            print('SKIP',name,k,c[:1],file=sys.stderr); continue
        allp[p].append({'src':name,'lines':c})
    print(name,'offsets',offs.most_common(6),file=sys.stderr)
# fix G1 sequence
json.dump(allp,open('pages.json','w'),ensure_ascii=False)
for p in sorted(allp): print(p,[(v['src'],len(v['lines'])) for v in allp[p]])
