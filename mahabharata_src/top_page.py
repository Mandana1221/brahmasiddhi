"""index.html の入口（叙事詩の欄）と「新着・更新」に、訳了範囲を書き込む。
使い方: python3 mahabharata_src/top_page.py 翻訳中の巻の訳了章 [月/日]（翻訳中の巻は CUR）
『マハーバーラタ』の項目は1つだけとし、更新のたびに先頭へ移して書き換える。"""
import re, sys
ch = int(sys.argv[1]); day = sys.argv[2] if len(sys.argv) > 2 else None
s = open('index.html', encoding='utf-8').read()
if not day:
    import datetime
    d = datetime.datetime.utcnow() + datetime.timedelta(hours=9); day = f'{d.month:02d}/{d.day:02d}'
KEY = 'mahabharata_complete_bilingual.html'
import os, gzip, json, collections
H = os.path.dirname(os.path.abspath(__file__))
CUR = int(re.search(r'^VOL=(\d+)', open(H + '/publish.sh').read(), re.M)[1])  # 翻訳中の巻（publish.sh の VOL）
NAME = {int(k): v[0] for k, v in json.load(open(H + '/meta.json', encoding='utf-8')).items()}; NAME[3] = '森の篇'
VS = collections.defaultdict(lambda: collections.defaultdict(set))
for l in gzip.open(H + '/sanskrit.tsv.gz', 'rt', encoding='utf-8'):
    b_, c_, n_ = l.split('\t')[:3]; VS[int(b_)][int(c_)].add(n_)
def split(b):  # build.py と同じ分け方
    nv = sum(map(len, VS[b].values())); k = max(1, round(nv / 2600)); out = []; cur = []; n = 0
    for c in VS[b]:
        cur.append(c); n += len(VS[b][c])
        if len(out) < k - 1 and n >= nv * (len(out) + 1) / k: out.append((cur[0], c)); cur = []
    return out + [(cur[0], cur[-1])]
def links(b, last):
    ps = split(b); r = []
    for k, (x, y) in enumerate(ps, 1):
        if x > last: break
        t = f'（第{x}〜{min(y, last)}章）' if len(ps) > 1 or last < y else ''
        f = f'mahabharata_b{b:02}_{k}_bilingual.html' if len(ps) > 1 else f'mahabharata_b{b:02}_bilingual.html'
        r.append(f'    <a href="{f}" class="new">第{b}巻 {NAME[b]}{t}</a>')
    return '\n'.join(r)
CNAME, CMAX = NAME[CUR], len(VS[CUR])
DONE = [(b, NAME[b]) for b in range(1, CUR)]
if ch >= CMAX: DONE.append((CUR, CNAME))
NEWS1 = ''.join(f'第{b_}巻「{n_}」・' for b_, n_ in DONE)
WORK1 = ''.join(f'第{b_}巻・' for b_, _ in DONE) + '第17巻・第18巻の全章'
NEWS2 = WORK2 = ''
if ch < CMAX:
    NEWS2 = f'と、第{CUR}巻「{CNAME}」第1〜{ch}章（全{CMAX}章のうち）'; WORK2 = f'と、第{CUR}巻第1〜{ch}章'
item = (f'    <li><span class="d">{day}</span>『マハーバーラタ』（Mahābhārata）の<a href="{KEY}">梵和対訳</a>を順次公開中。'
        f'現在、{NEWS1}第17巻「大出立の篇」・第18巻「昇天の篇」（全章）{NEWS2}。原文はプーナ批判校訂版</li>\n')
a = s.index('<section class="news"'); b = s.index('</section>', a)
news = s[a:b]
news = re.sub(r'    <li>(?:(?!</li>).)*' + re.escape(KEY) + r'(?:(?!</li>).)*</li>\n', '', news)
i = news.index('<ul>\n') + 5; news = news[:i] + item + news[i:]
top_end = news.index('  </ul>', i); lis = news[i:top_end].splitlines(True)
assert all(x.startswith('    <li>') for x in lis)
rest = lis[10:]; news = news[:i] + ''.join(lis[:10]) + news[top_end:]
j = news.index('<ul>\n', news.index('class="more"')) + 5
news = news[:j] + ''.join(rest) + news[j:]
n = news[j:].count('<li>')
news = re.sub(r'ほか\d+件', f'ほか{n}件', news)
s = s[:a] + news + s[b:]
if CUR == 16 and ch >= CMAX:  # 全18巻完成
    done = (f'    <li><span class="d">{day}</span>『マハーバーラタ』（Mahābhārata）の<a href="{KEY}">梵和対訳</a>、全18巻・73,816詩節を公開しました。原文はプーナ批判校訂版</li>\n')
    assert s.count(item) == 1; s = s.replace(item, done)
alllinks = '\n'.join([links(b, 999) for b in range(1, CUR)] + [links(CUR, ch)])
work = f'''<!--mbh--><div class="work">
  <h3>マハーバーラタ（Mahābhārata）梵和対訳（順次公開中）</h3>
  <p>インド二大叙事詩のもう一つ。プーナ批判校訂版による全18巻の対訳を、訳し終えた章から公開しています。現在、{WORK1}{WORK2}。原文はIAST／デーヴァナーガリーの切り替え、日本語訳のみの表示ができます。</p>
  <div class="links">
    <a href="{KEY}" class="new">目次（全18巻）</a>
    <a href="mahabharata_1hour.html" class="new">1時間でわかるマハーバーラタ（入門）</a>
    <a href="mahabharata_guide.html" class="new">読みやすい要約ガイド</a>
    <a href="mahabharata_synopsis.html" class="new">目次と内容梗概（全1,995章）</a>
    <a href="mahabharata_kadan.html" class="new">巻ごとの目次・詳しい科段</a>
{alllinks}
    <a href="mahabharata_b17_bilingual.html" class="new">第17巻 大出立の篇</a>
    <a href="mahabharata_b18_bilingual.html" class="new">第18巻 昇天の篇</a>
  </div>
</div><!--/mbh-->'''
if CUR == 16 and ch >= CMAX:
    work = work.replace('（順次公開中）', '')
    work = re.sub(r'プーナ批判校訂版による全18巻の対訳を.*?の全章。', 'プーナ批判校訂版による全18巻・73,816詩節の対訳です。', work)
if '<!--mbh-->' in s: s = re.sub(r'<!--mbh-->.*?<!--/mbh-->', lambda m: work, s, flags=re.S)
else:
    k = s.index('<div class="work">\n  <h3>マハーバーラタ カルナ篇'); s = s[:k] + work + '\n\n' + s[k:]
open('index.html', 'w', encoding='utf-8').write(s); print('新着', min(len(lis),10), 'ほか', n)
