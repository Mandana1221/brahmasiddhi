import re,json,math,html
B=None
def refs(t):
    def r(m):
        o=[]
        for x in m[1].split(','):
            a,b=x.split('-');k='b%02d-%d'%(int(a),int(b)); assert k in B,k
            o.append('<a class="rf" href="../brahmasiddhi_sankhapani_taiyaku/part%02d.html#b%s">第%d冊 b%s</a>'%(int(a),b,int(a),b))
        return ' '.join(o)
    return re.sub(r'\{([\d,\-]+)\}',r,t)
def wd(c): return 0.55 if ord(c)<0x2000 else 1
def wrap(t,w):
    L=[''];n=0
    for c in t:
        if c=='|': L.append('');n=0;continue
        if n+wd(c)>w and c not in '、。」』）？・ー': L.append('');n=0
        L[-1]+=c;n+=wd(c)
    return L
def box(x,y,w,h,title,lines=(),kind='n',fs=14,ts=12):
    st={'a':('#c25a12','none','#f4f1ea'),'n':('#ffffff1a','#ffffff55','#f4f1ea'),'g':('#ffb27a','none','#1b2347')}[kind] if kind in 'ang' else {'P':('var(--pp)','var(--saf)','var(--ink)'),'N':('var(--np)','var(--ind)','var(--ink)'),'O':('var(--okbg)','var(--ok)','var(--ink)'),'B':('var(--bg)','var(--line)','var(--ink)')}[kind]
    T=wrap(title,(w-16)/fs); S=[]
    for l in lines: S+=wrap(l,(w-16)/ts)
    tot=len(T)*(fs+4)+len(S)*(ts+5)
    o='<rect x="%g" y="%g" width="%g" height="%g" rx="10" fill="%s" stroke="%s" stroke-width="1.5"/>'%(x,y,w,h,st[0],st[1]);yy=y+(h-tot)/2+fs
    if tot>h-6: print('!! overflow',title,tot,h)
    for l in T: o+='<text x="%g" y="%g" fill="%s" font-weight="700" font-size="%d">%s</text>'%(x+w/2,yy,st[2],fs,l); yy+=fs+4
    yy+=1
    for l in S: o+='<text x="%g" y="%g" fill="%s" font-size="%d">%s</text>'%(x+w/2,yy,st[2],ts,l); yy+=ts+5
    return o
def arr(x1,y1,x2,y2,c='#ffb27a',lab='',dash=False):
    o='<path d="M%g %gL%g %g" stroke="%s" stroke-width="1.8" fill="none" marker-end="url(#m%s)"%s/>'%(x1,y1,x2,y2,c,'h' if c=='#ffb27a' else 'f',' stroke-dasharray="5 4"' if dash else '')
    if lab: o+='<text x="%g" y="%g" fill="%s" font-size="12" text-anchor="middle">%s</text>'%((x1+x2)/2,(y1+y2)/2-6,'var(--mute)',lab)
    return o
N=[0]
def svg(w,h,body,label):
    N[0]+=1;k=str(N[0]);return ('<svg viewBox="0 0 %d %d" role="img" aria-label="%s"><defs><marker id="mh" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#ffb27a"/></marker><marker id="mf" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--mute)"/></marker></defs><g text-anchor="middle">%s</g></svg>'%(w,h,html.escape(label),body)).replace('id="m','id="m'+k).replace('url(#m','url(#m'+k)
def flow(items,goal):
    """items: (title, sub, pages, anchor?, kind)"""
    n=len(items);per=4 if n>3 else n;W=1120;gw=150;bw=(W-gw-30-24*per)/per;rows=math.ceil(n/per);hh=96;o='';H=rows*hh+(rows-1)*24+20
    for i,(t,s,p,k) in enumerate(items):
        r,c=divmod(i,per);x=6+c*(bw+24);y=10+r*(hh+24)
        o+=box(x,y,bw,hh,t,[s,p],k)
        if c<per-1 and i<n-1: o+=arr(x+bw+2,y+hh/2,x+bw+22,y+hh/2)
        elif i<n-1: o+='<path d="M%g %gV%gH%gV%g" stroke="#ffb27a" stroke-width="1.8" fill="none" marker-end="url(#mh)"/>'%(x+bw/2,y+hh,y+hh+12,6+bw/2,y+hh+22)
        else: o+=arr(x+bw+2,y+hh/2,W-gw-8,H/2)
    o+=box(W-gw-6,H/2-40,gw,80,goal[0],[goal[1]],'g',15)
    return '<div class="map">%s</div><p class="hint" style="color:#c8cbe0">図は横にスクロールできます。</p>'%svg(W,H,o,'論の流れ：'+'→'.join(i[0] for i in items)+'→'+goal[0]+goal[1])
def table(head,rows): return '<div class="tw"><table class="stack"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'%(''.join('<th>%s</th>'%h for h in head),''.join('<tr>%s</tr>'%''.join('<td>%s</td>'%c for c in r) for r in rows))
def qa(rows):
    o='';n={'Q':0,'A':0}
    for k,t in rows: n[k]+=1;o+='<div class="%s"><b>%s%d</b><span>%s</span></div>'%(k,'反' if k=='Q' else '答',n[k],t)
    return '<div class="qa">%s</div>'%o
def steps(rows): return '<div class="steps">%s</div>'%''.join('<div><b>%s</b>%s</div>'%r for r in rows)
def q(sa,ja): return '<p class="q" lang="sa">%s<small lang="ja">%s</small></p>'%(sa,ja)
def fig(s,cap=''): return '<div class="fig w">%s</div><p class="hint">図は横にスクロールできます。</p>%s'%(s,'<p class="note">%s</p>'%cap if cap else '')
def bar(rows):
    c=['background:var(--saf);color:#fff;font-weight:700','background:var(--np);color:var(--ind)']
    return '<div class="bar">%s</div><div class="ax">%s</div>'%(''.join('<div style="flex:%g;%s">%s</div>'%(w,c[0] if k else c[1],t) for w,t,k,p in rows),''.join('<span style="flex:%g">%s</span>'%(w,p) for w,t,k,p in rows))
