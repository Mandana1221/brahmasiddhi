# build edition-body sentences cache & print those containing missing snippets
import re,json
src=open('/tmp/claude-0/s/443718226756/scratchpad/w/collate.py').read().split("A='';am=[]")[0]
exec(src)
D=json.load(open(S+'w/diff.json'))
sents=[]
full=''
for p in sorted(body):
    full+=f' ⟦{p}⟧ '+re.sub(r'[-‐]\s*\n','','\n'.join(body[p]))+'\n'
for s in re.split(r'[।;]|(?<=\?)',full):
    s=s.strip()
    if s: sents.append((norm(ss.transliterate(s,ss.DEVANAGARI,ss.IAST).lower()),' '.join(s.split())))
json.dump(sents,open(S+'w/edsents.json','w'),ensure_ascii=False)
for k in [299,437,485,537,607,763,800,830,1047,1079,1097,1464,1552,1583,1967,2025,2067,2154,2202,2408,2538,2564,2622,2628,2653,2690,2960,3083]:
    for x,y in D[str(k)]:
        if len(y)>=12:
            sn=y[3:15] if len(y)>18 else y
            sn2=y[-14:-2]
            hit=[i for i,(n,s) in enumerate(sents) if sn in n or sn2 in n]
            if hit: 
                a,b=hit[0],hit[-1]
                print(k,'::',' । '.join(s for n,s in sents[a:min(b,a+5)+1]))
