"""assign commentary units to mula blocks -> cb.json"""
import json,re,glob
U=json.load(open('cu.json')); B=[];sec=None
for f in sorted(glob.glob('../w/p??.txt')):
    for l in open(f,encoding='utf-8'):
        if l[0]=='#': sec=l[1:].split('|')
        m=re.match(r'@(\d+)(?:-(\d+))?\|([ps]?)\|(.+)',l)
        if m: B.append(dict(a=int(m[1]),z=int(m[2] or m[1]),f=m[3],t=m[4],no=sec[0],st=sec[2],u=[]))
import bisect
A=[b['a'] for b in B]
for u in U: B[bisect.bisect_right(A,u['m'])-1]['u'].append(u['i'])
json.dump(B,open('cb.json','w'),ensure_ascii=False)
T={u['i']:len(u['t']) for u in U}
sz=[sum(T[i] for i in b['u']) for b in B]
print(len(B),'empty',[k for k,s in enumerate(sz) if s==0].__len__(),'max',sorted(sz)[-15:])
ch={}
for b,s in zip(B,sz): ch.setdefault(b['no'].split('.')[0],[]).append(b['u'][-1:] )
