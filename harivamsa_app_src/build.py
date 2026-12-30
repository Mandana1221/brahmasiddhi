#!/usr/bin/env python3
"""付録第一（Appendix I）の対訳ページと目次を作る。 python3 harivamsa_app_src/build.py"""
import re,os,gzip,html,json,collections
H=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(H);S=ROOT+'/harivamsa_src'
rd=lambda f:open(f,encoding='utf-8').read()
e=html.escape
G=json.loads(rd(H+'/groups.json'));T=json.loads(rd(H+'/titles.json'));PJ={int(k):v for k,v in json.loads(rd(S+'/parts.json')).items()}
SK=collections.OrderedDict()   # 篇 → 部分 → 詩節 → [話者,行…]
for l in gzip.open(H+'/sanskrit.tsv.gz','rt',encoding='utf-8'):
    a,b,n,sp,t=l.rstrip('\n').split('\t');SK.setdefault(a,collections.OrderedDict()).setdefault(int(b),collections.OrderedDict()).setdefault(n,[sp]).append(t)
assert [x for g in G for x in g]==sorted(SK,key=lambda a:(int(re.match(r'\d+',a)[0]),a))
INDEX='harivamsa_app_complete_bilingual.html';fn=lambda i:f'harivamsa_app_{i+1}_bilingual.html'
JA={}
for a in SK:
    for b in SK[a]:
        p=f'{H}/ja/{a}_{b}.txt'
        if not os.path.exists(p): continue
        L=[l for l in rd(p).split('\n') if l];k,su=L[0][2:].split('|',1);assert k==f'{a}_{b}',p
        v={}
        for l in L[1:]:
            n,t=l.split('|',1);assert n not in v and t,(p,n);v[n]=t
        x,z=set(SK[a][b]),set(v);assert x==z,(p,'訳がない',sorted(x-z),'余分',sorted(z-x))
        JA[a,b]=(su,v)
def mainlink(a):
    pos=T[a][1];c=int(pos.split('.')[0]);v=pos.split('.')[1] if '.' in pos else ''
    for B,m in PJ.items():
        for k,(x,y) in enumerate(m[6]):
            if x<=c<=y:
                f=f'harivamsa_b{B}_bilingual.html' if len(m[6])==1 else f'harivamsa_b{B}_{k+1}_bilingual.html'
                vv=re.match(r'\d+',v)[0] if v else ''
                if v: assert f'id="v{c}-{vv}"' in rd(f'{ROOT}/{f}'),(a,pos)
                return f'<a href="{f}#{f"v{c}-{vv}" if v else f"s{c}"}">第{c}章{f"{vv}節" if v else ""}</a>{T[a][2].removeprefix("章")}'
done=lambda a:all((a,b) in JA for b in SK[a])
def verse(a,n,sk,t):
    m=re.match(r'〔([^〕]*言った。)〕',t);sp=''
    if m: sp=f'<span class="spk">〔{e(m[1])}〕</span>';t=t[m.end():]
    s=''.join(f'<span class="p">{e(x)}</span>' for x in sk[1:])
    return f'<div class="v" id="v{a}-{n}"><a class="vn" href="#v{a}-{n}">{a}.{n}</a><div class="sk" lang="sa-Latn">{s}</div><p class="ja">{sp}{e(t,False)}</p></div>'
FONT=re.search(r"FONT='''(.*?)'''",rd(S+'/build.py'),re.S)[1]
have=[i for i,g in enumerate(G) if any((a,b) in JA for a in g for b in SK[a])]
rng=lambda g:f'第{g[0]}〜{g[-1]}篇' if len(g)>1 else f'第{g[0]}篇'
nm=lambda a,b:f'第{a}篇'+(f'（{b}）' if len(SK[a])>1 else '')
def page(i):
    g=G[i];ch=[(a,b) for a in g for b in SK[a] if (a,b) in JA];allc=sum(len(SK[a]) for a in g)
    nv=sum(len(SK[a][b]) for a,b in ch)
    st=f'<span><b>{len({a for a,_ in ch})}</b>篇</span><span><b>{nv:,}</b>詩節</span><span>サンスクリット原文 ＋ 日本語訳</span>'
    if len(ch)<allc: st+=f'<span>翻訳中：{nm(*ch[-1])}まで</span>'
    toc='\n'.join(f'<li><a href="#s{a}_{b}"><span class="n">{a}{f"-{b}" if len(SK[a])>1 else ""}</span><span class="t"><b>{T[a][0]}</b>　{e(JA[a,b][0])}</span></a></li>' for a,b in ch)
    body='\n'.join(f'<section class="sarga" id="s{a}_{b}"><header class="sh"><div class="sh-num">{a}</div><div><h2>{nm(a,b)} {T[a][0]}<span class="skt">Appendix I, No. {a}</span></h2><p class="sum">{e(JA[a,b][0])}</p><p class="meta">{len(SK[a][b])}詩節 ・ 本編の{mainlink(a)}に入る異文 ・ <a href="#top">ページのはじめへ</a></p></div></header><div class="verses">\n'+'\n'.join(verse(a,n,SK[a][b][n],JA[a,b][1][n]) for n in SK[a][b])+'\n</div></section>' for a,b in ch)
    k=have.index(i);nav=''
    if k: nav+=f'<a class="pill" href="{fn(have[k-1])}">← {rng(G[have[k-1]])}</a>'
    nav+=f'<a class="pill" href="{INDEX}">付録の一覧</a><a class="pill" href="harivamsa_complete_bilingual.html">ハリヴァンシャ本編（全三巻）</a><a class="pill" href="harivamsa_guide.html">読みやすい要約ガイド</a>'
    if k+1<len(have): nav+=f'<a class="pill" href="{fn(have[k+1])}">{rng(G[have[k+1]])} →</a>'
    return f'''<!DOCTYPE html>
<html lang="ja" data-view="bi" data-script="iast">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ハリヴァンシャ 付録 {rng(g)} — 梵和対訳</title>
<meta name="description" content="ハリヴァンシャ校訂本の付録（Appendix I）{rng(g)}のサンスクリット原文と日本語訳。">
{FONT}
<style>{rd(S+'/page.css')}</style>
</head>

<body>
<header class="mast" id="top"><div class="mast-in">
<div class="crumb"><a href="index.html">原典研究の書庫</a> ／ <a href="harivamsa_complete_bilingual.html">ハリヴァンシャ 梵和対訳</a> ／ <a href="{INDEX}">付録</a></div>
<h1>ハリヴァンシャ　付録<small>{rng(g)}</small></h1>
<div class="skt">Harivaṃśa · Appendix I</div>
<p class="intro">校訂本が本文に採らず、付録にまとめた長い異文です。多くの写本では本編の中に入っています。</p>
<div class="stats">{st}</div>
</div></header>
<div class="bar" role="toolbar" aria-label="表示の設定"><div class="bar-in">
<span class="ttl">付録 {rng(g)}</span>
<span class="grp"><span class="lbl">表示</span><span class="seg"><button type="button" data-set-view="bi" aria-pressed="true">対訳</button><button type="button" data-set-view="ja" aria-pressed="false">和訳のみ</button></span></span>
<span class="grp only-bi"><span class="lbl">原文</span><span class="seg"><button type="button" data-set-script="iast" aria-pressed="true">IAST</button><button type="button" class="dv" data-set-script="deva" aria-pressed="false">देवनागरी</button></span></span>
<select class="jump" id="jump" aria-label="篇へ移動"><option value="">篇へ移動…</option><option value="top">ページのはじめ</option>{"".join(f'<option value="s{a}_{b}">{nm(a,b)}</option>' for a,b in ch)}</select>
<button type="button" class="iconbtn" id="theme" aria-label="明暗の切り替え" title="明暗の切り替え">◐</button>
</div></div>
<main class="wrap">
<details class="toc"><summary>篇の一覧と内容</summary><ol>
{toc}
</ol></details>
{body}
</main>
<footer class="foot"><div class="navrow">{nav}</div>
底本：プネー校訂本（P. L. Vaidya 校訂、Bhandarkar Oriental Research Institute）付録第一（Appendix I）の電子テキスト（Peter Schreiner、Horst Brinkhaus ほか入力、GRETIL 所収、CC BY-NC-SA 4.0）。付録の本文だけを掲げ、その中にさらに入る異本の挿入句は省きました。番号は「篇.はじめの行」で、校訂本の行番号によります。長い篇は奥書のところで（1）（2）…と分けました。話者は、原文に表示のあるものはそれに従い、ないものは文脈から補いました。原文はIASTで掲げ、「देवनागरी」ボタンでデーヴァナーガリー表記に切り替えられます（IASTからの自動変換）。訳文の〔　〕は訳者の補い、（　）は説明です。</footer>
<script>{rd(S+'/page.js')}</script>
</body>
</html>
'''
def index():
    ts=len(SK);nv={a:sum(len(x) for x in SK[a].values()) for a in SK};tv=sum(nv.values())
    ds=[a for a in SK if done(a)];dv=sum(len(SK[a][b]) for a,b in JA);li=[]
    for i,g in enumerate(G):
        for a in g:
            bs=[b for b in SK[a] if (a,b) in JA]
            if bs:
                name=f'<a href="{fn(i)}#s{a}_{bs[0]}">{T[a][0]}</a>';sk=f'<div class="parts">{e(JA[a,bs[0]][0]) if len(SK[a])==1 else e(T[a][3]) if len(T[a])>3 else e(JA[a,bs[0]][0])}</div><div class="parts">本編の{mainlink(a)}</div>'
                st='全訳' if done(a) else f'（{bs[-1]}）まで'
            else: name='（翻訳中）';sk='';st=''
            li.append(f'''    <li class="kanda-item{'' if bs else ' todo'}">
      <span class="kanda-num">{a}</span>
      <div class="kanda-info"><div class="kanda-name-ja">{name}</div>{sk}</div>
      <div class="kanda-meta">{nv[a]:,}節{f"<b>{st}</b>" if st else ""}</div>
    </li>''')
    P='style="display:inline-block;padding:.4rem 1rem;border:1px solid var(--accent);border-radius:999px;text-decoration:none;color:var(--accent)"'
    prog='' if len(ds)==ts else f'<br>現在、{len(ds)}篇・{dv:,}詩節まで訳し終えています。題名にリンクのある篇からお読みいただけます。'
    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
<link rel="stylesheet" href="iast-fonts.css">
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ハリヴァンシャ 付録 梵和対訳</title>
<style>{rd(S+'/index.css')}</style>
</head>
<body>
<div class="page">
  <header class="masthead">
    <div class="skt-title">Harivaṃśa · Appendix I</div>
    <h1>ハリヴァンシャ 付録<br>梵和対訳</h1>
    <p class="subtitle">校訂本の付録に収められた長い異文の対照テキスト</p>
    <div class="stats-row">
      <div class="stat"><span class="stat-num">{tv:,}</span><span class="stat-label">詩節</span></div>
      <div class="stat"><span class="stat-num">{ts}</span><span class="stat-label">篇</span></div>
    </div>
  </header>

  <p class="intro">
    『ハリヴァンシャ』の多くの写本には、校訂本の本文にない長い物語や讃歌が入っています。校訂本はそれらを付録第一（Appendix I）にまとめました。ここではその付録を、本編と同じ形で原文と日本語訳を並べて収録します。各篇に、本編のどこに入るかを示しました。{prog}
  </p>

  <p class="intro" style="display:flex;flex-wrap:wrap;gap:.6rem;margin-top:-1rem">
    <a href="harivamsa_complete_bilingual.html" {P}>ハリヴァンシャ 梵和対訳（本編）</a>
    <a href="harivamsa_guide.html" {P}>読みやすい要約ガイド</a>
    <a href="harivamsa_kadan.html" {P}>巻ごとの目次・詳しい科段</a>
  </p>

  <ol class="kanda-list">
{chr(10).join(li)}
  </ol>

  <footer class="colophon">
    底本：Bhandarkar Oriental Research Institute 校訂本（P. L. Vaidya 校訂）付録第一の電子テキスト（GRETIL 所収、CC BY-NC-SA 4.0）
  </footer>
</div>
</body>
</html>
'''
for i in have: open(f'{ROOT}/{fn(i)}','w',encoding='utf-8').write(page(i))
open(f'{ROOT}/{INDEX}','w',encoding='utf-8').write(index())
json.dump({'secs':[a for a in SK if done(a)],'nv':sum(len(SK[a][b]) for a,b in JA),'tv':sum(len(x) for a in SK for x in SK[a].values())},open(H+'/status.json','w'))
print(sum(map(done,SK)),'/',len(SK),'篇',sum(len(SK[a][b]) for a,b in JA),'詩節')
