"""NV 対訳（nv/nyayavarttika-N-taiyaku.html）を、NBh・NVTT・NVTP の対訳とそろえる。
すでに同じ体裁なので、次の点だけを変える。訳文・原文・解説・id は変えない。
 1. 解説欄の「関連箇所」を、ブロックの前の大きなボタンにする
 2. 「詳しい科段」を nyayavarttika-index.html から取り込む
 3. 目次に「図解」「科段」を加え、末尾に前後のページへのリンクを置く
使い方: python3 nv_format.py 入力.html 出力.html [リンクの基準URL（nv/ まで）]
入力と同じフォルダに nyayavarttika-index.html が必要。"""
import re, sys, os
from html import escape
from bs4 import BeautifulSoup

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = [('nbh', 'NBh', 'バーシュヤ'), ('nvtt', 'NVTT', 'タートパリヤ・ティーカー'), ('nvtp', 'NVTP', 'タートパリヤ・パリシュッディ')]
ZU = [7, 11, 21, 25, 34, 41, 55, 61, 78, 85]      # 図解 zu01–zu10 が扱う最後の章

def once(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:80])
    return s.replace(a, b)

def buttons(xr):
    lab = re.search(r'関連箇所（(.*?)）', xr).group(1)
    cols = ''
    for k, ab, name in KIND:
        links = re.findall(rf'<a href="(\.\./{k}_zenyaku_[^"]+)">(.*?)</a>', xr)
        if links: cols += f'<div class="col {k}">' + ''.join(f'<a href="{h}"><b>{ab}　{name}</b>{t}</a>' for h, t in links) + '</div>'
    return f'<div class="xbtns"><p class="cap">同じスートラを他の注釈で読む（{lab}）</p><div class="row">{cols}</div></div>\n'

def move_xr(s):
    """関連箇所をもつブロックの前にボタンを出し、id をその上へ移す"""
    parts = re.split(r'(?=<div class="mula[^"]*" id="u)', s); out = [parts[0]]
    for p in parts[1:]:
        xrs = re.findall(r'<div class="xr">.*?</div>', p, re.S)
        if xrs:
            for x in xrs: p = once(p, x, '')
            p = p.replace('<div class="exp"></div>', '')
            i = re.match(r'<div class="mula[^"]*" id="(u[^"]*)">', p).group(1)
            p = p.replace(f' id="{i}"', '', 1)
            p = f'<div class="anchor" id="{i}"></div>\n' + ''.join(map(buttons, xrs)) + p
        out.append(p)
    return ''.join(out)

def kadan(folder, n):
    ix = BeautifulSoup(open(os.path.join(folder, 'nyayavarttika-index.html'), encoding='utf-8').read(), 'lxml')
    top = ix.select_one(f'#c{n}'); size = len(top.select('li'))
    def ol(ul, lv):
        h = '<ol>'
        for li in ul.find_all('li', recursive=False):
            box = li.select_one(':scope>.row, :scope>details>summary'); tt = box.select_one('.tt')
            href = tt.select_one('a.ja').extract()['href'].split('#')[1]
            tags = ''.join(f'<span class="pill {"j" if "p" in t["class"] else "a"}">{t.extract().get_text()}</span> ' for t in tt.select('.tg'))
            sub = li.select_one(':scope>details>ul')
            h += (f'<li class="l{lv}"><a href="#{href}"><span class="n">{box.select_one(".no").get_text().split("-", 1)[1].replace("-", ".")}</span>{tags}{tt.decode_contents().strip()}</a>'
                  f'<span class="s">{box.select_one(".sx").get_text().strip()}</span>' + (ol(sub, lv + 1) if sub else '') + '</li>')
        return h + '</ol>'
    return size, ol(top.select_one(':scope>details>ul'), 1)

def convert(path, base=''):
    s = open(path, encoding='utf-8').read(); n = int(re.search(r'nyayavarttika-(\d+)', path).group(1))
    s = move_xr(s)
    size, k = kadan(os.path.dirname(os.path.abspath(path)), n)
    sec = ('<section id="kada" class="wrap kada">\n  <div class="sec-head"><h2 style="grid-column:1/-1">詳しい科段</h2><span class="sub">項目をクリックすると、本文のその箇所を含むブロックへ移る</span></div>\n'
           f'  <details{" open" if size <= 100 else ""}><summary>科段を開く／閉じる（{size}項）</summary>\n  {k}\n  </details>\n</section>\n\n')
    i = s.index('</section>', s.index('<section id="map"')) + len('</section>')
    s = s[:i] + '\n\n' + sec.rstrip() + s[i:]
    # 目次
    z = next(j for j, last in enumerate(ZU, 1) if n <= last)
    s = once(s, '<li><a href="nyayavarttika-index.html">目次</a></li>', f'<li><a href="nyayavarttika-index.html" class="chp">目次へ</a></li>\n    <li><a href="../nyayavarttika_kaidai/zu{z:02d}.html" class="chp">図解へ</a></li>')
    s = once(s, '<li><a href="#map">全体の地図</a></li>', '<li><a href="#map">全体の地図</a></li>\n    <li><a href="#kada">科段</a></li>')
    # 読み方
    a = s.index('<div class="howto">'); b = s.index('\n  </div>', a)
    s = s[:b] + '\n    <div><b>他の注釈へ</b>スートラのブロックの上のボタンから、同じスートラに対する NBh・NVTT・NVTP の訳へ移る</div>' + s[b:]
    # 末尾の前後リンク
    link = lambda m, t: f'<a href="nyayavarttika-{m}-taiyaku.html">{t}</a>' if 1 <= m <= 85 else '<span></span>'
    s = once(s, '<footer class="wrap">', '<div class="wrap pnav">' + link(n - 1, f'← 前へ（プラカラナ{n-1}）') + '<a href="nyayavarttika-index.html">目次</a>' + link(n + 1, f'次へ（プラカラナ{n+1}）→') + '</div>\n<footer class="wrap">')
    # 様式（.kada など、お手本にあって NV にない規則だけを加える）
    ref = open(os.path.join(HERE, 'taiyaku_format.css'), encoding='utf-8').read()
    css = [l for l in ref.split('\n') if l.startswith(('.kada', 'nav.toc a.chp'))]
    css += ref[ref.index('/* ニヤーヤ注釈用の追加 */'):].strip().split('\n') + ['.kada .pill{font-size:.68rem}', '.facts small,.facts i{overflow-wrap:anywhere}', ':root{--tz:#6A4C9C}', '@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--tz:#B9A2EE}}', ':root[data-theme="dark"]{--tz:#B9A2EE}', '']
    j = s.index('</style>', s.rindex('<style>')); s = s[:j] + '\n' + '\n'.join(css) + s[j:]
    if base:
        root = base.rsplit('/', 2)[0] + '/'
        s = re.sub(r'href="\.\./', f'href="{root}', s); s = re.sub(r'href="(?!https?:|#)', f'href="{base}', s)
    return s

if __name__ == '__main__':
    out = convert(sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else '')
    open(sys.argv[2], 'w', encoding='utf-8').write(out)
