#!/usr/bin/env python3
"""rajatarangini_index.html（目次）を作る。スタイルは raghuvamsa_index.html から取る。"""
import re
from build import ROOT,ALL,KAN,LAST,META,parts,fname,load,rich
css=re.search(r'<style>.*?</style>',open(ROOT+'/raghuvamsa_index.html',encoding='utf-8').read(),re.S)[0]
css=css.replace('</style>','  .chapter-card .parts { margin: .6rem 0 0; padding-left: 1.2rem; font-size: .86rem; }\n  .chapter-card .parts a { color: var(--link); }\n</style>')
SYN={
1:'詩人の務めと、よりどころにした史書を述べる序に始まる。ゴーナンダ一世から、アショーカ、ジャラウカ、クシャーナ朝のカニシュカらを経て、残虐なミヒラクラ、そして国を追われる盲目のユディシュティラまで、伝説の時代の王たちを語る。',
2:'ゴーナンダ家の外から迎えられた六人の王。飢饉から民を救うトゥンジーナと王妃ヴァークプシュター、杭にかけられて死に、よみがえって王となる大臣サンディマティの物語。',
3:'殺生を禁じて世界を征したメーガヴァーハナ、ヴィクラマーディティヤに仕えて王位を授かる詩人マートリグプタ、都プラヴァラプラ（現シュリーナガル）を建てたプラヴァラセーナ二世、女神を妃としたラナーディティヤ。',
4:'カールコータ朝。正義の王チャンドラーピーダ、四方を征服しマールターンダ寺院を建てたラリターディティヤ、学芸を保護しながら晩年に暴君となるジャヤーピーダ。',
5:'アヴァンティヴァルマンの善政とスッヤの治水に始まり、シャンカラヴァルマンの重税、タントリンの兵士たちによる王の売り買い、大飢饉、狂王ウンマッターヴァンティへと、国が乱れてゆく。',
6:'バラモンの会議に選ばれたヤシャスカラの裁き、簒奪者パルヴァグプタ、そして、孫たちを次々に除いて自ら王位に就き、半世紀近く国を動かした女王ディッダー。',
7:'第一ローハラ朝。トゥンガのシャーヒ救援、アナンタと息子カラシャの争い、王妃スーリヤマティーの殉死。華やかな才をもちながら、神像の略奪と圧政に至ったハルシャの栄華と、孤独な最期。',
8:'第二ローハラ朝。著者カルハナの同時代史で、全体の四割以上を占める。ウッチャラの暗殺、スッサラとビクシャーチャラの争い、ジャヤシンハのもとでの反乱と和解を、細かに記す。最後に、全巻の王の一覧を置く。'}
cards=[]
for b in range(1,9):
    P=parts(b);hs=[]
    ps=''
    if len(P)>1:
        items,_=load(b);rows=[]
        for p,(x,y) in enumerate(P):
            t=[];cur=None
            for i,it in enumerate(items):
                if it[0]=='h' and x<=items[i+1][1]<=y:t.append(it[1])
            rows.append(f'      <li><a href="{fname(b,p)}">（{p+1}）第{x}–{y}詩節</a>：{"、".join(rich(z) for z in t)}</li>')
        ps='\n    <ul class="parts">\n'+'\n'.join(rows)+'\n    </ul>'
    cards.append(f'''  <div class="chapter-card">
    <div class="chapter-header">
      <span class="chapter-num">第{b}巻</span>
      <span class="verse-count">全{LAST[b]}詩節</span>
    </div>
    <h3><a href="{fname(b)}">{META[str(b)]["title"]}</a></h3>
    <div class="synopsis">{SYN[b]}</div>{ps}
  </div>''')
h=f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ラージャタランギニー 全訳（梵和対訳）</title>
<link rel="stylesheet" href="iast-fonts.css">
{css}
</head>
<body>
<header>
  <div class="devanagari-title" lang="sa-Deva">राजतरङ्गिणी</div>
  <h1><span class="iast">Rājataraṅgiṇī</span> 全訳 ― サンスクリット原文と日本語訳</h1>
  <div class="subtitle">カルハナ作『ラージャタランギニー』（諸王の河）<br>全8巻・{sum(LAST):,}詩節</div>
</header>

<div class="intro">
  <h2>この対訳について</h2>
  <p>『ラージャタランギニー』は、カシミールの詩人カルハナ（<span class="iast">Kalhaṇa</span>）が西暦1148～50年ごろに著した、サンスクリット詩による王の年代記です。伝説の時代から著者の生きた時代までの王たちを、八つの「波」（<span class="iast">taraṅga</span>、巻）に分けて歌います。</p>
  <ul>
    <li>原文は、スタイン（<span class="iast">M. A. Stein</span>）校訂本（1892年）に基づく電子テキストによります。</li>
    <li>和訳は原文から起こし、スタインの英訳（1900年）を参照しました。地名・人名の同定と年代は、主に英訳の注によります。</li>
    <li>電子テキストの誤記と見られる箇所は訂正し、「校訂注」に示しました。訂正した詩節のうち約1,600は、刊本の紙面の画像と照合しました。スタインが英訳の注で後から改めた読みを採った箇所もあります。刊本でも欠けている箇所などには、推定で補ったものがあります。</li>
    <li>スタインが訳していない詩節や、文意の難しい詩節の訳は試みのものです。引用の際は、刊本と英訳をご確認ください。</li>
  </ul>
</div>

<div class="toc">
  <h2>目次 ― 全8巻</h2>
{chr(10).join(cards)}
</div>

<footer><a href="index.html#history" style="color:var(--link)">トップページへ戻る</a></footer>
</body>
</html>
'''
open(ROOT+'/rajatarangini_index.html','w',encoding='utf-8').write(h)
