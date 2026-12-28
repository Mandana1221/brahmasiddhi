"""NBh 全訳（nbh_zenyaku_*.html）を対訳フォーマットへ変換する。訳文・原文・id（#n1, #n1-2）は変えない。
使い方: python3 nbh_format.py 入力.html 出力.html [リンクの基準URL]"""
import re, sys, os
from html import escape
from bs4 import BeautifulSoup

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = 'https://fonts.googleapis.com/css2?family=Shippori+Mincho+B1:wght@600;800&family=Zen+Kaku+Gothic+New:wght@400;500;700&family=Gentium+Book+Plus:ital,wght@0,400;0,700;1,400&family=Noto+Serif+Devanagari:wght@400;600&display=swap'
KIND = {'nv': ('NV', 'ヴァールッティカ'), 'nvtt': ('NVTT', 'タートパリヤ・ティーカー'), 'nvtp': ('NVTP', 'タートパリヤ・パリシュッディ')}
# ページごとの紹介文
INTRO = {
 'nbh_zenyaku_01a.html': '<p>「認識手段によって対象が理解されるとき、活動が効果をもつので、認識手段は有意味である」——この一文から『ニヤーヤ・バーシュヤ』は始まります。このページでは，序につづいて，<strong>十六の句義</strong>の真実の知から至福があること（1.1.1），誤った知から苦までが順に除かれて解脱があること（1.1.2），そして<strong>四つの認識手段</strong>（知覚・推論・類比・言葉）の定義（1.1.3–1.1.8）を読みます。</p>',
}

def inner(el): return el.decode_contents().strip()
def heads(d):
    s = d.find('summary', recursive=False)
    t = s.select_one('.ttl'); sk = t.select_one('.sk')
    k = sk.get_text().strip() if sk else ''
    title = t.get_text().strip()
    return s.select_one('.num').get_text().strip(), title[:-len(k)].strip() if k else title, k
def short(t): return re.sub(r'^第[\d–]+スートラ：', '', t)
def rng(a): return '' if not a else (f'p.{a[0]}' if a[0] == a[-1] else f'pp.{a[0]}–{a[-1]}')

def buttons(xrefs):
    if not xrefs: return ''
    out = []
    for x in xrefs:
        k = next(c[5:] for c in x['class'] if c.startswith('xref-'))
        ab, name = KIND[k]
        out.append(f'<div class="col {k}">' + ''.join(
            f'<a href="{escape(a["href"])}"><b>{ab}　{name}</b>{re.sub(r"^(NV対訳|NVTT 全訳|NVTP 全訳) ", "", inner(a))}</a>' for a in x.find_all('a')) + '</div>')
    return '<div class="xbtns"><p class="cap">同じスートラを他の注釈で読む</p><div class="row">' + ''.join(out) + '</div></div>\n'

def convert(path, base=''):
    name = os.path.basename(path)
    soup = BeautifulSoup(open(path, encoding='utf-8').read(), 'lxml')
    hj = soup.select_one('.header-jp').get_text('\n').split('\n')
    chapter, scope = hj[0].strip(), hj[1].strip()
    pages = re.search(r'p\.(\d+)', scope).group(1)
    cur = int(pages); nblock = 0; secs = []; body = []
    for l1 in soup.select('details.lv1'):
        num, title, sk = heads(l1); b1 = l1.select_one(':scope>.body')
        ns = sk if sk.startswith('NS ') else ''
        subs, html, used, seen = [], [], [], False
        for l2 in b1.select(':scope>details.lv2'):
            n2, t2, k2 = heads(l2); subs.append((l2['id'], n2, t2, k2))
            only_sutra = bool(re.match(r'第\d+スートラ$', t2))
            if only_sutra: html.append(f'<div class="anchor" id="{l2["id"]}"></div>')
            else: html.append(f'<h4 class="sub-h" id="{l2["id"]}"><span class="snum">{n2}</span>{escape(t2)}<span class="sk">{escape(k2)}</span></h4>')
            for ch in l2.select_one(':scope>.body').find_all(True, recursive=False):
                c = ch['class'][0]
                if c == 'xref': html.append(buttons([ch])); continue
                assert c in ('seg', 'sutra'), c
                sa, ja = (('.seg-sa', '.seg-ja') if c == 'seg' else ('.sutra-text', '.sutra-jp'))
                src, tr = ch.select_one(sa), ch.select_one(ja)
                ps = [int(p.get_text()[2:]) for p in src.select('.pg')]
                first = src.select_one('.pg')
                lead = first is not None and not ''.join(str(x) for x in first.previous_siblings).strip()
                span = (ps if lead else [cur] + ps) if ps else [cur]
                cur = span[-1]; used += span
                if c == 'sutra': seen = True; ref = ns
                else: ref = ('NBh ad ' + ns) if ns and seen else ('NBh　' + ns + ' への導入' if ns else 'NBh')
                nblock += 1
                html.append(f'<div class="mula{" sutra" if c == "sutra" else ""}" id="b{nblock}">\n  <span class="ref">{ref} · {rng(span)}</span>\n'
                            f'  <div class="src deva" lang="sa">{inner(src)}</div>\n  <div class="tr">{inner(tr)}</div>\n</div>')
        g = b1.select_one(':scope>p.gist')
        secs.append(dict(id=l1['id'], num=num, title=title, sk=sk, pp=rng(used), subs=subs))
        body.append(f'<section id="{l1["id"]}" class="wrap">\n  <div class="sec-head"><span class="sec-no">{num}</span><h2>{escape(short(title))}</h2>'
                    f'<span class="sub"><span class="pg">{escape(ns) or "序"}</span><span class="pg">{rng(used)}</span></span></div>\n'
                    + buttons(b1.select(':scope>.xref'))
                    + (f'<div class="point"><span class="lbl">要旨</span><p>{inner(g)}</p></div>\n' if g else '') + '\n'.join(html) + '\n</section>\n')
    nav = [a for a in soup.select_one('.pnav').find_all('a') if a['href'] != 'nbh_index.html']
    prev = next((a for a in nav if '前' in a.get_text()), None); nxt = next((a for a in nav if '次' in a.get_text()), None)
    chip = lambda h, t, c='': f'<li><a href="{h}"{c}>{t}</a></li>'
    z = int(re.search(r'_(\d+)', name).group(1))
    toc = [chip('nbh_index.html', '目次へ', ' class="chp"'), chip(f'nyayabhasya_kaidai/zu{z:02d}.html', '図解へ', ' class="chp"')]
    if prev: toc.append(chip(prev['href'], '← 前へ'))
    toc += [chip('#intro', '入口'), chip('#map', '全体の地図'), chip('#kada', '科段')]
    toc += [chip('#' + s['id'], f'<b>{s["num"]}</b>{escape(short(s["title"]))}') for s in secs]
    if nxt: toc.append(chip(nxt['href'], '次へ →'))
    rows = ''.join(f'<tr><td class="num">{s["num"]}</td><td class="k"><a href="#{s["id"]}">{escape(short(s["title"]))}</a></td><td class="num">{escape(s["sk"]) if s["sk"].startswith("NS") else "—"}</td>'
                   f'<td class="num">{s["pp"]}</td><td class="sm">{"・".join(escape(t) for _, _, t, _ in s["subs"] if not re.match(r"第[0-9]+スートラ$", t)) or "—"}</td></tr>\n' for s in secs)
    kada = '<ol>' + ''.join(f'<li class="l1"><a href="#{s["id"]}"><span class="n">{s["num"]}</span>{escape(s["title"])}</a><span class="s">{escape(s["sk"])}</span><ol>'
                 + ''.join(f'<li class="l2"><a href="#{i}"><span class="n">{n}</span>{escape(t)}</a><span class="s">{escape(k)}</span></li>' for i, n, t, k in s['subs']) + '</ol></li>' for s in secs) + '</ol>'
    css = open(os.path.join(HERE, 'taiyaku_format.css'), encoding='utf-8').read()
    ends = '<div class="wrap pnav">' + (f'<a href="{prev["href"]}">{prev.decode_contents()}</a>' if prev else '<span></span>') + '<a href="nbh_index.html">目次</a>' + (f'<a href="{nxt["href"]}">{nxt.decode_contents()}</a>' if nxt else '<span></span>') + '</div>'
    page = f'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Nyāyabhāṣya 対訳　{chapter}</title>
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
  <h1>Nyāyabhāṣya</h1>
  <p class="deva-title" lang="sa">न्यायभाष्यम्</p>
  <p class="sub">ヴァーツヤーヤナ『ニヤーヤ・バーシュヤ』を，原文・和訳でテキスト順に読む</p>
  <span class="sample">全訳　{chapter}</span>
  {INTRO.get(name, "")}
</header>

<main>
<section id="intro" class="first wrap">
  <div class="sec-head"><h2 style="grid-column:1/-1">まず30秒で</h2></div>
  <dl class="facts">
    <div><dt>註釈</dt><dd>Vātsyāyana（ヴァーツヤーヤナ）<br><small>『ニヤーヤ・スートラ』（NS）に対する現存最古の註釈の著者</small></dd></div>
    <div><dt>このページの範囲</dt><dd>{chapter}<br><small>{scope}</small></dd></div>
    <div><dt>本文</dt><dd>A. Thakur 校訂本（1997）<br><small>OCR による。脚注の異読は省いた</small></dd></div>
    <div><dt>この対訳</dt><dd>{nblock}のブロック<br><small>スートラとバーシュヤを区別して並べた</small></dd></div>
  </dl>

  <h3>このページの読み方</h3>
  <div class="howto">
    <div><b>番号</b>各ブロック左上の <span class="ia">NS 1.1.1</span> の形はスートラ，<span class="ia">NBh ad NS 1.1.1</span> の形はそのスートラに対するバーシュヤ。<span class="ia">p.</span> は刊本の頁</div>
    <div><b>原文</b>デーヴァナーガリー。スートラは金色の線，バーシュヤは青緑の線のブロック。<span class="pg">p.2</span> は刊本の頁の変わり目</div>
    <div><b>和訳</b>原文の下，点線から後。〔　〕は訳者の補い，（　）は言い換え・原語</div>
    <div><b>他の注釈へ</b>各スートラの見出しの下のボタンから，同じスートラに対する NV・NVTT・NVTP の訳へ移る</div>
  </div>
</section>

<section id="map" class="wrap">
  <div class="sec-head"><h2 style="grid-column:1/-1">全体の地図</h2><span class="sub">スートラごとに分けた。右の列はその中の小見出し</span></div>
  <div class="tbl min">
    <table>
      <thead><tr><th>節</th><th>見出し</th><th>スートラ</th><th>頁</th><th>小見出し</th></tr></thead>
      <tbody>
{rows}      </tbody>
    </table>
  </div>
</section>

<section id="kada" class="wrap kada">
  <div class="sec-head"><h2 style="grid-column:1/-1">詳しい科段</h2><span class="sub">項目をクリックすると本文のその箇所へ移る</span></div>
  <details open><summary>科段を開く／閉じる</summary>
  {kada}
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
