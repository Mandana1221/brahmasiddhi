# 対訳ページの原文から KH / IAST のテキストを作る: python3 brahmasiddhi_src/translit.py
import re,glob,html,os
from indic_transliteration import sanscript as S
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J=[('brahmasiddhi','Brahmasiddhi (Mandanamisra)','GRETIL e-text (input: Diwakar Acharya; ed. S. Kuppuswami Sastri, Madras 1937), CC BY-NC-SA 4.0, collated with OCR of the edition'),
   ('brahmasiddhi_sankhapani','Brahmasiddhivyakhya (Sankhapani)','corrected OCR of the edition of S. Kuppuswami Sastri, Madras 1937, Part II; minor OCR errors remain')]
def conv(s,to):
    kh=to=='KH'
    # 引用符は KH では " に統一する（' はアヴァグラハ）
    s=re.sub("[‘’'“”\"]",'"',s).replace('\xa0',' ')
    s=re.sub('(?<=[\u0915-\u0939\u0905])(?=[\u0907\u0909])',' ',s) # a iti を ai と区別する
    o=''.join(S.transliterate(x,S.DEVANAGARI,S.HK if kh else S.IAST) if re.match('[\u0900-\u097f]',x) else x for x in re.split('([\u0900-\u097f]+)',s))
    if kh: o=o.replace('—','--')
    return re.sub(r' +([|,;])',lambda m:(' ' if m[1]=='|' else '')+m[1],re.sub(' +',' ',o)).strip()
for d,title,src in J:
    for to in ('KH','IAST'):
        L=['# '+title+' -- '+('Kyoto-Harvard' if to=='KH' else 'IAST'),'# Source: '+src,
           "# ' = avagraha; quotation marks are given as \"; lines beginning with # = volume / section / page / block",'']
        for n,f in enumerate(sorted(glob.glob(R+'/%s_taiyaku/part*.html'%d)),1):
            t=open(f,encoding='utf-8').read()
            for m in re.finditer(r'<div class="mula" id="b(\d+)">(.*?)<div class="src deva"[^>]*>(.*?)</div>',t,re.S):
                no=re.search(r'科段 ([\d.]+)',m[2])[1]; pg=re.search(r'class="pgref">([^<]*)<',m[2])[1]
                L.append('# %s | %s | vol.%d b%s'%(no,pg.replace('–','-'),n,m[1]))
                for p in re.split(r'</p>|<br>',m[3]):
                    p=html.unescape(re.sub(r'<[^>]+>','',p)).strip()
                    if p: L.append(conv(p,to))
                L.append('')
        open(R+'/brahmasiddhi_translit/%s_%s.txt'%(d,to.lower()),'w',encoding='utf-8').write('\n'.join(L))
