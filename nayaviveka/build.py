#!/usr/bin/env python3
"""Build the Nayaviveka bilingual pages from nayaviveka/src/*.txt.

Source format (one file per part, partNN.txt):
  @part NN | 短い名前 | 見出し | 対象スートラ | 頁範囲 | 説明（1行）
  @sec id | 番号 | 見出し | サンスクリット見出し | 頁範囲
  @h id | 番号 | 見出し | サンスクリット見出し        (小見出し, h3)
  @hh id | 番号 | 見出し | サンスクリット見出し       (さらに下位, h4)
  @b ラベル | 頁                                     本文（散文）
  @v ラベル | 頁                                     本文（偈、行ごと）
  @s ラベル | 頁                                     スートラ
  @q ラベル | 頁                                     引用
  本文行（デーヴァナーガリー）
  >> 和訳の段落
  ?? 解説の段落
  !! 注（OCR・本文の問題など）
Lines starting with # are comments.
"""
import html, re, sys, os, glob

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
OUT = os.path.join(HERE, 'out', 'nayaviveka_taiyaku')
CSS = open(os.path.join(SRC, 'style.css')).read()

# ---------- Devanagari -> IAST ----------
V = {'अ':'a','आ':'ā','इ':'i','ई':'ī','उ':'u','ऊ':'ū','ऋ':'ṛ','ॠ':'ṝ','ऌ':'ḷ','ए':'e','ऐ':'ai','ओ':'o','औ':'au'}
M = {'ा':'ā','ि':'i','ी':'ī','ु':'u','ू':'ū','ृ':'ṛ','ॄ':'ṝ','ॢ':'ḷ','े':'e','ै':'ai','ो':'o','ौ':'au'}
C = {'क':'k','ख':'kh','ग':'g','घ':'gh','ङ':'ṅ','च':'c','छ':'ch','ज':'j','झ':'jh','ञ':'ñ','ट':'ṭ','ठ':'ṭh','ड':'ḍ','ढ':'ḍh','ण':'ṇ',
     'त':'t','थ':'th','द':'d','ध':'dh','न':'n','प':'p','फ':'ph','ब':'b','भ':'bh','म':'m','य':'y','र':'r','ल':'l','ळ':'ḻ','व':'v',
     'श':'ś','ष':'ṣ','स':'s','ह':'h'}
O = {'ं':'ṃ','ः':'ḥ','ँ':'m̐','ऽ':"'",'।':'|','॥':'||','०':'0','१':'1','२':'2','३':'3','४':'4','५':'5','६':'6','७':'7','८':'8','९':'9'}

def iast(s):
    out = []; i = 0
    while i < len(s):
        ch = s[i]
        if ch in C:
            out.append(C[ch]); n = s[i+1] if i+1 < len(s) else ''
            if n == '्': i += 2; continue
            if n in M: out.append(M[n]); i += 2; continue
            out.append('a'); i += 1; continue
        if ch in V: out.append(V[ch])
        elif ch in O: out.append(O[ch])
        elif ch == '्': pass
        else: out.append(ch)
        i += 1
    return ''.join(out)

# ---------- parse ----------
def parse(path):
    part = None; items = []; cur = None
    for raw in open(path, encoding='utf-8'):
        line = raw.rstrip('\n')
        if not line.strip() or line.startswith('#'):
            continue
        if line.startswith('@'):
            tag, _, rest = line[1:].partition(' ')
            f = [x.strip() for x in rest.split('|')]
            if tag == 'part':
                part = dict(no=f[0], short=f[1], title=f[2], sutra=f[3], pages=f[4], desc=f[5] if len(f) > 5 else '')
                cur = None
            elif tag in ('sec', 'h', 'hh'):
                items.append(dict(kind=tag, id=f[0], num=f[1], title=f[2], skt=f[3] if len(f) > 3 else '', pages=f[4] if len(f) > 4 else ''))
                cur = None
            elif tag in ('b', 'v', 's', 'q'):
                cur = dict(kind=tag, ref=f[0], pg=f[1] if len(f) > 1 else '', src=[], tr=[], exp=[], nt=[])
                items.append(cur)
            else:
                raise SystemExit(f'{path}: unknown tag {tag}')
            continue
        if cur is None:
            raise SystemExit(f'{path}: text outside block: {line[:40]}')
        if line.startswith('>>'): cur['tr'].append(line[2:].strip())
        elif line.startswith('??'): cur['exp'].append(line[2:].strip())
        elif line.startswith('!!'): cur['nt'].append(line[2:].strip())
        else: cur['src'].append(line.strip())
    return part, items

def deva_html(lines, verse):
    t = (('<br>'.join(html.escape(l) for l in lines)) if verse else html.escape(' '.join(lines)))
    t = t.replace('⟨', '<span class="lac">⟨').replace('⟩', '⟩</span>')
    t = re.sub(r'॥\s*([०-९]+)\s*॥', lambda m: f'॥ {m.group(1)} ॥', t)
    return t

def jp(p, tr=False):
    p = p.replace('、', '，')
    return p.replace('。', '．') if tr else p

def block_html(b, bid):
    cls = {'b': 'mula', 'v': 'mula sutra', 's': 'mula sutra root', 'q': 'mula quote'}[b['kind']]
    pg = f' <span class="pg">{html.escape(b["pg"])}</span>' if b['pg'] else ''
    o = [f'<div class="{cls}" id="{bid}">', f'  <span class="ref">{html.escape(b["ref"])}{pg}</span>']
    verse = b['kind'] in ('v', 's') or (b['kind'] == 'q' and len(b['src']) > 1 and all('।' in l or '॥' in l for l in b['src']))
    o.append(f'  <div class="src deva" lang="sa">{deva_html(b["src"], verse)}</div>')
    if b['kind'] in ('v', 's'):
        o.append('<div class="src ia vi" lang="sa-Latn">' + '<br>'.join(html.escape(iast(l)) for l in b['src']) + '</div>')
    if b['tr']:
        o.append('  <div class="tr">' + ''.join(f'<p>{jp(p, True)}</p>' for p in b['tr']) + '</div>')
    if b['nt']:
        o.append(''.join(f'<div class="nt">{p}</div>' for p in b['nt']))
    if b['exp']:
        o.append('<div class="exp"><span class="lbl">解説</span>' + ''.join(f'<p>{jp(p)}</p>' for p in b['exp']) + '</div>')
    o.append('</div>')
    return '\n'.join(o)

HEAD = '''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho+B1:wght@600;800&family=Zen+Kaku+Gothic+New:wght@400;500;700&family=Gentium+Book+Plus:ital,wght@0,400;0,700;1,400&family=Noto+Serif+Devanagari:wght@400;600&display=swap">
<style>
{css}
</style>
</head>
<body>
'''

FOOT = '''<footer class="wrap">
  <p><strong>テキストについて</strong>　底本：<i>Nayaviveka of Bhavanātha Miśra with the Vivekatattva of Ravideva [Tarkapāda]</i>, ed. S. K. Ramanatha Sastri, Madras University Sanskrit Series 12, Madras: University of Madras, 1937。このページの本文は同書のOCRテキスト（archive.org 2015.368378）から Bhavanātha の本文だけを取り出し、明らかなOCRの誤りを直したもの。頁番号（p.）は同書の本文の頁。⟨　⟩はOCRで欠けた・崩れた箇所を前後と註から補ったもの。</p>
  <p>和訳と解説はこのページのために作成した試訳である。Ravideva の註『ヴィヴェーカタットヴァ』は訳出していないが、本文の区切りと読みの確認に用い、解説で適宜参照した。</p>
  <p><a href="../nayaviveka_guide.html">図解 ナヤヴィヴェーカ</a>　／　<a href="../index.html">トップ</a></p>
</footer>
'''

def sec_head(it):
    pg = f' <span class="pg">{html.escape(it["pages"])}</span>' if it['pages'] else ''
    skt = f'<span class="ia" lang="sa-Latn">{html.escape(it["skt"])}</span>' if it['skt'] else ''
    return f'<div class="sec-head"><span class="sec-no">{it["num"]}</span><h2>{it["title"]}</h2><span class="sub">{skt}{pg}</span></div>'

def build():
    os.makedirs(OUT, exist_ok=True)
    parts = []
    for p in sorted(glob.glob(os.path.join(SRC, 'part*.txt'))):
        part, items = parse(p)
        parts.append((part, items))
    bno = 0
    allheads = []   # (partno, item)
    pages = []
    for idx, (part, items) in enumerate(parts):
        fn = f'part{part["no"]}.html'
        secs = [it for it in items if it['kind'] == 'sec']
        nav = ['<nav class="toc" aria-label="目次">', '  <ol>', '    <li><a class="chp" href="index.html">目次</a></li>']
        for s in secs:
            nav.append(f'    <li><a href="#{s["id"]}"><b>{s["num"]}</b>{s["title"][:12]}{"…" if len(s["title"]) > 12 else ""}</a></li>')
        nav += ['  </ol>', '</nav>']
        body = []
        body.append(f'''<header class="hero wrap">
  <div class="eyebrow">ナヤヴィヴェーカを読む　{html.escape(part["short"])}</div>
  <h1>Nayaviveka</h1>
  <p class="deva-title" lang="sa">नयविवेकः</p>
  <p class="sub">{part["title"]}</p>
  <span class="sample">{html.escape(part["sutra"])}　{html.escape(part["pages"])}</span>
  <p>{part["desc"]}</p>
</header>
<main>''')
        open_sec = False; first = True
        for it in items:
            if it['kind'] == 'sec':
                if open_sec: body.append('</section>')
                body.append(f'<section id="{it["id"]}" class="wrap{" first" if first else ""}">')
                body.append(sec_head(it)); open_sec = True; first = False
                allheads.append((fn, it))
            elif it['kind'] in ('h', 'hh'):
                tag = 'h3' if it['kind'] == 'h' else 'h4'
                skt = f' <span class="sk"><i>{html.escape(it["skt"])}</i></span>' if it['skt'] else ''
                body.append(f'<{tag} class="sub-h" id="{it["id"]}"><span class="snum">{it["num"]}</span>{it["title"]}{skt}</{tag}>')
                allheads.append((fn, it))
            else:
                bno += 1
                body.append(block_html(it, f'b{bno}'))
        if open_sec: body.append('</section>')
        prev = f'<a href="part{parts[idx-1][0]["no"]}.html">← {html.escape(parts[idx-1][0]["short"])}</a>' if idx > 0 else '<a href="index.html">← 目次</a>'
        nxt = f'<a href="part{parts[idx+1][0]["no"]}.html">{html.escape(parts[idx+1][0]["short"])} →</a>' if idx + 1 < len(parts) else '<a href="index.html">目次 →</a>'
        body.append(f'<div class="wrap pager">{prev}{nxt}</div>')
        body.append('</main>')
        doc = HEAD.format(title=f'Nayaviveka 対訳 {part["short"]}', css=CSS) + '\n'.join(nav) + '\n' + '\n'.join(body) + '\n' + FOOT + '</body>\n</html>\n'
        open(os.path.join(OUT, fn), 'w', encoding='utf-8').write(doc)
        pages.append((part, fn, secs, sum(1 for it in items if it['kind'] in 'bvsq')))
    # ---------- index ----------
    intro = open(os.path.join(SRC, 'intro.html'), encoding='utf-8').read()
    rows = []
    for part, fn, secs, n in pages:
        rows.append(f'<tr class="grp"><td colspan="4"><a href="{fn}">{html.escape(part["short"])}　{part["title"]}</a></td></tr>')
        for s in secs:
            rows.append(f'<tr><td class="num">§{s["num"]}</td><td class="k"><a href="{fn}#{s["id"]}">{s["title"]}</a></td><td class="num">{html.escape(s["pages"])}</td><td class="sm"><i>{html.escape(s["skt"])}</i></td></tr>')
    kada = []
    for part, fn, secs, n in pages:
        kada.append(f'<li class="l1"><a href="{fn}"><span class="n">{html.escape(part["short"])}</span>{part["title"]}</a><ol>')
        for f2, it in allheads:
            if f2 != fn: continue
            lvl = {'sec': 'l2', 'h': 'l3', 'hh': 'l3'}[it['kind']]
            skt = f'<span class="s">{html.escape(it["skt"])}</span>' if it['skt'] else ''
            pad = ' style="margin-left:1.2em"' if it['kind'] == 'hh' else ''
            kada.append(f'<li class="{lvl}"{pad}><a href="{fn}#{it["id"]}"><span class="n">{it["num"]}</span>{it["title"]}</a>{skt}</li>')
        kada.append('</ol></li>')
    total = sum(n for *_, n in pages)
    nav = ['<nav class="toc" aria-label="目次">', '  <ol>', '    <li><a href="#intro">入口</a></li>', '    <li><a href="#map">全体の地図</a></li>', '    <li><a href="#kada">科段</a></li>']
    for part, fn, secs, n in pages:
        nav.append(f'    <li><a href="{fn}"><b>{html.escape(part["short"])}</b></a></li>')
    nav.append('    <li><a class="chp" href="../nayaviveka_guide.html">図解へ</a></li>')
    nav += ['  </ol>', '</nav>']
    idx = intro.replace('{{TOTAL}}', str(total)).replace('{{PARTS}}', str(len(pages)))
    idx += f'''
<section id="map" class="wrap">
  <div class="sec-head"><h2 style="grid-column:1/-1">全体の地図</h2><span class="sub">スートラ（論題）ごとに分けたページと、その中の節。頁は底本の本文の頁</span></div>
  <div class="tbl"><table>
  <thead><tr><th>節</th><th>見出し</th><th>頁</th><th>サンスクリット</th></tr></thead>
  <tbody>
{chr(10).join(rows)}
  </tbody></table></div>
</section>
<section id="kada" class="wrap kada">
  <div class="sec-head"><h2 style="grid-column:1/-1">詳しい科段</h2><span class="sub">底本には節見出しがないので、このページで本文の論の運びにしたがって区切り、見出しを付けた。項目をクリックすると本文のその箇所へ移る</span></div>
  <details open><summary>科段を開く／閉じる</summary>
  <ol>{"".join(kada)}</ol>
  </details>
</section>
</main>
'''
    doc = HEAD.format(title='Nayaviveka 対訳（タルカ・パーダ）', css=CSS) + '\n'.join(nav) + '\n' + idx + FOOT + '</body>\n</html>\n'
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(doc)
    print('parts', len(pages), 'blocks', total)

if __name__ == '__main__':
    build()
