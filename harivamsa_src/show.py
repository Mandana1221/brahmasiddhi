"""訳す章の原文を表示する。 usage: show.py 章 [終わりの章]"""
import gzip,os,sys
c=int(sys.argv[1]);d=int(sys.argv[2]) if len(sys.argv)>2 else c;last=None
for l in gzip.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sanskrit.tsv.gz'),'rt',encoding='utf-8'):
    C,n,t=l.rstrip('\n').split('\t')
    if not c<=int(C)<=d: continue
    if (C,n)!=last: print(f'\n{C}.{n}' if n=='1' or n=='0' else f'\n{n}',end=' ');last=(C,n)
    else: print(' / ',end='')
    print(t,end='')
print()
