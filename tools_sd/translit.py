V = {'अ':'a','आ':'ā','इ':'i','ई':'ī','उ':'u','ऊ':'ū','ऋ':'ṛ','ॠ':'ṝ','ऌ':'ḷ','ए':'e','ऐ':'ai','ओ':'o','औ':'au'}
M = {'ा':'ā','ि':'i','ी':'ī','ु':'u','ू':'ū','ृ':'ṛ','ॄ':'ṝ','ॢ':'ḷ','े':'e','ै':'ai','ो':'o','ौ':'au'}
C = dict(zip('क ख ग घ ङ च छ ज झ ञ ट ठ ड ढ ण त थ द ध न प फ ब भ म य र ल व श ष स ह ळ'.split(),
 'k kh g gh ṅ c ch j jh ñ ṭ ṭh ḍ ḍh ṇ t th d dh n p ph b bh m y r l v ś ṣ s h ḷ'.split()))
O = {'ं':'ṃ','ः':'ḥ','ँ':'m̐','ऽ':'’','।':'.','॥':'||','ॐ':'oṃ'}
D = {chr(0x966+i):str(i) for i in range(10)}
def iast(s):
    out=[];i=0;n=len(s)
    while i<n:
        ch=s[i]
        if ch in C:
            out.append(C[ch]); nx=s[i+1] if i+1<n else ''
            if nx=='़': i+=1; nx=s[i+1] if i+1<n else ''
            if nx=='्': i+=2; continue
            if nx in M: out.append(M[nx]); i+=2; continue
            out.append('a'); i+=1; continue
        if ch in V: out.append(V[ch])
        elif ch in O: out.append(O[ch])
        elif ch in D: out.append(D[ch])
        elif ch=='‍' or ch=='‌': pass
        else: out.append(ch)
        i+=1
    r=''.join(out)
    return r.replace(' .', '.').replace(' ||','||')
if __name__=='__main__':
    import sys; print(iast(sys.argv[1]))
