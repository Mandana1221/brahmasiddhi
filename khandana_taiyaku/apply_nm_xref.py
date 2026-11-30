"""『ニヤーヤマカランダ』対訳ページに、『カンダナカンダカーディヤ』への逆リンクを書き込む。
使い方: python3 apply_nm_xref.py <nyayamakaranda_taiyaku のディレクトリ> [xref_nyayamakaranda.json]
何度実行しても同じ結果になる（同じリンクは二重に入れない）。"""
import json,sys,os,re,html
d=sys.argv[1]; js=sys.argv[2] if len(sys.argv)>2 else os.path.join(os.path.dirname(__file__),'xref_nyayamakaranda.json')
data=json.load(open(js,encoding='utf-8'))
CSS='<style id="khxref-css">p.khxref{margin:.4em 0 0;font-size:.9em;line-height:1.6}p.khxref a{word-break:break-all}</style>'
byfile={}
for e in data: f,i=e['target'].split('#'); byfile.setdefault(f,[]).append((i,e['links']))
for f,items in byfile.items():
  p=os.path.join(d,f); t=open(p,encoding='utf-8').read(); n=0
  if 'id="khxref-css"' not in t: t=t.replace('</head>',CSS+'</head>',1)
  for i,links in items:
    para='<p class="khxref" data-for="%s">'%i+'<br>'.join('〔%s〕<a href="%s" target="_blank" rel="noopener">%s</a>'%(x['kind'],x['url'],html.escape(x['label'])) for x in links)+'</p>'
    t=re.sub(r'<p class="khxref" data-for="%s">.*?</p>'%re.escape(i),'',t)
    m=re.search(r'<(article|h3|section|div)[^>]*\bid="%s"[^>]*>'%re.escape(i),t)
    if not m: print('not found',f,i); continue
    if m.group(1)=='article':
      end=t.index('</article>',m.end()); t=t[:end]+para+t[end:]
    else:
      end=t.index('</%s>'%m.group(1),m.end())+len('</%s>'%m.group(1)); t=t[:end]+para+t[end:]
    n+=1
  open(p,'w',encoding='utf-8').write(t); print(f,n)
