import json,sys,os,re
_w=None
S,C,O=sys.argv[1:4]
import zulib; zulib.B=json.load(open(S+'/blocks.json'))
from zulib import *
import zu1,zu2
Z=zu1.Z+zu2.Z
css=open(C+'/zu.css').read(); kc=open(C+'/kaidai.css').read()
scr="<script>new MutationObserver(()=>{for(const c of document.querySelectorAll('.stack td:not([data-l])')){let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}).observe(document,{childList:true,subtree:true})</script>"
os.makedirs(O+'/brahmasiddhi_sankhapani_kaidai',exist_ok=True)
part={}
def jl(h):
    m=re.match(r'((?:「[^」]+」)+)(は、|：)',h)
    if m: return m[1]
    return re.sub(r'^第四章：','',h).split('：')[0]
for n,z in enumerate(Z,1):
    for p in z['parts']: part.setdefault(str(p),[]).append([n,z['t']])
    a=lambda h,t:'<a style="color:#ffb27a" href="%s">%s</a>'%(h,t)
    L=[a('index.html','Brahmasiddhi 注 図解 目次')]
    if n>1: L.append(a('zu%02d.html'%(n-1),'← 図解%d'%(n-1)))
    if n<len(Z): L.append(a('zu%02d.html'%(n+1),'図解%d →'%(n+1)))
    L+=[a('../brahmasiddhi_sankhapani_taiyaku/part%02d.html'%z['parts'][0],'注の対訳'),a('../brahmasiddhi-sankhapani-kadan.html','注の科段'),a('../brahmasiddhi_kaidai/index.html','本文の図解'),a('../index.html','資料一覧')]
    nav='<nav class="kd-site" style="display:flex;flex-wrap:wrap;gap:4px 14px;font:13px/1.6 \'Noto Sans\',\'Noto Sans JP\',sans-serif;padding:8px max(5vw,16px);background:#1b2347;color:#c8cbe0">%s</nav>'%'<span>｜</span>'.join(L)
    b='';fl=z['flow']
    def rng(s):
        m=re.findall(r'\d+',s); return int(m[0]),int(m[-1])
    rows=[(max(rng(p)[1]-rng(p)[0],.7),t if rng(p)[1]-rng(p)[0]>=(z['pg'][1]-z['pg'][0])*.1 else '',k=='a','p.%d'%rng(p)[0] if rng(p)[1]-rng(p)[0]>=(z['pg'][1]-z['pg'][0])*.07 else '') for t,s,p,k in fl[0]]
    pos='<section class="band" id="pos"><div class="in">\n<h2>話の流れと分量</h2>\n<p>帯の幅は刊本の頁数の目安です。名前の入らない短い部分は、下の表で確かめてください。</p>%s%s</div></section>'%(bar(rows),table(['順','論題','要点','刊本'],[[str(i),t,s,p] for i,(t,s,p,k) in enumerate(fl[0],1)]))
    for i,(id,h,t) in enumerate(z['secs']): b+='\n<section class="band%s" id="%s"><div class="in">\n<h2>%s</h2>\n%s\n</div></section>'%(' alt' if i%2==0 else '',id,h,t)
    k=len(z['secs'])
    b+='\n<section class="band%s" id="sum"><div class="in"><h2>まとめ</h2>%s</div></section>'%(' alt' if k%2==0 else '',steps(z['sum']))
    b+='\n<section class="band%s" id="src"><div class="in"><h2>主な典拠・関連する説</h2>%s<div class="caveat" style="margin:12px 0">この図解は、このサイトの『ブラフマ・シッディ注』対訳をもとに、論の筋を整理したものです。逐語訳ではありません。細かい言い方と試読の箇所は、各所の「第N冊 bM」から対訳で確かめてください。</div></div></section>'%(' alt' if k%2 else '',table(['書名・説','使われ方'],[list(x) for x in z['src']]))
    jump='<a href="#pos">流れと分量</a>'+''.join('<a href="#%s">%s</a>'%(i,jl(h)) for i,h,_ in z['secs'])+'<a href="#sum">まとめ</a><a href="#src">典拠</a>'
    open(O+'/brahmasiddhi_sankhapani_kaidai/zu%02d.html'%n,'w').write(refs('''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Brahmasiddhi 注 図解%d　%s</title>
<meta name="description" content="シャンカパーニ『ブラフマ・シッディ注』%s の図解。%s。">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans:ital,wght@0,400;0,500;0,700;1,400&family=Noto+Serif:wght@600;700&family=Noto+Serif+JP:wght@600;700&family=Noto+Sans+JP:wght@400;500;700&family=Noto+Serif+Devanagari:wght@400;600&display=swap" rel="stylesheet">
<style>'''%(n,z['t'],z['k'],z['m']))+css+'</style>\n'+scr+refs('''
</head>
<body>
%s
<header class="band hero"><div class="in">
<p style="margin:0 0 .4em;font-size:14px;color:#c8cbe0">Brahmasiddhi 注 図解 %d ／ %s ／ 刊本第二部 pp.%d–%d</p>
<h1>%s<br><span style="font-size:.5em;font-weight:600" class="dv" lang="sa">%s</span></h1>
<p class="lead">%s</p>
<nav class="nav">%s</nav>
%s
</div></header>
%s%s
%s
</body>
</html>
'''%(nav,n,z['k'],z['pg'][0],z['pg'][1],z['h'],z['sa'],z['lead'],jump,flow(*fl),pos,b,nav)))
json.dump(part,open(S+'/zu_of_part.json','w'),ensure_ascii=False)
open(O+'/brahmasiddhi_sankhapani_kaidai/index.html','w').write('''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Brahmasiddhi 注（シャンカパーニ）の図解</title>
<meta name="description" content="シャンカパーニ『ブラフマ・シッディ注』の議論の流れを、図と表で整理した図解の目次。">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;500;700&family=Noto+Serif:wght@600;700&family=Noto+Serif+JP:wght@600;700&family=Noto+Sans+JP:wght@400;500;700&display=swap" rel="stylesheet">
<style>%s</style></head>
<body><main>
<p class="crumb"><a href="../index.html">← 資料一覧</a>　｜　<a href="../brahmasiddhi_sankhapani_taiyaku/index.html">注の対訳（全16冊）</a>　｜　<a href="../brahmasiddhi-sankhapani-kadan.html">注の目次と詳しい科段</a></p>
<h1>Brahmasiddhi 注（シャンカパーニ）の図解</h1>
<p>シャンカパーニ（Śaṅkhapāṇi）の『ブラフマ・シッディ注』の議論を、八つの図解にまとめました。問い・反論・答えの流れを、図と表で示します。本文にある「第N冊 bM」は、対訳の該当箇所へのリンクです。1から順に読めるように書いています。本文の議論を先に知りたい方は、<a href="../brahmasiddhi_kaidai/index.html">本文の図解</a>からどうぞ。</p>
<div class="tw"><table>
<thead><tr><th>#</th><th>題</th><th>章・科段</th><th>刊本</th><th>主な内容</th></tr></thead>
<tbody>
%s
</tbody></table></div>
<p>底本は S. Kuppuswami Sastri 校訂本（Madras 1937）の第二部です。原文は刊本の OCR を整えたもので、誤字が残っています。図解は対訳をもとに論の筋を整理したもので、逐語訳ではありません。対訳には、読みに自信のない「試読」の箇所が含まれます。</p>
</main></body></html>
'''%(kc,'\n'.join('<tr><td><a href="zu%02d.html">%d</a></td><td><a href="zu%02d.html">%s</a></td><td>%s</td><td>pp.%d–%d</td><td>%s</td></tr>'%(n,n,n,z['t'],z['k'],z['pg'][0],z['pg'][1],z['m']) for n,z in enumerate(Z,1))))
