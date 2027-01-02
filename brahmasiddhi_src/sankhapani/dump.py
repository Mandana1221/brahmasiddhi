import json,subprocess,bisect
U=json.load(open('cu.json'));st=[1,585,1032,1338,1479,2143,2930,3337,3789,4056,4590,4964,5425,5705,6102,6286,6340]
idx=[];n=0
for p in range(16):
    us=U[st[p]-1:st[p+1]-1]; tot=sum(len(u['t']) for u in us); parts=max(1,round(tot/17000)); tgt=tot/parts; a=us[0]['i'];acc=0;k=0
    for j,u in enumerate(us):
        acc+=len(u['t'])
        if acc>=tgt*(k+1)-1 and k<parts-1 or j==len(us)-1:
            n+=1;k+=1; open('r/%02d.txt'%n,'w').write(subprocess.run(['python3','v.py',str(a),str(u['i'])],capture_output=True,text=True).stdout); idx.append((n,p+1,a,u['i'],u['pg'])); a=u['i']+1
print(idx)
