import re
V = {'अ':'a','आ':'A','इ':'i','ई':'I','उ':'u','ऊ':'U','ऋ':'R','ॠ':'RR','ऌ':'lR','ॡ':'lRR','ए':'e','ऐ':'ai','ओ':'o','औ':'au','ऑ':'o','ऍ':'e'}
M = {'ा':'A','ि':'i','ी':'I','ु':'u','ू':'U','ृ':'R','ॄ':'RR','ॢ':'lR','ॣ':'lRR','े':'e','ै':'ai','ो':'o','ौ':'au','ॉ':'o','ॅ':'e'}
C = {'क':'k','ख':'kh','ग':'g','घ':'gh','ङ':'G','च':'c','छ':'ch','ज':'j','झ':'jh','ञ':'J','ट':'T','ठ':'Th','ड':'D','ढ':'Dh','ण':'N',
     'त':'t','थ':'th','द':'d','ध':'dh','न':'n','प':'p','फ':'ph','ब':'b','भ':'bh','म':'m','य':'y','र':'r','ल':'l','ळ':'L','व':'v',
     'श':'z','ष':'S','स':'s','ह':'h','क़':'k','ख़':'kh','ग़':'g','ज़':'j','ड़':'D','ढ़':'Dh','फ़':'ph','य़':'y','ऩ':'n','ऱ':'r','ऴ':'L'}
O = {'ं':'M','ः':'H','ँ':'M','ऽ':"'",'।':'|','॥':'||','ॐ':'oM','॰':'.','़':''}
D = dict(zip('०१२३४५६७८९','0123456789'))
def kh(s):
    s = s.replace('\u200c','').replace('\u200d','')
    # quotation marks -> "
    s = re.sub(r"[“”‘’]", '"', s)
    s = s.replace("'", '"')
    out=[]; i=0; n=len(s)
    while i<n:
        ch=s[i]
        if ch in C:
            out.append(C[ch]); i+=1
            if i<n and s[i]=='़': i+=1
            if i<n and s[i] in M: out.append(M[s[i]]); i+=1
            elif i<n and s[i]=='्': i+=1
            else: out.append('a')
        elif ch in V: out.append(V[ch]); i+=1
        elif ch in M: out.append(M[ch]); i+=1   # stray matra
        elif ch=='्': i+=1
        elif ch in O: out.append(O[ch]); i+=1
        elif ch in D: out.append(D[ch]); i+=1
        else: out.append(ch); i+=1
    return ''.join(out)
if __name__=='__main__':
    for t in ['अथातो धर्मजिज्ञासा ॥ १ ॥','स्वाध्यायोऽध्येतव्यः','क्ष्म्य ज्ञ ॐ ऋषि शृङ्ग पितॄन् सं॑ ‘अग्निः’','तेऽपि वाक्संविद्']:
        print(kh(t))
