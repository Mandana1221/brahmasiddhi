#!/usr/bin/env python3
"""Sankhapani commentary: t/NN.txt + cu.json + cb.json -> kadan / taiyaku HTML.  usage: bc.py MAINSRC OUTDIR (run in this folder)"""
import json,re,sys,os,glob,difflib
W,O=sys.argv[1:3]; rd=lambda p:open(p,encoding='utf-8').read(); C=W+'/css'
U={u['i']:u for u in json.load(open('cu.json'))}
KB=json.load(open('cb.json')); BJ=list(json.load(open(W+'/blocks.json')).keys())
BT={}
# ---- source text
DV='\u0900-\u097f'
def clean(t):
    t=re.sub(r"\s?[१२३]?[\.,]?\s*(?:P\. )?\b\d+[-–]\s?\d+\b\.?|P\. \d+|\(नं[^)]*\) ५ ?|शब्दमात्रं 145- |",lambda m:'शब्दमात्रं ' if 'शब्दमात्रं' in m[0] else '',t)
    t=re.sub(r'\[?\b\d+\b\.?\]? ?','',t)
    t=re.sub(r"(?<=[%s])\s?\.(?=[\s,;'’”—-]|$)"%DV,'ः',t); t=t.replace('्ः',' ।').replace('.','').replace('•','').replace('·','').replace(' :','ः').replace(':','ः')
    def ex(m): return ' ?' if re.search(r'कथं|किं |कुतः|कस्मात्',t[:m.start()].split('।')[-1]) else ' ।'
    t=re.sub(r'\s*!',ex,t).replace('--','—').replace('–','—')
    t=re.sub(r'([%s])- ([%s])'%(DV,DV),r'\1\2',t)
    t=t.replace('पुर सर','पुरःसर').replace('। ।','।')
    t=re.sub('ं्(?=[क-ह])','ं',t).replace('अौ','औ')
    return re.sub(r' {2,}',' ',t).strip()
nz=lambda s:re.sub(r'\s*([,;।॥])',r'\1',s).replace('— ','—').replace('-','')
ids=sorted(U)
for a,b in zip(ids,ids[1:]):
    m=re.search(r"(?<=[।॥?])\s+(['\"“‘])\s*(⏎?)$",U[a]['t'])
    if m:
        t=U[a]['t']; q=m[1]; U[a]['t']=t[:m.start()]+m[2]; U[b]['t']=q+U[b]['t'] if not U[b]['t'].startswith(('“','‘')) else U[b]['t']
NF=0;FX=0
def fix(i,o,w,soft=False):
    global NF,FX
    t=U[i]['t']
    if o in t: U[i]['t']=t.replace(o,w); FX+=1; return
    n=nz(t); 
    if nz(o) in n: U[i]['t']=n.replace(nz(o),nz(w)); FX+=1
    elif not soft and nz(w) not in n: NF+=1
# ---- parse
P0={};S0=[]
for fi,f in enumerate(sorted(glob.glob(W+'/p??.txt')),1):
    for l in rd(f).split('\n'):
        if l.startswith('#'): no,_,t,d=l[1:].split('|'); S0.append((no,t,d,fi))
        elif l.startswith('@'): pass
CH={'1':('ब्रह्मकाण्डः','ブラフマ・カーンダ（ブラフマンの章）'),'2':('तर्ककाण्डः','タルカ・カーンダ（論理の章）'),'3':('नियोगकाण्डः','ニヨーガ・カーンダ（命令の章）'),'4':('सिद्धिकाण्डः','シッディ・カーンダ（成就の章）')}
GI=dict(l.split('|',1) for l in rd(W+'/gi.txt').split('\n') if '|' in l)
CG=dict(l.split('|',1) for l in rd('chap.txt').split('\n') if '|' in l); GI.update(CG)
N={};P=[dict(n=i+1,t=l.split('|')[0],l=l.split('|')[1],secs=[]) for i,l in enumerate(rd('parts.txt').strip().split('\n'))]
for k,(d,j) in CH.items(): N[k]=dict(no=k,t=j,d=d,kids=[],blocks=[],lv=1)
for no,t,d,fi in S0:
    N[no]=dict(no=no,t=t,d=d,kids=[],blocks=[],lv=no.count('.')+1,part=fi); N[no.rsplit('.',1)[0]]['kids'].append(N[no]); P[fi-1]['secs'].append(N[no])
order=[];lk=-1
for f in sorted(glob.glob('t/??.txt')):
    for l in rd(f).split('\n'):
        m=re.match(r'@(\d+)(?:-(\d+))?\|(\d+)\|([ps]?)\|(.+)',l)
        if m:
            b=dict(a=int(m[1]),z=int(m[2] or m[1]),k=int(m[3]),f=m[4],t=m[5].strip(),tr=[],exp=[]); s=N[KB[b['k']]['no']]
            assert b['a']==(order[-1]['z']+1 if order else 1); s['blocks'].append(b); b['sec']=s; b['part']=s['part']; order.append(b)
            assert b['k']>=lk; lk=b['k']
        elif l.startswith('='): i,o,w=l[1:].split('|'); fix(int(i),o,w)
        elif l.startswith('>'): b['exp'].append(l[1:].strip())
        elif l.strip(): b['tr'].append(l.strip())
assert order[-1]['z']==6339
for l in rd('extra.txt').split('\n'):
    if '|' in l: i,o,w=l.split('|'); fix(int(i),o,w,True)
for u in U.values(): u['t']=clean(u['t'])
BAD=[(u['i'],u['t'][:50]) for u in U.values() if re.search('[A-Za-z0-9.!]',u['t'])]
def allb(n):
    r=list(n['blocks'])
    for c in n['kids']: r+=allb(c)
    return sorted(r,key=lambda b:b['a'])
# prune sections the commentary does not treat separately
EMPTY=[]
for n in list(N.values()):
    if not allb(n): EMPTY.append(n['no']); N[n['no'].rsplit('.',1)[0]]['kids'].remove(n); P[n['part']-1]['secs'].remove(n); del N[n['no']]
for p in P:
    k=0
    for si,s in enumerate(p['secs'],1):
        s['s']=si
        for j,b in enumerate(s['blocks'],1): k+=1; b['b']=k; b['no']=s['no']+('.0' if s['kids'] else '')+'.%d'%j; b['lv']=b['no'].count('.')+1
    p['nb']=k
L=[b for p in P for s in p['secs'] for b in s['blocks']]
assert [b['a'] for b in L]==[b['a'] for b in order]
def span(n): bs=allb(n); return U[bs[0]['a']]['pg'],U[bs[-1]['z']]['pe'],bs
def pp(a,b,sp=' '): return 'p.%s%d'%(sp,a) if a==b else 'pp.%s%d–%d'%(sp,a,b)
def src(a,z):
    o='';cur='';pv=None
    def fl(c): return '<p>%s</p>'%c if c else ''
    if a==1: o='<p class="vs">%s<br>%s</p>'%(U[1]['t'].strip('⏎'),U[2]['t'].strip('⏎')); a=3
    for i in range(a,z+1):
        u=U[i]; br='⏎' in u['t']; t=u['t'].replace('⏎','').strip()
        if pv!=u['pg']: cur+=(' ' if cur else '')+'<span class="pn" lang="ja">[p.%d]</span>'%u['pg']
        pv=u['pe']; cur+=(' ' if cur else '')+re.sub(r'([%s])\s([।॥])'%DV,'\\1\u00a0\\2',t)
        if br: o+=fl(cur); cur=''
    return o+fl(cur)
def incipit(a,z):
    t=' '.join(U[i]['t'] for i in range(a,min(z,a+3)+1)).replace('⏎',' '); o=''
    for x in t.split():
        if o and len(o)+len(x)>42:
            if len(o)<16: o+=' '+x
            break
        o+=(' ' if o else '')+x
    return re.sub(r"[\s,;।॥—'‘“]+$",'',o)+' …'
TG={'p':'<span class="tg p">反論</span>','s':'<span class="tg s">答え</span>','':''}
def bare(b):
    t=b['t']; lab={'p':'反論','s':'答え'}.get(b['f'])
    t=re.sub(r'^(答え|反論|定説)：','',t) if lab else t
    t=re.sub(r'^(詩節[\d\.–前後半の]+) ?(答え|反論)：',r'\1：',t); return t
def tt(x): return TG[x['f']]+bare(x) if 'a' in x else (lambda m:('<span class="tg %s">%s</span>%s'%('p' if m[1] in('反論','前主張') else 's',m[1],x['t'][m.end():])) if m else x['t'])(re.match(r'^(反論|答え|定説|前主張)：',x['t']))
plain=lambda n:re.sub(r'^(反論|答え|定説|前主張)：','',n['t'])
# link to the root text: block k -> part, b
def root(k): a,b=BJ[k][1:].split('-'); return int(a),int(b)
def rl(b,pre=''): a,c=root(b['k']); return pre+'brahmasiddhi_taiyaku/part%02d.html#b%d'%(a,c)
KF='brahmasiddhi-sankhapani-kadan.html';TD='brahmasiddhi_sankhapani_taiyaku';ZD='brahmasiddhi_sankhapani_kaidai'
# ---- kadan
cnt=0;mx=0
def li(n):
    global cnt,mx
    cnt+=1;mx=max(mx,n['lv']); i='k'+n['no'].replace('.','-')
    if 'a' in n:
        return '<li class="d%d leaf" id="%s"><div class="row"><span class="no">%s</span><span class="tt">%s</span><span class="sx"><span>%s</span><a class="ja" href="%s/part%02d.html#b%d" aria-label="%s の対訳">対訳</a></span><span class="dv" lang="sa">%s</span></div></li>'%(n['lv'],i,n['no'],tt(n),pp(U[n['a']]['pg'],U[n['z']]['pe']),TD,n['part'],n['b'],n['no'],incipit(n['a'],n['z']))
    a,b,_=span(n)
    ja='' if n['lv']==1 else '<a class="ja" href="%s/part%02d.html#s%d" aria-label="%s の対訳">対訳</a>'%(TD,n['part'],n['s'],n['no'])
    gi='<p class="gi">%s</p>'%GI[n['no']] if n['no'] in GI else ''
    sk=' <i lang="sa" style="font-size:.78em;font-style:normal;font-weight:400;opacity:.75;font-family:\'Noto Serif Devanagari\',serif">%s</i>'%n['d']
    return '<li class="d%d" id="%s"><details open><summary><span class="no">%s</span><span class="tt">%s%s</span><span class="sx"><span>%s</span>%s</span></summary>%s<ul>%s</ul></details></li>'%(n['lv'],i,n['no'],tt(n),sk,pp(a,b),ja,gi,''.join(li(c) for c in n['blocks']+n['kids']))
tree=''.join(li(N[k]) for k in '1234')
def toc():
    h=''
    for k in '1234':
        n=N[k];a,b,_=span(n)
        h+='<section><h3><a href="#k%s"><span>第%s章 %s</span><em>%d–%d</em></a></h3><p class="gi">%s</p><ul>'%(k,'一二三四'[int(k)-1],n['t'],a,b,GI[k])
        for s in n['kids']:
            a,b,_=span(s);e='%d–%d'%(a,b) if a!=b else str(a); lk='<a href="#k%s"><span>%s</span><em>%s</em></a>'%(s['no'].replace('.','-'),s['t'],e)
            if s['kids']: h+='<li><details><summary>%s</summary><ul>%s</ul></details></li>'%(lk,''.join('<li><a href="#k%s"><span>%s</span><em>%s</em></a></li>'%(c['no'].replace('.','-'),c['t'],(lambda a,b,_:'%d–%d'%(a,b) if a!=b else a)(*span(c))) for c in s['kids']))
            else: h+='<li>%s</li>'%lk
        h+='</ul></section>'
    return h
acc={};x=0
for i in ids: acc[i]=x;x+=len(U[i]['t'])
acc[6340]=x;tot=x
def bar(no,name,col):
    a,b,bs=span(N[no]); return ['k'+no.replace('.','-'),name,round(acc[bs[0]['a']]/tot*100,3),round(acc[bs[-1]['z']+1]/tot*100,3),pp(a,b),col]
parts=[bar('1','1 ブラフマ・カーンダ','#e3a51f'),bar('2','2 タルカ・カーンダ','#7fb3a6'),bar('3','3 ニヨーガ・カーンダ','#e07a5f'),bar('4','4 シッディ・カーンダ','#8fb6e0')]
c1,c2,c3='#f2d488','#b5d6cd','#f0b8a8'
sub=[bar(*x) for x in [('1.1','敬礼',c1),('1.2','歓喜',c1),('1.3','一つ',c1),('1.4','不死・不生（無明論）',c1),('1.5','認識',c1),('1.6','不滅・言葉',c1),('1.8','恐れのない',c1),('1.9','聖典が根拠',c1),('1.10','祭式と知識',c1),('2.2','聖典と知覚',c2),('2.3','知覚と差異',c2),('2.4','はたらき',c2),('2.5','非認識',c2),('2.6','一般と特殊',c2),('2.7','想定',c2),('3.2','言葉の知',c3),('3.3','依存と非依存',c3),('3.4','「ある」と語の結びつき',c3),('3.5','文の目的',c3),('3.6','直証',c3),('3.7','解脱',c3),('3.8','知の規定と錯覚論',c3),('3.9','瞑想',c3)]]
js=rd(C+'/kadan.js').replace('__PARTS__',json.dumps(parts,ensure_ascii=False)).replace('__SUB__',json.dumps(sub,ensure_ascii=False))
pc=[round(p[3]-p[2]) for p in parts]
FN='<link rel="preconnect" href="https://fonts.googleapis.com">\n'
SRCNOTE='原文は、利用者から提供された刊本の OCR（文字の自動読み取り）を整えたものです。意味に関わる誤字は、刊本巻末の正誤表と文脈によって直しましたが、<b>細かい誤字は残っています</b>。引用の際は、必ず刊本を確かめてください。'
k='''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>シャンカパーニ『Brahmasiddhi 注』目次・詳しい科段</title>
<meta name="description" content="Śaṅkhapāṇi の『Brahmasiddhivyākhyā』（Kuppuswami Sastri 校訂、Madras 1937、第二部）の目次と詳しい科段。全%d項を最大%d層の入れ子で示し、反論と答えを色分けし、各項に刊本の頁と原文の冒頭句を付す。">
%s<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans:ital,wght@0,400;0,500;0,700;1,400&family=Noto+Sans+JP:wght@400;500;700&family=Noto+Serif:ital,wght@0,400;0,600;1,400&family=Noto+Serif+Devanagari:wght@400;600&family=Shippori+Mincho:wght@600;800&display=swap">
<style>%s</style>
</head>
<body>
<header>
<div class="w">
<p class="crumb"><a href="index.html">← 資料一覧</a> ｜ <a href="%s/index.html">注の対訳（全%d冊）</a> ｜ <a href="%s/index.html">注の図解</a> ｜ <a href="brahmasiddhi-kadan.html">本文の科段</a></p>
<h1>シャンカパーニ『Brahmasiddhi 注』目次・詳しい科段<span class="dv" lang="sa">ब्रह्मसिद्धिव्याख्या</span></h1>
<p class="lede">Śaṅkhapāṇi（シャンカパーニ）の注は、マンダナミシュラ『ブラフマ・シッディ』の語を一つずつ取り上げ、「なぜここでこう言うのか」を反論と答えに分けて説明する書です。本文が一行ですませた議論も、注では相手の言い分から組み立て直されます。節の番号は<a href="brahmasiddhi-kadan.html">本文の科段</a>と同じなので、見比べながら読めます。</p>
<p class="src">頁番号は S. Kuppuswami Sastri 校訂本（Madras Government Oriental Manuscripts Series 4, 1937）第二部（注）のもの。%s</p>
<div class="map" aria-label="注の構成比（注の分量）">
<div class="lab" id="l0"></div>
<div class="tier" id="t1"></div>
<div class="tier sub" id="t2"></div>
<div class="lab" id="lb"></div>
<div id="rows"></div>
<p class="cap">注の構成比（帯の幅＝注の文の分量）。上段は四つの章、下段はそのうちの主な論題。第三章が約%d％を占め、第四章は約%d％です。</p>
</div>
</div>
</header>
<div class="bar"><div class="w">
<div class="ctl">
<button type="button" data-d="3">大綱（3層）</button>
<button type="button" data-d="99" aria-pressed="true">すべて開く</button>
<label class="chk"><input type="checkbox" id="san" checked>原文の冒頭句</label>
<input type="search" id="q" placeholder="語句で絞り込む（例：無明、潜在印象）" aria-label="科段を語句で絞り込む">
</div>
<nav class="jump"><a href="#toc">目次</a><a href="#kd">科段</a>%s</nav>
</div></div>
<main class="w">
<section class="toc" id="toc"><h2>目次</h2><div class="tocg">%s</div></section>
<h2 class="kh" id="kd">詳しい科段</h2>
<div class="key"><span>全 %d 項・最大 %d 層</span><span><span class="tg p">反論</span>論敵の主張・反論</span><span><span class="tg s">答え</span>著者と注釈者の答え・結論</span><span>印のない項は地の説明</span><span>番号の途中の 0（例：1.3.0.1）は、下位の見出しに分かれる前の部分</span></div>
<ul id="tree">%s</ul>
<div class="foot"><p>1.1 や 3.7.5 などの節の番号・見出し・要旨は、<a href="brahmasiddhi-kadan.html">本文の科段</a>と共通です（章の要旨は注に合わせて書き直しました）。いちばん細かい項目は、注の論の切れ目に合わせて本ページで付けました。どちらも刊本にはありません。本文の節のうち %s は、注がまとめて扱っていて独立した説明が見分けられなかったため、項目を立てていません。</p>
<p>「詩節2.149」のような詩節の番号は、本文の電子テキスト（GRETIL、入力 Diwakar Acharya）のものです。第一・二章の詩節は 1.1–1.36、第三章は 2.1–2.183、第四章は 4.1–4.12 と数えられていて、章の番号とは合いません。</p>
<p>原文：S. Kuppuswami Sastri (ed.), <i>Brahmasiddhi by Ācārya Maṇḍanamiśra with Commentary by Śaṅkhapāṇi</i>, Madras 1937, Part II, pp. 1–300。</p></div>
</main>
<script>
%s
</script>
</body>
</html>
'''
jump=''.join('<a href="#k%s">%s</a>'%(a.replace('.','-'),t) for a,t in [('1','1 ブラフマ'),('1.4','1.4 無明'),('1.9','1.9 聖典'),('1.10','1.10 祭式と知識'),('2','2 タルカ'),('2.3','2.3 知覚と差異'),('2.6','2.6 一般と特殊'),('3','3 ニヨーガ'),('3.4','3.4 「ある」'),('3.7','3.7 解脱'),('3.8','3.8 錯覚論'),('4','4 シッディ')])
os.makedirs(O+'/'+TD,exist_ok=True)
open(O+'/'+KF,'w').write(k%(cnt,mx,FN,rd(C+'/kadan.css'),TD,len(P),ZD,SRCNOTE,pc[2],pc[3],jump,toc(),cnt,mx,tree,'・'.join(EMPTY) or 'なし',js))
# ---- taiyaku
tc=rd(C+'/taiyaku.css')+'\n.pn{font:.62em/1 "Zen Kaku Gothic New",sans-serif;opacity:.6;white-space:nowrap}\n'; KN='一二三四五六七八九十'
kn=lambda n:KN[n-1] if n<=10 else '十'+KN[n-11]
short=lambda t,m=15:t if len(t)<=m else t[:m]+'…'
FONT=FN+'<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho+B1:wght@600;800&family=Zen+Kaku+Gothic+New:wght@400;500;700&family=Gentium+Book+Plus:ital,wght@0,400;0,700;1,400&family=Noto+Serif+Devanagari:wght@400;600&display=swap">\n'
ZP=json.load(open('zu_of_part.json')) if os.path.exists('zu_of_part.json') else {}
for p in P:
    bs=[b for s in p['secs'] for b in s['blocks']]; p['a'],p['z']=U[bs[0]['a']]['pg'],U[bs[-1]['z']]['pe']; p['ks']=p['secs'][0]['no'],p['secs'][-1]['no']; p['ch']=CH[p['ks'][0][0]][1].split('（')[0]
def body(p):
    o=''
    for s in p['secs']:
        a,b,_=span(s) if not s['blocks'] else (U[s['blocks'][0]['a']]['pg'],U[s['blocks'][-1]['z']]['pe'],0); kk=s['no'].replace('.','-')
        o+='<section id="s%d" class="wrap%s">\n  <div class="sec-head"><span class="sec-no">%s</span><h2>%s</h2><span class="sub"><span class="ia" lang="sa">%s</span> <span class="pg">%s</span> <a href="../%s#k%s">科段 %s</a></span></div>\n'%(s['s'],' first' if s['s']==1 else '',s['no'],s['t'],s['d'],pp(a,b,''),KF,kk,s['no'])
        if s['no'] in GI: o+='<p class="cap">%s</p>\n'%GI[s['no']]
        for b in s['blocks']:
            pill={'p':'<span class="pill j">反論</span> ','s':'<span class="pill a">答え</span> ','':''}[b['f']]
            ex='<div class="exp"><span class="lbl">解説</span>%s</div>'%''.join('<p>%s</p>'%x for x in b['exp']) if b['exp'] else ''; r=root(b['k'])
            o+='<div class="mula" id="b%d">\n  <span class="ref">注 <a class="cx" href="../%s#k%s">科段 %s</a> <span class="pgref">%s</span> <a class="cx" href="%s">本文 第%d冊 b%d</a></span>\n  <h3 class="bh">%s%s</h3>\n  <div class="src deva" lang="sa">%s</div>\n  <div class="tr">%s</div>%s\n</div>\n'%(b['b'],KF,b['no'].replace('.','-'),b['no'],pp(U[b['a']]['pg'],U[b['z']]['pe'],''),rl(b,'../'),r[0],r[1],pill,bare(b),src(b['a'],b['z']),''.join('<p>%s</p>'%x for x in b['tr']),ex)
        o+='</section>\n'
    return o
for p in P:
    n=p['n'];nav='<p class="bt-nav" style="font-family:\'Zen Kaku Gothic New\',sans-serif;font-size:.9rem;margin:1rem max(1rem,calc(50%% - 23rem));padding:0">%s<a href="index.html">注の対訳の目次</a>　｜　<a href="../%s#k%s">注の科段</a>　｜　<a href="../%s/index.html">注の図解</a>　｜　<a href="../brahmasiddhi_taiyaku/part%02d.html">本文の対訳 第%d冊</a>　｜　<a href="../index.html">資料一覧</a>%s</p>'%('<a href="part%02d.html">← 第%d冊</a>　｜　'%(n-1,n-1) if n>1 else '',KF,p['ks'][0].replace('.','-'),ZD,n,n,'　｜　<a href="part%02d.html">第%d冊 →</a>'%(n+1,n+1) if n<len(P) else '')
    tocn='<li><a href="#intro">入口</a></li><li><a href="#map">全体の地図</a></li><li><a href="#kada">科段</a></li>'+''.join('<li><a href="#s%d"><b>%s</b>%s</a></li>'%(s['s'],s['no'],short(plain(s))) for s in p['secs'])
    rows='';kd=''
    for s in p['secs']:
        r=pp(U[s['blocks'][0]['a']]['pg'],U[s['blocks'][-1]['z']]['pe'],'') if s['blocks'] else pp(*span(s)[:2],'')
        rows+='<tr><td class="num">%s</td><td class="k"><a href="#s%d">%s</a></td><td class="num">%s</td><td class="sm">%s</td></tr>'%(s['no'],s['s'],s['t'],r,'・'.join(re.sub(r'^詩節[^：]*：','',bare(b)) for b in s['blocks']) or '（導入の見出し）')
        kd+='<li class="l1"><a href="#s%d"><span class="n">%s</span>%s</a><span class="s" lang="sa">%s</span><ol>%s</ol></li>'%(s['s'],s['no'],s['t'],s['d'],''.join('<li class="l2"><a href="#b%d"><span class="n">%s</span>%s</a></li>'%(b['b'],b['no'],b['t']) for b in s['blocks']))
    zk=ZP.get(str(n),[]); zl='<p class="cap">この冊の図解：'+'、'.join('<a href="../%s/zu%02d.html">%s</a>'%(ZD,a,t) for a,t in zk)+'</p>' if zk else ''
    open(O+'/%s/part%02d.html'%(TD,n),'w').write('''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>シャンカパーニ『Brahmasiddhi 注』対訳（%s）%s</title>
%s<style>%s</style>
</head>
<body>
%s
<nav class="toc" aria-label="目次"><ol>%s</ol></nav>
<header class="hero wrap">
  <div class="eyebrow">ヴェーダーンタを読む</div>
  <h1>シャンカパーニ『Brahmasiddhi 注』対訳（%s）</h1>
  <p class="deva-title" lang="sa">ब्रह्मसिद्धिव्याख्या — %s</p>
  <p class="sub">シャンカパーニの『ブラフマ・シッディ』注を，原文・和訳でテキスト順に読む</p>
  <span class="sample">分冊%d　%s（刊本第二部 %s）</span>
  <p><b>%s。</b>%s</p>
  %s
</header>
<main>
<section id="intro" class="first wrap">
  <div class="sec-head"><h2 style="grid-column:1/-1">まず30秒で</h2></div>
  <dl class="facts">
    <div><dt>著作</dt><dd>Śaṅkhapāṇi（シャンカパーニ）『ブラフマ・シッディ注』（Brahmasiddhivyākhyā）<br><small>マンダナミシュラ『ブラフマ・シッディ』の全体に付けられた注釈</small></dd></div>
    <div><dt>底本</dt><dd>S. Kuppuswami Sastri 校訂本，Madras 1937，第二部<br><small>%s</small></dd></div>
    <div><dt>省いたもの</dt><dd>異読の注記と校訂者の脚注</dd></div>
    <div><dt>和訳</dt><dd>このページのためにサンスクリットから訳したもの<br><small>「　」は多くが本文から引いた語，［　］は訳者の補い，（　）は言い換え・原語。［疑い］［反論］［答え］は話者の区別。読みに自信のない箇所は「試読」とした。専門家の確認は受けていない</small></dd></div>
    <div><dt>この対訳</dt><dd>%dのブロック<br><small>論の切れ目でまとめた。注の文は省略していない</small></dd></div>
  </dl>
  <h3>このページの読み方</h3>
  <div class="howto">
    <div><b>番号</b><span class="pg">p.14</span> は刊本第二部（注）のページ。「科段」は<a href="../%s">注の科段</a>へ，「本文」は<a href="../brahmasiddhi_taiyaku/part%02d.html">本文の対訳</a>の対応する箇所へのリンク</div>
    <div><b>原文</b>デーヴァナーガリー。[p.14] はそこから注の14ページが始まる印（文の単位で付けた目安）</div>
    <div><b>和訳</b>注は「〜」と本文の語を掲げてから説明する。「〜と言う」の主語は，多くは本文の著者マンダナ</div>
    <div><b>解説</b>灰色の欄。典拠や論の流れを，要るところだけ短く説明した</div>
  </div>
</section>
<section id="map" class="wrap">
  <div class="sec-head"><h2 style="grid-column:1/-1">全体の地図</h2><span class="sub">右の列はその節の小見出し</span></div>
  <div class="tbl"><table><thead><tr><th>節</th><th>見出し</th><th>刊本</th><th>小見出し</th></tr></thead><tbody>%s</tbody></table></div>
</section>
<section id="kada" class="wrap kada">
  <div class="sec-head"><h2 style="grid-column:1/-1">この冊の科段</h2><span class="sub">項目をクリックすると本文のその箇所へ移る</span></div>
  <details><summary>科段を開く／閉じる</summary><ol>%s</ol></details>
</section>
%s</main>
<footer class="wrap"><p>原文：S. Kuppuswami Sastri (ed.), <i>Brahmasiddhi by Ācārya Maṇḍanamiśra with Commentary by Śaṅkhapāṇi</i>, Madras 1937, Part II。OCR をもとにしたもので、誤字が残っています。和訳・解説・見出しは本ページで付けたもので、引用の際は刊本で確かめてください。</p></footer>
%s
</body>
</html>
'''%(kn(n),p['t'],FONT,tc,nav,tocn,kn(n),[l[3:] for l in rd(W+'/p%02d.txt'%n).split('\n') if l.startswith('%d|')][0],n,p['ch'],pp(p['a'],p['z'],''),p['t'],p['l'],zl,SRCNOTE,p['nb'],KF,n,rows,kd,body(p),nav))
open(O+'/%s/index.html'%TD,'w').write('''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>シャンカパーニ『Brahmasiddhi 注』対訳 — 目次</title>
%s<style>%s</style>
</head>
<body>
<main>
<p class="back"><a href="../index.html">← 資料一覧</a>　｜　<a href="../%s">注の目次と詳しい科段</a>　｜　<a href="../%s/index.html">注の図解</a>　｜　<a href="../brahmasiddhi_taiyaku/index.html">本文の対訳</a></p>
<h1>シャンカパーニ『Brahmasiddhi 注』対訳</h1>
<p class="lede">Śaṅkhapāṇi（シャンカパーニ）による『ブラフマ・シッディ』注の全文を、サンスクリット原文（デーヴァナーガリー）・和訳・解説の形で%d冊に分けて読みます。注の文は省略していません（全%dブロック）。冊の分け方は<a href="../brahmasiddhi_taiyaku/index.html">本文の対訳</a>と同じで、各ブロックから本文の対応する箇所へ移れます。はじめての方は、<a href="../%s/index.html">注の図解</a>で話の筋をつかんでから読むのがおすすめです。</p>
<table>
<thead><tr><th>冊</th><th>題</th><th>章</th><th>注の頁</th><th>科段</th><th>本文</th></tr></thead>
<tbody>%s</tbody>
</table>
<p class="lede">底本は S. Kuppuswami Sastri 校訂本（Madras 1937）の第二部です。%s 訳にも「試読」とした箇所があり、専門家の確認は受けていません。</p>
</main>
</body>
</html>
'''%(FONT,rd(C+'/tidx.css'),KF,ZD,len(P),len(order),ZD,''.join('<tr><td>%d</td><td><a href="part%02d.html">%s</a></td><td>%s</td><td>%s</td><td><a href="../%s#k%s">%s</a></td><td><a href="../brahmasiddhi_taiyaku/part%02d.html">第%d冊</a></td></tr>'%(p['n'],p['n'],p['t'],p['ch'],pp(p['a'],p['z'],''),KF,p['ks'][0].replace('.','-'),p['ks'][0]+('' if p['ks'][0]==p['ks'][1] else '–'+p['ks'][1]),p['n'],p['n']) for p in P),SRCNOTE))
json.dump({'b%02d-%d'%(b['part'],b['b']):b['no'] for b in order},open('blocks.json','w'))
json.dump({'b%02d-%d'%(b['part'],b['b']):[b['a'],b['z'],b['t']] for b in order},open('bmap.json','w'),ensure_ascii=False)
# root block -> commentary block
M={}
for j,key in enumerate(BJ):
    c=[b for b in order if b['k']==j] or [[b for b in order if b['k']<=j][-1]]
    M[key]=[c[0]['part'],c[0]['b']]
json.dump(M,open(W+'/sp_of_block.json','w'))
print('items',cnt,'levels',mx,'blocks',len(order),'bars',pc,'empty',EMPTY,'fix',FX,'nofix',NF,'bad',BAD)
