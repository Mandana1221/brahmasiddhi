"""訳文の点検: 鉤括弧の対応と、まぎれ込んだ異種文字。usage: python3 harivamsa_src/check.py（何も出なければよい）"""
import glob,os,re
for f in sorted(glob.glob(os.path.dirname(os.path.abspath(__file__))+'/ja/*.txt')):
    st=[];P={'」':'「','』':'『','〉':'〈','）':'（','〕':'〔'};last=0
    for l in open(f,encoding='utf-8'):
        k=l.split('|')[0]
        if re.search(r'[A-Za-zÀ-ʯḀ-ỿ\u0400-\u04ff\uac00-\ud7af\u0900-\u097f]',l): print(f[-7:],k,'文字',l[:60])
        if k.isdigit():
            if int(k)<last: print(f[-7:],k,'順番')
            last=int(k)
        for ch in l:
            if ch in P.values():
                if ch in [x for x,_ in st]: print(f[-7:],k,'二重',ch)
                st.append((ch,k))
            elif ch in P:
                if st and st[-1][0]==P[ch]: st.pop()
                else: print(f[-7:],k,'対応しない',ch)
    if st: print(f[-7:],'閉じ忘れ',st)
