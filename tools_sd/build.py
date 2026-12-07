"""Build a seidoku (close-reading) page from a spec file.

Spec syntax
  @key value          header fields: no title dev en sub page prev next range
  ## id | 見出し       h2 (goes into TOC)
  ### 見出し           h3 with auto-numbered ①②…
  blank line          paragraph break
  inline: **b**  *iast*  [text](href)  raw HTML allowed
  ::src NODEID [NODEID…]   source blocks pulled from @page (Devanagari, IAST, Japanese)
  ::logic … ::end     lines "no | formula | why", "---" = rule
  ::table [cls] … ::end   rows split by " | "; first row header; cell prefix "^" = centered
  ::point T / ::note T / ::box … ::end
  ::debate … ::end    lines "話者 | 発言"  (話者 containing 反論/前主張 => objector colour)
  ::fig caption … ::end   raw SVG body (viewBox given in first line "vb W H")
  ::flow caption … ::end  node lines "ID col row style label | sub" ; edges "A > B label", ">>" accent, "~>" dashed, "<>" both
"""
import re, sys, json, os, html as H
sys.path.insert(0, os.path.dirname(__file__))
from extract import parse
from translit import iast

CIRC = '①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳'

def inline(s):
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<![\w*])\*([^*\n]+?)\*(?!\w)', r'<span class="iast">\1</span>', s)
    s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', s)
    return s

def esc(s): return H.escape(s, quote=False)

# ---------------------------------------------------------------- flow diagrams
def flow(caption, lines, fid):
    nodes, edges = {}, []
    for ln in lines:
        ln = ln.strip()
        if not ln: continue
        m = re.match(r'^(\w+)\s*(>>|~>|<>|>)\s*(\w+)\s*(.*)$', ln)
        if m and m.group(1) in nodes and m.group(3) in nodes:
            edges.append(m.groups()); continue
        p = ln.split(None, 4)
        nid, col, row, sty = p[0], float(p[1]), float(p[2]), p[3]
        rest = p[4] if len(p) > 4 else ''
        lab, _, sub = rest.partition(' | ')
        w = None
        mw = re.match(r'^w=(\d+)\s+(.*)$', lab)
        if mw: w, lab = int(mw.group(1)), mw.group(2)
        nodes[nid] = dict(col=col, row=row, sty=sty, lab=lab.strip(), sub=sub.strip(), w=w)
    ncol = int(max(n['col'] for n in nodes.values())) + 1
    nrow = max(n['row'] for n in nodes.values()) + 1
    W = 760; gap = 34
    bw = min(210, (W - 20 - 64 * (ncol - 1)) / ncol)
    rowh = 112
    def maxlen(s): return len(s)
    for n in nodes.values():
        def _tw(s, fs):
            return sum(fs if ord(ch) > 0x2000 else fs * 0.55 for ch in s)
        est = max([_tw(l, 14) for l in n['lab'].split('\\n')] + [_tw(n['sub'], 12)]) + 22
        nw = n['w'] or max(bw, min(est, bw + 70))
        lines = n['lab'].split('\\n')
        h = 26 + 21 * len(lines) + (18 if n['sub'] else 0)
        span = (W - 20 - bw) / (ncol - 1) if ncol > 1 else 0
        cx = 10 + bw / 2 + n['col'] * span if ncol > 1 else W / 2
        cy = 20 + n['row'] * rowh + 36
        cx = min(max(cx, 4 + nw / 2), W - 4 - nw / 2)
        n.update(x=cx - nw / 2, y=cy - h / 2, w=nw, h=h, cx=cx, cy=cy, lines=lines)
    H_ = int(max(n['y'] + n['h'] for n in nodes.values()) + 16)
    out = [f'<figure><svg viewBox="0 0 {W} {H_}" role="img" aria-label="{esc(caption)}">']
    def clip(n, tx, ty):
        dx, dy = tx - n['cx'], ty - n['cy']
        if dx == 0 and dy == 0: return n['cx'], n['cy']
        sx = (n['w'] / 2 + 3) / abs(dx) if dx else 1e9
        sy = (n['h'] / 2 + 3) / abs(dy) if dy else 1e9
        s = min(sx, sy)
        return n['cx'] + dx * s, n['cy'] + dy * s
    for a, kind, b, lab in edges:
        A, B = nodes[a], nodes[b]
        x1, y1 = clip(A, B['cx'], B['cy']); x2, y2 = clip(B, A['cx'], A['cy'])
        cls = {'>': 'ar', '>>': 'ara', '~>': 'dash', '<>': 'ar'}[kind]
        mk = 'aha' if kind == '>>' else 'ah'
        start = f' marker-start="url(#{mk})"' if kind == '<>' else ''
        out.append(f'<line class="{cls}" x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" marker-end="url(#{mk})"{start}/>')
        if lab:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            horiz = abs(x2 - x1) > abs(y2 - y1)
            if horiz:
                tx, ty, anchor = mx, my - 7, 'middle'
            elif (x2 - x1) * (y2 - y1) < 0:
                tx, ty, anchor = mx + 8, my + 4, 'start'
            else:
                tx, ty, anchor = mx - 8, my + 4, 'end'
            if abs(x2 - x1) < 2: tx, anchor = mx + 8, 'start'
            tcls = 'acc' if kind == '>>' else 'mut'
            out.append(f'<text x="{tx:.0f}" y="{ty:.0f}" text-anchor="{anchor}" class="{tcls}" font-size="12">{esc(lab)}</text>')
    for n in nodes.values():
        cls = {'a': 'bxa', 'b': 'bxb', 'n': 'bxn', 'o': 'bxo'}.get(n['sty'], 'bx')
        out.append(f'<rect class="{cls}" x="{n["x"]:.0f}" y="{n["y"]:.0f}" width="{n["w"]:.0f}" height="{n["h"]:.0f}" rx="8"/>')
        y = n['y'] + 26
        for l in n['lines']:
            out.append(f'<text x="{n["cx"]:.0f}" y="{y:.0f}" text-anchor="middle" font-size="14">{inline_svg(l)}</text>'); y += 21
        if n['sub']:
            out.append(f'<text x="{n["cx"]:.0f}" y="{y - 2:.0f}" text-anchor="middle" class="mut" font-size="12">{inline_svg(n["sub"])}</text>')
    out.append('</svg>')
    out.append(f'<figcaption>{inline(caption)}</figcaption></figure>')
    return '\n'.join(out)

def inline_svg(s):
    s = esc(s)
    s = re.sub(r'\*([^*]+)\*', r'<tspan font-style="italic">\1</tspan>', s)
    return s

# ---------------------------------------------------------------- main
def build(spec_path, out_dir):
    meta, body, toc = {}, [], []
    lines = open(spec_path, encoding='utf-8').read().split('\n')
    i = 0; para = []; h3n = 0; covered = []
    nodes_cache = {}
    def flush():
        nonlocal para
        if para:
            body.append('<p>' + inline(' '.join(para)) + '</p>'); para = []
    def get_nodes(page):
        if page not in nodes_cache: nodes_cache[page] = {n['id']: n for n in parse(page)}
        return nodes_cache[page]
    while i < len(lines):
        ln = lines[i]
        if ln.startswith('@'):
            k, _, v = ln[1:].partition(' '); meta[k] = v.strip(); i += 1; continue
        if ln.startswith('## '):
            flush(); h3n = 0
            hid, _, ht = ln[3:].partition(' | ')
            toc.append((hid.strip(), ht.strip()))
            body.append(f'<h2 id="{hid.strip()}">{inline(ht.strip())}</h2>'); i += 1; continue
        if ln.startswith('### '):
            flush()
            body.append(f'<h3><span class="num">{CIRC[h3n]}</span>{inline(ln[4:].strip())}</h3>'); h3n += 1; i += 1; continue
        if ln.startswith('::src'):
            flush()
            args = ln.split()[1:]
            page = meta['page']
            if args and args[0].startswith('page='):
                page = args[0][5:]; args = args[1:]
            nd = get_nodes(page)
            for nid in args:
                n = nd[nid]
                top = nid.split('-')[0]
                if top not in covered: covered.append(top)
                lbl = f'{n["num"]}　{esc(n["title"])}' + (f'　<span class="iast">{esc(n["sk"])}</span>' if n['sk'] else '')
                lbl += f'　<a class="zl" href="{page}#{nid}">全訳↗</a>'
                if n['sutra']:
                    sa, jp = n['sutra']
                    body.append(f'<div class="src sutra"><div class="lbl">{lbl}</div><div class="row"><span class="dv">{esc(sa)}</span>'
                                f'<span class="iast">{esc(iast(sa))}</span><span class="ja">{esc(jp)}</span></div></div>')
                if n['segs']:
                    rows = ''.join(f'<div class="row"><span class="dv">{pg(esc(a))}</span><span class="iast">{pg(esc(iast(a)))}</span>'
                                   f'<span class="ja">{esc(b)}</span></div>' for a, b in n['segs'])
                    if not n['sutra']:
                        body.append(f'<div class="src"><div class="lbl">{lbl}</div>{rows}</div>')
                    else:
                        body.append(f'<div class="src"><div class="lbl">（スートラに続く注）</div>{rows}</div>')
            i += 1; continue
        m = re.match(r'^::(\w+)\s*(.*)$', ln)
        if m:
            flush()
            kind, arg = m.groups()
            j = i + 1; blk = []
            while j < len(lines) and lines[j].strip() != '::end':
                blk.append(lines[j]); j += 1
            i = j + 1
            body.append(render_block(kind, arg, blk))
            continue
        if ln.strip() == '':
            flush()
        else:
            para.append(ln.strip())
        i += 1
    flush()
    meta['covered'] = covered
    html = page_html(meta, toc, '\n'.join(body))
    fn = f'nbh_seidoku_{int(meta["no"]):02d}.html'
    open(os.path.join(out_dir, fn), 'w', encoding='utf-8').write(html)
    return fn, meta

def pg(s):
    return re.sub(r'⟨(p\.\d+)⟩', r'<span class="pg">\1</span>', s)

def render_block(kind, arg, blk):
    if kind == 'logic':
        out = ['<div class="logic">']
        for l in blk:
            if not l.strip(): continue
            if l.strip() == '---': out.append('<hr>'); continue
            p = [x.strip() for x in l.split(' | ')]
            while len(p) < 3: p.append('')
            out.append(f'<div class="ln"><span class="no">{inline(p[0])}</span><span class="f">{inline(p[1])}</span><span class="why">{inline(p[2])}</span></div>')
        out.append('</div>'); return '\n'.join(out)
    if kind == 'table':
        rows = [l for l in blk if l.strip()]
        out = ['<div class="tbl-wrap"><table>']
        for r_i, r in enumerate(rows):
            cells = [c.strip() for c in r.split(' | ')]
            tag = 'th' if r_i == 0 else 'td'
            tds = []
            for c_i, c in enumerate(cells):
                cls = ''
                t = tag
                if c.startswith('^'): cls = ' class="c"'; c = c[1:]
                if c.startswith('!'): t = 'th'; c = c[1:]
                tds.append(f'<{t}{cls}>{inline(c)}</{t}>')
            out.append('<tr>' + ''.join(tds) + '</tr>')
        out.append('</table></div>'); return '\n'.join(out)
    if kind in ('point', 'note', 'box'):
        paras = '\n'.join(blk).strip().split('\n\n')
        inner = ''.join(f'<p>{inline(" ".join(p.split(chr(10))))}</p>' for p in paras if p.strip())
        title = f'<b class="t">{inline(arg)}</b>' if arg else ''
        return f'<div class="{kind}">{title}{inner}</div>'
    if kind == 'debate':
        out = ['<div class="debate">']
        for l in blk:
            if not l.strip(): continue
            who, _, txt = l.partition(' | ')
            cls = 'obj' if any(k in who for k in ('反論', '前主張', '論敵', '問')) else 'ans'
            out.append(f'<div class="turn {cls}"><span class="who">{inline(who.strip())}</span><span class="say">{inline(txt.strip())}</span></div>')
        out.append('</div>'); return '\n'.join(out)
    if kind == 'fig':
        vb = blk[0].split()
        svg = '\n'.join(blk[1:])
        return (f'<figure><svg viewBox="0 0 {vb[1]} {vb[2]}" role="img" aria-label="{esc(arg)}">{svg}</svg>'
                f'<figcaption>{inline(arg)}</figcaption></figure>')
    if kind == 'flow':
        return flow(arg, blk, None)
    if kind == 'ol' or kind == 'ul':
        items = ''.join(f'<li>{inline(l.strip().lstrip("-").strip())}</li>' for l in blk if l.strip())
        return f'<{kind} class="lst">{items}</{kind}>'
    raise ValueError(kind)

SYMS = '''<details class="sym"><summary>▸ 論理記号の読み方</summary><div class="tbl-wrap"><table>
<tr><th class="c">記号</th><th>読み方</th><th>意味</th></tr>
<tr><td class="c">¬<i>p</i></td><td>pでない</td><td>否定</td></tr>
<tr><td class="c"><i>p</i> ∧ <i>q</i> ／ <i>p</i> ∨ <i>q</i></td><td>pかつq ／ pまたはq</td><td>連言 ／ 選言</td></tr>
<tr><td class="c"><i>p</i> → <i>q</i></td><td>pならばq</td><td>qはpの必要条件。対偶 ¬<i>q</i> → ¬<i>p</i> と同じ</td></tr>
<tr><td class="c"><i>p</i> ↔ <i>q</i></td><td>pとqは同値</td><td>互いに「ならば」</td></tr>
<tr><td class="c">∀<i>x</i> ／ ∃<i>x</i></td><td>すべてのxについて ／ あるxについて</td><td>全称 ／ 存在</td></tr>
<tr><td class="c"><i>p</i> □→ <i>q</i></td><td>もしpだったら、qだったろう</td><td>反実仮想の条件文</td></tr>
<tr><td class="c">⊢ ／ ⊬</td><td>導かれる ／ 導かれない</td><td>論証として成り立つかどうか</td></tr>
<tr><td class="c">∴ ／ ⊥</td><td>ゆえに ／ 矛盾</td><td></td></tr>
<tr><td class="c"><i>x</i> ∈ <i>A</i> ／ <i>A</i> ⊆ <i>B</i></td><td>xはAに属する ／ AはBに含まれる</td><td>集合の記号</td></tr>
</table></div></details>'''

def page_html(meta, toc, body):
    no = int(meta['no'])
    nav_prev = f'<a href="{meta["prev"]}">← 前回</a>' if meta.get('prev') else '<span></span>'
    nav_next = f'<a href="{meta["next"]}">次回 →</a>' if meta.get('next') and os.path.exists(os.path.join('/home/user/gh', meta['next'])) else ('<a href="nbh_seidoku_index.html">精読目次へ →</a>' if not meta.get('next') else '<span class="mut">次回（準備中）</span>')
    toc_html = ''.join(f'<li><a href="#{a}">{re.sub(r"<[^>]+>", "", inline(b))}</a></li>' for a, b in toc)
    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ニヤーヤ・バーシュヤ精読 第{no}回　{esc(re.sub(r"<[^>]+>", "", meta["title"]))}</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,600;1,400;1,600&family=Noto+Serif+Devanagari:wght@400;600&family=Shippori+Mincho:wght@400;600&display=swap">
<link rel="stylesheet" href="nbh_seidoku.css">
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--ink-soft)"/></marker>
<marker id="aha" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--accent)"/></marker>
</defs></svg>
<div class="wrap">
<header>
  <div class="dev">{meta.get("dev", "न्यायभाष्यम्")}</div>
  <h1>ニヤーヤ・バーシュヤ精読　第{no}回<br>{meta["title"]}</h1>
  <div class="en">{meta.get("en", "")}</div>
  <div class="sub">{meta.get("sub", "")}</div>
</header>
<nav class="top">
  {nav_prev}
  <span><a href="nbh_seidoku_index.html">精読 目次</a>　｜　<a href="nbh_index.html">全訳 目次</a>　｜　<a href="{meta["page"]}">この箇所の全訳</a></span>
  {nav_next}
</nav>
{SYMS}
<ul class="toc">{toc_html}</ul>
{body}
<nav class="top bottom">
  {nav_prev}
  <span><a href="nbh_seidoku_index.html">精読 目次</a></span>
  {nav_next}
</nav>
<footer>
本文・和訳は本サイトの「<a href="{meta["page"]}">ニヤーヤ・バーシュヤ全訳</a>」（底本：A. Thakur 校訂, ICPR 1997）による。ローマ字転写はデーヴァナーガリーからの機械的な転写で、連声（サンディ）は分けていない。記号化・図・表・補った例・比較の節は解説のために加えたもので、原文の一部ではない。
</footer>
</div>
</body>
</html>
'''

if __name__ == '__main__':
    out = sys.argv[2] if len(sys.argv) > 2 else '/home/user/gh'
    fn, meta = build(sys.argv[1], out)
    man_p = os.path.join(os.path.dirname(__file__), 'manifest.json')
    man = json.load(open(man_p)) if os.path.exists(man_p) else {}
    man[str(int(meta['no']))] = dict(file=fn, title=re.sub(r'<[^>]+>', '', meta['title']), range=meta.get('range', ''),
                                     page=meta['page'], covered=meta['covered'], sub=meta.get('sub', ''))
    json.dump(man, open(man_p, 'w'), ensure_ascii=False, indent=1)
    print(fn, meta['covered'])
