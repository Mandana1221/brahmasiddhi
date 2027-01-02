import re,collections
L=open('../src/ocr.txt').read().split('\n')[12808:20005]
pages={};cur=None
for l in L:
    m=re.match(r'^\s*(\d+)\s*ページ',l)
    if m: cur=int(m[1])-332; pages[cur]=[]
    elif cur: pages[cur].append(l.rstrip())
print(len(pages),[p for p in range(1,301) if p not in pages])
print('--- first lines'); 
for p in list(pages)[:300:23]: print(p,[x for x in pages[p] if x.strip()][:3])
print('--- last lines')
for p in list(pages)[:300:23]: print(p,[x[-90:] for x in pages[p] if x.strip()][-3:])
la=[(p,l[:110]) for p in pages for l in pages[p] if re.search('[A-Za-z]',l) and not re.search(r'P\.? ?\d+ ?[-–]',l)]
print('--- latin',len(la)); [print(x) for x in la[:45]]
pm=[(p,m) for p in pages for l in pages[p] for m in re.findall(r'P ?\.? ?\d+ ?[-–,. ]+ ?\d+',l)]
print('--- P',len(pm),pm[:12],pm[-12:])
b='\n'.join('\n'.join(v) for v in pages.values())
print(collections.Counter(c for c in b if not('\u0900'<=c<='\u097f') and c not in ' \n').most_common(70))
