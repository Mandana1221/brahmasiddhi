"""index.html の「新着・更新」と叙事詩の欄に、ハリヴァンシャの公開範囲を書き込む。
usage: python3 harivamsa_src/top_page.py（リポジトリ直下で。何度実行してもよい）"""
import re,json,os,glob,datetime
H=os.path.dirname(os.path.abspath(__file__));KEY='harivamsa_complete_bilingual.html'
M={int(k):v for k,v in json.load(open(H+'/parts.json',encoding='utf-8')).items()}
have=sorted(int(f[-7:-4]) for f in glob.glob(H+'/ja/*.txt'));last=max(have);assert have==list(range(1,last+1))
full=last==118
d=datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=9)
rng='全3巻118章・6,073詩節を公開しました' if full else f'を順次公開中。現在、第1〜{last}章（全118章のうち）'
item=f'    <li><span class="d">{d.month:02d}/{d.day:02d}</span>『ハリヴァンシャ』（Harivaṃśa、『マハーバーラタ』の補遺、クリシュナの生涯）の<a href="{KEY}">梵和対訳</a>{"、" if full else ""}{rng}。原文はプーナ批判校訂版</li>\n'
s=open('index.html',encoding='utf-8').read()
a=s.index('<section class="news"');b=s.index('</section>',a);news=s[a:b]
item2=f'    <li><span class="d">{d.month:02d}/{d.day:02d}</span>『ハリヴァンシャ』（Harivaṃśa）全3巻の<a href="harivamsa_kadan.html">巻ごとの目次と詳しい科段</a>を公開。大きな区分・段・章・章の中の項に分け、各項に話者、原文の冒頭句、対訳へのリンクを付けた</li>\n'
item3=f'    <li><span class="d">{d.month:02d}/{d.day:02d}</span>『ハリヴァンシャ』（Harivaṃśa）の入門と案内の3ページを公開。<a href="harivamsa_1hour.html">1時間でわかるハリヴァンシャ（入門）</a>、<a href="harivamsa_guide.html">読みやすい要約ガイド</a>、<a href="harivamsa_synopsis.html">目次と内容梗概（全118章）</a></li>\n'
A=json.load(open('harivamsa_app_src/status.json',encoding='utf-8'));AK='harivamsa_app_complete_bilingual.html'
arng='全59篇を公開しました' if len(A['secs'])==59 else f"を順次公開中。現在、59篇のうち{len(A['secs'])}篇"
item4=f'    <li><span class="d">{d.month:02d}/{d.day:02d}</span>『ハリヴァンシャ』校訂本の付録（多くの写本に入る長い異文）の<a href="{AK}">梵和対訳</a>{"、" if len(A["secs"])==59 else ""}{arng}</li>\n'
i=news.index('<ul>\n')+5
for it,key in((item,KEY),(item2,'harivamsa_kadan.html'),(item3,'harivamsa_1hour.html'),(item4,AK)):
    if it.split('</span>',1)[1] in news: continue   # 同じ項目がすでにあれば、日付も順番も動かさない
    news=re.sub(r'    <li>(?:(?!</li>).)*'+re.escape(key)+r'(?:(?!</li>).)*</li>\n','',news)
    news=news[:i]+it+news[i:]
j=news.index('<ul>\n',news.index('class="more"'))+5
te=news.index('  </ul>',i);top=news[i:te].splitlines(True);assert all(x.startswith('    <li>') for x in top)
rest=news[j:];re_end=rest.index('  </ul>');more=rest[:re_end].splitlines(True)
L=top+more;news=news[:i]+''.join(L[:10])+news[te:j]+''.join(L[10:])+rest[re_end:]
news=re.sub(r'ほか\d+件',f'ほか{len(L)-10}件',news,count=1)
s=s[:a]+news+s[b:]
ln=[]
for b_,v in M.items():
    for k,(x,y) in enumerate(v[6],1):
        if x>last: continue
        f=f'harivamsa_b{b_}_bilingual.html' if len(v[6])==1 else f'harivamsa_b{b_}_{k}_bilingual.html'
        ln.append(f'    <a href="{f}" class="new">第{b_}巻 {v[0]}（第{x}〜{min(y,last)}章）</a>')
work=f'''<!--hv--><div class="work">
  <h3>ハリヴァンシャ（Harivaṃśa）梵和対訳{"" if full else "（順次公開中）"}</h3>
  <p>『マハーバーラタ』の補遺とされる、クリシュナの家系と生涯の物語。プーナ批判校訂版による全3巻118章の対訳{"です" if full else f"を、訳し終えた章から公開しています。現在、第1〜{last}章"}。原文はIAST／デーヴァナーガリーの切り替え、日本語訳のみの表示ができます。物語の流れは「要約ガイド」、各章の内容は「目次と内容梗概」でたどれます。</p>
  <div class="links">
    <a href="harivamsa_1hour.html" class="new">1時間でわかるハリヴァンシャ（入門）</a>
    <a href="harivamsa_guide.html" class="new">読みやすい要約ガイド</a>
    <a href="harivamsa_synopsis.html" class="new">目次と内容梗概（全118章）</a>
    <a href="{KEY}" class="new">目次（全3巻）</a>
    <a href="harivamsa_kadan.html" class="new">巻ごとの目次・詳しい科段</a>
    <a href="{AK}" class="new">付録（異文）の対訳{"" if len(A["secs"])==59 else "・順次公開中"}</a>
{chr(10).join(ln)}
  </div>
</div><!--/hv-->'''
if '<!--hv-->' in s: s=re.sub(r'<!--hv-->.*?<!--/hv-->',lambda m:work,s,flags=re.S)
else: assert s.count('<!--/mbh-->')==1;s=s.replace('<!--/mbh-->','<!--/mbh-->\n\n'+work)
open('index.html','w',encoding='utf-8').write(s);print('新着',min(len(L),10),'ほか',len(L)-10,'／第',last,'章まで')
