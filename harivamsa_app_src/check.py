"""訳文の点検: 鉤括弧の対応と、まぎれ込んだ異種文字。usage: python3 harivamsa_app_src/check.py（何も出なければよい）"""
import glob,os,re
for f in sorted(glob.glob(os.path.dirname(os.path.abspath(__file__))+'/ja/*.txt')):
    st=[];P={'」':'「','』':'『','〉':'〈','）':'（','〕':'〔'};last=0
    for l in open(f,encoding='utf-8'):
        if l.startswith('#'): l='#|'+l.split('|',1)[1]
        k=l.split('|')[0]
        if re.search(r'[A-Za-zÀ-ʯḀ-ỿ\u0400-\u04ff\uac00-\ud7af\u0900-\u097f]',l.split('|',1)[1]): print(os.path.basename(f),k,'文字',l[:60])
        if k.rstrip('abcdefgh').isdigit():
            if int(k.rstrip('abcdefgh'))<last: print(os.path.basename(f),k,'順番')
            last=int(k.rstrip('abcdefgh'))
        for ch in l:
            if ch in P.values():
                if ch in [x for x,_ in st]: print(os.path.basename(f),k,'二重',ch)
                st.append((ch,k))
            elif ch in P:
                if st and st[-1][0]==P[ch]: st.pop()
                else: print(os.path.basename(f),k,'対応しない',ch)
    if st: print(os.path.basename(f),'閉じ忘れ',st)
