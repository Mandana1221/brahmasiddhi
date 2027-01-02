# refresh r/NN.txt with frozen boundaries
import subprocess
E=[185,384,584,815,1031,1176,1337,1478,1634,1805,1983,2142,2314,2493,2709,2929,3131,3336,3567,3788,4055,4339,4589,4761,4963,5211,5424,5704,5904,6101,6285,6339]
a=1;ps=[]
for n,z in enumerate(E,1): ps.append(subprocess.Popen(['python3','v.py',str(a),str(z)],stdout=open('r/%02d.txt'%n,'w')));a=z+1
[p.wait() for p in ps]
