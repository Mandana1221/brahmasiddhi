import pickle, re, json
from kh import kh
L = pickle.load(open('labeled_proof.pkl','rb'))
src = json.load(open('srcinfo.json'))['srcinfo']

def fix_markers(t):
    t = re.sub(r'(\S*)\{(\d+)\}(\S*)', lambda m: (m.group(1)+m.group(3)+' [p.%s]' % m.group(2)) if m.group(3) else (m.group(1)+' [p.%s]' % m.group(2)), t)
    return re.sub(r'\s+', ' ', t).strip()

def tr(t, mode):
    t = fix_markers(t)
    t = re.sub(r'[॒॑]', '', t)
    if mode == 'kh':
        t = kh(t).replace('—', '--').replace('–', '-')
    return t

HEAD = {
 'kh': """Khandadeva: Bhattadipika (adhyaya 1-3) -- Kyoto-Harvard transliteration
Source: Bhattadipika, prathamam samputam, ed. Mandan Mishra / Sampannarayanacarya,
  Rashtriya Sanskrit Sansthan (photo-reprint of the Mysore edition), printed pp. 1-351
  (adhyaya 1.1 - 3.4). Machine OCR (MITRA OCR / Gemini), converted automatically. NOT proofread.
Conventions:
  [p.N]    start of printed page N
  # A.P    adhyaya A, pada P
  ## A.P.n adhikarana n (number as printed in the sutra heading)
  SU:      Jaiminisutra
""",
 'deva': """खण्डदेवः — भाट्टदीपिका (अध्यायाः १–३) — देवनागरी (OCR, असंशोधितम्)
""",
}

def render(mode, full):
    out = [HEAD['kh' if mode=='kh' else 'deva']]
    if full and mode=='kh':
        out[0] += "  SB:      Sarabodhini (Jaiminisutravrtti) of Ranganatha\n  BhD:     Bhattadipika\n  FN[p.N]: editor's footnote on printed page N\n"
    elif mode=='kh':
        out[0] += "  (no prefix) Bhattadipika. Sarabodhini and footnotes omitted (see the _full file).\n"
    out.append('')
    for x in L:
        k = x[0]
        if k == 'PADA':
            a, p = x[1]
            out += ['', '# %d.%d' % (a, p), '']
            continue
        if k == 'GAP':
            continue
        txt, pa, info = x[1], x[2], x[3]
        if info:
            out += ['', '## %d.%d.%d' % info]
        if txt.strip():
            line = tr(txt, mode)
            if pa.get('startpage') and pa['startpage'] != 0:
                line = '[p.%d] ' % pa['startpage'] + line
            if k == 'V' and not full:
                pm = re.findall(r'\[p\.\d+\]', line)
                line = None
                if pm:
                    out.append(' '.join(pm))
            if line:
                pre = {'S':'SU: ','V':'SB: ','D':'BhD: ' if full else ''}[k]
                out.append(pre + line)
        elif pa.get('startpage') and k == 'D' and not full:
            pass
        if full:
            for p, f in pa.get('fns', []):
                out.append('  FN[p.%d]: %s' % (p, tr(f, mode)))
    s = '\n'.join(out)
    s = re.sub(r'\n{3,}', '\n\n', s)
    return s + '\n'

import os
os.makedirs('out', exist_ok=True)
open('out/bhattadipika_KH.txt','w').write(render('kh', False))
open('out/bhattadipika_full_KH.txt','w').write(render('kh', True))
open('out/bhattadipika_full_deva.txt','w').write(render('deva', True))
