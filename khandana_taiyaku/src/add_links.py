import os,collections
from links_spec import S,B
uid_part={}
order=[]
for i in range(1,29):
  for ln in open('part%02d.src'%i):
    if ln.startswith('@u '):
      u=ln[3:].split('|')[0].strip(); uid_part[u]=i; order.append(u)
def resolve(t):
  if t in uid_part: return t
  for u in order:
    if u.startswith(t+'.'): return u
  raise SystemExit('no unit '+t)
G=collections.OrderedDict()
for t,h,l in S:
  u=resolve(t); G.setdefault(u,[]).append((h,l))
def apply(path,u,items):
  L=open(path,encoding='utf-8').read().split('\n')
  i=next(k for k,x in enumerate(L) if x.startswith('@u ') and x[3:].split('|')[0].strip()==u)
  j=i+1
  while j<len(L) and not L[j].startswith('@'): j+=1
  blk=range(i+1,j)
  add=[(('%s<a href="%s" target="_blank" rel="noopener">%s</a>'%(l[:l.index('〕')+1],U(h),l[l.index('〕')+1:])) if l.startswith('〔') else '〔関連〕<a href="%s" target="_blank" rel="noopener">%s</a>'%(U(h),l)) for h,l in items if U(h) not in '\n'.join(L[i:j])]
  if not add: return 0
  n=[k for k in blk if L[k].startswith('NOTE:')]
  if n: L[n[0]]=L[n[0]].rstrip()+'<br>'+'<br>'.join(add)
  else:
    ja=[k for k in blk if L[k].startswith('JA:')][-1]
    L.insert(ja+1,'NOTE: '+'<br>'.join(add))
  open(path,'w',encoding='utf-8').write('\n'.join(L)); return len(add)
def U(h): return h if h.startswith('http') else B+h
tot=0
for u,items in G.items():
  p=uid_part[u]
  for path in ['part%02d.src'%p,'part%02d.tpl'%p]:
    if os.path.exists(path): c=apply(path,u,items)
  tot+=len(items); print(p,u,len(items))
print('total',tot,'units',len(G))
