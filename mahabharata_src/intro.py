#!/usr/bin/env python3
"""マハーバーラタの「1時間でわかる」「要約ガイド」「目次と内容梗概」を作る。
本文は intro/hour.txt・guide.txt。[[巻.章.節|文字]]＝対訳へのリンク、{{q 巻.章.節 説明}}＝訳文の引用、{{t 巻.章.節}}＝訳文だけ。
引用と章の要旨は ja*.txt から取るので、訳を直したら実行し直す。"""
import re,os,json,html,glob
H=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(H);rd=lambda p:open(f'{H}/{p}',encoding='utf-8').read()
META={int(k):v for k,v in json.loads(rd('meta.json')).items()};KJ='一二三四五六七八九十';kan=lambda n:KJ[n-1] if n<=10 else '十'+KJ[n-11]
FILE={};VID=set();FIRST={};NV={b:0 for b in META}
for f in sorted(glob.glob(R+'/mahabharata_b??*_bilingual.html')):
    b=int(re.search(r'_b(\d\d)',f)[1]);t=open(f,encoding='utf-8').read();fn=os.path.basename(f)
    for c in re.findall(r'id="s(\d+)"',t): FILE[b,int(c)]=fn
    v=re.findall(r'id="v(\d+-[^"]+)"',t);VID|={(b,x) for x in v};NV[b]+=len(v);FIRST.setdefault(b,[]).append(fn)
JA={};SUM={b:{} for b in META}
for b in META:
    for l in rd(f'ja{b}.txt').split('\n'):
        if l.startswith('# '): c,s=l[2:].split('|',1);c=int(c);SUM[b][c]=s
        elif '|' in l: n,s=l.split('|',1);JA[b,c,n]=s
NC={b:len(SUM[b]) for b in META};TC,TV=sum(NC.values()),sum(NV.values())
def href(r):
    a=r.split('.');b,c=int(a[0]),int(a[1]);f=FILE[b,c]
    if len(a)==2: return f'{f}#s{c}'
    assert (b,f'{c}-{a[2]}') in VID,r
    return f'{f}#v{c}-{a[2]}'
def txt(r):
    a=r.split('.');s=JA[int(a[0]),int(a[1]),a[2]]
    s=re.sub(r'^[『「]|[』」]$','',s) if s.count('『')!=s.count('』') or s.startswith('『') and s.endswith('』') else s
    s=s.replace('『','“').replace('』','”') if False else s
    return re.sub('、$','……',html.escape(s))
def expand(t):
    t=re.sub(r'\[\[([\d.]+)\|(.*?)\]\]',lambda m:f'<a href="{href(m[1])}">{m[2]}</a>',t)
    def q(m):
        b,c,n=m[1].split('.');return f'<blockquote class="q">「{txt(m[1])}」<cite><a href="{href(m[1])}">第{b}巻 {c}章{n}節（{m[2]}）</a></cite></blockquote>'
    t=re.sub(r'\{\{q ([\d.]+) (.*?)\}\}',q,t)
    return re.sub(r'\{\{t ([\d.]+)\}\}',lambda m:txt(m[1]),t)
FOOT=lambda s,x:'<div class="navrow">'+''.join(f'<a class="pill" href="{u}">{n}</a>' for u,n in (('mahabharata_1hour.html','1時間でわかるマハーバーラタ'),('mahabharata_guide.html','読みやすい要約ガイド'),('mahabharata_synopsis.html','目次と内容梗概'),('mahabharata_kadan.html','詳しい科段'),('mahabharata_complete_bilingual.html','全十八巻の対訳'),('index.html','原典研究の書庫')) if u!=x)+'</div>'+s
def page(out,css,title,desc,h1,skt,intro,stats,nav,body,foot):
    open(f'{R}/{out}','w',encoding='utf-8').write(f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+JP:wght@400;600;700&family=Noto+Serif:ital,wght@0,400;0,600;1,400&display=swap">
<link rel="stylesheet" href="iast-fonts.css">
<style>{rd('intro/'+css)}</style>
</head>

<body>
<header class="mast" id="top"><div class="mast-in">
<div class="crumb"><a href="index.html">原典研究の書庫</a> ／ <a href="mahabharata_complete_bilingual.html">マハーバーラタ 梵和対訳</a></div>
<h1>{h1}</h1><div class="skt">{skt}</div>
<p class="intro">{intro}</p>
<div class="stats">{stats}</div>{nav}
</div></header>{body}<footer class="foot">{FOOT(foot,out)}</footer>
<script>(function(){{try{{var t=localStorage.getItem('mbh-theme');if(t)document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}}})();</script>
</body>
</html>
''')
STAT=f'<span><b>18</b>巻</span><span><b>{TC:,}</b>章</span><span><b>{TV:,}</b>詩節</span>'
# ---- 要約ガイド
EV={1:'物語の由来、王子たちの誕生と成長、紫膠の家、ドラウパディーの婿選び',2:'祭祀の栄光、骰子の賭け、ドラウパディーへの辱め、追放',3:'森の十二年。ナラ王、サーヴィトリーなどの物語、夜叉の問い',4:'身分を隠した十三年目、キーチャカ殺し、牛をめぐる戦い',5:'味方集め、和平の使者クリシュナ、カルナの選択',6:'『バガヴァッド・ギーター』、第1〜10日、ビーシュマが倒れる',7:'第11〜15日。アビマニユ、ジャヤドラタ、ガトートカチャ、ドローナの死',8:'第16・17日。兄弟の争いと和解、カルナの死',9:'第18日。シャリヤの死、棍棒の決闘',10:'アシュヴァッターマンの夜襲',11:'戦場での女たちの嘆き、カルナの素性',12:'即位と、ビーシュマの教え（王の法・災いの法・解脱の法）',13:'施しと行いの教え、ビーシュマの昇天',14:'アヌギーター、パリクシットの誕生、馬の祭祀',15:'老王たちの森への隠棲と死、死者との一夜',16:'クリシュナの一族の滅びと、クリシュナの死',17:'最後の旅と、一匹の犬',18:'天界と地獄、再会と結び'}
def books():
    return '<div class="tw"><table class="t">\n<tr><th class="c">巻</th><th>巻名</th><th class="r">章</th><th class="r">詩節</th><th>主なできごと</th></tr>\n'+'\n'.join(f'<tr><td class="c no"><a href="#k{b}">{b}</a></td><td>{META[b][0]}<br><span class="sk">{META[b][2]}</span></td><td class="r">{NC[b]}</td><td class="r">{NV[b]:,}</td><td>{EV[b]}</td></tr>' for b in META)+f'\n<tr class="sum"><td class="c" colspan="2">合計</td><td class="r">{TC:,}</td><td class="r">{TV:,}</td><td></td></tr>\n</table></div>'
def kh(m):
    b=int(m[1]);v=META[b];l=FIRST[b]
    ln=f'<a href="{l[0]}">対訳を読む</a>'+('（'+'・'.join(f'<a href="{f}">{i}</a>' for i,f in enumerate(l,1))+'）' if len(l)>1 else '')
    return f'<h3 class="kh" id="k{b}">第{kan(b)}巻　{v[0]}（{v[1]}）</h3>\n<p class="kmeta">{NC[b]}章・{NV[b]:,}詩節 ｜ {ln} ｜ <a href="mahabharata_synopsis.html#k{b}">章ごとの梗概</a> ｜ <a href="mahabharata_b{b:02}_kadan.html">詳しい科段</a></p>'
g=rd('intro/guide.txt');g=re.sub(r'\{\{kh (\d+)\}\}',kh,g).replace('{{books}}',books())
g=g.replace('{{read}}','<div class="tw"><table class="t">\n<tr><th>巻</th><th class="r">章</th><th class="r">詩節</th><th>読む</th></tr>\n'+'\n'.join(f'<tr><td>第{b}巻　{META[b][0]}</td><td class="r">{NC[b]}</td><td class="r">{NV[b]:,}</td><td>'+' ・ '.join(f'<a href="{f}">'+(f'第{min(c for (x,c),y in FILE.items() if y==f)}〜{max(c for (x,c),y in FILE.items() if y==f)}章' if len(FIRST[b])>1 else '対訳を読む')+'</a>' for f in FIRST[b])+'</td></tr>' for b in META)+'\n</table></div>')
nav='\n<div class="navrow" style="margin-top:1.2rem">'+''.join(f'<a class="pill" href="#k{b}">第{b}巻</a>' for b in META)+'</div>'
page('mahabharata_guide.html','guide.css','マハーバーラタ 読みやすい要約ガイド','マハーバーラタ全十八巻のあらすじを、人物表・図・表を交えて一般向けにまとめたガイド。','マハーバーラタ<small>読みやすい要約ガイド</small>','Mahābhārata · kathāsāra','従兄弟どうしの争い、骰子の賭け、森での歳月、十八日間の大戦、そして勝者たちの最後の旅——インドの大叙事詩の全十八巻を、人物表や図を交えて順にたどります。各巻から原文と日本語訳の対訳へ進むことができます。',STAT,nav,'<main class="wrap read">\n'+expand(g)+'\n</main>','底本：プネー批判校訂版の電子テキスト。各巻のあらすじは、本サイトの日本語訳の本文にもとづいています。引用は、本サイトの訳文です。')
# ---- 1時間
COL={**{b:'var(--accent)' for b in META},**{b:'#a9432f' for b in range(6,11)},12:'#a8834e',13:'#a8834e'}
strip='<div class="strip" role="img" aria-label="'+'、'.join(f'第{b}巻{NV[b]}' for b in META)+'詩節">'+''.join(f'<div style="flex:{NV[b]};background:{COL[b]}">{b if NV[b]>1100 else ""}</div>' for b in META)+'</div>'
wr=sum(NV[b] for b in range(6,11))/TV;te=(NV[12]+NV[13])/TV
cap=f'最も長いのは第12巻（{NV[12]:,}詩節）、最も短いのは第17巻（{NV[17]}詩節）。大戦の5巻で全体の約{wr*100:.0f}％、教えの2巻で約{te*100:.0f}％を占める。数字のない細い帯は、第10・11巻と第15〜18巻。'
bars='<div class="tw"><table class="t">\n<tr><th>巻</th><th>巻名</th><th class="r">章</th><th class="r">詩節</th><th>分量</th></tr>\n'+''.join(f'<tr><td class="nm">第{b}巻</td><td>{META[b][0]} <span class="sk">{META[b][2]}</span></td><td class="r">{NC[b]}</td><td class="r">{NV[b]:,}</td><td style="width:26%"><span class="bar" style="width:{NV[b]/max(NV.values())*100:.1f}%;background:{COL[b]}"></span></td></tr>' for b in META)+f'\n<tr><td class="nm">計</td><td></td><td class="r">{TC:,}</td><td class="r">{TV:,}</td><td></td></tr>\n</table></div>'
S=['kar ma ṇye vā dhi kā ras te','mā pha le ṣu ka dā ca na','mā kar ma pha la he tur bhūr','mā te saṅ go ’stva kar ma ṇi']
syl='<div class="hd"></div>'+''.join(f'<div class="hd">{i}</div>' for i in range(1,9))+''.join(f'<div class="h">第{i}パーダ</div>'+''.join(f'<div class="{"k" if i%2==0 and j in(4,5,6) else ""}">{x}</div>' for j,x in enumerate(p.split())) for i,p in enumerate(S,1))
SC={1:('争いの始まり','婿選びと弓の試し',179),2:('争いの始まり','ドラウパディーの問い',60),3:('追放の十三年','夜叉の問答',297),4:('追放の十三年','アルジュナ、正体を明かす',39),5:('和平の決裂','カルナの答え',139),6:('大戦 第1〜10日','ギーター（23〜40章）',23),7:('大戦 第11〜15日','アビマニユの死',48),8:('大戦 第16・17日','沈む車輪',66),9:('大戦 第18日','棍棒の決闘',57),10:('大戦の夜','眠る陣営への夜襲',8),11:('戦いのあと','戦場のガーンダーリー',16),12:('教え','王位をめぐる論争',7),13:('教え','死はだれのせいか',1),14:('治世','黄金のマングース',93),15:('治世','死者との一夜',41),16:('終わり','クリシュナの死',5),17:('終わり','犬を捨てない王',3),18:('終わり','地獄の声',2)}
AB={1:'クル王家の由来と、王子たちの成長。五人を妬むドゥルヨーダナは紫膠の家に火を放たせるが、五人は逃れ、弓の試しに勝ってドラウパディーを妻とする。',2:'ユディシュティラは祭祀で王の上に立つが、骰子の賭けで王国も妻も失う。ドラウパディーは集会場で辱められ、一家は追放される。',3:'森での十二年。アルジュナは神々から武器を得る。聖地をめぐる旅の中で、ナラ王、ラーマ、サーヴィトリーの物語が語られる。',4:'六人は召し使いに身をやつして、マツヤ国の王宮で十三年目を過ごす。牛を奪いに来た大軍を、アルジュナが一人で破る。',5:'約束の年が過ぎても王国は返されない。クリシュナの和平の使いも退けられ、カルナは弟たちと戦う道を選ぶ。',6:'身内と戦うことをためらうアルジュナに、クリシュナが『ギーター』を説く。十日目、祖父ビーシュマが矢の床に倒れる。',7:'車輪の陣で若いアビマニユが殺され、アルジュナは仇を討つ。戦いは夜まで続き、偽りの知らせで師ドローナが死ぬ。',8:'カルナが総大将となる。ビーマはドゥフシャーサナの血を飲み、アルジュナは、車輪を大地に呑まれたカルナを討つ。',9:'シャリヤが死に、軍は滅びる。湖に隠れたドゥルヨーダナは、ビーマとの決闘で、反則の一撃により腿を砕かれる。',10:'父の仇を討とうとするアシュヴァッターマンが、眠る陣営を襲い、ドラウパディーの五人の息子らを皆殺しにする。',11:'女たちが戦場で亡骸を捜して泣く。ガーンダーリーはクリシュナを呪い、クンティーはカルナがわが子だと明かす。',12:'王位を厭うユディシュティラが説得されて即位し、矢の床のビーシュマから、国の治め方と解脱の道を学ぶ。最も長い巻。',13:'施し、祖霊祭、害さないことなどの教えが続く。教え終えたビーシュマは、太陽が北へ向かう時を待って世を去る。',14:'罪を清める馬の祭祀。死んで生まれた跡継ぎパリクシットを、クリシュナが生き返らせる。',15:'老王夫妻とクンティーが森に入る。戦死者たちが一夜だけよみがえり、やがて三人は森の火の中で世を去る。',16:'呪いによって、クリシュナの一族が酒宴で殺し合う。クリシュナも猟師の矢を受けて、天に帰る。',17:'五人とドラウパディーは国を譲って旅立ち、次々に倒れる。残ったユディシュティラは、犬を捨てることを拒む。',18:'天界で宿敵の栄華を、地獄で弟たちの苦しみを見る。それは最後の試しで、やがて皆が再会する。'}
cards='<div class="books">'+''.join(f'<div class="bk"><div class="no">第{kan(b)}巻・{SC[b][0]}</div><h4>{META[b][0]}</h4><p>{AB[b]}</p><div class="key">名場面：[[{b}.{SC[b][2]}|{SC[b][1]}]]</div><a href="{FIRST[b][0]}">対訳を読む →</a></div>' for b in META)+'</div>'
def svg():
    N=[];P=[];T=[]
    def n(t,x,y,w,k=''): N.append(f'<g class="nd {k}"><rect x="{x-w/2}" y="{y-17}" width="{w}" height="34" rx="7"/><text x="{x}" y="{y}">{t}</text></g>')
    def p(d,c='fam'): P.append(f'<path class="{c}" d="{d}"/>')
    def l(t,x,y,c='',a=''): T.append(f'<text class="el {c}" x="{x}" y="{y}"{a}>{t}</text>')
    for x,y,w,h,t in ((14,14,872,232,'クルの王家（上の世代）'),(14,274,362,312,'カウラヴァとその味方'),(400,274,486,312,'パーンダヴァとその味方')): P.append(f'<rect class="rg" x="{x}" y="{y}" width="{w}" height="{h}" rx="12"/>');T.append(f'<text class="rgt" x="{x+14}" y="{y+(24 if y<100 else 300)}">{t}</text>')
    n('ガンガー（河の女神）',118,68,168);n('シャンタヌ王',290,68,110);n('サティヤヴァティー',470,68,140);n('ヴィヤーサ（聖仙）',690,68,150)
    p('M202 68 H235 M345 68 H400 M540 68 H615');l('婚前の子',577,60,a=' text-anchor="middle"')
    p('M218 68 V118');n('ビーシュマ',190,135,96,'k');p('M372 68 V118');n('ヴィチトラヴィーリヤ',372,135,160);l('子のないまま死ぬ',460,139)
    p('M690 85 V168 M235 168 H690 M235 168 V188 M400 168 V188 M520 168 V188');l('跡継ぎをもうける',700,130)
    n('ガーンダーリー',92,205,118);n('ドリタラーシュトラ',239,205,152,'k');n('ヴィドゥラ',400,205,88);n('パーンドゥ',520,205,92);n('クンティー',650,205,94);n('マードリー',790,205,94)
    p('M151 205 H163 M566 205 H603 M697 205 H743');l('妃',720,197,a=' text-anchor="middle"');l('妃',584,197,a=' text-anchor="middle"')
    p('M157 205 V300 M92 300 H262 M92 300 V313 M262 300 V313');n('ドゥルヨーダナ',92,330,118,'e');n('ドゥフシャーサナ',262,330,130);l('百人の息子',168,294)
    n('ユディシュティラ',470,330,124,'k');n('ビーマ',572,330,60);n('アルジュナ',652,330,82,'k');n('ナクラ',736,330,64);n('サハデーヴァ',827,330,98)
    p('M650 222 V300 M470 300 H652 M470 300 V313 M572 300 V313 M652 300 V313 M790 222 V300 M736 300 H827 M736 300 V313 M827 300 V313')
    p('M630 222 V262 H388 V425 H352');l('ひそかに産んだ長子',398,257,a=' text-anchor="start"')
    n('カルナ',310,425,80,'e');n('シャクニ',82,425,84);p('M82 408 V347');l('母の兄弟',90,385)
    p('M282 408 L125 347','ally');l('親友',222,378,'a')
    n('ドローナ（師）',92,520,116);n('アシュヴァッターマン',276,520,156);p('M150 520 H198');l('子',174,512,a=' text-anchor="middle"')
    p('M470 347 V376 H827 V347 M572 347 V376 M640 347 V376 M736 347 V376 M480 376 V408','ally');l('五人の共通の妻',492,394,'a')
    n('ドラウパディー',480,425,118,'k');n('スバドラー',668,425,92);n('クリシュナ',812,425,92,'k');p('M668 347 V408','ally');p('M714 425 H766');l('妹',740,417,a=' text-anchor="middle"')
    n('ドルパダ王',480,520,92);p('M480 503 V442');l('娘',488,476);n('アビマニユ',668,520,92);p('M668 503 V442');l('子',676,476)
    p('M812 408 L690 345','ally');l('友・御者',778,386,'a')
    p('M327 330 H408','foe');l('対立',392,322,'f',' text-anchor="middle"')
    return '<svg class="rel" viewBox="0 0 900 600" role="img" aria-labelledby="relt"><title id="relt">主要人物の関係図</title>'+''.join(P)+''.join(T)+''.join(N)+'</svg>'
h=rd('intro/hour.txt')
for k,v in (('strip',strip),('stripcap',cap),('bars',bars),('syl',syl),('svg',svg()),('cards',cards)): assert '{{'+k+'}}' in h;h=h.replace('{{'+k+'}}',v)
page('mahabharata_1hour.html','hour.css','1時間でわかるマハーバーラタ','インドの叙事詩マハーバーラタを、図と表で1時間で理解するための大学初年次向け解説。','1時間でわかるマハーバーラタ<small>図と表で読む、インドの大叙事詩</small>','Mahābhārata · an introduction in six lessons','大学1年生を想定した入門解説です。6つのレッスン（合計約60分）で、作品の成り立ち、人物関係、あらすじ、主な論点、アジアへの広がりまでを図と表でたどります。',f'<span><b>6</b>レッスン</span><span><b>60</b>分</span><span>原典：全18巻・{TC:,}章・{TV:,}詩節</span>','','<main class="wrap read">\n'+expand(h)+'\n</main>','本文の引用・章番号は、プネー批判校訂版の電子テキストと、本サイトの日本語訳によります。')
# ---- 梗概
o=['<main class="wrap"><nav class="kanda-nav" aria-label="巻">']+[f'<a class="pill" href="#k{b}">第{b}巻 {META[b][0]}</a>' for b in META]+['</nav>'];cnt=0
for b,v in META.items():
    ln=' ・ '.join(f'<a href="{f}">{"この巻の対訳を読む →" if len(FIRST[b])==1 else f"対訳（{i}）"}</a>' for i,f in enumerate(FIRST[b],1))
    o.append(f'<section class="kanda" id="k{b}"><div class="kh"><div class="no">第{kan(b)}巻</div><h2>{v[0]}　<span style="font-size:.7em;font-weight:600;color:var(--text-2)">{v[1]}</span></h2><div class="skt">{v[2]}</div><p>{v[3]}</p><div class="meta"><span>{NC[b]}章・{NV[b]:,}詩節</span>{ln}<a href="mahabharata_b{b:02}_kadan.html">詳しい科段</a></div></div>')
    pv=[l[1:].split('|') for l in rd(f'kadan/{b}.txt').split('\n') if l.startswith('=')];cs=sorted(SUM[b])
    st=[int(x[0]) for x in pv];assert st[0]==cs[0]
    for i,x in enumerate(pv):
        c2=[c for c in cs if c>=st[i] and (i+1==len(pv) or c<st[i+1])];sk=f'{x[2]}　' if x[2] else ''
        o.append(f'<div class="pv"><h3>{x[1]}<small>{sk}第{c2[0]}{"〜"+str(c2[-1]) if len(c2)>1 else ""}章</small></h3>'+(f'<p>{x[3]}</p>' if len(x)>3 and x[3] else '')+'</div><ol class="sl">')
        for c in c2: cnt+=1;o.append(f'<li><span class="n"><a href="{FILE[b,c]}#s{c}">{c}</a></span><span>{html.escape(SUM[b][c])}</span></li>')
        o.append('</ol>')
    o.append('<a class="top" href="#top">▲ ページの先頭へ</a></section>')
assert cnt==TC==1995,cnt
page('mahabharata_synopsis.html','synopsis.css','マハーバーラタ 目次と内容梗概','マハーバーラタ全十八巻1,995章の目次と、各章の内容梗概。','マハーバーラタ<small>目次と内容梗概</small>','Mahābhārata · adhyāyānukramaṇī',f'全十八巻・{TC:,}章のそれぞれについて、何が起こるかを短くまとめました。章番号を押すと、その章の対訳（原文と日本語訳）に移ります。物語の流れを先に知りたい方は「<a href="mahabharata_guide.html" style="color:#cfe0cc">読みやすい要約ガイド</a>」をどうぞ。',STAT,'','\n'.join(o)+'\n</main>','章ごとの梗概は、各章の本文（日本語訳）にもとづいて作成しました。小見出しは伝統的な「小篇」の区分によりますが、境目は刊本と照合していません。第8・14・16〜18巻の小見出しは、内容によって付けたものです。底本：プネー批判校訂版の電子テキスト。')
for f in ('guide','1hour','synopsis'):
    t=open(f'{R}/mahabharata_{f}.html',encoding='utf-8').read();assert '{{' not in t and '[[' not in t,f;print(f,len(t.encode())//1024,'KB',cap if f=='1hour' else '')
