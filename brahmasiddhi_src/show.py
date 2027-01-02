import json,sys,re
S='/tmp/claude-0/s/443718226756/scratchpad/w/'
U=json.load(open(S+'units.json'));D=json.load(open(S+'diff.json'));N=json.load(open(S+'notes.json'))
def triv(x,y):
    k=re.search('<(.*)>',x)[1]
    return (k,y) in T or 'edition' in k or 'editioM' in k
T={('ḥ',''),('M',''),('m','M'),('d','t'),('','t'),('t','d'),('n','M'),('b','v'),('v','b'),('ttv','cc'),('ñ',''),('cch','tś'),('ḥ','M'),('','M'),('','ḥ'),('d',''),('t',''),('M','m'),('s','ḥ'),('bh','r'),('n','t'),('','n'),('','m'),('ra','ṛ'),('rā','ṛ'),('ḥ','s')}
a,b=map(int,sys.argv[1:3])
lp=0;ps=set()
for u in U:
    if a<=u['i']<=b:
        ps.add(u['pg'])
        if u['p']!=lp: print();lp=u['p']
        s=u['t'].replace('kks_','p')
        d=''.join(' {%s→%s}'%(x[:60],y[:40]) for x,y in D.get(str(u['i']),[]) if not triv(x,y))
        print(f"{u['i']}:{s.rstrip(' /') if not u['v'] else s}{d}",end='\n' if u['v'] or d else ' ')
print()
for p in sorted(ps):
    r=[x for x in N.get(str(p),[]) if re.search('[A-Za-z]{3}',x)]
    if r: print('#',p,' | '.join(r)[:500])
