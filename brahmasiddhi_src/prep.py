import re,json,difflib,html
from indic_transliteration import sanscript as ss
S='/tmp/claude-0/s/443718226756/scratchpad/'
t=html.unescape(open(S+'src/sa_mandanamizra-brahmasiddhi.txt').read().split('# Text',1)[1])
t=re.sub(r'\[(iti śrī.*?|//\s*tarka.*?|// iti maṇḍ.*?)\]','',t,flags=re.S)
t=re.sub(r'//\s*(iti niyogakāṇḍas tṛtīyaḥ|niyogakāṇḍaḥ|caturthaḥ \(siddhi\)kāṇḍaḥ)\s*//','',t)
U=[];page=1;pid=0
for para in t.split('\n\n'):
    para=para.strip()
    if not para: continue
    pid+=1
    verse='mbs_' in para and len(para)<900 and ('\n' in para)
    txt=re.sub(r'\s*\n\s*',' ⏎ ' if verse else ' ',para)
    sents=[txt] if verse else [x for x in re.split(r'(?<= /)\s+(?=\S)|(?<=//)\s+',txt) if x.strip()]
    for s in sents:
        p0=None;pp=page
        m=[int(x) for x in re.findall(r'\[kks_(\d+)\]?',s)]
        if m:
            if re.match(r'\s*\[kks',s): pp=m[0]
            page=m[-1]
        U.append(dict(i=len(U)+1,p=pid,v=verse,pg=pp,pe=page,t=s.strip()))
# attach tiny page-only units
V=[]
pend=''
for u in U:
    if re.fullmatch(r'\[kks_\d+\]?',u['t']): pend+=u['t']+' ';continue
    u['t']=pend+u['t'];pend='';V.append(u)
for i,u in enumerate(V):u['i']=i+1
json.dump(V,open(S+'w/units.json','w'),ensure_ascii=False)
print(len(V),sum(len(u['t']) for u in V), sum(u['v'] for u in V))
# OCR compare
o=open(S+'src/ocr.txt').read().split('\n')[2123:]
end=[i for i,l in enumerate(o) if 'PART II' in l or 'शङ्खपाणि' in l][:3];print(end)
