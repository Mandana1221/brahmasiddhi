"""訳文の点検: 鉤括弧の対応と、紛れ込んだ異種文字を調べる。使い方: python3 check.py 巻"""
import re, sys, os
c = None; d = q = 0
def rep(m): print(c, m)
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), f'ja{sys.argv[1]}.txt')
for l in open(f, encoding='utf-8'):
    if l[0] == '#':
        if d or q: rep(('閉じ忘れ', d, q))
        c = l.split('|')[0]; d = q = 0; continue
    if re.search(r'[A-Za-z\u0400-\u04ff\uac00-\ud7af]', l): rep(('文字', l[:50]))
    for ch in l:
        if ch in '「」': d += 1 if ch == '「' else -1
        if ch in '『』': q += 1 if ch == '『' else -1
        if not (0 <= d <= 1 and 0 <= q <= 1): rep(l[:40]); d = min(max(d,0),1); q = min(max(q,0),1)
if d or q: rep('閉じ忘れ')
