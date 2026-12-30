"""GRETIL の sa_harivaMza.txt（ハリヴァンシャ校訂本・異本挿入句つき）から、校訂本の本文だけを取り出す。
usage: prep.py sa_harivaMza.txt → sanskrit.tsv.gz（章 詩節 本文。1行1句）
異本の挿入句は行末が「|」なので除く。番号の誤植は、前後の並びから直す。"""
import re,sys,gzip,os
T=open(sys.argv[1],encoding='utf-8').read().split('# Text\n',1)[1]
out=[];cur=[];pc=0;pn=-1;fixed=[]
for l in T.split('\n'):
    l=l.strip()
    if not l: continue
    m=re.match(r'(.*?)\s*// HV_(\S+)$',l)
    if m: l=m[1]
    if not l.endswith('|'): cur.append(re.sub(r'\s+',' ',l.replace('*','')).strip())
    if m:
        k=re.fullmatch(r'(\d+)[.,](\d+)',m[2])
        c,n=(int(k[1]),int(k[2])) if k else (pc,pn+1)
        if not (c==pc and n>pn) and not (c==pc+1 and n==1): c,n=pc,pn+1   # 章番号の誤植
        if f'{c}.{n}'!=m[2]: fixed.append((m[2],f'{c}.{n}'))
        assert cur,(c,n)
        if c==0: out+=[f"1\t0\t{x}\n" for x in cur];cur=[];pc,pn=0,0;continue   # 帰敬の詩節は第1章の前に置く
        out+=[f'{c}\t{n}\t{x}\n' for x in cur];cur=[];pc,pn=c,n
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'sanskrit.tsv.gz')
with open(p,'wb') as f, gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0) as g: g.write(''.join(out).encode())
print(len(out),'行','残り',cur);print('直した番号',fixed)
