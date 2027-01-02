"""check t/NN.txt: coverage, fixes apply"""
import json,re,sys
U={u['i']:u['t'] for u in json.load(open('cu.json'))}
nz=lambda s:re.sub(r'\s*([,;।॥])',r'\1',s).replace('— ','—').replace('-','')
for n in sys.argv[1:]:
    e=None;tr=0;nf=[]
    for l in open('t/%s.txt'%n,encoding='utf-8'):
        l=l.rstrip('\n')
        m=re.match(r'@(\d+)(?:-(\d+))?\|(\d+)\|([ps]?)\|(.+)',l)
        if m:
            a,z=int(m[1]),int(m[2] or m[1]); 
            if e and a!=e+1: print(n,'GAP',e,a)
            e=z
        elif l.startswith('@'): print('BAD',l[:60])
        elif l.startswith('='):
            i,o,w=l[1:].split('|'); i=int(i); t=nz(U[i]); o2=nz(o)
            if nz(w) in t and o2!=nz(w) and o2 not in t: continue
            if o2 not in t: nf.append(l[:34])
            else: U[i]=t.replace(o2,nz(w),1)
        else: tr+=len(l)
    print(n,'end',e,'chars',tr,'nofix',nf)
