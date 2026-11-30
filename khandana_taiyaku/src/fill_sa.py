import re,sys
tpl,out,p0,p1,start,end=sys.argv[1:7]
mula=open('/home/user/brahmasiddhi/khandana_mula_deva.txt',encoding='utf-8').read()
pages=re.split(r'=== p\.(\d+) ===',mula)
d={int(pages[i]):pages[i+1] for i in range(1,len(pages),2)}
txt=''
for p in range(int(p0),int(p1)+1):
    if p not in d: continue
    t=d[p].replace('(no mūla on this page)',' ').strip()
    if not t: continue
    if txt.endswith('-'): txt=txt[:-1]+t
    else: txt=(txt+' '+t) if txt else t
txt=txt.replace('(no mūla on this page)',' ')
txt=re.sub(r'\s+',' ',txt)
KEEP={'हि','तद्यथा','यथा','किञ्च','यपि','यदप्युक्तम्','च','अपि'}
def fixh(m):
    i=m.start(); pre=txt[:i].split(' ')[-1]
    return '— ' if pre in KEEP else ''
txt=re.sub(r'(?<=\S)-(?=\S)',fixh,txt)
DROP=set(" \t\n-–—।॥'‘’")
def nm(s):
    s=s.replace('(no mūla on this page)','')
    return ''.join(c for c in s if c not in DROP)
idx=[i for i,c in enumerate(txt) if c not in DROP]
N=''.join(txt[i] for i in idx)
def pos(a):
    x=nm(a)
    while len(x)>=8:
        k=N.find(x)
        if k>=0:
            assert N.find(x,k+1)<0,('dup',a,x); return idx[k]
        x=x[:-1]
    raise AssertionError(('anchor?',a))
s0=pos(start); s1=pos(end) if end!='-' else len(txt)
lines=open(tpl,encoding='utf-8').read().split('\n')
anc=[(i,l[6:]) for i,l in enumerate(lines) if l.startswith('SA: @@')]
ps=[pos(a) for _,a in anc]+[s1]
assert ps[0]==s0, (ps[0],s0)
for k,(i,a) in enumerate(anc):
    assert ps[k+1]>ps[k],a
    lines[i]='SA: '+txt[ps[k]:ps[k+1]].strip()
open(out,'w',encoding='utf-8').write('\n'.join(lines))
