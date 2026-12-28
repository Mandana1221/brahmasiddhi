"""訳す章の原文を表示する。 usage: show.py 巻 章 [章の終わり]"""
import gzip,os,sys
b,c=int(sys.argv[1]),int(sys.argv[2]);d=int(sys.argv[3]) if len(sys.argv)>3 else c
last=None
for l in gzip.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sanskrit.tsv.gz'),'rt',encoding='utf-8'):
    B,C,n,s,t=l.rstrip('\n').split('\t')
    if int(B)!=b or not c<=int(C)<=d: continue
    if (C,n)!=last: print(f'\n{C}.{n}',end=' ');last=(C,n)
    print(f'[{t}]' if not s else t,end=' / ')
print()
