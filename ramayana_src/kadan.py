#!/usr/bin/env python3
"""ラーマーヤナの巻ごとの「目次・詳しい科段」を、対訳ページ ramayana_kN_bilingual.html から作る。 python3 ramayana_src/kadan.py
区分は kadan/巻.txt（=開始章|区分名|要旨 ／ -開始章|段の見出し）。章の見出しは対訳ページの要旨。
章の中の区切り・話者・見出しは機械で決める。体裁と共通の道具は mahabharata_src/kadan.py のものを使う。"""
import re,sys,os,io,json,html,contextlib
H=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(H)
sys.dont_write_bytecode=True;sys.path.insert(0,ROOT+'/mahabharata_src')
with contextlib.redirect_stdout(io.StringIO()): import kadan as K
from kadan import deva,head,light,PAL,CSS,JS,HEAD,rg
esc=lambda t:html.escape(t,quote=False)
KIDX='ramayana_kadan.html';TOP='ramayana_complete_bilingual.html'
kfn=lambda b:f'ramayana_k{b}_kadan.html'
fn=lambda b:f'ramayana_k{b}_bilingual.html'
META={1:('少年の巻','Bālakāṇḍa','ガンガー、苦行'),2:('アヨーディヤーの巻','Ayodhyākāṇḍa','カイケーイー、履物'),3:('森林の巻','Āraṇyakāṇḍa','ジャターユ、鹿'),4:('キシュキンダーの巻','Kiṣkindhākāṇḍa','ヴァーリン、雨'),5:('美の巻','Sundarakāṇḍa','指輪、宝珠'),6:('戦争の巻','Yuddhakāṇḍa','クンバカルナ、矢'),7:('後の巻','Uttarakāṇḍa','双子、大地')}
# ---- 対訳ページを読む
SK={};JA={};SUM={};INTRO={}
strip=lambda t:html.unescape(re.sub('<[^>]+>','',t))
for b in META:
    t=open(f'{ROOT}/{fn(b)}',encoding='utf-8').read();INTRO[b]=strip(re.search(r'<p class="intro">(.*?)</p>',t,re.S)[1])
    SK[b]={};JA[b]={};SUM[b]={}
    for s in re.split(r'(?=<section class="sarga" id="s\d+">)',t)[1:]:
        c=int(re.match(r'<section class="sarga" id="s(\d+)"',s)[1]);SUM[b][c]=strip(re.search(r'<p class="sum">(.*?)</p>',s,re.S)[1]);SK[b][c]={};JA[b][c]={}
        for n,sk,j in re.findall(r'<div class="v" id="v\d+-(\d+)">.*?<div class="sk"[^>]*>(.*?)</div><p class="ja">(.*?)</p></div>',s,re.S):
            SK[b][c][int(n)]=[strip(x) for x in re.findall(r'<span class="p">(.*?)</span>',sk,re.S)];JA[b][c][int(n)]=strip(j)
NCH={b:len(SK[b]) for b in META};NV={b:sum(map(len,SK[b].values())) for b in META}
# ---- 話者
_N='祖父|人々|妃|王妃|后|王子|王子たち|王女|王|大王|大仙|聖仙|聖仙たち|聖者|仙人|仙|神々|神|女神|子|息子|娘|母|母たち|父|妻|妻たち|夫|兄|弟|兄弟|師|弟子|バラモン|バラモンたち|羅刹|羅刹たち|羅刹女|羅刹女たち|羅刹王|夜叉|大鷲|鷲|鷲の王|竜|鳥|猿|猿たち|猿王|猿の王|熊の王|御者|使者|使者たち|門番|大臣|大臣たち|重臣|重臣たち|祭官|侍女|女|女たち|乙女|少年|老人|苦行者|苦行者たち|女行者|行者|海神|海|梵天|太陽神|風神|火の神|大地|民|市民たち|臣下たち|娘たち|息子たち|間者|間者たち|漁師|猟師|グハ|ナラ|ブダ|イラ|マヤ|カラ|カーラ|怪物|天女|将軍|番人'
NAMEX=re.compile(r'(?<!彼)((?:[ァ-ヴー・]{2,}(?:と|の))?(?:(?:'+_N+r')?[ァ-ヴー・]{3,}(?:たち|双神|王|仙|神)?|(?:'+_N+r')))$')
VERB=r'(?:言|云|語|答え|尋ね|問|告げ|叫|命じ|述べ|呼び|申し|話し|話し|懇願|嘆|慰め|諭|促|願|祈|罵|責め|讃え|称え|説|返|教え|誓|励ま|唱え)'
def who(t):
    s=[x for x in re.split('[。？！]',t) if x.strip()]
    if not s: return ''
    s=s[-1]
    if not re.search(VERB,s[-26:]): return ''
    s=re.sub(r'（[^）]*）','',s)
    for x in reversed(re.findall(r'([^、]*?)は(?:、|(?=[^、]))',s)):
        k=NAMEX.search(x)
        if k and len(k[1])<=18:
            r=re.sub(r'^(?:子|息子|娘|女|王|弟|兄|妻|妃|人)(?=[ァ-ヴ])','',k[1])
            return '' if r in('人','子','海') and len(x)>1 and x[-2:-1] not in('、','') and r!='海' else r
    m=re.search(r'([ァ-ヴー・]{3,})が[^は]*$',s)
    return m[1] if m else ''
ASK=K.ASK;TURN=K.TURN
def parse(b,c):
    """各詩節を (引用の外の文字, 引用で始まるか, 引用の外の導き文) に分ける"""
    d=0;R={}
    for n,t in JA[b][c].items():
        if t[0]=='「': d=0
        s0=d;out='';pre=None;fq=None
        for i,ch in enumerate(t):
            if ch=='「':
                if d==0 and fq is None: fq=i;pre=out
                d+=1
            elif ch=='」': d=max(0,d-1)
            elif d==0: out+=ch
        out=re.sub(r'[。、？！…\s]|^と$','',out)
        R[n]=(out,s0,pre,fq,d)
    return R
def leaves(b,c):
    P=parse(b,c);J=JA[b][c];N=list(J);S=[];cur=None   # S: [開始,終わり,話者,見出しの詩節,見出し文]
    for i,n in enumerate(N):
        out,s0,pre,fq,d=P[n];t=J[n]
        pure=len(out)<=5                       # ほぼ引用だけの詩節
        if pure and cur=='q': S[-1][1]=i;continue
        if pure:
            w=who(re.sub(r'「.*?(?:」|$)','、',J[N[i-1]])) if i and P[N[i-1]][0] else ''
            back=i
            if S and S[-1][5]=='n' and S[-1][1]-S[-1][0]<=1 and not S[-1][2]: a=S.pop();back=a[0]
            S.append([back,i,w,i,t.lstrip('「'),'q']);cur='q';continue
        if fq is not None and s0==0 and i+1<len(N) and len(P[N[i+1]][0])<=5 and len(t)-fq>8 and (d>0 or t.rstrip().endswith('」')) and who(t[:fq]):
            w=who(t[:fq]);back=i
            if S and S[-1][5]=='n' and S[-1][1]==S[-1][0] and not S[-1][2]: a=S.pop();back=a[0]
            S.append([back,i,w,i,t[fq+1:],'q']);cur='q';continue
        if s0>0 and cur=='q' and d==0 and len(out)<18: S[-1][1]=i;cur=None;continue
        if cur=='n' and S: S[-1][1]=i
        else: S.append([i,i,'',i,t,'n'])
        cur='n'
    # 一詩節だけの地の文は、前の語りがあれば前へ、なければ次の言葉へ
    M=[]
    for s in S:
        if M and s[5]=='n' and s[1]==s[0] and M[-1][1]-M[-1][0]>=1: M[-1][1]=s[1]
        elif M and s[2]=='' and s[5]=='q' and s[1]==s[0] and M[-1][5]=='n': M[-1][1]=s[1]
        else: M.append(s)
    R=[]
    for a,z,w,hv,ht,kd in M:
        k=a;first=True
        while k<=z:
            e_=z
            if z-k+1>16:
                e_=None
                for y in range(k+6,min(z-3,k+15)):
                    if TURN.match(J[N[y]].lstrip('「')): e_=y-1;break
                if e_ is None: e_=min(k+11,z-3)
            if first and hv<=e_: x=(N[k],N[e_],w,N[hv],ht)
            else: x=(N[k],N[e_],w if first else '',N[k],J[N[k]])
            R.append(x);first=False;k=e_+1
    return R
def struct(b):
    G=[]
    for l in open(f'{H}/kadan/{b}.txt',encoding='utf-8'):
        f=l.rstrip('\n')[1:].split('|');c=int(f[0])
        if l[0]=='=': G.append([c,f[1],f[2],[]])
        else: assert G[-1][3] or c==G[-1][0],(b,l);G[-1][3].append([c,f[1]])
    assert G[0][0]==1
    for i,g in enumerate(G):
        g.append(G[i+1][0]-1 if i+1<len(G) else NCH[b]);assert g[4]>=g[0]
        for j,d in enumerate(g[3]): d.append(g[3][j+1][0]-1 if j+1<len(g[3]) else g[4]);assert d[2]>=d[0],(b,d)
    return G
lk=lambda b,c,n=None:fn(b)+(f'#v{c}-{n}' if n else f'#s{c}')
vs=lambda b,x,y:sum(len(SK[b][c]) for c in range(x,y+1))
def inc(b,c,n): return deva(' '.join(re.sub(r'[;,.|/]',' ',SK[b][c][n][0]).split()[:4]))+' …'
J_=lambda p,s:JS.replace('__PARTS__',json.dumps(p,ensure_ascii=False)).replace('__SUB__',json.dumps(s,ensure_ascii=False))
def kpage(b):
    G=struct(b);tot=NV[b];ja,skt,ex=META[b];parts=[];sub=[];pos=0;toc=[];tree=[];cnt=[0,0,0]
    def chap(c):
        li=[];L=leaves(b,c);cnt[2]+=len(L)
        for n1,n2,w,hv,ht in L:
            txt=' '.join(JA[b][c][n] for n in range(n1,n2+1) if n in JA[b][c]);ask=w and n2-n1<=7 and ASK.search(txt[-50:])
            tg=f'<span class="tg {"p" if ask else "s"}">{esc(w)}{"の問い" if ask else ""}</span>' if w else ''
            r=f'{c}.{n1}' if n1==n2 else f'{c}.{n1}–{n2}'
            li.append(f'<li class="d4 leaf" id="v{c}-{n1}"><div class="row"><span class="no">{r}</span><span class="tt">{tg}{esc(head(ht))}</span><span class="sx"><a class="ja" href="{lk(b,c,n1)}">対訳</a></span><span class="dv" lang="sa">{inc(b,c,hv)}</span></div></li>')
        return f'<li class="d3 ch" id="c{c}"><details><summary><span class="no">第{c}章</span><span class="tt">{esc(SUM[b][c])}</span><span class="sx"><span>{len(SK[b][c])}詩節</span><a class="ja" href="{lk(b,c)}">対訳</a></span></summary><ul>{"".join(li)}</ul></details></li>'
    chs=lambda p,q:''.join(chap(c) for c in range(p,q+1))
    tch=lambda p,q:''.join(f'<li class="cr"><a href="#c{c}"><span class="cn">第{c}章</span><span>{esc(SUM[b][c])}</span></a></li>' for c in range(p,q+1))
    for i,(x,nm,gist,ds,y) in enumerate(G,1):
        v=vs(b,x,y);col=PAL[(i-1)%len(PAL)];kid=f'k{i}';q=pos
        parts.append([kid,nm,round(pos/tot*100,3),round((pos+v)/tot*100,3),rg(x,y),col])
        for j,(dx,dn,dy) in enumerate(ds,1):
            w=vs(b,dx,dy)
            if w/tot>.035 and len(ds)>1: sub.append([f'{kid}-{j}',re.split('[：（、]',dn)[0].rstrip('と'),round(q/tot*100,3),round((q+w)/tot*100,3),rg(dx,dy),light(col)])
            q+=w
        pos+=v;cnt[0]+=1;cnt[1]+=len(ds)
        if ds:
            inner=''.join(f'<li class="d2" id="{kid}-{j}"><details open><summary><span class="no">{i}.{j}</span><span class="tt">{esc(dn)}</span><span class="sx"><span>{rg(dx,dy)}</span></span></summary><ul>{chs(dx,dy)}</ul></details></li>' for j,(dx,dn,dy) in enumerate(ds,1))
            tl=''.join(f'<li><details><summary><a href="#{kid}-{j}"><span>{esc(dn)}</span><em>{rg(dx,dy)}</em></a></summary><ul>{tch(dx,dy)}</ul></details></li>' for j,(dx,dn,dy) in enumerate(ds,1))
        else: inner=chs(x,y);tl=tch(x,y)
        tree.append(f'<li class="d1" id="{kid}"><details open><summary><span class="no">{i}</span><span class="tt">{esc(nm)}</span><span class="sx"><span>{rg(x,y)}・{v:,}詩節</span></span></summary><p class="gi">{esc(gist)}</p><ul>{inner}</ul></details></li>')
        toc.append(f'<section><h3><a href="#{kid}"><span>{i}　{esc(nm)}</span><em>{rg(x,y)}</em></a></h3><p class="gi">{esc(gist)}</p><ul>{tl}</ul></section>')
    big=max(parts,key=lambda p:p[3]-p[2])
    vols='<nav class="vols" aria-label="ほかの巻">'+''.join(f'<b>{k} {META[k][0]}</b>' if k==b else f'<a href="{kfn(k)}">{k} {META[k][0]}</a>' for k in META)+'</nav>'
    desc=f'『ラーマーヤナ』第{b}巻「{ja}」（{skt}）の目次と詳しい科段。全{NCH[b]}章・{tot:,}詩節を{cnt[2]:,}の項に分け、各項に原文の冒頭句と対訳へのリンクを付す。'
    return HEAD%(f'ラーマーヤナ 第{b}巻 {ja} 目次・詳しい科段',desc)+f'''<header>
<div class="w">
<p class="crumb"><a href="index.html">← 原典研究の書庫</a> ｜ <a href="{TOP}">ラーマーヤナ 対訳（全7巻）</a> ｜ <a href="{KIDX}">科段の一覧</a> ｜ <a href="{fn(b)}">この巻の対訳</a></p>
<h1>ラーマーヤナ 第{b}巻<br>{ja} 目次・詳しい科段<span class="dv" lang="sa">{deva(skt[0].lower()+skt[1:])}</span></h1>
<p class="lede">{esc(INTRO[b])}</p>
<p class="src">章と詩節の番号は、対訳と同じGRETIL所収テキストのものです。全{NCH[b]}章・{tot:,}詩節を、大きな区分{cnt[0]}、段{cnt[1]}、項{cnt[2]:,}に分けました。</p>
<div class="map" aria-label="本巻の構成比（詩節の数）">
<div class="lab" id="l0"></div>
<div class="tier" id="t1"></div>
<div class="tier sub" id="t2"{"" if sub else ' style="display:none"'}></div>
<div class="lab" id="lb"></div>
<div id="rows"></div>
<p class="cap">本巻の構成比（帯の幅＝詩節の数）。上段は大きな区分、下段はそのうちとくに長い段。最も長いのは「{big[1]}」（約{big[3]-big[2]:.0f}％）です。</p>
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
<input type="search" id="q" placeholder="語句で絞り込む（例：{ex}）" aria-label="科段を語句で絞り込む">
</div>
<nav class="jump"><a href="#toc">目次</a><a href="#kd">科段</a>{"".join(f'<a href="#{p[0]}">{k} {esc(p[1])}</a>' for k,p in enumerate(parts,1))}</nav>
</div></div>
<main class="w">
<section class="toc" id="toc"><h2>目次</h2><div class="tocg">{"".join(toc)}</div></section>
<h2 class="kh" id="kd">詳しい科段</h2>
<div class="key"><span><span class="tg s">話者</span>その人の言葉が始まる所</span><span><span class="tg p">話者の問い</span>短い問いかけ</span><span>印のない項は、語りの文、または話者を特定できなかった言葉</span></div>
<ul id="tree">{"".join(tree)}</ul>
<div class="foot"><p>大きな区分と段は、原文にある区分ではなく、章の内容から本ページで付けたものです。原文の区分は巻と章だけです。</p><p>章の中の区切りは、訳文のかぎ括弧（人の言葉）と、話の変わり目の語（「それから」など）を目印に機械で決め、見出しには、その項の始まりの訳文を使いました。項の全体の要約ではないので、内容は「対訳」から確かめてください。</p></div>
</main>
<script>{J_(parts,sub)}</script>
</body>
</html>
''',cnt,G
def kindex(C):
    s='';tv=sum(NV.values());parts=[];pos=0;n=sum(c[2] for c,_ in C.values())
    for b,(cnt,G) in C.items():
        ja,skt,_=META[b];a=pos/tv*100;pos+=NV[b];parts.append([f'b{b}',ja,round(a,3),round(pos/tv*100,3),f'{NCH[b]}章',PAL[b-1]])
        s+=f'<section id="b{b}"><h3><a href="{kfn(b)}"><span>第{b}巻　{ja}（<i>{skt}</i>）</span><em>{NCH[b]}章・{NV[b]:,}詩節</em></a></h3><p class="gi">{esc(INTRO[b])}</p><ul>'+''.join(f'<li><a href="{kfn(b)}#k{i}"><span>{esc(g[1])}</span><em>{rg(g[0],g[4])}</em></a></li>' for i,g in enumerate(G,1))+'</ul></section>'
    js=J_(parts,[]);js=js[:js.index("const tree=")]+'}';big=max(META,key=NV.get)
    return HEAD%('ラーマーヤナ 巻ごとの目次・詳しい科段','『ラーマーヤナ』全7巻の目次と詳しい科段の一覧。')+f'''<header><div class="w">
<p class="crumb"><a href="index.html">← 原典研究の書庫</a> ｜ <a href="{TOP}">ラーマーヤナ 対訳（全7巻）</a></p>
<h1>ラーマーヤナ<br>巻ごとの目次・詳しい科段<span class="dv" lang="sa">{deva('rāmāyaṇam')}</span></h1>
<p class="lede">全7巻・{sum(NCH.values())}章・{tv:,}詩節の構成を、巻ごとに、大きな区分、段、章、章の中の項（全{n:,}項）の順に細かく示します。巻の名を押すと、その巻の科段が開きます。</p>
<div class="map" aria-label="全巻の構成比（詩節の数）"><div class="lab" id="l0"></div><div class="tier" id="t1"></div><div class="tier sub" id="t2" style="display:none"></div><div class="lab" id="lb"></div><div id="rows"></div><p class="cap">全巻の構成比（帯の幅＝詩節の数）。最も長いのは第{big}巻「{META[big][0]}」です。</p></div>
</div></header>
<main class="w"><section class="toc" id="toc"><h2>全7巻の一覧</h2><div class="tocg">{s}</div></section></main>
<script>{js}</script>
</body>
</html>
'''
if __name__=='__main__':
    C={}
    for b in META:
        h,cnt,G=kpage(b);C[b]=(cnt,G);open(f'{ROOT}/{kfn(b)}','w',encoding='utf-8').write(h);print(f'科段 第{b}巻',cnt,len(h.encode())//1024,'KB')
    open(f'{ROOT}/{KIDX}','w',encoding='utf-8').write(kindex(C))
