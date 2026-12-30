#!/usr/bin/env python3
"""読みもの3ページ（1時間でわかる／要約ガイド／目次と内容梗概）を作る。 python3 harivamsa_src/yomimono.py
本文は yomimono/1hour.html と guide.html、梗概は ja/章.txt の1行目（章の要旨）。体裁はラーマーヤナの同じ3ページと共通。
本文中の [[章|文字]] は章への、[[章-詩節|文字]] は詩節へのリンクになる（ない番号はエラー）。"""
from build import *
Y=H+'/yomimono/';rf=lambda f:open(Y+f,encoding='utf-8').read()
PG={c:fn(b,p) for b in PARTS for p,(x,y) in enumerate(PARTS[b]) for c in range(x,y+1)}
def link(m):
    c,n,t=int(m[1]),m[2],m[3]
    if n: assert int(n) in SK[c] or n in SK[c],m[0]
    return f'<a href="{PG[c]}#'+(f'v{c}-{n}' if n else f's{c}')+f'">{t}</a>'
links=lambda s:re.sub(r'\[\[(\d+)(?:-(\d+))?\|([^\]]+)\]\]',link,s)
KN='〇一二三'
def shell(k,title,desc,h1,sub,skt,intro,extra,cls,main,pills,note):
    pl=''.join(f'<a class="pill" href="{u}">{t}</a>' for u,t in pills)
    s=f'''<!DOCTYPE html>
<html lang="ja" data-view="bi" data-script="iast">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
{FONT}
<style>
{rf(k+'.css')}</style>
</head>

<body>
<header class="mast" id="top"><div class="mast-in">
<div class="crumb"><a href="index.html">原典研究の書庫</a> ／ <a href="{INDEX}">ハリヴァンシャ 梵和対訳</a></div>
<h1>{h1}<small>{sub}</small></h1><div class="skt">{skt}</div>
<p class="intro">{intro}</p>
{extra}</div></header><main class="{cls}">
{main}
</main><footer class="foot"><div class="navrow">{pl}</div>{note}</footer>
<script>(function(){{var R=document.documentElement;try{{var t=localStorage.getItem('rmy-theme');if(t)R.setAttribute('data-theme',t)}}catch(e){{}}}})();</script>
</body>
</html>
'''
    s=links(s);assert '[[' not in s and '@@' not in s
    open(f'{ROOT}/harivamsa_{k}.html','w',encoding='utf-8').write(s)
TOT=sum(NV.values());assert (sum(NCH.values()),TOT,[NCH[b] for b in NCH],[NV[b] for b in NV])==(118,6073,[45,68,5],[2443,3425,205])
STATS=f'<div class="stats"><span><b>3</b>巻</span><span><b>118</b>章</span><span><b>{TOT:,}</b>詩節</span></div>\n'
P1=('harivamsa_1hour.html','1時間でわかるハリヴァンシャ');P2=('harivamsa_guide.html','読みやすい要約ガイド');P3=('harivamsa_synopsis.html','目次と内容梗概')
P4=('harivamsa_kadan.html','詳しい科段');P5=(INDEX,'全三巻の対訳');P6=('index.html','原典研究の書庫')
# ---- 目次と内容梗概
o=['<nav class="kanda-nav" aria-label="巻">']+[f'<a class="pill" href="#k{b}">第{b}巻 {META[b][0]}</a>' for b in META]+['</nav>']
for b in META:
    ja,yo,skt,x,y,d=META[b][:6];ps=PARTS[b]
    rd_='<a href="%s">この巻の対訳を読む →</a>'%fn(b,0) if len(ps)==1 else ''.join(f'<a href="{fn(b,p)}">第{q[0]}〜{q[1]}章の対訳を読む →</a>' for p,q in enumerate(ps))
    o.append(f'<section class="kanda" id="k{b}"><div class="kh"><div class="no">第{KN[b]}巻</div><h2>{ja}　<span style="font-size:.7em;font-weight:600;color:var(--text-2)">{yo}</span></h2><div class="skt">{skt}</div><p>{d}</p><div class="meta"><span>{NCH[b]}章・{NV[b]:,}詩節</span>{rd_}</div></div><ol class="sl">')
    o+=[f'<li><span class="n"><a href="{PG[c]}#s{c}">{c}</a></span><span>{e(JA[b][c][0])}</span></li>' for c in CH[b]]
    o.append('</ol><a class="top" href="#top">▲ ページの先頭へ</a></section>')
W='style="color:#cfe0cc"'
shell('synopsis','ハリヴァンシャ 目次と内容梗概','ハリヴァンシャ全3巻118章の目次と、章ごとの内容梗概。','ハリヴァンシャ','目次と内容梗概','Harivaṃśa · adhyāyānukramaṇī',
 f'全三巻・118章のそれぞれについて、何が語られるかを短くまとめました。章番号を押すと、その章の対訳（原文と日本語訳）に移ります。物語の流れを先に知りたい方は「<a href="{P2[0]}" {W}>読みやすい要約ガイド</a>」を、章の中の区切りまで見たい方は「<a href="{P4[0]}" {W}>詳しい科段</a>」をどうぞ。',
 STATS,'wrap','\n'.join(o),[P5,P2,P1,P4,P6],'章ごとの梗概は、各章の本文（日本語訳）にもとづいて作成しました。章の番号は、プーナ批判校訂版の全巻通し番号です。')
# ---- 要約ガイド
shell('guide','ハリヴァンシャ 読みやすい要約ガイド','ハリヴァンシャ全3巻のあらすじを、人物表と図を交えてたどる要約ガイド。','ハリヴァンシャ','読みやすい要約ガイド','Harivaṃśa · kathāsāra',
 '世界の始まりと王たちの系譜、牛飼いの村で育つ少年クリシュナ、暴君カンサとの対決、海辺の都の英雄譚、そして末の世の予言——『マハーバーラタ』の補遺とされる全三巻を、人物表や図を交えて順にたどります。各巻から原文と日本語訳の対訳へ進むことができます。',
 STATS+'<div class="navrow" style="margin-top:1.2rem">'+''.join(f'<a class="pill" href="#k{b}">第{b}巻</a>' for b in META)+'</div>\n','wrap read',rf('guide.html'),[P5,P3,P1,P4,P6],
 '底本：P. L. Vaidya 校訂、プーナ批判校訂版。あらすじは、本サイトの日本語訳の本文にもとづいています。')
# ---- 1時間でわかる：音節表と関係図
SY=['na jā tu kā maḥ kā mā nām','u pa bho ge na śām ya ti','ha vi ṣā kṛṣ ṇa vart me va','bhū ya e vā bhi var dha te']
assert ''.join(SY).replace(' ','')==re.sub(r'\s','',''.join(re.sub(r'\W','',x) for x in SK[22][37 if 37 in SK[22] else '37']))
V='aāiīuūṛṝeo'
def heavy(a,nx): return bool(re.search('[āīūṝeo]',a)) or not a[-1] in V or bool(re.match('[^%s]{2}'%V,nx) and not re.match('[kgcjṭḍtdpb]h[%s]'%V,nx))
g=['<div class="sl"><div class="hd"></div>'+''.join(f'<div class="hd">{i}</div>' for i in range(1,9))]
for i,l in enumerate(SY):
    l=l.split();assert len(l)==8
    if i%2: assert [heavy(l[j],l[j+1]) for j in(4,5,6)]==[False,True,False],l
    g.append(f'<div class="h">第{i+1}パーダ</div>'+''.join(f'<div class="{"k" if i%2 and j in(4,5,6) else ""}">{x}</div>' for j,x in enumerate(l)))
METER=''.join(g)+'</div>'
def nd(x,y,t,w=104,c=''): return f'<g class="nd {c}"><rect x="{x-w/2}" y="{y-17}" width="{w}" height="34" rx="7"/><text x="{x}" y="{y}">{t}</text></g>'
def rg(x,y,w,h,t): return f'<rect class="rg" x="{x}" y="{y}" width="{w}" height="{h}" rx="12"/><text class="rgt" x="{x+14}" y="{y+24}">{t}</text>'
def pa(c,d): return f'<path class="{c}" d="{d}"/>'
def el(x,y,t,c='',a=''): return f'<text class="el {c}" x="{x}" y="{y}"{f" text-anchor={chr(34)}{a}{chr(34)}" if a else ""}>{t}</text>'
SVG='<svg class="rel" viewBox="0 0 900 510" role="img" aria-labelledby="relt"><title id="relt">主要人物の関係図</title>'+''.join([
 rg(14,14,576,232,'ヤドゥの一族（マトゥラー）'),rg(604,14,282,232,'牛飼いの村'),rg(14,292,190,204,'外の敵'),rg(216,292,190,204,'妃と子孫'),rg(460,292,426,204,'ショーニタプラ'),
 pa('fam','M142 72 H178 M282 72 H318 M160 72 V173 M300 72 V173 M510 89 V173'),pa('fam','M727 72 H763 M745 72 V173'),
 pa('fam','M300 367 V396 M300 430 V445'),pa('fam','M740 367 V405 H620 V445 M672 462 H724'),
 pa('foe','M352 190 H458'),el(405,182,'討伐（76章）','f','middle'),
 pa('ally','M320 207 V228 H745 V207'),el(476,222,'誕生の夜に取り替え','a'),
 pa('ally','M300 207 V333'),el(308,274,'結婚（87・88章）','a'),
 pa('foe','M262 207 L125 333'),el(172,268,'十八度の戦い（82章）','f','end'),
 pa('foe','M274 207 L161 432'),el(28,396,'討伐（91章）','f'),
 pa('foe','M345 207 L730 333'),el(632,284,'千の腕を断つ（112章）','f'),
 pa('ally','M612 350 H708'),el(660,342,'守護','a','middle'),
 pa('ally','M352 459 H568'),pa('ally','M352 465 H568'),el(434,452,'恋と結婚','a','middle'),
 el(640,400,'娘'),el(697,455,'友','','middle'),
 nd(90,72,'ローヒニー'),nd(230,72,'ヴァスデーヴァ',104),nd(370,72,'デーヴァキー'),nd(510,72,'ウグラセーナ'),
 nd(160,190,'バララーマ',104,'k'),nd(300,190,'クリシュナ',104,'k'),nd(510,190,'カンサ',104,'e'),
 nd(675,72,'ナンダ'),nd(815,72,'ヤショーダー'),nd(745,190,'エーカーナンシャー',160),
 nd(109,350,'ジャラーサンダ',112,'e'),nd(109,440,'ナラカ',104,'e'),
 nd(300,350,'ルクミニー'),nd(300,413,'プラデュムナ'),nd(300,462,'アニルッダ',104,'k'),
 nd(560,350,'シヴァ神'),nd(760,350,'バーナ',104,'e'),nd(620,462,'ウシャー',104,'k'),nd(782,462,'チトラレーカー',116)])+'</svg>'
shell('1hour','1時間でわかるハリヴァンシャ','『ハリヴァンシャ』を、図と表で1時間で理解するための大学初年次向け解説。','1時間でわかるハリヴァンシャ','図と表で読む、クリシュナの家系と生涯','Harivaṃśa · an introduction in six lessons',
 '大学1年生を想定した入門解説です。6つのレッスン（合計約60分）で、作品の成り立ち、人物関係、あらすじ、主な論点、後の時代への広がりまでを図と表でたどります。','','wrap read',
 rf('1hour.html').replace('@@METER@@',METER).replace('@@SVG@@',SVG),[P2,P3,P4,P5,P6],
 '本文の引用・章番号は、プーナ批判校訂版の本文と、本サイトの日本語訳によります。成立や受容についての説明は、本文の外の、一般的な解説です。')
print('読みもの3ページ')
