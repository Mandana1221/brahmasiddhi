"""原文を表示する。 usage: show.py 篇_章 [篇_章 …]　または show.py -r はじめ 数（通し番号）"""
import gzip,os,sys
S={}
for l in gzip.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sanskrit.tsv.gz'),'rt',encoding='utf-8'):
    a,b,n,sp,t=l.rstrip('\n').split('\t');S.setdefault(f'{a}_{b}',{}).setdefault(n,[sp]).append(t)
for a in sys.argv[1:]:
    k,_,r=a.partition(':');lo,_,hi=r.partition('-');lo=int(lo or 0);hi=int(hi or 9e9)
    print('=',k)
    for n,v in S[k].items():
        if lo<=int(n.rstrip('abcdefgh'))<=hi: print(n+(' {'+v[0].split()[0]+'}' if v[0] else ''),' / '.join(v[1:]))
