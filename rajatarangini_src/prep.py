"""電子テキスト（京大系 KRT）から詩節ごとの IAST を作る。 usage: prep.py raj.txt out.tsv"""
import re,sys,collections
from skt import *
D=collections.OrderedDict();b=0;last=None
for l in open(sys.argv[1],encoding='utf-8'):
    m=re.match(r'(.*?)KRT_(\d)_(\S+)',l)
    if not m: continue
    t=m.group(1).strip()
    g=re.match(r'(\d{4})(\w*)$',m.group(3))
    if g and g.group(1).isdigit(): key=(int(m.group(2)),int(g.group(1)))
    else: print('?',l.strip(),file=sys.stderr);key=last
    last=key
    D.setdefault(key,[]).append(t)
for k,ls in D.items():
    s=' '.join(ls)
    raw=s
    s=re.sub(r'\d','',s).replace('\t',' ')
    s=kh2iast(s)
    s=s.replace('āa','ā').replace('āā','ā').replace('L','l')
    s=re.sub(r'\s*\|\|\s*',' ‖ ',s);s=re.sub(r'\s*\|\s*',' | ',s);s=re.sub(r' +',' ',s).strip()
    print(k[0],k[1],s,sep='\t')
