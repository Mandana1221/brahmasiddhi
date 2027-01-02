import re,glob,os,sys
from html.parser import HTMLParser
O='/tmp/claude-0/s/443718226756/scratchpad/out/'
F=glob.glob(O+'brahmasiddhi*.html')+glob.glob(O+'brahmasiddhi_*/*.html');I={}
VOID={'meta','link','br','input','img'}
for f in F:
    t=open(f).read();ids=re.findall(r'\bid="([^"]+)"',t);I[f]=set(ids)
    d=[x for x in set(ids) if ids.count(x)>1]
    if d: print('dup',f,d)
    st=[]
    class P(HTMLParser):
        def handle_starttag(s,a,b):
            if a not in VOID and a not in('path','rect'): st.append(a)
        def handle_endtag(s,a):
            if a in('path','rect'):return
            if not st or st[-1]!=a: print('bad',f[-30:],s.getpos(),a,st[-3:]);sys.exit()
            st.pop()
    P().feed(t)
    if st: print('open',f,st)
n=0
for f in F:
    for h in re.findall(r'href="([^"]+)"',open(f).read()):
        if h.startswith('http'): continue
        a,_,b=h.partition('#');p=os.path.normpath(os.path.join(os.path.dirname(f),a)) if a else f
        if p==O+'index.html': continue
        n+=1
        if p not in I: print('MISSING',f[-30:],h)
        elif b and b not in I[p]: print('NOID',f[-30:],h)
print('files',len(F),'links',n)
