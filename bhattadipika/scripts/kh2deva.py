import re
VOW = [('lRR','ॡ','ॣ'),('RR','ॠ','ॄ'),('lR','ऌ','ॢ'),('ai','ऐ','ै'),('au','औ','ौ'),('A','आ','ा'),('i','इ','ि'),('I','ई','ी'),
       ('u','उ','ु'),('U','ऊ','ू'),('R','ऋ','ृ'),('e','ए','े'),('o','ओ','ो'),('a','अ','')]
CON = [('kh','ख'),('gh','घ'),('ch','छ'),('jh','झ'),('Th','ठ'),('Dh','ढ'),('th','थ'),('dh','ध'),('ph','फ'),('bh','भ'),
       ('k','क'),('g','ग'),('G','ङ'),('c','च'),('j','ज'),('J','ञ'),('T','ट'),('D','ड'),('N','ण'),('t','त'),('d','द'),
       ('n','न'),('p','प'),('b','ब'),('m','म'),('y','य'),('r','र'),('l','ल'),('L','ळ'),('v','व'),('z','श'),('Z','श'),
       ('S','ष'),('s','स'),('h','ह')]
def deva(s):
    s = s.replace('kL', 'klR')
    out=[]; i=0; n=len(s); prevcons=False
    while i<n:
        m=None
        for k,d in CON:
            if s.startswith(k,i): m=('c',k,d); break
        if not m:
            for k,ind,mat in VOW:
                if s.startswith(k,i): m=('v',k,ind,mat); break
        if m and m[0]=='c':
            if prevcons: out.append('्')
            out.append(m[2]); i+=len(m[1]); prevcons=True; continue
        if m and m[0]=='v':
            out.append(m[3] if prevcons else m[2]); i+=len(m[1]); prevcons=False; continue
        if prevcons: out.append('्'); prevcons=False
        ch=s[i]
        out.append({'M':'ं','H':'ः',"'":'ऽ','|':'।'}.get(ch,ch)); i+=1
    if prevcons: out.append('्')
    return ''.join(out).replace('।।','॥')
if __name__=='__main__':
    print(deva("ZrImatkhaNDadevaviracitA bhATTadIpikA | svAdhyAyo 'dhyetavyaH tasyAZrca kLpta uJcAraNa saMbhavati ||"))
