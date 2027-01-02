"""『バーマティー』に言及する文献との相互リンク。
rel_src.txt（対応の表）を読み、相手の対訳の段の終わりに <!--bh-->…<!--/bh--> を入れ、rel.tsv（build.py が使う）を書く。くりかえし実行してよい。
使い方: python3 bhamati_src/rel_links.py [kadambari のクローンの場所]"""
import re,os,sys,html,unicodedata
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(H); K=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(R),'kadambari')
BU='https://mandana1221.github.io/brahmasiddhi/'; KU='https://keikataoka1969-boop.github.io/kadambari/'
W={'tatparyacandrika_taiyaku':'ヴィヤーサティールタ『タートパリヤチャンドリカー』','advaitasiddhi_taiyaku':'マドゥスーダナ『アドヴァイタシッディ』','nyayamrta_taiyaku':'ヴィヤーサティールタ『ニヤーヤームリタ』','nyayamakaranda_taiyaku':'アーナンダボーダ『ニヤーヤ・マカランダ』','tattvapradipika_taiyaku':'チトスカ『タットヴァ・プラディーピカー』','vivarana_taiyaku':'プラカーシャートマン『ヴィヴァラナ』','pancapadika_taiyaku':'パドマパーダ『パンチャパーディカー』','bhattalankara_taiyaku':'『バーッターランカーラ』','vbhusanasara_taiyaku':'『ヴァイヤーカラナ・ブーシャナサーラ』','.':'『ヴィディラサーヤナドゥーシャナ』'}
rd=lambda p:open(p,encoding='utf-8',newline='').read()
def wr(p,s): open(p,'w',encoding='utf-8',newline='').write(s)
tx=lambda s:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',s))).strip()
def sq(s): return re.sub(r'[^\u0904-\u0939\u093e-\u094c\u0960\u0961]','',re.sub(r'[ङञणनम]्(?=[क-म])|ं','',s))
def block(t,i):
    m=re.search(r'<(div|article|section)\b[^>]*\bid="'+re.escape(i)+'"[^>]*>',t); assert m,i
    d=0
    for x in re.finditer(r'<(/?)'+m[1]+r'\b[^>]*>',t[m.start():]):
        d+=-1 if x[1] else 1
        if d==0: return m.start(),m.start()+x.start()
    raise Exception(i)
BC={}
def bh(ref):
    if ref not in BC:
        p,b=ref.split('.'); f=f'part{int(p):02d}.html'; t=rd(f'{R}/bhamati_taiyaku/{f}'); a,z=block(t,'b'+b); s=t[a:z]
        g=re.sub(r'<span class="pill.*?</span>','',re.search(r'<p class="g">(.*?)</p>',s,re.S)[1])
        BC[ref]=(f,'b'+b,int(p),tx(g),sq(tx(re.search(r'<div class="src deva"[^>]*>(.*?)</div>',s,re.S)[1])))
    return BC[ref]
def lcs(a,b,n=14):
    G={b[i:i+n] for i in range(len(b)-n+1)}; best=cur=0
    for i in range(len(a)-n+1):
        cur=cur+1 if a[i:i+n] in G else 0; best=max(best,cur and cur+n-1)
    return best
NM=re.compile('भामत|वाचस्पत'); NJ=re.compile('バーマティー|ヴァーチャスパティ|Bhāmatī|Vācaspati')
out=[]; T={}
for l in open(H+'/rel_src.txt',encoding='utf-8'):
    l=l.rstrip('\n')
    if l[0]=='@': side,w=l[1:].split(' '); continue
    a,refs,note=(l.split(' ',2)+[''])[:3]; f,i=a.split(':'); refs=refs.split(',')
    rel=(w+'/' if w!='.' else '')+f+'.html'; p=f'{K if side=="K" else R}/{rel}'
    if p not in T: T[p]=re.sub(r'<!--bh-->.*?<!--/bh-->','',rd(p),flags=re.S)
    t=T[p]; s0,e=block(t,i); s=t[s0:e]
    sa=' '.join(tx(x) for x in re.findall(r'<div class="(?:src deva|sa|deva)[^"]*"[^>]*>(.*?)</div>',s,re.S))
    com=note=='P'; L=max(lcs(sq(tx(s) if com else sa),bh(r)[4]) for r in refs)
    if com: kind='注釈が名を挙げて引く' if L>=16 else '注釈が名を挙げる。内容が対応'; note=''
    elif NM.search(sa): kind='名を挙げて引く' if L>=16 else '名を挙げる。内容が対応'
    elif L>=16: kind='原文が一致、または引用'
    elif NJ.search(tx(s)): kind='見出し・解説が名を挙げる。内容が対応'
    else: kind='内容が対応'
    note=note or f'「{bh(refs[0])[3]}」の箇所'
    g=re.search(r'<p class="g">(.*?)</p>',s,re.S) or re.search(r'<h4>(.*?)</h4>',s,re.S)
    g=tx(re.sub(r'<span class="pill.*?</span>','',g[1])) if g else ''
    if len(g)>46: g=g[:45]+'…'
    n=re.match(r'part(\d+)',f); no=re.search(r'<span class="no">(.*?)</span>',s)
    lab=(f'第{int(n[1])}冊' if n and not no else no[1] if no else '')
    if not g: r=re.search(r'<span class="ref">(.*?)</span>\s*\n',s,re.S); g=''; q=re.search(r'(文[\d–]+|p\.[\d–]+)',tx(r[1]) if r else ''); lab+=' '+(q[1] if q else i)
    title=lab+(f'「{g}」' if g else '')
    base=BU+'bhamati_taiyaku/' if side=='K' else ('../' if w!='.' else '')+'bhamati_taiyaku/'
    at=' target="_blank" rel="noopener"' if side=='K' else ''
    ln='、'.join(f'<a href="{base}{bh(r)[0]}#{bh(r)[1]}"{at}>{"ヴァーチャスパティ・ミシュラ『バーマティー』" if k==0 else ""}第{bh(r)[2]}冊「{html.escape(bh(r)[3],False)}」</a>' for k,r in enumerate(refs))
    # もとのページの見た目に合わせる（解説の枠のない冊では、枠のない段落にする）
    if '.exp' in t: new=f'<!--bh--><div class="exp"><span class="lbl">『バーマティー』との対応</span><p>〔関連〕{ln}（{note}。{kind}）</p></div><!--/bh-->'
    else: new=f'<!--bh--><p class="ttrel" style="font-size:.88rem;line-height:1.8;margin:.6rem 0 1rem;overflow-wrap:anywhere">〔関連〕{ln}（{note}。{kind}）</p><!--/bh-->'
    T[p]=t[:e]+new+t[e:]
    out.append([side,w,rel,i,title,','.join(refs),kind,note]); print(L,kind,a,refs[0],title[:40],sep='\t')
# 書名だけが出る所（作品の紹介・図解）は、その語にリンクを付ける：ファイル, 目印の直前の文, 語, 行き先
for l in open(H+'/rel_inline.tsv',encoding='utf-8'):
    if l[0]=='#': continue
    side,f,pre,word,to=l.rstrip('\n').split('\t'); p=f'{K if side=="K" else R}/{f}'
    if p not in T: T[p]=re.sub(r'<!--bh-->.*?<!--/bh-->','',rd(p),flags=re.S)
    t=re.sub(r'(?<='+re.escape(pre)+')<a class="bhl" [^>]*>(.*?)</a>',r'\1',T[p])
    assert t.count(pre+word)==1,(f,pre,t.count(pre+word))
    u=(BU if side=='K' else '../'*f.count('/'))+to; at=' target="_blank" rel="noopener"' if side=='K' else ''
    T[p]=t.replace(pre+word,f'{pre}<a class="bhl" href="{u}"{at}>{word}</a>')
for p,t in T.items(): wr(p,t)
wr(H+'/rel.tsv','# 自動生成（rel_links.py）：側 文献 ファイル 段 見出し バーマティーの冊.段 対応の種類 内容\n'+''.join('\t'.join(o)+'\n' for o in out))
print(len(out))
