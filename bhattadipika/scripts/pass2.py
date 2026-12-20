import pickle,re,sys
sys.argv=['x']
src=open('extract.py').read().split("K=10")[0].replace("RAW = RAW_ALL[start:] if len(sys.argv)<2 else open(sys.argv[1]).read()","RAW = open('prab_raw.txt').read()")
exec(src)
L=pickle.load(open('labeled_proof.pkl','rb'))
K=20; grams=set()
for x in L:
    if x[0] in ('D','S'):
        a,_=norm(x[1])
        for j in range(len(a)-K): grams.add(a[j:j+K])
mark=bytearray(len(GN))
for i in range(len(GN)-K):
    if GN[i:i+K] in grams:
        for k in range(i,i+K): mark[k]=1
runs=[]; i=0
while i<len(GN):
    if mark[i]:
        j=i
        while j<len(GN) and mark[j]: j+=1
        if j-i>=60: runs.append((i,j))
        i=j
    else: i+=1
print('runs',len(runs),sum(b-a for a,b in runs))
rr=[[GSRC[a],GSRC[b-1]+1] for a,b in runs]
for a,b in runs[:12]: print(RAW[GSRC[a]-60:GSRC[a]].replace('\n',' '),'[[',RAW[GSRC[a]:GSRC[a]+80].replace('\n',' '),']]')
pickle.dump((RAW,rr),open('mula_runs2.pkl','wb'))
