"""bhamati_* の頁と index.html の内部リンク・id の重複を調べる"""
import re,glob,os
ids={};bad=0
def I(p):
    if p not in ids:
        L=re.findall(r'\bid="([^"]+)"',open(p,encoding='utf-8').read()); ids[p]=set(L)
        if 'bhamati' in p and len(L)!=len(ids[p]): print('重複id',p)
    return ids[p]
for f in ['bhamati_kadan.html','index.html']+glob.glob('bhamati_taiyaku/*.html')+glob.glob('bhamati_kaidai/*.html'):
    t=open(f,encoding='utf-8').read().split('<script>')[0]
    for h in set(re.findall(r'href="([^"]+)"',t)):
        if re.match(r'https?:|mailto:|//',h) or (f=='index.html' and 'bhamati' not in h and 'vacaspati' not in h): continue
        a,_,q=h.partition('#'); p=os.path.normpath(os.path.join(os.path.dirname(f),a)) if a else f
        if not os.path.exists(p) or (q and q not in I(p)): print('切れたリンク',f,h); bad+=1
print('切れたリンク',bad)
