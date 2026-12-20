import re
T=open('prab_raw2.txt').read()
T=T.replace('AdhyAya 1, AdhikaraNa 1:','',1)
T,nh=re.subn(r"Khandadeva: Bhattadipika, a commentary.*?THE TEXT IS NOT PROOF-READ!",'',T,flags=re.S)
T=re.sub(r'(?m)^#<\.\.\.># = BOLD\s*$','',T)
T=re.sub(r'(?m)^\(\d+\s*$','',T)
print('GRETIL headers removed',nh)
def fix(s):
    s=re.sub(r'Zr(?=[kgcjTDtdpbmyrlvzsSh]|Zr)','Z',s)
    s=re.sub(r'([uU])Jc',r'\1cc',s)
    s=re.sub(r"r'(?=[a-zA-Z])",'r',s)
    s=s.replace('kL','klR')
    s=s.replace('Z','z')
    return s
ORD={'prathama':1,'dvitIya':2,'tRtIya':3,'caturtha':4}
lines=T.split('\n'); out=[]
PADAS=[(1,2),(1,3),(1,4),(2,1),(2,2),(2,3),(2,4),(3,1),(3,2),(3,3)]; pi=0; cur=None
ADH=re.compile(r'\((\d+) adhikaraNam\s*\|?\s*\)')
isopen=lambda t: len(t)<60 and re.search(r'pAdaH \|$',t) and not t.startswith(('iti','|'))
OPEN=[i for i,l in enumerate(lines) if isopen(l.strip())]
START=set()
for i in OPEN:
    j=i
    for k in range(i-1,max(0,i-15),-1):
        if re.search(r'\(1 adhikaraNam',lines[k]): j=k
    START.add(j)
for idx,l in enumerate(lines):
    s=l.strip()
    if idx in START and pi<len(PADAS):
        cur=PADAS[pi]; pi+=1
        out += ['', '# %d.%d'%cur, '']
    if not s:
        out.append(''); continue
    if s=='<<BhD>>':
        if out and out[-1]!='[BhD]': out.append('[BhD]')
        continue
    if 'bhATTadIpikAyAM' in s and 'pAdaH' in s and 'prabhAval' not in s:
        if out and out[-1]!='[BhD]': out.append('[BhD]')
        continue
    while True:
        m=ADH.search(s)
        if not m: break
        pre=s[:m.start()].strip(' -')
        if pre: out.append(fix(pre))
        out += ['', '## %d.%d.%s'%(cur[0],cur[1],m.group(1))]
        s=s[m.end():].strip()
        s=re.sub(r'^\(a\.\s*\d+\s*pA\.\s*\d+\s*adhi\.\s*\d+\)\s*','',s)
    if not s: continue
    if re.match(r'^\(\d+\)\s*F\.N\.',s):
        s='FN: '+re.sub(r'^\(\d+\)\s*F\.N\.\s*-?\s*','',s)
    out.append(fix(s))
print('padas found',pi)
txt='\n'.join(out)
txt=re.sub(r'\n{3,}','\n\n',txt)
head="""Sambhubhatta: Prabhavali on Khandadeva's Bhattadipika (adhyaya 1.2 - 3.3) -- Kyoto-Harvard
Source: GRETIL e-text "Bhattadipika with Prabhavali" (based on the ed. by N.S. Ananta Krishna Sastri,
  Bombay 1921-22; input by Sansknet; GRETIL: "NOT PROOF-READ").
Extracted automatically: passages of the Bhattadipika (mula), identified by collation with the
  OCR text of the Mysore/RSS edition, were removed and replaced by [BhD].
Encoding normalized to KH: Z->z, Zr+consonant->z, uJc/UJc->ucc/Ucc, r'X->rX, kL->klR.
Conventions:
  # A.P      adhyaya.pada (inserted from the colophons)
  ## A.P.n   adhikarana heading of the edition
  [BhD]      position of the removed mula text
  (....)     topic headings of the Bombay edition
  FN:        editor's footnote
  Word division as in GRETIL (largely unsegmented).

"""
open('out/prabhavali_KH.txt','w').write(head+txt.strip()+'\n')
