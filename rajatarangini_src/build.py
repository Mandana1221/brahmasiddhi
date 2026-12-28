#!/usr/bin/env python3
import re,os,html,json,collections
from skt import *
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE)
KAN=['','一','二','三','四','五','六','七','八']
ORD=['','prathama','dvitīya','tṛtīya','caturtha','pañcama','ṣaṣṭha','saptama','aṣṭama']
LAST=[0,373,171,530,720,483,368,1732,3449]
SPLIT={7:[(1,662),(663,1732)],8:[]}
if os.path.exists(HERE+'/split.json'): SPLIT.update({int(k):[tuple(x) for x in v] for k,v in json.load(open(HERE+'/split.json')).items()})
TAGS={'yugalakam':'yugalaka（二詩節一文）','yugmam':'yugma（二詩節一文）','tilakam':'tilaka（三詩節一文）','cakkalakam':'cakkalaka（四詩節一文）','kulakam':'kulaka（連続詩節群）','kalāpakam':'kalāpaka（四詩節一文）'}
SK={};BAD=[]
for l in open(HERE+'/sanskrit.tsv',encoding='utf-8'):
    b,n,s=l.rstrip('\n').split('\t');SK[int(b),int(n)]=s
def rich(t):
    return re.sub(r'\{([^}]*)\}',r'<span class="iast">\1</span>',html.escape(t,quote=False))
def both(s,extra=''):
    s=s.strip()
    d=deva(s.replace('||','‖')).replace('‖','॥');i=s.replace('‖','||')
    d=d.replace(' ।','&nbsp;।').replace(' ॥','&nbsp;॥').replace('॥ ','॥&nbsp;');i=i.replace(' |','&nbsp;|').replace('|| ','||&nbsp;')
    return f'<span class="sk-dev" lang="sa-Deva">{d}</span><span class="sk-iast" lang="sa-Latn">{i}</span>'
def load(b):
    items=[];fix=collections.defaultdict(list)
    p=f'{HERE}/book{b}.txt'
    if not os.path.exists(p): return items,fix
    for ln,l in enumerate(open(p,encoding='utf-8'),1):
        l=l.rstrip('\n')
        if not l.strip(): continue
        if l[0]=='#':
            a=l[1:].strip().split('|');items.append(('h',a[0],a[1] if len(a)>1 else ''))
        elif l[0]=='~':
            n,r=l[1:].split('|',1)
            for q in r.split(';'):
                o,w=q.split('=>');fix[int(n)].append((o,w))
        else:
            a=l.split('|',2)
            m=re.match(r'(\d+)(?:-(\d+))?$',a[0]); assert m and len(a)>=2,(b,ln,l[:50])
            x=int(m[1]);y=int(m[2] or x);items.append(('v',x,y,a[1],a[2] if len(a)>2 else ''))
    return items,fix
def text(b,n,fix):
    s=SK[b,n]
    for o,w in fix.get(n,[]):
        if o not in s: BAD.append((b,n,o,s));continue
        s=s.replace(o,w,1)
    tag=None
    for t in TAGS:
        if re.search(r'(?<!\S)'+t+r'(?!\S)',s): tag=t;s=re.sub(r'(?<!\S)'+t+r'(?!\S)','',s).strip()
    s=re.sub(r'[‖ ]+$',' ‖',s)
    s=re.sub(r'\.{2,}','…',s)
    return s,tag
def stanza(b,n,fix):
    s,tag=text(b,n,fix)
    h=[x.strip() for x in re.split('[|‖]',s) if x.strip()]
    cls='stanza';met=None;end=f' ‖ {n} ‖'
    if len(h)==2 and '…' not in s:
        met,pp=analyse(*h)
        if met=='Śloka':cls+=' sloka'
        out=[]
        for k,half in enumerate(pp):
            ps=[''.join(x) for x in half];spans=[]
            for j,p in enumerate(ps):
                last=j==len(ps)-1;hy=not last and not p.endswith(' ')
                q=p.strip()+('-' if hy else '')
                if last:q+=' |' if k==0 else end
                spans.append(f'<span class="pd{" hy" if hy else ""}">{both(q)}</span>'+('' if hy or last else ' '))
            if met=='Śloka': out.append('<span class="ln">'+''.join(spans)+'</span>')
            else: out+=['<span class="ln">'+x.strip()+'</span>' for x in spans]
    else:
        out=[]
        for k,x in enumerate(h):
            if k<len(h)-1 and len(h)>1:
                q=x+' |'
            else:q=x+end
            out.append(f'<span class="ln"><span class="pd">{both(q)}</span></span>')
        if len(h) in(1,3): 
            cls+=' sloka'
    return f'        <p class="{cls}" id="s{b}-{n}">'+''.join(out)+'</p>',met,tag
def article(b,it,fix,mets):
    _,x,y,ja,note=it
    st=[stanza(b,n,fix) for n in range(x,y+1)]
    ms=[]
    for _,m,_ in st:
        if m: mets[m]+=1
        if m and m not in ms:ms.append(m)
    lab=f'{b}.{x}'+(f'–{y}' if y>x else '')
    tag=next((t for _,_,t in reversed(st) if t),None)
    if tag and y==x: tag=None
    head=''.join(f'<span class="meter">{m}</span>' for m in ms)+(f'<span class="tag">{TAGS[tag]}</span>' if tag else '')
    alt=''.join(f'<span id="v{b}-{n}"></span>' for n in range(x+1,y+1))
    o=[f'  <article class="verse" id="v{b}-{x}">{alt}',
       f'    <div class="vhead"><a class="vid" href="#v{b}-{x}" aria-label="第{b}巻 第{x}{"–"+str(y) if y>x else ""}詩節">{lab}</a>{head}</div>',
       '    <div class="parallel">','      <div class="sk">']+[s for s,_,_ in st]+['      </div>',f'      <div class="ja">{rich(ja)}</div>','    </div>']
    fx=[(n,o_,w) for n in range(x,y+1) for o_,w in fix.get(n,[])]
    if note or fx:
        o.append('    <div class="notes">')
        if note:o+=['      <div class="note-heading">注</div>']+[f'      <p>{rich(p)}</p>' for p in note.split('//')]
        if fx:
            if note:o.append('      <hr class="separator">')
            o.append('      <div class="note-heading">校訂注</div>')
            lab=('欠落のある箇所を仮に補い、誤記を訂正：' if '仮に' in note else
                 '電子テキストの誤記を訂正（一部は推定）：' if '訂正は訳者の推定' in note or '訂正は推定' in note else '電子テキストの誤記を訂正：')
            o.append('      <p>'+lab+'；'.join((f'{n}：' if y>x else '')+f'<span class="iast">{o_.strip()}</span> → <span class="iast">{w.strip()}</span>' for n,o_,w in fx)+'。</p>')
        o.append('    </div>')
    o.append('  </article>')
    return '\n'.join(o)
def fname(b,p=0): return f'rajatarangini_book{b}_bilingual.html' if p==0 else f'rajatarangini_book{b}_part{p+1}_bilingual.html'
def parts(b): return SPLIT.get(b) or [(1,LAST[b])]
ALL=[(b,p,r) for b in range(1,9) for p,r in enumerate(parts(b))]
META=json.load(open(HERE+'/meta.json',encoding='utf-8'))
def label(b,p): return f'第{b}巻'+(f'（{p+1}）' if len(parts(b))>1 else '')
def page(b,p,r,items,fix,done):
    mets=collections.Counter();body=[];toc=[];pend=None
    pv=[it for it in items if it[0]=='h' or r[0]<=it[1]<=r[1]]
    # 範囲外の見出しを落とす
    res=[];hd=None
    for it in items:
        if it[0]=='h':hd=it
        elif r[0]<=it[1]<=r[1]:
            if hd:res.append(hd);hd=None
            elif not res:
                prev=[h for h in items[:items.index(it)] if h[0]=='h']
                if prev:res.append(('h',prev[-1][1]+'（続き）',prev[-1][2]))
            res.append(it)
        else:hd=None
    for i,it in enumerate(res):
        if it[0]=='h':
            f=next(x for x in res[i+1:] if x[0]=='v')
            nxt=[k for k in range(i+1,len(res)) if res[k][0]=='h'];l=[x for x in res[i+1:(nxt[0] if nxt else None)] if x[0]=='v'][-1]
            rg=f'{b}.{f[1]}–{l[2]}'
            body.append(f'  <section class="king" id="sec{b}-{f[1]}"><h2>{rich(it[1])}</h2><p>{rich(it[2])+"　" if it[2] else ""}<span class="rg">{rg}</span></p></section>')
            toc.append(f'<li><a href="#sec{b}-{f[1]}">{rich(it[1])}</a> <span class="rg">{rg}</span></li>')
        else: body.append(article(b,it,fix,mets))
    k=ALL.index((b,p,r));pr=ALL[k-1] if k else None;nx=ALL[k+1] if k+1<len(ALL) else None
    m=META[str(b)];lab=label(b,p);n=r[1]-r[0]+1
    ms='、'.join(f'<span class="iast">{x}</span> {c}' for x,c in mets.most_common())
    rng=f'全{LAST[b]}詩節' if len(parts(b))==1 else f'全{LAST[b]}詩節のうち第{r[0]}–{r[1]}詩節'
    lastp=p==len(parts(b))-1
    colo=''
    if lastp:
        colo=f'''<footer class="colophon">
  <p class="colo-sk">{both("iti rājataraṅgiṇyāṃ "+ORD[b]+"staraṅgaḥ ‖")}</p>
  <p class="colo-ja">{m.get("colophon_ja","以上、『ラージャタランギニー』第"+KAN[b]+"巻（第"+KAN[b]+"の波） 終")}</p>
</footer>
'''
    kosher='pañcama' 
    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
<link rel="stylesheet" href="iast-fonts.css">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>ラージャタランギニー {lab} 対訳</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Gentium+Book+Plus:ital,wght@0,400;0,700;1,400&amp;family=Noto+Sans+JP:wght@400;500;700&amp;family=Noto+Serif+Devanagari:wght@400;600&amp;display=swap">
<link rel="stylesheet" href="raghuvamsa.css">
<link rel="stylesheet" href="rajatarangini.css">
<script>(function(){{try{{var d=document.documentElement,q=new URLSearchParams(location.search).get('script'),s=q||localStorage.getItem('rv-script');if(s==='iast')d.setAttribute('data-script','iast');if(localStorage.getItem('rv-notes')==='hide')d.setAttribute('data-notes','hide')}}catch(e){{}}}})();</script>
<script src="raghuvamsa.js" defer></script>
</head>
<body>
<div class="toolbar">
  <div class="toolbar-inner">
    <a class="tb-home" href="rajatarangini_index.html">目次</a>
    <span class="tb-title">{lab}</span>
    <div class="seg" role="group" aria-label="サンスクリットの表記">
      <span class="seg-label">表記</span>
      <button type="button" data-script-btn="dev" lang="sa-Deva">देवनागरी</button>
      <button type="button" data-script-btn="iast" lang="sa-Latn">IAST</button>
    </div>
    <div class="seg" role="group" aria-label="注釈の表示">
      <span class="seg-label">注</span>
      <button type="button" data-notes-btn="show">表示</button>
      <button type="button" data-notes-btn="hide">隠す</button>
    </div>
  </div>
</div>

<header class="page-head">
  <p class="eyebrow">カルハナ作『ラージャタランギニー』（諸王の河）</p>
  <h1>{both("rājataraṅgiṇī").replace("rājataraṅgiṇī","Rājataraṅgiṇī")} <span class="h1-sarga">{lab}</span></h1>
  <p class="meta">サンスクリット原文・和訳対照 ｜ {rng} ｜ {rich(m["title"])}<br>底本：<span class="iast">M. A. Stein</span> 校訂本（1892） ｜ 参照：<span class="iast">Stein</span> 英訳（1900）</p>
</header>

<details class="legend">
  <summary>凡例</summary>
  <ul>
    <li>各詩節は、左（スマートフォンでは上）にサンスクリット原文、右（下）に和訳を示します。原文は詩脚（<span class="iast">pāda</span>）ごとに改行しています。</li>
    <li>画面上部の「表記」ボタンで、原文の文字をデーヴァナーガリーとローマ字転写（IAST）とに切り替えられます。選択はブラウザに記憶されます。</li>
    <li>原文は <span class="iast">Stein</span> 校訂本に基づく電子テキストによります。底本に従い、アヴァグラハ（ऽ）は補っていません（例：<span class="iast">kopi</span> = <span class="iast">ko 'pi</span>）。電子テキストの誤記と見られる箇所は訂正し、「校訂注」に示しました。訂正した詩節のうち、文意にかかわるものや疑わしいもの約1,600は、刊本の紙面の画像と照合しました。残りの約600（綴りだけの訂正や、刊本の自動読み取りと一致したもの）は、紙面を一つずつは見ていません。<span class="iast">Stein</span> が英訳（1900年）の注で刊本の本文を改めている箇所では、その読みを採ったものがあります。訂正していない詩節は照合していません。刊本でも欠けている箇所や、刊本の読みでは文意の通らない箇所には、推定で補い改めたものがあり、注に記しました。引用の際は刊本をご確認ください。</li>
    <li>詩節番号の横の韻律名は、音節の長短からプログラムで判定したものです。{"このページの韻律：" + ms + "。" if ms else ""}</li>
    <li>注には、主に <span class="iast">Stein</span> の英訳と注による地名・人物の同定、語の二重の意味（掛詞）などを記します。「注」ボタンで注釈欄を隠せます。</li>
    <li>訳文中の〔　〕は訳者による補い、（　）は語の説明または原語です。</li>
  </ul>
</details>

<details class="legend toc-kings"{" open" if len(toc)<40 else ""}>
  <summary>このページの内容</summary>
  <ul>
    {chr(10).join(toc)}
  </ul>
</details>

<main>
{chr(10).join(body)}
</main>

{colo}
<nav class="pager" aria-label="巻の移動">
  {f'<a href="{fname(*pr[:2])}">← {label(*pr[:2])}</a>' if pr else '<span></span>'}
  <a href="rajatarangini_index.html">目次</a>
  {f'<a href="{fname(*nx[:2])}">{label(*nx[:2])} →</a>' if nx else '<span></span>'}
</nav>
</body>
</html>
'''
def main():
    for b in range(1,9):
        items,fix=load(b)
        cov=[n for it in items if it[0]=='v' for n in range(it[1],it[2]+1)]
        if not cov: print(b,'未訳');continue
        assert len(cov)==len(set(cov)),(b,'重複',[n for n,c in collections.Counter(cov).items() if c>1])
        assert cov==sorted(cov),(b,'順序',[(x,y) for x,y in zip(cov,cov[1:]) if y<x])
        miss=sorted(set(range(1,LAST[b]+1))-set(cov))
        print(b,len(cov),'/',LAST[b],'欠' if miss else '完',miss[:20])
        for p,r in enumerate(parts(b)):
            if not any(r[0]<=n<=r[1] for n in cov):continue
            open(f'{ROOT}/{fname(b,p)}','w',encoding='utf-8').write(page(b,p,r,items,fix,not miss))
if __name__=='__main__':
    main()
    for x in BAD: print('訂正が一致しない',*x)
