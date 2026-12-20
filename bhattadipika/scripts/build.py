import json, re, math, sys, difflib, collections, statistics

P = {int(k): v for k, v in json.load(open('pages.json')).items()}
P = {k: v for k, v in P.items() if 1 <= k <= 351}

SUTRA_START = re.compile(r'^[\(\[]\s*([०-९0-9]{1,3})((?:\s*[-–]\s*[०-९0-9]{1,3})?)\s*[\)\]]\s*[—\-–]*\s*')
DEVA = re.compile('[\u0900-\u097F]')
D2A = str.maketrans('०१२३४५६७८९', '0123456789')
HDR = re.compile(r'(पिकासहित|पिकासाहित|पीकासहित|पिकासहि|मीमांसादर्शन|मिमांसादर्शन|मीसादर्शन|मांसदर)')

# ---------------------------------------------------------------- garbage check
def tokens(lines):
    return ' '.join(lines).split()

def is_garbage(lines):
    t = [x for x in tokens(lines) if DEVA.search(x)]
    if len(t) < 5:
        return False
    return len(set(t)) / len(t) < 0.45

# ---------------------------------------------------------------- trigram model
tri = collections.Counter()
for vs in P.values():
    for v in vs:
        s = ' '.join(v['lines'])
        for w in s.split():
            w = '#' + w + '#'
            for i in range(len(w) - 2):
                tri[w[i:i + 3]] += 1

def score(tok):
    w = '#' + tok + '#'
    if len(w) < 3:
        return 0
    return sum(math.log(tri[w[i:i + 3]] + 1) for i in range(len(w) - 2)) / (len(w) - 2)

# ---------------------------------------------------------------- header / footnote split
def is_header_line(l):
    s = l.strip()
    if re.fullmatch(r'[0-9०-९:.\s]{1,6}', s):
        return True
    if len(s) < 48 and (HDR.search(s) or re.search(r'अध्या|सहित|दर्शन|दशन|मीमां|मीमौ|मार्मा|दीपि|ीपिका', s)):
        return True
    if re.match(r'^\S{2,6}\s*[.,]?\s*[०-९0-9]{1,2}\s*[.,]?\s*\]?$', s) and len(s) < 16:
        return True  # अधि. ४.]
    return False

FN_CITE = re.compile(r'^\*?\s*[\u0900-\u097F]{1,6}\.?\s*[\u0900-\u097F]{0,6}\.?\s*[\u0900-\u097F]{0,4}\.?\s*[०-९0-9][०-९0-9\-–.,:\s]*$')
def fn_start(l):
    s = l.strip()
    if re.match(r'^(\*|†|[0-9]{1,2}\s|[0-9]{1,2}[\u0900-\u097F“"‘\'(])', s):
        return True
    if FN_CITE.match(s) and len(s) < 40:
        return True
    return False

def is_cite_line(s):
    toks = [t for t in s.replace(',', ' ').split() if re.search(r'[\u0900-\u097F0-9]', t)]
    if not toks or len(s) > 70:
        return False
    dig = sum(1 for t in toks if re.fullmatch(r'\*?[०-९0-9][०-९0-9\-–.:]*', t))
    abbr = sum(1 for t in toks if re.fullmatch(r'\*?[\u0900-\u097F.]{1,10}\.', t))
    return dig >= 1 and abbr >= 1 and dig + abbr >= len(toks) - 1

def strong_fn(l):
    s = l.strip()
    if re.match(r'^[०-९0-9]{1,2}\s*॥', s):
        return False
    if is_cite_line(s):
        return True
    if re.match(r'^(\*|†|[0-9०-९]{1,2}\s|[0-9०-९]{1,2}[\u0900-\u097F“"‘\'(])', s):
        return True
    if FN_CITE.match(s) and len(s) < 40:
        return True
    return False

def split_page(lines):
    lines = [l for l in lines if l.strip()]
    i = 0
    while i < min(4, len(lines)) and is_header_line(lines[i]):
        i += 1
    body = [l for k, l in enumerate(lines[i:]) if (DEVA.search(l) or len(l.strip()) > 3)
            and not (k < 4 and is_header_line(l) and len(l.strip()) < 30)]
    n = len(body)
    cut = n
    for j in range(1, n):
        if (j >= n * 0.4 or n - j <= 8) and strong_fn(body[j]) and not SUTRA_START.match(body[j].strip()):
            cut = j
            break
    body, raw = body[:cut], body[cut:]
    fns = []
    for f in raw:
        f = f.strip()
        if fns and not re.match(r'^(\*|†|‡|§|¶|[0-9०-९]{1,2})', f) and not is_cite_line(f):
            fns[-1] = fns[-1][:-1] + f if fns[-1].endswith('-') else fns[-1] + ' ' + f
        else:
            fns.append(f)
    if body:
        m = re.search(r'\s((?:[0-9]\s+)?\S{1,6}\.\s*\S{1,6}\.\s*[०-९][०-९\-–]*\.(?:\s+[0-9]\s+\S{1,6}\.\s*\S{1,6}\.\s*[०-९][०-९\-–]*\.)*)\s*$', body[-1])
        if m and re.match(r'^[0-9]\s', m.group(1)):
            fns = [m.group(1)] + fns
            body[-1] = body[-1][:m.start()]
    return body, fns

# ---------------------------------------------------------------- merge two versions
def merge(primary, secondary):
    a = tokens(primary)
    b = tokens(secondary)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    if sm.ratio() < 0.6:
        return None
    out_tokens = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'replace' and i2 - i1 == j2 - j1:
            for x, y in zip(a[i1:i2], b[j1:j2]):
                out_tokens.append(y if score(y) > score(x) + 0.05 else x)
        else:
            out_tokens.extend(a[i1:i2])
    return out_tokens

def retokenize(lines, toks):
    """put merged tokens back into the line structure of `lines`"""
    out = []
    k = 0
    for l in lines:
        n = len(l.split())
        out.append(' '.join(toks[k:k + n]))
        k += n
    if k < len(toks):
        out[-1] += ' ' + ' '.join(toks[k:])
    return out

pages = {}
srcinfo = {}
for p in sorted(P):
    vs = [v for v in P[p] if not is_garbage(v['lines'])]
    if not vs:
        vs = P[p]
    # primary: non-RSS version if present
    vs.sort(key=lambda v: v['src'] == 'RSS')
    prim = vs[0]
    body, fns = split_page(prim['lines'])
    used = [prim['src']]
    if len(vs) > 1:
        b2, f2 = split_page(vs[1]['lines'])
        m = merge(body, b2)
        if m is not None:
            body = retokenize(body, m)
            used.append(vs[1]['src'])
    pages[p] = (body, fns)
    srcinfo[p] = used

# ---------------------------------------------------------------- page -> adhyaya/pada from even headers
hdrpada = {}
for p in sorted(P):
    for v in P[p]:
        for l in v['lines'][:4]:
            m = re.search(r'अध्या[.,]?\s*([०-९0-9])[.,]?\s*\S{0,3}[.,]?\s*([०-९0-9])', l)
            if m:
                hdrpada[p] = (int(m.group(1).translate(D2A)), int(m.group(2).translate(D2A)))

# ---------------------------------------------------------------- stream lines -> paragraphs
def endmark(s):
    m = re.search(r'॥\s*(?:[०-९0-9]{1,3}\s*[-–]\s*)?([०-९0-9]{1,3})\s*॥?\s*[.।]?\s*$', s)
    return int(m.group(1).translate(D2A)) if m else None

paras = []   # each: dict(text, pages_marks, page)
cur = None
prev_page = None
for p in sorted(pages):
    body, fns = pages[p]
    if prev_page is not None and p != prev_page + 1:
        if cur:
            paras.append(cur)
        cur = None
        paras.append({'gap': (prev_page, p)})
    lens = [len(l) for l in body if len(l) < 200]
    med = statistics.median(lens) if lens else 60
    first = True
    for l in body:
        s = l.strip()
        s = re.sub(r'\s+', ' ', s)
        if not s:
            continue
        starts_sutra = bool(SUTRA_START.match(s))
        if cur is None or starts_sutra or cur.get('closed'):
            if cur:
                paras.append(cur)
            cur = {'text': '', 'page': p, 'fns': []}
        # page marker
        if first:
            if cur['text']:
                cur['text'] += '{%d}' % p
            else:
                cur['startpage'] = p
            first = False
        t = cur['text']
        if t.endswith('-') and not t.endswith(' -'):
            cur['text'] = t[:-1] + s
        elif t.endswith('}') and re.search(r'[^ ]-\{\d+\}$', t):
            cur['text'] = re.sub(r'-(\{\d+\})$', r'\1', t) + s
        elif t:
            cur['text'] = t + ' ' + s
        else:
            cur['text'] = s
        # paragraph end?
        long_layout = len(s) > 180
        if (re.search(r'॥\s*[०-९0-9\-–]*\s*॥?\s*[.।]?\s*$', s) and not re.search(r'[—-]$', s)) or \
           re.search(r'प्राप्ते\s*[—\-–]+$', s) or long_layout or \
           re.search(r'(पादः|ऽध्यायः|ध्यायः)\s*[.।]?\s*$', s) or \
           (len(s) < 0.72 * med and re.search(r'[।॥.]\s*$|इति ।?$', s)):
            cur['closed'] = True
    if cur is not None:
        cur.setdefault('fns', [])
        cur['fns'] = cur['fns'] + [(p, f) for f in fns]
    else:
        paras.append({'text': '', 'page': p, 'fns': [(p, f) for f in fns]})
    prev_page = p
if cur:
    paras.append(cur)

PADA_START = {1: (1, 1), 15: (1, 2), 36: (1, 3), 57: (1, 4), 82: (2, 1), 107: (2, 2), 139: (2, 3), 165: (2, 4), 180: (3, 1), 209: (3, 2), 242: (3, 3), 291: (3, 4)}
GAP_START = {}
def page_pada(p):
    # even page header; odd pages use next even page
    cands = [p] if p % 2 == 0 else [p + 1, p - 1]
    for q in cands:
        if q in hdrpada and q in P:
            a_, p_ = hdrpada[q]
            if 1 <= a_ <= 3 and 1 <= p_ <= 4:
                # smoothing: must agree with a neighbour even page or neighbour missing
                nb = [hdrpada.get(q - 2), hdrpada.get(q + 2)]
                if any(x == (a_, p_) for x in nb) or all(x is None for x in nb):
                    return (a_, p_)
                # allow transition: next neighbour equals next pada
                return (a_, p_) if hdrpada.get(q + 2) and hdrpada.get(q + 2)[0] >= a_ else None
    return None

# ---------------------------------------------------------------- label paragraphs
state = 'D'
S = []
labeled = [('PADA', (1, 1), 1)]
adh, pada = hdrpada.get(2, (1, 1))
last_adhik = 0
i = 0
sync_next = True
pending_switch = False
while i < len(paras):
    pa = paras[i]
    if 'gap' in pa:
        labeled.append(('GAP', pa['gap'], None))
        sync_next = True
        i += 1
        continue
    txt = pa['text']
    if sync_next:
        # take pada from first even header at or after this page
        c0 = GAP_START.get(pa['page'])
        if c0:
            adh, pada = c0
            labeled.append(('PADA', c0, pa['page']))
            last_adhik = -1
        sync_next = False
    m = SUTRA_START.match(txt)
    if m:
        an = int(m.group(1).translate(D2A))
        orig_an = an
        nxt = [(k, v) for k, v in sorted(PADA_START.items()) if k <= pa['page']]
        sp, cand = nxt[-1] if nxt else (1, (1, 1))
        switch = False
        if cand != (adh, pada):
            if pending_switch:
                switch = True
            elif pa['page'] - sp <= 3 and (an == 1 or (an <= 3 and an < last_adhik)):
                switch = True
        if switch:
            adh, pada = cand
            labeled.append(('PADA', (adh, pada), pa['page']))
            last_adhik = 0
            if an > 3:
                an = 1
        elif last_adhik >= 0 and an <= last_adhik:
            an = last_adhik + 1
        pending_switch = False
        if an != orig_an:
            txt = SUTRA_START.sub(lambda m_: '(%d%s)— ' % (an, m_.group(2)), txt, count=1)
        else:
            txt = SUTRA_START.sub(lambda m_: '(%d%s)— ' % (an, m_.group(2).replace(' ', '')), txt, count=1)
        pa['text'] = txt
        rg = re.match(r'^\(\d+[-–](\d+)\)', txt)
        last_adhik = int(rg.group(1)) if rg else an
        state = 'S'
        S = [int(x.translate(D2A)) for x in re.findall(r'॥\s*([०-९0-9]{1,3})\s*॥?', txt)]
        labeled.append(('S', txt, pa, (adh, pada, an)))
        i += 1
        continue
    if state == 'S':
        mm = re.search(r'॥\s*([०-९0-9]{1,3})\s*॥?', txt)
        x = int(mm.group(1).translate(D2A)) if mm else None
        if S and x is not None and x == max(S) + 1 and mm.start() < 160:
            # sutra continuation
            S += [int(y.translate(D2A)) for y in re.findall(r'॥\s*([०-९0-9]{1,3})\s*॥?', txt)]
            labeled.append(('S', txt, pa, None))
            i += 1
            continue
        state = 'V'
    if state == 'V':
        labeled.append(('V', txt, pa, None))
        e = endmark(txt)
        last = max(S) if S else None
        if (e is not None and last is not None and e >= last) or \
           (e is not None and last is None):
            state = 'Vend'
        elif re.match(r'^इति (जैमिनिसूत्रवृत्तौ|सारबोधिन्या)', txt):
            state = 'D'
        elif re.search(r'प्राप्ते\s*[—\-–]+\s*$', txt):
            labeled[-1] = ('D', txt, pa, None)
            state = 'D'
        i += 1
        continue
    if state == 'Vend':
        if re.match(r'^इति (जैमिनिसूत्रवृत्तौ|सारबोधिन्या)', txt) or \
           (labeled and labeled[-1][0] == 'V' and re.match(r'^इति (जैमिनि|सारबोधि)', labeled[-1][1]) and re.search(r'पादः', txt) and len(txt) < 60):
            labeled.append(('V', txt, pa, None))
            i += 1
            continue
        state = 'D'
    if re.match(r'^इति .*दीपिकायां', txt) and 'पादः' in txt:
        pending_switch = True
    labeled.append(('D', txt, pa, None))
    i += 1

json.dump({'srcinfo': srcinfo}, open('srcinfo.json', 'w'))
import pickle
pickle.dump(labeled, open('labeled.pkl', 'wb'))
c = collections.Counter(x[0] for x in labeled)
print(c)
