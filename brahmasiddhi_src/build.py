#!/usr/bin/env python3
"""Brahmasiddhi: pNN.txt + units.json + fix.txt + gi.txt -> kadan / taiyaku HTML.  usage: build.py SRCDIR REFCSSDIR OUTDIR"""
import json,re,sys,html,os
from indic_transliteration import sanscript as sc
S,C,O=sys.argv[1:4]
SP=json.load(open(S+'/sp_of_block.json')) if os.path.exists(S+'/sp_of_block.json') else {}
rd=lambda p:open(p,encoding='utf-8').read()
U={u['i']:u for u in json.load(open(S+'/units.json'))}
FIX={}
for l in rd(S+'/fix.txt').split('\n'):
    if l.strip(): a,b=l.split('|',1); FIX[int(a)]=b
for i,t in FIX.items(): U[i]['t']=t
def clean(t):
    t=t.replace('%','').replace('\xa0',' ')
    t=re.sub(r'\[(kks_|p)\s*\d+\]',' ',t)
    t=re.sub(r'\(\s*[^()]*?(?:edition|editor|mss? ab?|@)[^()]*\)','',t)
    t=re.sub(r'\(@[^()]*\)','',t)
    return re.sub(r'[ \t]+',' ',t).strip()
for u in U.values(): u['t']=clean(u['t'])
FORCE=(3356,3357,3358)
# a label that starts a unit belongs to the verse line that ends the unit before
for i in sorted(U):
    m=re.match(r"mbs_(\d+\.\d+)\s*//\s*(⏎)?\s*",U[i]['t'])
    if m:
        p=re.sub(r'\s*//?\s*$','',U[i-1]['t'])
        U[i-1]['t']=p+' // mbs_%s //'%m[1]; U[i]['t']=U[i]['t'][m.end():].strip()
        U[i-1]['hv']=1; 
        if U[i]['t']: U[i]['v0']=1
def lat2deva(t):
    t=re.sub(r"(//\s*)mbs_(\d+\.\d+)\s*//",r"॥ \2 ॥",t)
    t=t.replace("';","’").replace('---','—').replace('//','॥').replace('/','।').replace('⏎','<br>')
    d=sc.transliterate(t.replace('<br>','\u0001'),sc.IAST,sc.DEVANAGARI)
    d=d.replace('\u0001','<br>').replace(" '",'ऽ').replace("'",'ऽ')
    d=re.sub(r'\s*<br>\s*','<br>',d); d=re.sub(r'^(<br>)+|(<br>)+$','',d)
    d=re.sub(r'\s+([,;?।॥’])',r' \1' if 0 else r'\1',d).replace('।',' ।').replace('॥',' ॥')
    d=d.replace(' ऽ','ऽ'); return re.sub(r' {2,}',' ',d).replace('<br> ','<br>').strip()
SPLIT={2397:'naca pramāṇāntarāvagamyatā'}
def syl(t):
    t=re.sub(r"mbs_\S+|\[[^\]]*\]","",t); return len(re.findall(r"ai|au|[aāiīuūṛṝḷeo]",t))
def segs(items):
    """items: [(text,isverse)] -> [[text,verse?]]"""
    S=[]
    for t,v in items:
        t=re.sub(r'(mbs_\d+\.\d+ //)\s*',r'\1 ⏎ ',t)
        ls=[x for x in re.split(r'⏎|(?<=---)\s|(?<=//)\s(?!mbs_)|(?<=\s/)\s',t) if x and x.strip()]
        same=v==2 or v and len({syl(x) for x in ls})==1 and syl(ls[0])<46
        for x in ls: S.append([x.strip(),bool(same),syl(x),'//' in x])
    for s in S:
        if s[2]==16 and s[3]: s[1]=True
    ch=True
    while ch:
        ch=False
        for k,s in enumerate(S):
            if not s[1] and s[2]==16 and re.search(r'/$',s[0]) and ((k and S[k-1][1]) or (k+1<len(S) and S[k+1][1])): s[1]=ch=True
    return S
def src(a,b):
    h=[];cur=[];pv=None
    def flush():
        if not cur: return
        S=segs(cur);o='';k=0
        while k<len(S):
            m=k
            while m<len(S) and S[m][1]==S[k][1]: m+=1
            if S[k][1]: o+='<p class="vs">%s</p>'%'<br>'.join(lat2deva(x[0]) for x in S[k:m])
            else: o+='<p>%s</p>'%lat2deva(' '.join(x[0] for x in S[k:m]))
            k=m
        h.append(o); cur.clear()
    for i in range(a,b+1):
        u=U[i];t=u['t']
        if i in SPLIT:
            x,y=t.split(SPLIT[i]); t=SPLIT[i]+y if i==a else x
        if not t: continue
        if pv is not None and u['p']!=pv and not (u['v'] and V.get(pv)): flush()
        cur.append((t,u['v']) if i not in FORCE else (t,2)); pv=u['p']
    flush(); return ''.join(h)
V={u['p']:u['v'] for u in U.values()}
def incipit(a,b):
    t=''
    for i in range(a,b+1):
        x=U[i]['t']
        if i in SPLIT and i==a: x=SPLIT[i]
        t+=' '+x
        if len(t)>70: break
    t=re.sub(r'mbs_\S+','',t.replace('⏎',' ').replace('//','/')); t=re.sub(r'\s+',' ',t).strip(' /')
    w=t.split(' ');o='';
    for x in w:
        if o and len(o)+len(x)>46:
            if len(o)<20: o+=' '+x
            break
        o+=(' ' if o else '')+x
    return lat2deva(o.rstrip(" ,;/-—'‘"))+' …'
# ---- parse
P=[];order=[];N={}
CH={'1':('ब्रह्मकाण्डः','ブラフマ・カーンダ（ブラフマンの章）'),'2':('तर्ककाण्डः','タルカ・カーンダ（論理の章）'),'3':('नियोगकाण्डः','ニヨーガ・カーンダ（命令の章）'),'4':('सिद्धिकाण्डः','シッディ・カーンダ（成就の章）')}
GI={}
for l in rd(S+'/gi.txt').split('\n'):
    if '|' in l: a,b=l.split('|',1); GI[a]=b
for k,(d,j) in CH.items(): N[k]=dict(no=k,t=j,d=d,f='',kids=[],blocks=[],lv=1); 
import glob
for fi,f in enumerate(sorted(glob.glob(S+'/p??.txt')),1):
    pt=dict(n=fi,secs=[]);P.append(pt);b=None
    for l in rd(f).split('\n'):
        if l.startswith('%'): pt[l[1]]=l[3:]
        elif l.startswith('#'):
            no,fl,t,d=l[1:].split('|'); n=dict(no=no,t=t,d=d,f=fl,kids=[],blocks=[],lv=no.count('.')+1,part=fi);N[no]=n;N[no.rsplit('.',1)[0]]['kids'].append(n);pt['secs'].append(n);b=None
        elif l.startswith('@'):
            m=re.match(r'@(\d+)(?:-(\d+))?\|([ps]?)\|(.+)$',l);a=int(m[1]);z=int(m[2] or a)
            b=dict(a=a,z=z,f=m[3],t=m[4],tr=[],exp=[],part=fi);n['blocks'].append(b);order.append(b)
        elif l.startswith('>'): b['exp'].append(l[1:])
        elif l.strip(): b['tr'].append(l)
e=1
for b in order:
    assert b['a'] in (e,e-1 if e-1 in SPLIT else e),(b['a'],e); e=b['z']+1
    assert b['tr'],b['t']
assert e-1==max(U)
for p in P:
    k=0
    for si,s in enumerate(p['secs'],1):
        s['s']=si
        for j,b in enumerate(s['blocks'],1):
            k+=1; b['b']=k; b['no']=s['no']+('.0' if s['kids'] else '')+'.%d'%j
            b['lv']=b['no'].count('.')+1; b['sec']=s
    p['nb']=k
def span(n):
    bs=allb(n); return U[bs[0]['a']]['pg'],U[bs[-1]['z']]['pe'],bs
def allb(n):
    r=list(n['blocks'])
    for c in n['kids']: r+=allb(c)
    return r
def pp(a,b,sp=' '): return 'p.%s%d'%(sp,a) if a==b else 'pp.%s%d–%d'%(sp,a,b)
TG={'p':'<span class="tg p">反論</span>','s':'<span class="tg s">答え</span>','':''}
def strip_tag(t): return re.sub(r'^(反論の続き|反論の結論|反論|答え|定説|前主張|結論の?|付論)：',lambda m:'' if m[1] in('反論','答え','定説','前主張') else m[0],t)
def tt(x):
    m=re.match(r'^(反論|答え|定説|前主張)：',x['t']); f=x['f']
    if m:
        lab=m[1]; return '<span class="tg %s">%s</span>%s'%('p' if lab in('反論','前主張') else 's',lab,x['t'][m.end():])
    return TG[f]+x['t']
def link(t):
    def r(m):
        k=m[2]
        return m[1]+'<a href="../brahmasiddhi-kadan.html#k%s">%s</a>'%(k.replace('.','-'),k) if k in N else m[0]
    return re.sub(r'(科段 ?)(\d(?:\.\d+)+)',r,t)
FN='<link rel="preconnect" href="https://fonts.googleapis.com">\n'
# ---- kadan
leaves=len(order); cnt=0;mx=0
def li(n):
    global cnt,mx
    cnt+=1;mx=max(mx,n['lv']); i='k'+n['no'].replace('.','-')
    if 'a' in n:
        mxp=pp(U[n['a']]['pg'],U[n['z']]['pe'])
        return '<li class="d%d leaf" id="%s"><div class="row"><span class="no">%s</span><span class="tt">%s</span><span class="sx"><span>%s</span><a class="ja" href="brahmasiddhi_taiyaku/part%02d.html#b%d" aria-label="%s の対訳">対訳</a></span><span class="dv" lang="sa">%s</span></div></li>'%(n['lv'],i,n['no'],tt(n),mxp,n['part'],n['b'],n['no'],incipit(n['a'],n['z']))
    a,b,_=span(n)
    ja='' if n['lv']==1 else '<a class="ja" href="brahmasiddhi_taiyaku/part%02d.html#s%d" aria-label="%s の対訳">対訳</a>'%(n['part'],n['s'],n['no'])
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
            if s['kids']:
                h+='<li><details><summary>%s</summary><ul>'%lk
                for c in s['kids']:
                    a,b,_=span(c); h+='<li><a href="#k%s"><span>%s</span><em>%s</em></a></li>'%(c['no'].replace('.','-'),c['t'],'%d–%d'%(a,b) if a!=b else a)
                h+='</ul></details></li>'
            else: h+='<li>%s</li>'%lk
        h+='</ul></section>'
    return h
tot=sum(len(U[i]['t']) for i in U);acc={};x=0
for i in sorted(U): acc[i]=x;x+=len(U[i]['t'])
acc[max(U)+1]=x
def bar(no,name,col):
    a,b,bs=span(N[no]); return ['k'+no.replace('.','-'),name,round(acc[bs[0]['a']]/tot*100,3),round(acc[bs[-1]['z']+1]/tot*100,3),pp(a,b),col]
parts=[bar('1','1 ブラフマ・カーンダ','#e3a51f'),bar('2','2 タルカ・カーンダ','#7fb3a6'),bar('3','3 ニヨーガ・カーンダ','#e07a5f'),bar('4','4 シッディ・カーンダ','#8fb6e0')]
sub=[bar(*x) for x in [('1.2','歓喜','#f2d488'),('1.3','一つ','#f2d488'),('1.4','不死・不生（無明論）','#f2d488'),('1.5','認識','#f2d488'),('1.6','不滅・言葉','#f2d488'),('1.9','聖典が根拠','#f2d488'),('1.10','祭式と知識','#f2d488'),('2.2','聖典と知覚','#b5d6cd'),('2.3','知覚と差異','#b5d6cd'),('2.4','はたらき','#b5d6cd'),('2.5','非認識','#b5d6cd'),('2.6','一般と特殊','#b5d6cd'),('2.7','想定','#b5d6cd'),('3.2','言葉の知','#f0b8a8'),('3.3','依存と非依存','#f0b8a8'),('3.4','「ある」と語の結びつき','#f0b8a8'),('3.5','文の目的','#f0b8a8'),('3.6','直観','#f0b8a8'),('3.7','解脱','#f0b8a8'),('3.8','知の規定と誤知論','#f0b8a8'),('3.9','瞑想','#f0b8a8')]]
kc=rd(C+'/kadan.css');js=rd(C+'/kadan.js')
js=js.replace('__PARTS__',json.dumps(parts,ensure_ascii=False)).replace('__SUB__',json.dumps(sub,ensure_ascii=False))
pc=[round(p[3]-p[2]) for p in parts]
k='''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Brahmasiddhi 目次・詳しい科段</title>
<meta name="description" content="Maṇḍanamiśra の『Brahmasiddhi』（Kuppuswami Sastri 校訂、Madras 1937）の目次と詳しい科段。全%d項を最大%d層の入れ子で示し、反論と答えを色分けし、各項に刊本の頁と原文の冒頭句を付す。">
%s<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans:ital,wght@0,400;0,500;0,700;1,400&family=Noto+Sans+JP:wght@400;500;700&family=Noto+Serif:ital,wght@0,400;0,600;1,400&family=Noto+Serif+Devanagari:wght@400;600&family=Shippori+Mincho:wght@600;800&display=swap">
<style>%s</style>
</head>
<body>
<header>
<div class="w">
<p class="crumb"><a href="index.html">← 資料一覧</a> ｜ <a href="brahmasiddhi_taiyaku/index.html">対訳（全%d冊）</a> ｜ <a href="brahmasiddhi_kaidai/index.html">図解</a> ｜ <a href="brahmasiddhi-sankhapani-kadan.html">シャンカパーニ注の科段</a></p>
<h1>Brahmasiddhi 目次・詳しい科段<span class="dv" lang="sa">ब्रह्मसिद्धिः</span></h1>
<p class="lede">Maṇḍanamiśra（マンダナミシュラ）が、詩節と自注の散文で不二一元論を説いた書です。「ブラフマンは歓喜であり、一つであり、認識である」と讃える冒頭の一詩節を解きほぐし（第一章）、ものごとの違いは知覚や推理では証明できないと論じ（第二章）、ウパニシャッドは命令の書ではなく真実を伝える書であることを示し（第三章）、未知のブラフマンを言葉がどう伝えるかに答えます（第四章）。</p>
<p class="src">頁番号は S. Kuppuswami Sastri 校訂本（Madras Government Oriental Manuscripts Series 4, 1937）のもの。冒頭句は、同本にもとづく GRETIL の電子テキスト（Diwakar Acharya 入力）を、刊本の OCR と機械で照らし合わせて整えたものです。引用の際は刊本を確認してください。</p>
<div class="map" aria-label="本書の構成比（本文の分量）">
<div class="lab" id="l0"></div>
<div class="tier" id="t1"></div>
<div class="tier sub" id="t2"></div>
<div class="lab" id="lb"></div>
<div id="rows"></div>
<p class="cap">本書の構成比（帯の幅＝本文の分量）。上段は四つの章、下段はそのうちの主な論題。第三章が約%d％を占め、第四章は約%d％です。</p>
</div>
</div>
</header>
<div class="bar"><div class="w">
<div class="ctl">
<button type="button" data-d="3">大綱（3層）</button>
<button type="button" data-d="4">4層まで</button>
<button type="button" data-d="99" aria-pressed="true">すべて開く</button>
<label class="chk"><input type="checkbox" id="san" checked>原文の冒頭句</label>
<input type="search" id="q" placeholder="語句で絞り込む（例：無明、解脱）" aria-label="科段を語句で絞り込む">
</div>
<nav class="jump"><a href="#toc">目次</a><a href="#kd">科段</a>%s</nav>
</div></div>
<main class="w">
<section class="toc" id="toc"><h2>目次</h2><div class="tocg">%s</div></section>
<h2 class="kh" id="kd">詳しい科段</h2>
<div class="key"><span>全 %d 項・最大 %d 層</span><span><span class="tg p">前主張</span><span class="tg p">反論</span>論敵の主張・反論</span><span><span class="tg s">答え</span><span class="tg s">定説</span>著者の答え・結論</span><span>印のない項は主題の提示と地の説明</span><span>番号の途中の 0（例：1.10.0.1）は、下位の見出しに分かれる前の導入部分</span></div>
<ul id="tree">%s</ul>
<div class="foot"><p>科段の区切り・見出し・要旨は本ページで付けたもので、刊本にはありません。刊本巻頭の詳しいサンスクリット目次を参考にしました。「2.149」のような詩節の番号は電子テキストのものです。第一・二章の詩節は 1.1–1.36、第三章は 2.1–2.183、第四章は 4.1–4.12 と数えられていて、章の番号とは合いません（第三章を「3」と数えて引用する研究もあります）。</p>
<p>原文：S. Kuppuswami Sastri (ed.), <i>Brahmasiddhi by Ācārya Maṇḍanamiśra</i>, Madras 1937。電子テキスト：<a href="https://gretil.sub.uni-goettingen.de/gretil/corpustei/sa_mandanamizra-brahmasiddhi.xml">GRETIL</a>（入力 Diwakar Acharya、CC BY-NC-SA 4.0）。</p></div>
</main>
<script>
%s
</script>
</body>
</html>
'''
jump=''.join('<a href="#k%s">%s</a>'%(a.replace('.','-'),t) for a,t in [('1','1 ブラフマ'),('1.4','1.4 無明'),('1.9','1.9 聖典'),('1.10','1.10 祭式と知識'),('2','2 タルカ'),('2.3','2.3 知覚と差異'),('2.6','2.6 一般と特殊'),('3','3 ニヨーガ'),('3.4','3.4 「ある」'),('3.7','3.7 解脱'),('3.8','3.8 誤知論'),('4','4 シッディ')])
os.makedirs(O+'/brahmasiddhi_taiyaku',exist_ok=True)
open(O+'/brahmasiddhi-kadan.html','w').write(k%(cnt,mx,FN,kc,len(P),pc[2],pc[3],jump,toc(),cnt,mx,tree,js))
# ---- taiyaku
tc=rd(C+'/taiyaku.css'); KN='一二三四五六七八九十'
kn=lambda n:KN[n-1] if n<=10 else '十'+KN[n-11]
short=lambda t,m=15:t if len(t)<=m else t[:m]+'…'
FONT=FN+'<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho+B1:wght@600;800&family=Zen+Kaku+Gothic+New:wght@400;500;700&family=Gentium+Book+Plus:ital,wght@0,400;0,700;1,400&family=Noto+Serif+Devanagari:wght@400;600&display=swap">\n'
def plain(n): return re.sub(r'^(反論|答え|定説|前主張)：','',n['t'])
for p in P:
    bs=[b for s in p['secs'] for b in s['blocks']]; p['a'],p['z']=U[bs[0]['a']]['pg'],U[bs[-1]['z']]['pe']
    vs=[x for b in bs for i in range(b['a'],b['z']+1) for x in re.findall(r'mbs_(\d+\.\d+)',U[i]['t'])]
    p['vs']='詩節 '+(vs[0] if len(vs)==1 else vs[0]+'–'+vs[-1]) if vs else '散文のみ'
    p['ks']=p['secs'][0]['no'],p['secs'][-1]['no']
    ch=p['secs'][0]['no'][0]; p['ch']=CH[ch][1].split('（')[0]
for p in P:
    n=p['n'];spl=lambda n,b:(lambda x:' <a class="cx" href="../brahmasiddhi_sankhapani_taiyaku/part%02d.html#b%d">注 第%d冊 b%d</a>'%(x[0],x[1],x[0],x[1]) if x else '')(SP.get('b%02d-%d'%(n,b)));nav='<p class="bt-nav" style="font-family:\'Zen Kaku Gothic New\',sans-serif;font-size:.9rem;margin:1rem max(1rem,calc(50%% - 23rem));padding:0">%s<a href="index.html">対訳の目次</a>　｜　<a href="../brahmasiddhi-kadan.html#k%s">目次と詳しい科段</a>　｜　<a href="../brahmasiddhi_kaidai/index.html">図解</a>　｜　<a href="../index.html">資料一覧</a>%s</p>'%('<a href="part%02d.html">← 第%d冊</a>　｜　'%(n-1,n-1) if n>1 else '',p['ks'][0].replace('.','-'),'　｜　<a href="part%02d.html">第%d冊 →</a>'%(n+1,n+1) if n<len(P) else '')
    tocn='<li><a href="#intro">入口</a></li><li><a href="#map">全体の地図</a></li><li><a href="#kada">科段</a></li>'+''.join('<li><a href="#s%d"><b>%s</b>%s</a></li>'%(s['s'],s['no'],short(plain(s))) for s in p['secs'])
    rows='';kd=''
    for s in p['secs']:
        if s['blocks']: r=pp(U[s['blocks'][0]['a']]['pg'],U[s['blocks'][-1]['z']]['pe'],'')
        else: r=pp(*span(s)[:2],'')
        rows+='<tr><td class="num">%s</td><td class="k"><a href="#s%d">%s</a></td><td class="num">%s</td><td class="sm">%s</td></tr>'%(s['no'],s['s'],s['t'],r,'・'.join(re.sub(r'（詩節.*?）','',plain(b)) for b in s['blocks']) or '（導入の見出し）')
        kd+='<li class="l1"><a href="#s%d"><span class="n">%s</span>%s</a><span class="s" lang="sa">%s</span><ol>%s</ol></li>'%(s['s'],s['no'],s['t'],s['d'],''.join('<li class="l2"><a href="#b%d"><span class="n">%s</span>%s</a></li>'%(b['b'],b['no'],b['t']) for b in s['blocks']))
    body=''
    for s in p['secs']:
        a,b,_=span(s) if not s['blocks'] else (U[s['blocks'][0]['a']]['pg'],U[s['blocks'][-1]['z']]['pe'],0)
        body+='<section id="s%d" class="wrap%s">\n  <div class="sec-head"><span class="sec-no">%s</span><h2>%s</h2><span class="sub"><span class="ia" lang="sa">%s</span> <span class="pg">%s</span> <a href="../brahmasiddhi-kadan.html#k%s">科段 %s</a></span></div>\n'%(s['s'],' first' if s['s']==1 else '',s['no'],s['t'],s['d'],pp(a,b,''),s['no'].replace('.','-'),s['no'])
        if s['no'] in GI: body+='<p class="cap">%s</p>\n'%GI[s['no']]
        for b in s['blocks']:
            pill={'p':'<span class="pill j">反論</span> ','s':'<span class="pill a">答え</span> ','':''}[b['f']]
            ex='<div class="exp"><span class="lbl">解説</span>%s</div>'%''.join('<p>%s</p>'%link(x) for x in b['exp']) if b['exp'] else ''
            body+='<div class="mula" id="b%d">\n  <span class="ref">BS <a class="cx" href="../brahmasiddhi-kadan.html#k%s">科段 %s</a> <span class="pgref">%s</span>%s</span>\n  <h3 class="bh">%s%s</h3>\n  <div class="src deva" lang="sa">%s</div>\n  <div class="tr">%s</div>%s\n</div>\n'%(b['b'],b['no'].replace('.','-'),b['no'],pp(U[b['a']]['pg'],U[b['z']]['pe'],''),spl(n,b['b']),pill,re.sub(r'^(反論|答え|定説)：','',b['t']),src(b['a'],b['z']),''.join('<p>%s</p>'%x for x in b['tr']),ex)
        body+='</section>\n'
    zk=json.load(open(S+'/zu_of_part.json')).get(str(n),[]) if os.path.exists(S+'/zu_of_part.json') else []
    zl='<p class="cap">この冊の図解：'+'、'.join('<a href="../brahmasiddhi_kaidai/zu%02d.html">%s</a>'%(a,t) for a,t in zk)+'</p>' if zk else ''
    open(O+'/brahmasiddhi_taiyaku/part%02d.html'%n,'w').write('''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Brahmasiddhi 対訳（%s）%s</title>
%s<style>%s</style>
</head>
<body>
%s
<nav class="toc" aria-label="目次"><ol>%s</ol></nav>
<header class="hero wrap">
  <div class="eyebrow">ヴェーダーンタを読む</div>
  <h1>Brahmasiddhi 対訳（%s）</h1>
  <p class="deva-title" lang="sa">ब्रह्मसिद्धिः — %s</p>
  <p class="sub">マンダナミシュラ『ブラフマ・シッディ』を，原文・和訳でテキスト順に読む</p>
  <span class="sample">分冊%d　%s（%s・刊本 %s）</span>
  <p>%s</p>
  %s
</header>
<main>
<section id="intro" class="first wrap">
  <div class="sec-head"><h2 style="grid-column:1/-1">まず30秒で</h2></div>
  <dl class="facts">
    <div><dt>著作</dt><dd>Maṇḍanamiśra（マンダナミシュラ）『ブラフマ・シッディ』（BS）<br><small>詩節と自注の散文からなる。シャンカラとほぼ同じ時代の不二一元論の書</small></dd></div>
    <div><dt>底本</dt><dd>S. Kuppuswami Sastri 校訂本，Madras 1937<br><small>原文は GRETIL の電子テキスト（Diwakar Acharya 入力，CC BY-NC-SA 4.0）。刊本の OCR と機械で照らし合わせ，脱落や誤りとみた箇所は刊本によって直した。全文字の目視照合はしていない</small></dd></div>
    <div><dt>省いたもの</dt><dd>異読の注記と校訂者の脚注<br><small>必要なものだけ解説で触れた</small></dd></div>
    <div><dt>和訳</dt><dd>このページのためにサンスクリットから訳したもの<br><small>［　］は訳者の補い，（　）は言い換え・原語。［反論］［答え］は話者の区別。読みに自信のない箇所は「試読」とした</small></dd></div>
    <div><dt>この対訳</dt><dd>%dのブロック<br><small>論の切れ目でまとめた。本文は省略していない</small></dd></div>
  </dl>
  <h3>このページの読み方</h3>
  <div class="howto">
    <div><b>番号</b><span class="ia">BS</span> は本書。<span class="pg">p.14</span> は刊本のページ。「科段」は<a href="../brahmasiddhi-kadan.html">詳しい科段</a>の同じ箇所へのリンク</div>
    <div><b>原文</b>デーヴァナーガリー。詩節は太字</div>
    <div><b>和訳</b>詩節の番号は（2.149）のように訳の末尾に付けた</div>
    <div><b>解説</b>灰色の欄。論の流れ，術語，典拠を短く説明した</div>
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
<footer class="wrap"><p>原文：S. Kuppuswami Sastri (ed.), <i>Brahmasiddhi</i>, Madras 1937（<a href="https://gretil.sub.uni-goettingen.de/gretil/corpustei/sa_mandanamizra-brahmasiddhi.xml">GRETIL 電子テキスト</a>、入力 Diwakar Acharya、<a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>。本ページでは文字をデーヴァナーガリーに直し、一部の読みを改めた）。和訳・解説・見出しは本ページで付けたもので、引用の際は刊本で確かめてください。</p></footer>
%s
</body>
</html>
'''%(kn(n),p['t'],FONT,tc,nav,tocn,kn(n),p['d'],n,p['ch'],p['vs'],pp(p['a'],p['z'],''),p['l'],zl,p['nb'],rows,kd,body,nav))
tx=rd(C+'/tidx.css')
open(O+'/brahmasiddhi_taiyaku/index.html','w').write('''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Brahmasiddhi 対訳 — 目次</title>
%s<style>%s</style>
</head>
<body>
<main>
<p class="back"><a href="../index.html">← 資料一覧</a>　｜　<a href="../brahmasiddhi-kadan.html">目次と詳しい科段</a>　｜　<a href="../brahmasiddhi_kaidai/index.html">図解</a>　｜　<a href="../brahmasiddhi_sankhapani_taiyaku/index.html">シャンカパーニ注の対訳</a></p>
<h1>Brahmasiddhi 対訳</h1>
<p class="lede">Maṇḍanamiśra（マンダナミシュラ）『ブラフマ・シッディ』の全文を、サンスクリット原文（デーヴァナーガリー）・和訳・解説の形で%d冊に分けて読みます。本文は省略していません（全%dブロック）。はじめての方は、<a href="../brahmasiddhi_kaidai/index.html">図解</a>で話の筋をつかんでから読むのがおすすめです。</p>
<table>
<thead><tr><th>冊</th><th>題</th><th>章</th><th>詩節</th><th>刊本</th><th>科段</th></tr></thead>
<tbody>%s</tbody>
</table>
<p class="lede">原文は S. Kuppuswami Sastri 校訂本（Madras 1937）にもとづく <a href="https://gretil.sub.uni-goettingen.de/gretil/corpustei/sa_mandanamizra-brahmasiddhi.xml">GRETIL 電子テキスト</a>（入力 Diwakar Acharya、CC BY-NC-SA 4.0）です。刊本の OCR と機械で照らし合わせ、脱落などは刊本によって補いました。全文字を目で照合したものではなく、訳にも「試読」とした箇所があります。Śaṅkhapāṇi（シャンカパーニ）の注は、<a href="../brahmasiddhi_sankhapani_taiyaku/index.html">注の対訳</a>に分けて載せています。各ブロックの「注」から、対応する箇所へ移れます。</p>
</main>
</body>
</html>
'''%(FONT,tx,len(P),len(order),''.join('<tr><td>%d</td><td><a href="part%02d.html">%s</a></td><td>%s</td><td>%s</td><td>%s</td><td><a href="../brahmasiddhi-kadan.html#k%s">%s</a></td></tr>'%(p['n'],p['n'],p['t'],p['ch'],p['vs'].replace('詩節 ',''),pp(p['a'],p['z'],''),p['ks'][0].replace('.','-'),p['ks'][0]+('' if p['ks'][0]==p['ks'][1] else '–'+p['ks'][1])) for p in P)))
json.dump({'b%02d-%d'%(b['part'],b['b']):b['no'] for b in order},open(S+'/blocks.json','w'))
print('items',cnt,'levels',mx,'blocks',len(order),'parts',len(P),'bars',pc)
