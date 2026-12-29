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
CUR, CNAME, CMAX = 4, 'ヴィラータの篇', 67  # 翻訳中の巻。次の巻へ進むときに書き換え、DONE に前の巻を足す
DONE = [(1, '始原の篇'), (2, '集会の篇'), (3, '森の篇')]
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
PAGES = [(1, 65), (66, 137), (138, 225)]  # build.py が第1巻を分ける範囲
links1 = '\n'.join(f'    <a href="mahabharata_b01_{k}_bilingual.html" class="new">第1巻 始原の篇（第{a1}〜{b1}章）</a>'
                   for k, (a1, b1) in enumerate(PAGES, 1))
PAGES3 = [(1, 74), (75, 154), (155, 219), (220, 299)]  # build.py が第3巻を分ける範囲
links3 = '\n'.join(f'    <a href="mahabharata_b03_{k}_bilingual.html" class="new">第3巻 森の篇（第{a1}〜{b1}章）</a>'
                   for k, (a1, b1) in enumerate(PAGES3, 1))
work = f'''<!--mbh--><div class="work">
  <h3>マハーバーラタ（Mahābhārata）梵和対訳（順次公開中）</h3>
  <p>インド二大叙事詩のもう一つ。プーナ批判校訂版による全18巻の対訳を、訳し終えた章から公開しています。現在、{WORK1}{WORK2}。原文はIAST／デーヴァナーガリーの切り替え、日本語訳のみの表示ができます。</p>
  <div class="links">
    <a href="{KEY}" class="new">目次（全18巻）</a>
{links1}
    <a href="mahabharata_b02_bilingual.html" class="new">第2巻 集会の篇</a>
{links3}
    <a href="mahabharata_b04_bilingual.html" class="new">第4巻 ヴィラータの篇{'' if ch >= CMAX else f'（第1〜{ch}章）'}</a>
    <a href="mahabharata_b17_bilingual.html" class="new">第17巻 大出立の篇</a>
    <a href="mahabharata_b18_bilingual.html" class="new">第18巻 昇天の篇</a>
  </div>
</div><!--/mbh-->'''
if '<!--mbh-->' in s: s = re.sub(r'<!--mbh-->.*?<!--/mbh-->', lambda m: work, s, flags=re.S)
else:
    k = s.index('<div class="work">\n  <h3>マハーバーラタ カルナ篇'); s = s[:k] + work + '\n\n' + s[k:]
open('index.html', 'w', encoding='utf-8').write(s); print('新着', min(len(lis),10), 'ほか', n)
