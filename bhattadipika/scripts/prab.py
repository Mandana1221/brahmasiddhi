import pickle, re, collections, sys
IN = sys.argv[1] if len(sys.argv)>1 else 'mula_runs.pkl'
OUT = sys.argv[2] if len(sys.argv)>2 else 'prab_raw.txt'
RAW, runs = pickle.load(open(IN,'rb'))
sn=[]
for s,e in runs:
    while s>0 and RAW[s-1] not in ' \n)': s-=1
    while e<len(RAW) and RAW[e] not in ' \n(': e+=1
    while e<len(RAW) and RAW[e] in ' |,;.0123456789': e+=1
    if sn and s<=sn[-1][1]: sn[-1][1]=max(sn[-1][1],e)
    else: sn.append([s,e])
out=[]; p=0
for s,e in sn:
    out.append(RAW[p:s]); out.append('\n<<BhD>>\n'); p=e
out.append(RAW[p:])
T=''.join(out)
T=re.sub(r'(\n<<BhD>>\n[\s|]*)+', '\n<<BhD>>\n', T)
open(OUT,'w').write(T)
