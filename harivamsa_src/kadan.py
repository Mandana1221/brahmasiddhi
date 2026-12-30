#!/usr/bin/env python3
"""対訳ページを作り直し（build.py）、巻ごとの「目次・詳しい科段」を作る。 python3 harivamsa_src/kadan.py
区分は kadan/巻.txt（= 開始章|大きな区分|原語名|要旨 ／ - 開始章|段の見出し）。章の見出しは ja/章.txt の要旨。
章の中の区切りは、話者の交替、長い引用、話の変わり目の語から自動で決め、見出しは訳文の言葉で作る。
仕組みと体裁はマハーバーラタの科段（mahabharata_src/kadan.py）と同じ。"""
from build import *
D=H+'/kadan'
kfn=lambda b:f'harivamsa_b{b}_kadan.html'
KIDX='harivamsa_kadan.html'
# 訳文の先頭の〔〜は言った。〕を話者として分ける
SPKR={};TX={}
for _b in JA:
    TX[_b]={}
    for _c,(_su,_v) in JA[_b].items():
        d={}
        for _n in SK[_c]:
            m=re.match(r'〔([^〕]*言った。)〕',_v[_n]);d[_n]=_v[_n][m.end():] if m else _v[_n]
            if m: SPKR[_c,_n]=re.sub(r'は、?(?:[^は]*に、?)?言った。$','',m[1])
        TX[_b][_c]=(_su,d)
WHO=dict(l.rstrip('\n').split('|') for l in open(D+'/speakers.txt',encoding='utf-8') if l[0]!='#');used=set()
# ---- IAST→デーヴァナーガリー（page.js と同じ規則）
_V=dict(zip('a ā i ī u ū ṛ ṝ ḷ ḹ e ai o au'.split(),'अ आ इ ई उ ऊ ऋ ॠ ऌ ॡ ए ऐ ओ औ'.split()))
_M=dict(zip('ā i ī u ū ṛ ṝ ḷ ḹ e ai o au'.split(),'ा ि ी ु ू ृ ॄ ॢ ॣ े ै ो ौ'.split()));_M['a']=''
_C=dict(zip('kh gh ch jh ṭh ḍh th dh ph bh k g ṅ c j ñ ṭ ḍ ṇ t d n p b m y r l v ś ṣ s h ḻ'.split(),'ख घ छ झ ठ ढ थ ध फ भ क ग ङ च ज ञ ट ड ण त द न प ब म य र ल व श ष स ह ळ'.split()))
_X={'ṃ':'ं','ṁ':'ं','ḥ':'ः',"'":'ऽ','’':'ऽ'}
def deva(l):
    ws=[]
    for w in l.strip().split():
        if ws and (w[0] in "'’" or re.search('[kgṅcjñṭḍṇtdnpbmyrlvśṣsh]$',ws[-1],re.I)): ws[-1]+='\x01'+w
        else: ws.append(w)
    out=[]
    for w in ws:
        t=[];i=0;w=w.lower()
        while i<len(w):
            a,b=w[i:i+2],w[i]
            if b=='\x01': i+=1
            elif len(a)==2 and a in _C: t.append(('C',a));i+=2
            elif a in('ai','au'): t.append(('V',a));i+=2
            else: t.append(('C',b) if b in _C else ('V',b) if b in _V else ('X',_X.get(b,b)));i+=1
        s='';i=0
        while i<len(t):
            k,x=t[i]
            if k=='C':
                s+=_C[x]
                if i+1<len(t) and t[i+1][0]=='V': s+=_M[t[i+1][1]];i+=1
                else: s+='्'
            else: s+=_V[x] if k=='V' else x
            i+=1
        out.append(s)
    return ' '.join(out)
# ---- 章の中を分ける
TURN=re.compile(r'(それから|そのとき|すると|さて|やがて|けれども|しかし|一方|ついで|次に|その後|その間|翌|夜が|朝|かつて|昔|だが|そこで|さらに)')
VOC=re.compile(r'^(?:[^、。『「]{1,16}(?:よ|方々よ)、|また、|そして、|それから、|そのとき、|さて、|けれども、|だが、|しかし、|すると、|そこで、|まことに、|まさに、|かの、|その、)+')
def head(t,n=44):
    t=re.sub(r'[『』「」〈〉]','',t);u=VOC.sub('',t)
    if len(u)<8: u=t
    m=re.match(r'(.*?[。？])',u)
    if m and len(m[1])<12: m=re.match(r'(.{12,}?[。？])',u) or m
    cut=not(m and len(m[1])<=n)
    if not cut: return m[1].rstrip('。')
    p=[i for i,ch in enumerate(u[:n]) if ch=='、' and i>=14]
    if p: u=u[:p[-1]]
    else: u=u[:n]
    for a,b in ('（）','〔〕'):
        if u.count(a)>u.count(b): u=u[:u.rindex(a)] if u.rindex(a)>=10 else u+b
        elif u.count(b)>u.count(a): u=u.replace(b,'',1)
    return u.rstrip('、')+'……'
SAY=re.compile(r'([^。『』「」、]{1,30}?(?:は|が))、?[^。『』]*?(?:言っ|言い|言う|語っ|語り|答え|尋ね|問う|問い|告げ|叫|命じ|語る|述べ|呼びかけ|語りかけ|話し)[^。『』]{0,14}[。、]?$')
def who(t):
    m=SAY.search(t.rstrip())
    if not m: return ''
    last=re.split('[。』]',t.rstrip().rstrip('。'))[-1];ks=[NAMEX.search(x) for x in re.findall(r'([^、]*?)は(?:、|(?=[^、]*$))',last)]
    k=next((x for x in reversed(ks) if x),None) or NAMEX.search(re.sub(r'[はが]$','',m[1]))
    if not k or len(k[1])>18: return ''
    r=re.sub(r'^(?:虎|牛|子|息子|娘|孫|女|王|弟)(?=[ァ-ヴ])','',k[1]);return '' if r in('虎','牛') else r
_N='王妃|王子|王女|王|大仙|聖仙|仙人|神々|神|女神|子|息子|娘|母|父|妻|夫|兄|弟|祖父|孫|師|弟子|バラモン|クシャトラ|羅刹|羅刹女|夜叉|竜|蛇|大蛇|鳥|鳩|鷹|猫|鼠|山犬|禿鷲|烏|白鳥|魚|牛|犬|獅子|虎|鹿|猟師|漁師|御者|使者|門番|大臣|祭官|宮廷祭官|女|男|乙女|少年|老人|苦行者|成就者|梵天|火の神|風の神|法の神|太陽神|大地|河|人々|戦士たち|王たち|弟たち|息子たち|兄弟たち|バラモンたち|聖仙たち|苦行者たち|女たち|娘たち|弟子たち|羅刹たち|蛇たち|都の人々|双神|兄弟|大主|祖父|悪魔|アスラたち'
NAMEX=re.compile(r'((?:[ァ-ヴー・]{2,}(?:と|の))?(?:(?:'+_N+r')?[ァ-ヴー・]{3,}(?:双神|たち|王|仙)?|(?:'+_N+r')))$')
ASK=re.compile(r'(?:か。|か』|か」|語ってください|お語り(?:ください|あれ)|お聞かせ|聞きたい|聞くことを望)')
def leaves(b,c):
    J=TX[b][c][1];N=list(SK[c]);sp={}
    for n in N:
        if (c,n) in SPKR: sp[n]=SPKR[c,n]
    # 引用のかたまり（外側の『』が2詩節以上にわたるもの）
    Q={};dep=0;prev='';q0=None
    for n in N:
        t=J[n]
        for i,ch in enumerate(t):
            if ch=='『':
                if dep==0: q0=(n,who(t[:i]) if t[:i].strip() else who(prev))
                dep+=1
            elif ch=='』':
                dep=max(0,dep-1)
                if dep==0 and q0 and n-q0[0]>=1: Q[q0[0]]=(n,q0[1])
        if n in sp and dep and not t.count('『'): dep=0
        prev=t
    segs=[];i=0;ix={n:k for k,n in enumerate(N)};cur='';tag=''
    st={N[0]:''}
    for n in N:
        if n in sp: st[n]=sp[n]
    for a,(z,w) in Q.items():
        if a not in st or not st[a]: st[a]=w or st.get(a,'')
        k=ix[z]+1
        if k<len(N): st.setdefault(N[k],'')
    for n in N:
        k=f'{c}.{n}'
        if k in WHO: assert n in st,('項の始まりではない',k);st[n]=WHO[k];used.add(k)
        elif st.get(n)=='ラーマ': st[n]='バララーマ'
    ks=sorted(st,key=ix.get);out=[]
    for j,a in enumerate(ks):
        z=ix[ks[j+1]]-1 if j+1<len(ks) else len(N)-1
        out.append([ix[a],z,st[a],a in sp])
    # 一詩節だけの地の文は前に付ける
    mer=[]
    for s in out:
        if mer and not s[2] and s[1]==s[0] and not mer[-1][3]: mer[-1][1]=s[1]
        else: mer.append(s)
    res=[]
    for x,z,w,_ in mer:
        k=x;first=True
        while k<=z:
            e_=z
            if z-k+1>16:
                e_=None
                for y in range(k+6,min(z-3,k+15)):
                    if TURN.match(VOC.sub(lambda m:m[0] if TURN.search(m[0]) else '',J[N[y]])) or TURN.match(J[N[y]]): e_=y-1;break
                if e_ is None:
                    e_=min(k+11,z)
                    for y in range(k+8,min(k+14,z)):
                        if re.search(r'[。』」]$',J[N[y-1]]) and re.match(r'[^、。]{1,16}よ、',J[N[y]]): e_=y-1;break
            res.append((N[k],N[e_],w if first else '',w));first=False;k=e_+1
    return res
def incipit(b,c,n):
    ls=SK[c][n]
    return deva(' '.join(re.sub(r'[;,.|/]',' ',ls[0]).split()[:4]))+' …'
def struct(b):
    G=[]
    for l in open(f'{D}/{b}.txt',encoding='utf-8'):
        l=l.rstrip('\n')
        if not l: continue
        f=l[1:].split('|');c=int(f[0])
        if l[0]=='=': G.append([c,f[1],f[2],f[3],[]])
        else: assert G[-1][4] or c==G[-1][0],(b,l);G[-1][4].append([c,f[1]])
    assert G[0][0]==CH[b][0]
    for i,g in enumerate(G):
        g.append(G[i+1][0]-1 if i+1<len(G) else CH[b][-1])
        for j,d in enumerate(g[4]): d.append(g[4][j+1][0]-1 if j+1<len(g[4]) else g[5])
    return G
PAL=['#e3a51f','#f2c14e','#e6b98a','#7fb3a6','#a8c98f','#8fc7c9','#c9d27a','#e07a5f','#9c8fd1','#8fb6e0','#d9a0b8','#b7b08a']
def light(h): return '#'+''.join(f'{round(int(h[i:i+2],16)*.55+255*.45):02x}' for i in(1,3,5))
def lk(b,c,n=None):
    p=next(i for i,(x,y) in enumerate(PARTS[b]) if x<=c<=y);return fn(b,p)+(f'#v{c}-{n}' if n else f'#s{c}')
rg=lambda x,y:f'{x}章' if x==y else f'{x}–{y}章'
vs=lambda b,x,y:sum(len(SK[c]) for c in range(x,y+1))
CSS=open(D+'/kadan.css',encoding='utf-8').read();JS=open(D+'/kadan.js',encoding='utf-8').read()
HEAD='''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans:ital,wght@0,400;0,500;0,700;1,400&family=Noto+Sans+JP:wght@400;500;700&family=Noto+Serif:ital,wght@0,400;0,600;1,400&family=Noto+Serif+Devanagari:wght@400;600&family=Shippori+Mincho:wght@600;800&display=swap">
<style>
'''+CSS.replace('%','%%')+'''</style>
</head>
<body>
'''
def kpage(b):
    G=struct(b);tot=NV[b];ja,rd_,skt,_,_,intro,_=META[b]
    parts=[];sub=[];pos=0;toc=[];tree=[];cnt=[0,0,0]
    own=not any(g[2] for g in G)
    for i,(x,nm,ia,gist,ds,y) in enumerate(G,1):
        v=vs(b,x,y);a=pos/tot*100;z=(pos+v)/tot*100;col=PAL[(i-1)%len(PAL)];kid=f'k{i}'
        parts.append([kid,re.sub(r'の篇$|（[^）]*）','',nm) or nm,round(a,3),round(z,3),rg(x,y),col]);q=pos
        for j,(dx,dn,dy) in enumerate(ds,1):
            w=vs(b,dx,dy)
            if w/tot>.035 and len(ds)>1: sub.append([f'{kid}-{j}',re.split('[：（、]',dn)[0].rstrip('と'),round(q/tot*100,3),round((q+w)/tot*100,3),rg(dx,dy),light(col)])
            q+=w
        pos+=v;cnt[0]+=1;cnt[1]+=len(ds)
        def chap(c):
            L=leaves(b,c);cnt[2]+=len(L);li=[]
            for n1,n2,w,w0 in L:
                txt=' '.join(TX[b][c][1][n] for n in SK[c] if n1<=n<=n2);t=TX[b][c][1][n1]
                if w and '『' in t and (c,n1) not in SPKR: t=t[t.index('『')+1:] or t
                ask=w and w!='ヴァイシャンパーヤナ' and n2-n1<=7 and '「' not in txt and ('『' not in txt or TX[b][c][1][n1].startswith('『') or (c,n1) not in SPKR) and ASK.search(txt[-50:])
                tg=f'<span class="tg {"p" if ask else "s"}">{e(w)}{"の問い" if ask else ""}</span>' if w else ''
                r=f'{c}.{n1}' if n1==n2 else f'{c}.{n1}–{n2}'
                li.append(f'<li class="d4 leaf" id="v{c}-{n1}"><div class="row"><span class="no">{r}</span><span class="tt">{tg}{e(head(t),False)}</span><span class="sx"><a class="ja" href="{lk(b,c,n1)}">対訳</a></span><span class="dv" lang="sa">{incipit(b,c,n1)}</span></div></li>')
            return f'<li class="d3 ch" id="c{c}"><details><summary><span class="no">第{c}章</span><span class="tt">{e(TX[b][c][0])}</span><span class="sx"><span>{len(SK[c])}詩節</span><a class="ja" href="{lk(b,c)}">対訳</a></span></summary><ul>{"".join(li)}</ul></details></li>'
        chs=lambda p,q_:''.join(chap(c) for c in range(p,q_+1))
        tch=lambda p,q_:'<ul>'+''.join(f'<li class="cr"><a href="#c{c}"><span class="cn">第{c}章</span><span>{e(TX[b][c][0])}</span></a></li>' for c in range(p,q_+1))+'</ul>'
        iast=f'（<i>{ia}-parvan</i>）' if ia and ia!='Anugītā' else f'（<i>{ia}</i>）' if ia else ''
        if ds:
            inner=''.join(f'<li class="d2" id="{kid}-{j}"><details open><summary><span class="no">{i}.{j}</span><span class="tt">{e(dn)}</span><span class="sx"><span>{rg(dx,dy)}</span></span></summary><ul>{chs(dx,dy)}</ul></details></li>' for j,(dx,dn,dy) in enumerate(ds,1))
            tl=''.join(f'<li><details><summary><a href="#{kid}-{j}"><span>{e(dn)}</span><em>{rg(dx,dy)}</em></a></summary>{tch(dx,dy)}</details></li>' for j,(dx,dn,dy) in enumerate(ds,1))
        else: inner=chs(x,y);tl=tch(x,y)[4:-5]
        tree.append(f'<li class="d1" id="{kid}"><details open><summary><span class="no">{i}</span><span class="tt">{e(nm)}{iast}</span><span class="sx"><span>{rg(x,y)}・{v:,}詩節</span></span></summary><p class="gi">{e(gist)}</p><ul>{inner}</ul></details></li>')
        toc.append(f'<section><h3><a href="#{kid}"><span>{i}　{e(nm)}</span><em>{rg(x,y)}</em></a></h3><p class="gi">{e(gist)}</p><ul>{tl}</ul></section>')
    big=sorted(parts,key=lambda p:p[2]-p[3])[:2]
    cap='本巻の構成比（帯の幅＝詩節の数）。上段は大きな区分、下段はそのうちとくに長い段。'+('最も長いのは「%s」（約%d％）です。'%(big[0][1],round(big[0][3]-big[0][2])) if len(G)>1 else '')
    vols='<nav class="vols" aria-label="ほかの巻">'+''.join(f'<b>{META[k][0]}</b>' if k==b else f'<a href="{kfn(k)}">{k} {META[k][0]}</a>' for k in META)+'</nav>'
    unit='大きな区分'
    note='『ハリヴァンシャ』の三つの巻は、小篇には分けられていないため、大きな区分は本ページで付けたものです。話者は、原文の電子テキストに表示がないので、文脈から補いました（別名で呼ばれる人物は、クリシュナ、バララーマ、インドラ、シヴァのように、ふつうの名にそろえてあります）。'
    desc=f'『ハリヴァンシャ』第{b}巻「{ja}」（{skt}）の目次と詳しい科段。全{NCH[b]}章・{tot:,}詩節を{cnt[0]}の区分と{cnt[2]:,}の項に分け、各項に原文の冒頭句と対訳へのリンクを付す。'
    P=[fn(b,p) for p in range(len(PARTS[b]))]
    yk='・'.join(f'<a href="{f}">対訳{"" if len(P)==1 else k+1}</a>' for k,f in enumerate(P))
    js=JS.replace('__PARTS__',json.dumps(parts,ensure_ascii=False)).replace('__SUB__',json.dumps(sub,ensure_ascii=False))
    return HEAD%(f'ハリヴァンシャ 第{b}巻 {ja} 目次・詳しい科段',desc)+f'''<header>
<div class="w">
<p class="crumb"><a href="index.html">← 原典研究の書庫</a> ｜ <a href="{INDEX}">ハリヴァンシャ 対訳（全3巻）</a> ｜ <a href="{KIDX}">科段の一覧</a> ｜ この巻の{yk}</p>
<h1>ハリヴァンシャ 第{b}巻<br>{ja} 目次・詳しい科段<span class="dv" lang="sa">{deva(skt[0].lower()+skt[1:])}</span></h1>
<p class="lede">{e(intro)}</p>
<p class="src">章と詩節の番号は、プネー校訂本のものです。全{NCH[b]}章・{tot:,}詩節を、{unit}{cnt[0]}、段{cnt[1]}、項{cnt[2]:,}に分けました。</p>
<div class="map" aria-label="本巻の構成比（詩節の数）">
<div class="lab" id="l0"></div>
<div class="tier" id="t1"></div>
<div class="tier sub" id="t2"{"" if sub else ' style="display:none"'}></div>
<div class="lab" id="lb"></div>
<div id="rows"></div>
<p class="cap">{cap}</p>
</div>
{vols}
</div>
</header>
<div class="bar"><div class="w">
<div class="ctl">
<button type="button" data-d="2">大綱</button>
<button type="button" data-d="3" aria-pressed="true">章まで</button>
<button type="button" data-d="99">すべて開く</button>
<label class="chk"><input type="checkbox" id="san" checked>原文の冒頭句</label>
<input type="search" id="q" placeholder="語句で絞り込む（例：{SRCH[b]}）" aria-label="科段を語句で絞り込む">
</div>
<nav class="jump"><a href="#toc">目次</a><a href="#kd">科段</a>{"".join(f'<a href="#{p[0]}">{k} {e(p[1])}</a>' for k,p in enumerate(parts,1))}</nav>
</div></div>
<main class="w">
<section class="toc" id="toc"><h2>目次</h2><div class="tocg">{"".join(toc)}</div></section>
<h2 class="kh" id="kd">詳しい科段</h2>
<div class="key"><span><span class="tg s">話者</span>その人の言葉が始まる所</span><span><span class="tg p">話者の問い</span>短い問いかけ</span><span>印のない項は、前の語りの続き</span></div>
<ul id="tree">{"".join(tree)}</ul>
<div class="foot"><p>{note}</p><p>段の見出しと章の要旨は、本ページで付けたものです。章の中の区切りは、話者の交替、長い引用、話の変わり目の語（「それから」など）を目印に機械で決め、見出しには、その項の始まりの訳文を使いました。項の全体の要約ではないので、内容は「対訳」から確かめてください。</p></div>
</main>
<script>{js}</script>
</body>
</html>
''',cnt,G
SRCH={1:'プリトゥ、宝珠',2:'カーリヤ、ルクミニー',3:'カリ、インドラ'}
def kindex(C):
    s=''
    for b,(cnt,G) in C.items():
        ja,_,skt,_,_,intro,_=META[b]
        s+=f'<section><h3><a href="{kfn(b)}"><span>第{b}巻　{ja}（<i>{skt}</i>）</span><em>{NCH[b]}章・{NV[b]:,}詩節</em></a></h3><p class="gi">{e(intro)}</p><ul>'+''.join(f'<li><a href="{kfn(b)}#k{i}"><span>{e(g[1])}</span><em>{rg(g[0],g[5])}</em></a></li>' for i,g in enumerate(G,1))+'</ul></section>'
    tv=sum(NV.values());n=sum(c[2] for c,_ in C.values());parts=[];pos=0
    for b in C:
        a=pos/tv*100;pos+=NV[b];parts.append([f'b{b}',META[b][0],round(a,3),round(pos/tv*100,3),f'{NCH[b]}章',PAL[(b-1)%len(PAL)]])
    s=re.sub(r'<section><h3><a href="harivamsa_b(\d+)',lambda m:f'<section id="b{m[1]}"><h3><a href="harivamsa_b{m[1]}',s)
    js=JS.replace('__PARTS__',json.dumps(parts,ensure_ascii=False)).replace('__SUB__','[]');js=js[:js.index("const tree=")]+'}'
    return HEAD%('ハリヴァンシャ 巻ごとの目次・詳しい科段',f'『ハリヴァンシャ』全3巻の目次と詳しい科段の一覧。')+f'''<header><div class="w">
<p class="crumb"><a href="index.html">← 原典研究の書庫</a> ｜ <a href="{INDEX}">ハリヴァンシャ 対訳（全3巻）</a></p>
<h1>ハリヴァンシャ<br>巻ごとの目次・詳しい科段<span class="dv" lang="sa">हरिवंशः</span></h1>
<p class="lede">全3巻・{sum(NCH.values()):,}章・{tv:,}詩節の構成を、巻ごとに、大きな区分、段、章、章の中の項（全{n:,}項）の順に細かく示します。巻の名を押すと、その巻の科段が開きます。</p>
<div class="map" aria-label="全巻の構成比（詩節の数）"><div class="lab" id="l0"></div><div class="tier" id="t1"></div><div class="tier sub" id="t2" style="display:none"></div><div class="lab" id="lb"></div><div id="rows"></div><p class="cap">全巻の構成比（帯の幅＝詩節の数）。最も長いのは第2巻「ヴィシュヌの篇」です。</p></div>
</div></header>
<main class="w"><section class="toc" id="toc"><h2>全3巻の一覧</h2><div class="tocg">{s}</div></section></main>
<script>{js}</script>
</body>
</html>
'''
if __name__=='__main__':
    C={}
    for b in META:
        h,cnt,G=kpage(b);C[b]=(cnt,G);open(f'{ROOT}/{kfn(b)}','w',encoding='utf-8').write(h)
        print(f'科段 第{b}巻',cnt,len(h.encode())//1024,'KB')
    assert used==set(WHO),set(WHO)-used
    open(f'{ROOT}/{KIDX}','w',encoding='utf-8').write(kindex(C))
