"""Regenerate nbh_seidoku_index.html and patch nbh_index.html with 精読 links."""
import json, re, os, html as H
GH='/home/user/gh'
man=json.load(open(os.path.join(os.path.dirname(__file__),'manifest.json')))
items=sorted(man.items(), key=lambda kv:int(kv[0]))
# ---- patch nbh_index.html
p=os.path.join(GH,'nbh_index.html'); t=open(p,encoding='utf-8').read()
t=re.sub(r' <a class="sd-link"[^>]*>精読</a>','',t)
t=re.sub(r'<!--SD-BANNER-->.*?<!--/SD-BANNER-->','',t,flags=re.S)
t=re.sub(r'/\*SD-CSS\*/.*?/\*/SD-CSS\*/','',t,flags=re.S)
t=t.replace('</style>','/*SD-CSS*/ .sd-link{display:inline-block;font-size:.75rem;border:1px solid var(--accent-soft);color:var(--accent);border-radius:10px;padding:0 .5rem;margin-left:.4rem;text-decoration:none;line-height:1.6}.sd-link:hover{background:var(--point-bg)}.sd-banner{background:var(--point-bg);border-left:4px solid var(--accent-soft);padding:.7rem 1rem;margin:1rem 0;border-radius:4px} /*/SD-CSS*/</style>',1)
banner=('<!--SD-BANNER--><div class="sd-banner"><b>精読・解説シリーズ</b>：本文を図・表・論理記号で読み解き、西洋哲学などとの比較を添えた解説を順次公開しています。'
        f'→ <a href="nbh_seidoku_index.html">精読・解説 目次</a>（現在 第{items[-1][0]}回まで）。各節の <span class="sd-link">精読</span> から該当回へ進めます。</div><!--/SD-BANNER-->')
t=t.replace('<h2 class="chapter">目次</h2>',banner+'<h2 class="chapter">目次</h2>',1)
for no,m in items:
    for nid in m['covered']:
        pat=re.compile(r'(<li><a href="'+re.escape(m['page'])+'#'+nid+r'">.*?)(</li>)',re.S)
        t,k=pat.subn(lambda mo: mo.group(1)+f' <a class="sd-link" href="{m["file"]}">精読</a>'+mo.group(2),t,count=1)
open(p,'w',encoding='utf-8').write(t)
# ---- series index
rows=''.join(f'<li><a href="{m["file"]}"><span class="n">第{int(no)}回</span>{H.escape(m["title"])}</a><span class="rng">{H.escape(m.get("sub",""))}</span></li>' for no,m in items)
page=f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>ニヤーヤ・バーシュヤ精読・解説 目次</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,600;1,400;1,600&family=Noto+Serif+Devanagari:wght@400;600&family=Shippori+Mincho:wght@400;600&display=swap">
<link rel="stylesheet" href="nbh_seidoku.css">
<style>ol.series{{list-style:none;margin:1rem 0}}ol.series li{{border-bottom:1px solid var(--rule-light);padding:.6rem 0}}ol.series .n{{display:inline-block;min-width:4.5em;color:var(--accent);font-weight:600}}ol.series .rng{{display:block;font-size:.85rem;color:var(--muted);margin-left:4.5em}}</style>
</head><body><div class="wrap">
<header><div class="dev">न्यायभाष्यम्</div><h1>ニヤーヤ・バーシュヤ精読・解説　目次</h1>
<div class="en">A close reading of Vātsyāyana’s Nyāyabhāṣya</div>
<div class="sub">図・表・論理記号で議論の構造を明らかにし、西洋哲学や他の思想との比較を添える</div></header>
<nav class="top"><a href="nbh_index.html">← 全訳 目次</a><span></span></nav>
<div class="point"><b class="t">このシリーズについて</b><p>ヴァーツヤーヤナ『ニヤーヤ・バーシュヤ』を冒頭から順に読む解説です。各回は、原文（デーヴァナーガリー・ローマ字転写・和訳）を節ごとに引き、議論の構造を図・表・論理記号で示し、最後に西洋哲学やインドの他学派の平行する議論と比較します。本文と和訳は<a href="nbh_index.html">全訳</a>によります。</p></div>
<ol class="series">{rows}</ol>
<footer>順次公開中。</footer>
</div></body></html>'''
open(os.path.join(GH,'nbh_seidoku_index.html'),'w',encoding='utf-8').write(page)
print('ok',len(items))
