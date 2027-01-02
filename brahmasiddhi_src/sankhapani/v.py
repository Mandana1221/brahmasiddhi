"""show units a..z with mula-block hints; then list of mula block titles in range"""
import json,sys,bisect
U={u['i']:u for u in json.load(open('cu.json'))};B=json.load(open('cb.json'));a,z=map(int,sys.argv[1:3]);A=[b['a'] for b in B];p=0;lk=None
bk=lambda i:bisect.bisect_right(A,U[i]['m'])-1
print('MULA',' / '.join('%d=%s%s'%(k,('§'+B[k]['no']+' ') if k==0 or B[k-1]['no']!=B[k]['no'] else '',B[k]['t']) for k in range(max(0,bk(a)-1),min(len(B),bk(z)+3))))
for i in range(a,z+1):
    u=U.get(i)
    if not u: break
    if u['pg']!=p: p=u['pg'];print('\n<p%d>'%p,end='')
    if u.get('k') and bk(i)!=lk: lk=bk(i);print('{%d}'%lk,end='')
    print('[%d]%s'%(i,u['t'].replace('⏎','/')),end='')
print()
