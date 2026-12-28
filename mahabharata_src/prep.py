"""GRETIL の MBH1-18U.HTM から校訂本の本文だけを取り出す。 usage: prep.py MBH1-18U.HTM
出力 sanskrit.tsv.gz : 巻 章 詩節 行記号 本文（異本の挿入 *…・付録 @… は除く）"""
import re,sys,gzip,os
out=[];skip=[]
for l in open(sys.argv[1],encoding='utf-8'):
    l=l.replace('<BR>','').strip()
    m=re.match(r'(\d\d),(\d{3})\.(\d{2,3})([a-zA-Z]?)(<>|\s+)(.*)$',l)
    if not m:
        if re.match(r'\d\d,',l) and not re.match(r'\d\d,\d{3}\.\d{2,3}[a-zA-Z]*[*@]',l): skip.append(l)
        continue
    b,c,n,s,_,t=m.groups()
    out.append(f'{int(b)}\t{int(c)}\t{int(n)}\t{s}\t{re.sub(r" +"," ",t).strip()}\n')
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'sanskrit.tsv.gz')
with open(p,'wb') as f, gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0) as g: g.write(''.join(out).encode())
print(len(out),'行'); print('読めない行:',skip)
