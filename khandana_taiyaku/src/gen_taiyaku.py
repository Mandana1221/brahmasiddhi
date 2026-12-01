import re, sys, html, os
D = os.path.dirname(os.path.abspath(__file__))
OUT = '/home/user/brahmasiddhi/khandana_taiyaku'
os.makedirs(OUT, exist_ok=True)
S = os.path.dirname(D)
nm = open(S + '/nm_part1.html', encoding='utf-8').read()
STYLE = nm[nm.index('<style>'):nm.index('</style>') + 8]
STYLE = STYLE.replace('</style>', 'a{color:var(--sid)}\nh1,h2,h3,h4,nav.toc a,.ja,.note{overflow-wrap:anywhere}\n.titlebox{font-family:var(--f-sa);text-align:center;font-size:1.45rem;line-height:2}\n.sa{font-size:1.4rem;line-height:2.1}\n</style>')
HEAD = '''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans:ital,wght@0,400;0,500;0,700;1,400&family=Noto+Sans+JP:wght@400;500;700&family=Noto+Serif:ital,wght@0,400;0,600;1,400&family=Noto+Serif+Devanagari:wght@400;600&family=Shippori+Mincho+B1:wght@600;800&display=swap">
''' + STYLE + '\n</head>\n<body>\n<div class="wrap">\n'

# parts plan: (file, label, theme, pages, contents)
PLAN = [
 ('part01', '序分・1.1–1.2', '序分と論争の土台', '1–40', '帰敬偈と本書の効用／論争に認識手段の実在の承認は要らない／非実在でも取り決めは原因になる'),
 ('part02', '1.3–1.6', '意識は自ら輝く', '41–68', '自照説／行為と対象・対象と主体の関係／仏教徒とブラフマン論者の違い'),
 ('part03', '1.7–1.8', '不二と聖典', '68–121', '不二の認識手段は聖典／知覚は差異をとらえない／4種の差異の否定'),
 ('part04', '1.9–1.12', '否定の論法と「経験」の否定', '122–169', '否定の論法の使い方／「真実」の語の否定／経験性という普遍の否定／再認識の分析'),
 ('part05', '1.13–1.16', '「記憶とは別」の否定と偶然に正しい認識', '169–215', '記憶とは別であること／相互非存在と関係非存在／記憶の定義／偶然に正しい認識'),
 ('part06', '1.17–1.23', '「正しい認識」の別の定義', '216–248', '如実な経験・完全な把握・誤りのない経験・齟齬のない経験・打ち消されない経験など'),
 ('part07', '1.24–1.26', '手段・作用', '249–295', '手段であること・作用・結果から外れないこと'),
 ('part08', '1.27（前半）', '知覚(1)', '296–326', '知覚の定義(1)(2)と、定義を述べることの意味'),
 ('part09', '1.27（後半）', '知覚(2)', '326–364', '「直接知であること」の諸案(3)〜(22)の否定'),
 ('part10', '1.28–1.29', '推論・遍充', '365–399', '推論の定義・遍充の定義と遍充をとらえる手段'),
 ('part11', '1.30–1.32', '付帯条件・主題', '399–422', '付帯条件・主題・主題に属すること'),
 ('part12', '1.33–1.34', '類比・言葉', '422–447', '類比の定義・信頼できる人と「語」の定義'),
 ('part13', '1.35–1.36', '要請・非認識', '448–462', '要請と非認識の定義'),
 ('part14', '1.37–1.38', '不成立・矛盾', '463–488', '誤った理由1・2：不成立と矛盾'),
 ('part15', '1.39', '不確定', '488–508', '誤った理由3：不確定（逸脱をもつもの）'),
 ('part16', '1.40', '対立推論', '508–532', '誤った理由4：対立推論'),
 ('part17', '1.41', '打ち消し・第1章の結び', '532–548', '誤った理由5：打ち消し／「それ以外」の否定／第1章の奥書'),
 ('part18', '2.1–2.3', '主張の放棄・すり替え・矛盾', '549–565', '敗北の判定基準1〜3'),
 ('part19', '2.4–2.5', '投げ返し・自説からの逸脱', '565–590', '投げ返しと自説からの逸脱'),
 ('part20', '第3章', '代名詞の意味', '591–599', '「何」の意味と問いの成り立たなさ'),
 ('part21', '4.1–4.3', '存在・非存在・限定されたもの', '600–619', '存在・非存在・限定されたものの定義'),
 ('part22', '4.4–4.8', '実体・普遍・関係・基体', '620–649', '実体と属性・普遍・特殊・関係・基体'),
 ('part23', '4.9', '対象と主体の関係', '650–667', '対象と主体の関係の定義'),
 ('part24', '4.10', '差異', '667–703', '差異の定義'),
 ('part25', '4.11–4.12', '原因・現在', '703–734', '原因であること・現在であることなど'),
 ('part26', '4.13–4.14', '疑い・存在と非存在の矛盾', '734–752', '疑いの定義・存在と非存在の矛盾'),
 ('part27', '4.15–4.16', '仮定的推論', '752–776', '仮定的推論一般・個々の仮定的推論'),
 ('part28', '4.17–4.20', '他の仮定的推論と結び', '777–792', '対象の違いによる仮定的推論・誤りの区分・否定の論法・結び'),
]

mula = open('/home/user/brahmasiddhi/khandana_mula_deva.txt', encoding='utf-8').read()
def norm(s):
    s = re.sub(r'=== p\.\d+ ===', ' ', s)
    s = s.replace('-\n', '').replace('‌', '').replace('‍', '')
    s = re.sub(r'[\s\-–—]+', '', s)
    s = s.replace('(nomūlaonthispage)', '')
    s = s.replace('॥', '').replace('।', '').replace("'", '').replace('‘', '').replace('’', '')
    return s
NM = norm(mula)

def esc_keep(s):  # allow simple inline tags we wrote
    return s

def build(src):
    lines = open(src, encoding='utf-8').read().split('\n')
    meta = {}; items = []; cur = None
    for ln in lines:
        if not ln.strip(): continue
        if ln.startswith('@'):
            k, _, v = ln[1:].partition(' ')
            f = [x.strip() for x in v.split('|')]
            if k == 'meta': meta.update(file=f[0], label=f[1], theme=f[2], pages=f[3])
            elif k == 'lede': meta['lede'] = v
            elif k == 'kaisetsu': meta['kaisetsu'] = v
            elif k == 'sec': items.append(('sec', f)); cur = None
            elif k == 'title': items.append(('title', f)); cur = None
            elif k == 'h3': items.append(('h3', f)); cur = None
            elif k == 'u': cur = {'f': f, 'SA': '', 'JA': '', 'NOTE': ''}; items.append(('u', cur))
            continue
        m = re.match(r'(SA|JA|NOTE): ?(.*)', ln)
        if m and cur is not None:
            cur[m.group(1)] = m.group(2)
        elif cur is not None:
            raise SystemExit('stray line: ' + ln[:60])
    # check SA
    bad = 0
    for t, x in items:
        if t == 'u':
            sa = x['SA']
            chunks = [c for c in re.split(r'\s*\(बन्धन\)\s*|[0-9०-९]+\.\s', sa) if c.strip()]
            for c in chunks:
                if norm(c) not in NM:
                    # locate first mismatch
                    n = norm(c); lo = 0
                    for L in range(10, len(n) + 1, 10):
                        if n[:L] in NM: lo = L
                        else: break
                    print('SA mismatch', x['f'][0], '...', n[max(0, lo - 10):lo + 30]); bad += 1
    return meta, items, bad

def kcls(k): return {'p': 'k-p', 's': 'k-s', 'n': 'k-n'}[k]
TAG = {'p': '<span class="tag p">相手</span>', 's': '<span class="tag s">応答</span>', 'n': '<span class="tag n">補説</span>'}
def aid(n): return n.replace('.', '-')

def render(meta, items):
    i = [p[0] for p in PLAN].index(meta['file'])
    prev = PLAN[i - 1] if i > 0 else None
    nxt = PLAN[i + 1] if i + 1 < len(PLAN) else None
    out = HEAD.replace("{title}", f"カンダナ対訳 {meta['label']}")
    out += '<p class="back"><a href="index.html">対訳の目次</a>　｜　<a href="../khandana_kadan.html">科段</a>　｜　<a href="../%s">解説</a>　｜　<a href="../index.html">原典研究の書庫</a></p>\n' % meta['kaisetsu']
    out += f'''<header>
  <p class="eyebrow">Śrīharṣa · Khaṇḍanakhaṇḍakhādya · {html.escape(meta['label'])}</p>
  <h1>カンダナカンダカーディヤ 対訳　{html.escape(meta['label'])}</h1>
  <p class="lede">{meta['lede']}</p>
</header>
<div class="box">
  <strong>このページの読み方</strong>
  <ul>
    <li>各単元は「原文（左）→ 和訳（右）→ 解説（下）」の順です。狭い画面では上から順に並びます。</li>
    <li>単元の番号は<a href="../khandana_kadan.html">科段</a>の番号と一致しています。〔p.〕は底本の印刷頁です。</li>
    <li>左の色の帯は、<span class="tag p">相手</span>相手（主にニヤーヤ）の主張、<span class="tag s">応答</span>シュリーハルシャの応答・自説、<span class="tag n">補説</span>偈・見出し・補足、を表します。</li>
    <li>和訳の（　）は補った語、〔反論〕〔応答〕は本文の問答を分かりやすくするために補った印です。術語は IAST で記しています。</li>
  </ul>
</div>
<div class="box">
  <strong>原文について</strong>
  <p style="margin:.4rem 0 0">底本は Chowkhamba Vidyabhawan 版（Svāmī Yogīndrānanda 校訂）です。原文は、本文（mūla）のOCRテキストをもとに、注釈の混入を除き、一部は原書の画像で確認したものです。校訂本ではありません。和訳と解説は、サンスクリット本文だけに基づく試訳です。</p>
</div>
'''
    # toc
    toc = '<nav class="toc box" aria-label="目次"><strong>目次</strong><ol>'
    open_sec = False
    for t, x in items:
        if t == 'sec':
            if open_sec: toc += '</ol></li>'
            toc += f'<li><a href="#c{aid(x[0])}"><span class="no">{x[0]}</span>{x[1]}</a> <span class="pg">{x[2]}</span><ol>'
            open_sec = True
        elif t == 'h3':
            toc += f'<li><a href="#c{aid(x[0])}"><span class="no">{x[0]}</span>{x[2]}</a></li>'
    toc += '</ol></li></ol></nav>\n'
    out += toc
    body = ''; in_sec = False
    for t, x in items:
        if t == 'sec':
            if in_sec: body += '</section>\n'
            body += f'<section class="chap" id="c{aid(x[0])}"><h2><span class="no">{x[0]}</span>{x[1]} <span class="pg">pp. {x[2]}</span></h2>\n'
            in_sec = True
        elif t == 'title':
            body += f'<div class="box"><div class="titlebox" lang="sa">{x[1]}</div><p class="note" style="margin-top:.6rem"><span class="pg">{x[0]}</span>　{x[2]}</p></div>\n'
        elif t == 'h3':
            pg = x[3]; pp = 'pp.' if '–' in pg else 'p.'
            body += f'<h3 id="c{aid(x[0])}" class="{kcls(x[1])}"><span class="no">{x[0]}</span>{TAG[x[1]]}{x[2]} <span class="pg">{pp} {pg}</span></h3>\n'
        elif t == 'u':
            f = x['f']; pg = f[3]; pp = 'pp.' if '–' in pg else 'p.'
            note = f'<div class="note"><span class="lbl">解説</span>{x["NOTE"]}</div>' if x['NOTE'] else ''
            body += f'''<article class="unit {kcls(f[1])}" id="u{aid(f[0])}">
<header><span class="no">{f[0]}</span><h4>{f[2]}</h4><span class="pg">{pp} {pg}</span></header>
<div class="cols"><div class="sa" lang="sa">{re.sub(r" +([।॥])", "\u00a0\\1", x['SA'])}</div><div class="ja"><p>{x['JA']}</p></div></div>{note}</article>
'''
    body += '</section>\n'
    out += body
    out += '<p class="note" style="margin-top:3rem">原文はOCRをもとに整えたもので、校訂本ではありません。和訳と解説は試訳です。</p>\n'
    l = f'<a href="{prev[0]}.html">← {prev[1]}</a>' if prev else '<span></span>'
    if nxt and os.path.exists(os.path.join(D, nxt[0] + '.src')):
        r = f'<a href="{nxt[0]}.html">{nxt[1]} →</a>'
    else:
        r = '<span></span>'
    out += f'<p class="back" style="display:flex;justify-content:space-between;margin-top:2rem">{l}<span>{r}</span></p>\n</div>\n</body>\n</html>\n'
    return out

def index():
    out = HEAD.replace("{title}", 'カンダナ全文対訳')
    out += '<p class="back"><a href="../index.html">← 原典研究の書庫</a>　｜　<a href="../khandana_kadan.html">科段</a>　｜　解説：<a href="../khandana_kaisetsu_1.html">第1章</a>・<a href="../khandana_kaisetsu_2.html">第2章</a>・<a href="../khandana_kaisetsu_3.html">第3章</a>・<a href="../khandana_kaisetsu_4.html">第4章</a></p>\n'
    out += '''<header>
  <p class="eyebrow">Śrīharṣa · Khaṇḍanakhaṇḍakhādya</p>
  <h1>カンダナカンダカーディヤ 全文対訳</h1>
  <p class="lede">シュリーハルシャ『カンダナカンダカーディヤ』の本文（mūla）を、デーヴァナーガリーの原文と和訳で単元ごとに並べ、解説を付けた対訳です。番号は<a href="../khandana_kadan.html">科段</a>の番号と一致しています。科段の順に、部ごとに公開していきます。</p>
</header>
<div class="tbl"><table>
<thead><tr><th>部</th><th>科段</th><th>主題</th><th>頁</th><th>内容</th></tr></thead>
<tbody>
'''
    for f, lab, th, pg, ct in PLAN:
        ok = os.path.exists(os.path.join(D, f + '.src'))
        name = f'<a href="{f}.html">{f[-2:].lstrip("0")}</a>' if ok else f[-2:].lstrip('0')
        st = '' if ok else '<br><span class="pg">準備中</span>'
        out += f'<tr><td>{name}</td><td>{lab}</td><td>{th}{st}</td><td>{pg}</td><td>{ct}</td></tr>\n'
    out += '''</tbody></table></div>
<div class="box">
  <strong>原文と和訳について</strong>
  <p style="margin:.4rem 0 0">底本は Chowkhamba Vidyabhawan 版（Svāmī Yogīndrānanda 校訂）です。原文は本文（mūla）のOCRテキストを整えたもので、注釈は含みません。和訳と解説は、サンスクリット本文だけに基づく試訳です。頁は底本の印刷頁です。</p>
</div>
</div>
</body>
</html>
'''
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(out)

total_bad = 0
for f, *_ in PLAN:
    src = os.path.join(D, f + '.src')
    if not os.path.exists(src): continue
    meta, items, bad = build(src)
    a, b = re.findall(r'\d+', meta['pages'])[:2]
    seg = mula[mula.index('=== p.%s ===' % a):mula.index('=== p.%d ===' % (int(b) + 1))].replace('(no mūla on this page)', '')
    rest = norm(seg)
    for t, x in items:
        txt = x['SA'] if t == 'u' else (x[1] if t == 'title' else None)
        if txt:
            for c in re.split(r'\s*\(बन्धन\)\s*', txt):
                n = norm(c)
                if n in rest: rest = rest.replace(n, '|', 1)
    rest = re.sub(r'\|+', '|', rest).strip('|')
    print(f, 'uncovered:', [r[:40] + ('…' if len(r) > 40 else '') + f'({len(r)})' for r in rest.split('|') if r])
    total_bad += bad
    open(os.path.join(OUT, f + '.html'), 'w', encoding='utf-8').write(render(meta, items))
    print(f, 'units', sum(1 for t, _ in items if t == 'u'), 'bad', bad)
index()
