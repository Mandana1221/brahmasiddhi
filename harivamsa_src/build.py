#!/usr/bin/env python3
"""対訳ページと目次を作る。 python3 build.py （リポジトリ直下に harivamsa_*.html を書き出す）"""
import re,os,gzip,html,json,collections,sys
H=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(H)
rd=lambda f:open(f'{H}/{f}',encoding='utf-8').read()
e=html.escape
META={int(k):v for k,v in json.loads(rd('parts.json')).items()}
KAN='〇一二三四五六七八九'
SK=collections.OrderedDict()   # 章 → 詩節 → 行
for l in gzip.open(H+'/sanskrit.tsv.gz','rt',encoding='utf-8'):
    c,n,t=l.rstrip('\n').split('\t');SK.setdefault(int(c),collections.OrderedDict()).setdefault(int(n),[]).append(t)
PARTS={b:[tuple(x) for x in META[b][6]] for b in META}
CH={b:[c for c in SK if META[b][3]<=c<=META[b][4]] for b in META}
NCH={b:len(CH[b]) for b in META};NV={b:sum(len(SK[c]) for c in CH[b]) for b in META}
fn=lambda b,p:f'harivamsa_b{b}_bilingual.html' if len(PARTS[b])==1 else f'harivamsa_b{b}_{p+1}_bilingual.html'
INDEX='harivamsa_complete_bilingual.html'
def load(b):
    """ja/章.txt … 1行目が「# 章|要約」、以下「詩節番号|訳文」。まだない章は飛ばす"""
    d=collections.OrderedDict()
    for c in CH[b]:
        p=f'{H}/ja/{c:03}.txt'
        if not os.path.exists(p): continue
        L=[l for l in open(p,encoding='utf-8').read().split('\n') if l];k,su=L[0][2:].split('|',1);assert int(k)==c,p
        v={}
        for l in L[1:]:
            n,t=l.split('|',1);n=int(n);assert n not in v and t,(c,n);v[n]=t
        x,z=set(SK[c]),set(v);assert x==z,(c,'訳がない',sorted(x-z),'余分',sorted(z-x))
        d[c]=(su,v)
    return d
JA={b:load(b) for b in META}
def verse(c,n,t):
    m=re.match(r'〔([^〕]*言った。)〕',t);sp=''
    if m: sp=f'<span class="spk">〔{e(m[1])}〕</span>';t=t[m.end():]
    sk=''.join(f'<span class="p">{e(x)}</span>' for x in SK[c][n])
    return f'<div class="v" id="v{c}-{n}"><a class="vn" href="#v{c}-{n}">{c}.{n}</a><div class="sk" lang="sa-Latn">{sk}</div><p class="ja">{sp}{e(t,False)}</p></div>'
FONT='''<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+JP:wght@400;600;700&family=Noto+Serif+Devanagari:wght@400;600&family=Noto+Serif:ital,wght@0,400;0,600;1,400&display=swap">
<link rel="stylesheet" href="iast-fonts.css">'''
have=[(b,p) for b in PARTS for p,(x,y) in enumerate(PARTS[b]) if any(x<=c<=y for c in JA[b])]
def lab(b,p): return f'第{b}巻 {META[b][0]}'+(f'（{p+1}）' if len(PARTS[b])>1 else '')
def page(b,p):
    x,y=PARTS[b][p];ja,rd_,skt,_,_,intro,_=META[b];ch=[c for c in JA[b] if x<=c<=y];assert ch==sorted(ch)
    nv=sum(len(SK[c]) for c in ch);multi=len(PARTS[b])>1;full=len(ch)==y-x+1
    st=f'<span><b>{len(ch)}</b>章</span><span><b>{nv:,}</b>詩節</span><span>サンスクリット原文 ＋ 日本語訳</span>'
    if not full: st+=f'<span>翻訳中：第{x}〜{y}章のうち{len(ch)}章まで</span>'
    toc='\n'.join(f'<li><a href="#s{c}"><span class="n">{c}</span><span class="t">{e(JA[b][c][0])}</span></a></li>' for c in ch)
    body='\n'.join(f'<section class="sarga" id="s{c}"><header class="sh"><div class="sh-num">{c}</div><div><h2>第{c}章<span class="skt">adhyāya {c}</span></h2><p class="sum">{e(JA[b][c][0])}</p><p class="meta">{len(SK[c])}詩節 ・ <a href="#top">巻のはじめへ</a></p></div></header><div class="verses">\n'+'\n'.join(verse(c,n,JA[b][c][1][n]) for n in SK[c])+'\n</div></section>' for c in ch)
    i=have.index((b,p));nav=''
    if i: nav+=f'<a class="pill" href="{fn(*have[i-1])}">← {lab(*have[i-1])}</a>'
    nav+=f'<a class="pill" href="{INDEX}">全三巻の一覧</a><a class="pill" href="harivamsa_b{b}_kadan.html">この巻の目次・詳しい科段</a><a class="pill" href="harivamsa_guide.html">読みやすい要約ガイド</a><a class="pill" href="harivamsa_synopsis.html">目次と内容梗概</a><a class="pill" href="mahabharata_complete_bilingual.html">マハーバーラタ 梵和対訳</a>'
    if i+1<len(have): nav+=f'<a class="pill" href="{fn(*have[i+1])}">{lab(*have[i+1])} →</a>'
    return f'''<!DOCTYPE html>
<html lang="ja" data-view="bi" data-script="iast">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ハリヴァンシャ {lab(b,p)} — 梵和対訳</title>
<meta name="description" content="ハリヴァンシャ第{b}巻（{skt}）のサンスクリット原文と日本語訳。">
{FONT}
<style>{rd('page.css')}</style>
</head>

<body>
<header class="mast" id="top"><div class="mast-in">
<div class="crumb"><a href="index.html">原典研究の書庫</a> ／ <a href="{INDEX}">ハリヴァンシャ 梵和対訳</a></div>
<h1>ハリヴァンシャ　第{KAN[b]}巻{f"（{p+1}）" if multi else ""}<small>{ja}（{rd_}）</small></h1>
<div class="skt">Harivaṃśa · {skt}</div>
<p class="intro">{intro}</p>
<div class="stats">{st}</div>
</div></header>
<div class="bar" role="toolbar" aria-label="表示の設定"><div class="bar-in">
<span class="ttl">{lab(b,p)}</span>
<span class="grp"><span class="lbl">表示</span><span class="seg"><button type="button" data-set-view="bi" aria-pressed="true">対訳</button><button type="button" data-set-view="ja" aria-pressed="false">和訳のみ</button></span></span>
<span class="grp only-bi"><span class="lbl">原文</span><span class="seg"><button type="button" data-set-script="iast" aria-pressed="true">IAST</button><button type="button" class="dv" data-set-script="deva" aria-pressed="false">देवनागरी</button></span></span>
<select class="jump" id="jump" aria-label="章へ移動"><option value="">章へ移動…</option><option value="top">巻のはじめ</option>{"".join(f'<option value="s{c}">第{c}章</option>' for c in ch)}</select>
<button type="button" class="iconbtn" id="theme" aria-label="明暗の切り替え" title="明暗の切り替え">◐</button>
</div></div>
<main class="wrap">
<details class="toc"><summary>章の一覧と内容（{"全" if full and not multi else ""}{len(ch)}章）</summary><ol>
{toc}
</ol></details>
{body}
</main>
<footer class="foot"><div class="navrow">{nav}</div>
底本：プネー校訂本（P. L. Vaidya 校訂、Bhandarkar Oriental Research Institute、1969）の電子テキスト（Peter Schreiner、Horst Brinkhaus ほか入力、GRETIL 所収、CC BY-NC-SA 4.0）。校訂本の本文だけを掲げ、異本の挿入句は省きました。章と詩節の番号は校訂本によります。電子テキストには話者の表示がないため、〔〜は言った。〕は文脈から訳者が補いました。原文はIASTで掲げ、「देवनागरी」ボタンでデーヴァナーガリー表記に切り替えられます（IASTからの自動変換）。訳文の〔　〕は訳者の補い、（　）は説明です。</footer>
<script>{rd('page.js')}</script>
</body>
</html>
'''
def index():
    tv=sum(NV.values());tc=sum(NCH.values());dc=sum(len(d) for d in JA.values());dv=sum(len(SK[c]) for b in JA for c in JA[b])
    li=[]
    for b in META:
        ja,_,skt=META[b][:3];ps=[p for q,p in have if q==b];n=len(JA[b])
        name=f'<a href="{fn(b,ps[0])}">{ja}</a>' if ps else ja
        ex=''
        if len(ps)>1: ex='<div class="parts">'+' ・ '.join(f'<a href="{fn(b,p)}">第{PARTS[b][p][0]}〜{PARTS[b][p][1]}章</a>' for p in ps)+'</div>'
        ex+=f'<div class="parts"><a href="harivamsa_b{b}_kadan.html">目次・詳しい科段</a></div>'
        st='全訳' if n==NCH[b] else f'第{max(JA[b])}章まで' if n else ''
        li.append(f'''    <li class="kanda-item{'' if ps else ' todo'}">
      <span class="kanda-num">{b}</span>
      <div class="kanda-info">
        <div class="kanda-name-ja">{name}</div>
        <div class="kanda-name-skt">{skt}</div>{ex}
      </div>
      <div class="kanda-meta">{NCH[b]}章 · {NV[b]:,}節{f"<b>{st}</b>" if st else ""}</div>
    </li>''')
    P='style="display:inline-block;padding:.4rem 1rem;border:1px solid var(--accent);border-radius:999px;text-decoration:none;color:var(--accent)"'
    prog='' if dc==tc else f'<br>現在、{dc:,}章・{dv:,}詩節まで訳し終えています。題名にリンクのある巻からお読みいただけます。'
    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
<link rel="stylesheet" href="iast-fonts.css">
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ハリヴァンシャ 梵和対訳 全篇</title>
<style>{rd('index.css')}</style>
</head>
<body>
<div class="page">
  <header class="masthead">
    <div class="skt-title">Harivaṃśa</div>
    <h1>ハリヴァンシャ<br>梵和対訳</h1>
    <p class="subtitle">サンスクリット原文（IAST）と日本語訳の全篇対照テキスト</p>
    <div class="stats-row">
      <div class="stat"><span class="stat-num">{tv:,}</span><span class="stat-label">詩節</span></div>
      <div class="stat"><span class="stat-num">{tc:,}</span><span class="stat-label">章</span></div>
      <div class="stat"><span class="stat-num">3</span><span class="stat-label">巻</span></div>
    </div>
  </header>

  <p class="intro">
    『ハリヴァンシャ』（ハリの家系）は、叙事詩『マハーバーラタ』の補遺として伝えられるサンスクリットの作品で、世界の創造と諸王の系譜、そしてクリシュナ（ハリ、ヴィシュヌ）の生涯を語ります。プネー校訂本の本文に基づき、サンスクリット原文と日本語訳を対照形式で収録します（原文はIASTとデーヴァナーガリーを切り替え可能、「和訳のみ」表示にも対応）。{prog}
  </p>

  <p class="intro" style="display:flex;flex-wrap:wrap;gap:.6rem;margin-top:-1rem">
    <a href="harivamsa_1hour.html" {P}>1時間でわかるハリヴァンシャ（入門）</a>
    <a href="harivamsa_guide.html" {P}>読みやすい要約ガイド</a>
    <a href="harivamsa_synopsis.html" {P}>目次と内容梗概（全118章）</a>
    <a href="harivamsa_kadan.html" {P}>巻ごとの目次・詳しい科段</a>
    <a href="harivamsa_app_complete_bilingual.html" {P}>付録（異文）の梵和対訳</a>
    <a href="mahabharata_complete_bilingual.html" {P}>マハーバーラタ 梵和対訳</a>
  </p>

  <ol class="kanda-list">
{chr(10).join(li)}
  </ol>

  <footer class="colophon">
    <span class="skt">śṛṇu rājan kathāṃ divyāṃ puṇyāṃ pāpapraṇāśinīm</span>
    底本：Bhandarkar Oriental Research Institute 校訂本（P. L. Vaidya 校訂、1969）の電子テキスト（GRETIL 所収、CC BY-NC-SA 4.0）
  </footer>
</div>
</body>
</html>
'''
for b,p in have: open(f'{ROOT}/{fn(b,p)}','w',encoding='utf-8').write(page(b,p))
open(f'{ROOT}/{INDEX}','w',encoding='utf-8').write(index())
for b in META:
    if JA[b]: print(f'第{b}巻 {len(JA[b])}/{NCH[b]}章')

