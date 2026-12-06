"""Parse nbh_zenyaku_*.html into nodes: id, num, title, sk, gist, sutra, segs, xrefs, level."""
import re, sys, json, html as H, glob, os
GH = '/home/user/gh'
def clean(s):
    s = re.sub(r'<span class="pg">(p\.\d+)</span>', r'⟨\1⟩', s)
    s = re.sub(r'<[^>]+>', '', s)
    return H.unescape(s).strip()
def parse(page):
    t = open(os.path.join(GH, page), encoding='utf-8').read()
    nodes = []
    for m in re.finditer(r'<details class="node lv(\d)" id="([^"]+)"><summary><span class="num">([^<]*)</span><span class="ttl">(.*?)</span></summary>', t):
        lv, nid, num, ttl = m.groups()
        sk = re.search(r'<span class="sk">(.*?)</span>', ttl)
        title = clean(re.sub(r'<span class="sk">.*?</span>', '', ttl))
        start = m.end()
        nxt = re.search(r'<details class="node', t[start:])
        body = t[start: start + nxt.start()] if nxt else t[start:]
        gist = re.search(r'<p class="gist">(.*?)</p>', body, re.S)
        segs = [(clean(a), clean(b)) for a, b in re.findall(r'<div class="seg-sa dev">(.*?)</div><div class="seg-ja">(.*?)</div></div>', body, re.S)]
        sut = re.search(r'<div class="sutra-text">(.*?)</div><div class="sutra-jp">(.*?)</div>', body, re.S)
        xrefs = re.findall(r'<a href="([^"]+)">(.*?)</a>', ''.join(re.findall(r'<div class="xref[^"]*">.*?</div>', body, re.S)))
        nodes.append(dict(lv=int(lv), id=nid, num=num, title=title, sk=clean(sk.group(1)) if sk else '',
             gist=clean(gist.group(1)) if gist else '', segs=segs,
             sutra=(clean(sut.group(1)), clean(sut.group(2))) if sut else None,
             xrefs=[(h, clean(x)) for h, x in xrefs]))
    return nodes
if __name__ == '__main__':
    page = sys.argv[1]
    nodes = parse(page)
    sel = sys.argv[2:]  # lv1 ids like n1 n2
    on = not sel
    for n in nodes:
        if n['lv'] == 1: on = (not sel) or n['id'] in sel
        if not on: continue
        print(f"[{n['id']}] {n['num']} {n['title']} ({n['sk']})")
        if n['gist']: print('  GIST:', n['gist'])
        for h, x in n['xrefs']: print('  XREF:', h, x)
        if n['sutra']: print('  SUTRA:', n['sutra'][0], '\n  SJ:', n['sutra'][1])
        for a, b in n['segs']: print('  SA:', a, '\n  JA:', b)
