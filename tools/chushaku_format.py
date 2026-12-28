"""NVTT 全訳（nvtt_zenyaku_*.html）を対訳フォーマットへ変換する。訳文・原文・id は変えない。
使い方: python3 chushaku_format.py 入力.html 出力.html [リンクの基準URL]"""
import re, sys, os
from html import escape
from bs4 import BeautifulSoup
from nbh_format import HERE, FONTS, inner, heads, rng
from nvtt_intro import INTRO as NVTT_INTRO

KIND = {'nbh': ('NBh', 'バーシュヤ'), 'nv': ('NV', 'ヴァールッティカ'), 'nvtt': ('NVTT', 'タートパリヤ・ティーカー'), 'nvtp': ('NVTP', 'タートパリヤ・パリシュッディ')}
CONF = {'nvtt': dict(
    ab='NVTT', h1='Nyāyavārttika&shy;tātparyaṭīkā', title='Nyāyavārttikatātparyaṭīkā', deva='न्यायवार्त्तिकतात्पर्यटीका', index='nvtt_index.html', kaidai='nvtt_kaidai/zu{:02d}.html',
    sub='ヴァーチャスパティ・ミシュラ『タートパリヤ・ティーカー』を、原文・和訳・解説でテキスト順に読む', intro=NVTT_INTRO, others='NBh・NV・NVTP',
    who='Vācaspatimiśra（ヴァーチャスパティ・ミシュラ）<br><small>ウッディヨータカラ『ニヤーヤ・ヴァールッティカ』（NV）への註釈の著者</small>',
    text='A. Thakur 校訂本（1996）の頁による<br><small>GRETIL の電子テキストをデーヴァナーガリーに転写し、校訂本と照合した</small>')}

GUIDE_VARS = '''
.guide{--rule:var(--line);--rule-light:var(--line);--ink-soft:var(--muted);--card-bg:var(--card);--note-bg:var(--band);--point-bg:var(--gold-soft);--ground:var(--paper);--ok-color:var(--ans);--it-color:var(--jati)}
'''

def short(t): return re.sub(r'^第[\d–・〜～]+スートラ：', '', t)
def is_sutra_title(t): return bool(re.match(r'第[\d–・〜～]+スートラ$', t))
def kind(a): return re.match(r'(?:\.\./)?(nbh|nvtt|nvtp|nv)[_/]', a['href']).group(1)
def label(a): return re.sub(r'\s*→$', '', re.sub(r'^(NV対訳|(NBh|NVTT|NVTP) 全訳) ', '', inner(a)))

def buttons(links):
    out = []
    for k, (ab, name) in KIND.items():
        g = [a for a in links if kind(a) == k]
        if g: out.append(f'<div class="col {k}">' + ''.join(f'<a href="{escape(a["href"])}"><b>{ab}　{name}</b>{label(a)}</a>' for a in g) + '</div>')
    return '<div class="xbtns"><p class="cap">同じスートラを他の注釈で読む</p><div class="row">' + ''.join(out) + '</div></div>\n' if out else ''

def convert(path, base=''):
    name = os.path.basename(path); C = CONF[name.split('_')[0]]
    soup = BeautifulSoup(open(path, encoding='utf-8').read(), 'lxml')
    hj = soup.select_one('.header-jp').get_text('\n').split('\n')
    chapter, scope = hj[0].strip(), hj[1].strip()
    st = {'cur': int(re.search(r'p\.(\d+)', scope).group(1)), 'nb': 0, 'notes': 0}

    def walk(d, depth, sec):
        """details を順にたどり、(目次の項目, HTML) を返す"""
        num, title, sk = heads(d); num = re.sub(r'^99', '結', num)
        node = dict(id=d['id'], num=num, title=title, sk=sk, subs=[], used=[])
        html, blk = [], None
        def flush():
            nonlocal blk
            if blk is None: return
            links = blk['links']
            html.append(blk['head'] + ''.join(blk['notes']) + (
                '<div class="plinks">' + ''.join(f'<a class="{kind(a)}" href="{escape(a["href"])}"><b>{KIND[kind(a)][0]}</b>{label(a)} →</a>' for a in links) + '</div>' if links else '') + '\n</div>')
            blk = None
        if depth == 1: pass
        elif is_sutra_title(title): html.append(f'<div class="anchor" id="{d["id"]}"></div>')
        else:
            h = 'h4' if depth == 2 else 'h5'
            html.append(f'<{h} class="sub-h" id="{d["id"]}"><span class="snum">{num}</span>{escape(title)}<span class="sk">{escape(sk)}</span></{h}>')
        for ch in d.select_one(':scope>.body').find_all(True, recursive=False):
            c = ch['class']
            if ch.name == 'details':
                flush(); sub, h = walk(ch, depth + 1, sec); node['subs'].append(sub); node['used'] += sub['used']; html.append(h)
            elif c[0] == 'gist':
                if depth > 1: flush(); html.append(f'<div class="point"><span class="lbl">要旨</span><p>{inner(ch)}</p></div>')
            elif c[0] == 'xref' and len(c) > 1:
                if depth > 1: flush(); sec['pend'].append(ch); 
                if depth > 1 and ch.find_next_sibling(True) is not None and 'xref-' not in ' '.join(ch.find_next_sibling(True).get('class', [])):
                    html.append(buttons([a for x in sec['pend'] for a in x.find_all('a')])); sec['pend'] = []
            elif c[0] == 'xref':
                assert blk, d['id']; blk['links'] += ch.find_all('a')
            elif c[0] == 'tnote':
                assert blk, d['id']; st['notes'] += 1
                n = BeautifulSoup(str(ch), 'lxml').div; lab = '解説' + n.select_one('.tnote-h').extract().get_text().strip().removeprefix('ノート')
                if re.match(r'\d+行', n.get_text().strip()):
                    blk['notes'].append('<div class="nt">' + re.sub(r'^<p>(.*)</p>$', r'\1', inner(n), flags=re.S) + '</div>')
                else: blk['notes'].append(f'<div class="exp"><span class="lbl">{lab}</span>{inner(n)}</div>')
            elif c[0] == 'guide': flush(); html.append(str(ch))
            elif c[0] in ('seg', 'sutra'):
                flush(); s = c[0] == 'sutra'
                src, tr = (ch.select_one('.sutra-text'), ch.select_one('.sutra-jp')) if s else (ch.select_one('.seg-sa'), ch.select_one('.seg-ja'))
                ps = [int(p.get_text()[2:]) for p in src.select('.pg')]; first = src.select_one('.pg')
                lead = first is not None and not ''.join(str(x) for x in first.previous_siblings).strip()
                span = (ps if lead else [st['cur']] + ps) if ps else [st['cur']]
                st['cur'] = span[-1]; node['used'] += span
                if s and sec['ns']: ref = sec['nums'].pop(0) if sec['nums'] else sec['ns']
                elif s: ref = f'{C["ab"]}（偈）'
                else: ref = f'{C["ab"]} ad {sec["ns"]}' if sec['ns'] else C['ab']
                st['nb'] += 1
                blk = dict(head=f'<div class="mula{" sutra" if s else ""}" id="b{st["nb"]}">\n  <span class="ref">{ref} · {rng(span)}</span>\n'
                           f'  <div class="src deva" lang="sa">{inner(src)}</div>\n  <div class="tr">{inner(tr)}</div>', notes=[], links=[])
            else: raise ValueError(c)
        flush()
        return node, '\n'.join(html)

    secs, body = [], []
    for l1 in soup.select('details.lv1'):
        num, title, sk = heads(l1); ns = sk if sk.startswith('NS ') else ''
        m = re.match(r'NS (\d+\.\d+)\.(\d+)(?:–(\d+))?$', sk); nums = []
        if m:
            nums = [f'NS {m[1]}.{i}' for i in range(int(m[2]), int(m[3] or m[2]) + 1)]
            if len(nums) != len(l1.select('.sutra')): nums = []
        sec = dict(ns=ns, nums=nums, pend=[])
        node, html = walk(l1, 1, sec); secs.append(node)
        b1 = l1.select_one(':scope>.body'); g = b1.select_one(':scope>.gist')
        xs = b1.select(':scope>.xref[class*="xref-"]') or l1.select('.xref[class*="xref-"]')
        body.append(f'<section id="{node["id"]}" class="wrap">\n  <div class="sec-head"><span class="sec-no">{node["num"]}</span><h2>{escape(short(title))}</h2>'
                    f'<span class="sub"><span class="pg">{escape(ns or sk)}</span><span class="pg">{rng(node["used"])}</span></span></div>\n'
                    + buttons([a for x in xs for a in x.find_all('a')])
                    + (f'<div class="point"><span class="lbl">要旨</span><p>{inner(g)}</p></div>\n' if g else '') + html + '\n</section>\n')

    nav = [a for a in soup.select_one('.pnav').find_all('a') if a['href'] != C['index']]
    prev = next((a for a in nav if '前へ' in a.get_text()), None); nxt = next((a for a in nav if '次へ' in a.get_text()), None)
    chip = lambda h, t, c='': f'<li><a href="{h}"{c}>{t}</a></li>'
    few = len(secs) <= 2                       # スートラが少ない頁は、下の層を地図と目次に出す
    top = [n for s in secs for n in (s['subs'] or [s])] if few else secs
    z = int(re.search(r'_(\d+)', name).group(1))
    toc = [chip(C['index'], '目次へ', ' class="chp"'), chip(C['kaidai'].format(z), '図解へ', ' class="chp"')]
    if prev: toc.append(chip(prev['href'], '← 前へ'))
    toc += [chip('#intro', '入口'), chip('#map', '全体の地図'), chip('#kada', '科段')]
    toc += [chip('#' + n['id'], f'<b>{n["num"]}</b>{escape(short(n["title"]))}') for n in top]
    if nxt: toc.append(chip(nxt['href'], '次へ →'))
    rows = ''.join(f'<tr><td class="num">{n["num"]}</td><td class="k"><a href="#{n["id"]}">{escape(short(n["title"]))}</a></td>'
                   + ('' if few else f'<td class="num">{escape(n["sk"]) if n["sk"].startswith("NS") else "—"}</td>')
                   + f'<td class="num">{rng(n["used"])}</td><td class="sm">{"・".join(escape(x["title"]) for x in n["subs"] if not is_sutra_title(x["title"])) or "—"}</td></tr>\n' for n in top)
    def ol(ns, lv): return '<ol>' + ''.join(f'<li class="l{lv}"><a href="#{n["id"]}"><span class="n">{n["num"]}</span>{escape(n["title"])}</a><span class="s">{escape(n["sk"])}</span>' + (ol(n['subs'], lv + 1) if n['subs'] else '') + '</li>' for n in ns) + '</ol>'
    css = ''.join(open(os.path.join(HERE, f), encoding='utf-8').read() for f in ('taiyaku_format.css', 'taiyaku_extra.css'))
    if soup.select_one('.guide'):                # 図入りの補説は元の様式を引き継ぐ
        css += GUIDE_VARS + '\n'.join(l for l in str(soup.head).split('\n') if l.startswith('.guide')) + '\n'
    ends = '<div class="wrap pnav">' + (f'<a href="{prev["href"]}">{inner(prev)}</a>' if prev else '<span></span>') + f'<a href="{C["index"]}">目次</a>' + (f'<a href="{nxt["href"]}">{inner(nxt)}</a>' if nxt else '<span></span>') + '</div>'
    page = f'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{C["title"]} 対訳　{chapter}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{escape(FONTS)}">
<style>
{css}</style>
</head>
<body>
<nav class="toc" aria-label="目次">
  <ol>{"".join(toc)}</ol>
</nav>

<header class="hero wrap">
  <div class="eyebrow">ニヤーヤを読む</div>
  <h1>{C["h1"]}</h1>
  <p class="deva-title" lang="sa">{C["deva"]}</p>
  <p class="sub">{C["sub"]}</p>
  <span class="sample">全訳　{chapter}</span>
  {C["intro"][name]}
</header>

<main>
<section id="intro" class="first wrap">
  <div class="sec-head"><h2 style="grid-column:1/-1">まず30秒で</h2></div>
  <dl class="facts">
    <div><dt>註釈</dt><dd>{C["who"]}</dd></div>
    <div><dt>このページの範囲</dt><dd>{chapter}<br><small>{scope}</small></dd></div>
    <div><dt>本文</dt><dd>{C["text"]}</dd></div>
    <div><dt>この対訳</dt><dd>{st["nb"]}のブロック<br><small>スートラと註釈を区別して並べた</small></dd></div>
  </dl>

  <h3>このページの読み方</h3>
  <div class="howto">
    <div><b>番号</b>各ブロック左上の <span class="ia">NS 1.1.2</span> の形はスートラ、<span class="ia">{C["ab"]} ad NS 1.1.2</span> の形はそのスートラに対する註釈。<span class="ia">p.</span> は刊本の頁</div>
    <div><b>原文</b>デーヴァナーガリー。スートラは金色の線、註釈は青緑の線のブロック。<span class="pg">p.61</span> は刊本の頁の変わり目</div>
    <div><b>和訳</b>原文の下、点線から後。〔　〕は訳者の補い、（　）は言い換え・原語</div>
    <div><b>解説</b>灰色の欄。論の流れ、術語、論敵、典拠の短い説明。「注」は本文についての注記</div>
    <div><b>他の注釈へ</b>見出しの下のボタンから、同じスートラに対する {C["others"]} の訳へ移る。ブロックの末尾の小さなボタンは、その箇所に対する註釈へ移る</div>
  </div>
</section>

<section id="map" class="wrap">
  <div class="sec-head"><h2 style="grid-column:1/-1">全体の地図</h2><span class="sub">右の列はその中の小見出し</span></div>
  <div class="tbl min">
    <table>
      <thead><tr><th>節</th><th>見出し</th>{"" if few else "<th>スートラ</th>"}<th>頁</th><th>小見出し</th></tr></thead>
      <tbody>
{rows}      </tbody>
    </table>
  </div>
</section>

<section id="kada" class="wrap kada">
  <div class="sec-head"><h2 style="grid-column:1/-1">詳しい科段</h2><span class="sub">項目をクリックすると本文のその箇所へ移る</span></div>
  <details open><summary>科段を開く／閉じる</summary>
  {ol(secs, 1)}
  </details>
</section>

{"".join(body)}
{ends}
<footer class="wrap">
  <p><strong>テキストについて</strong>　{inner(soup.footer)}</p>
</footer>
</main>
</body>
</html>
'''
    if base: page = re.sub(r'href="(?!https?:|#)', f'href="{base}', page)
    return page

if __name__ == '__main__':
    out = convert(sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else '')
    open(sys.argv[2], 'w', encoding='utf-8').write(out)
