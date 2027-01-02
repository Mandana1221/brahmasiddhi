# 図解のための、かんたんな書き方 → HTML。m*.txt から使う
import re,html
_n=[0]
def wrap(s,n):
    "全角 n 字ほどで折る"
    o=[];c='';w=0
    for ch in s:
        d=.56 if ord(ch)<0x250 else 1
        if w+d>n and ch not in '、。」』）・ー々っゃゅょ':
            o.append(c);c='';w=0
        c+=ch;w+=d
    if c:o.append(c)
    return o
plain=lambda s:re.sub(r'<[^>]+>|\[\[.*?\]\]','',s)
def T(x,y,lines,fs,cls='',w=False,a='middle',lh=1.45):
    return f'<text font-size="{fs}" text-anchor="{a}" fill="var(--{cls or "ink"})"{" font-weight=%s700%s"%(chr(34),chr(34)) if w else ""}>'+''.join(f'<tspan x="{x}" y="{y+i*fs*lh:.0f}">{html.escape(l)}</tspan>' for i,l in enumerate(lines))+'</text>'
def svg(w,h,label,body):
    return f'<div class="fig w"><svg viewBox="0 0 {w} {h:.0f}" role="img" aria-label="{html.escape(plain(label),quote=True)}">{body}</svg></div><p class="hint">図は横に動かせます。</p>'
sp=lambda l,n:(l.split('|')+['']*n)[:n]
def tree(L,cap):
    # 一行目=根、- 子、-- 孫。左から右へ
    root=sp(L[0],2); ch=[]
    for l in L[1:]:
        if l.startswith('-- '): ch[-1][1].append(sp(l[3:],2))
        else: ch.append((sp(l[2:],2),[]))
    deep=any(g for _,g in ch); y=16; out='';pos=[]
    def box(x,y,w,a,b,f):
        n=int((w-24)/17); m=int((w-24)/14); t=wrap(plain(a),n); u=wrap(plain(b),m) if b else []
        h=22+len(t)*24+len(u)*20
        return h,f'<rect x="{x}" y="{y:.0f}" width="{w}" height="{h}" rx="12" fill="var(--{f})"/>'+T(x+w/2,y+29,t,17,'ind',True,lh=1.4)+(T(x+w/2,y+29+len(t)*24-2,u,14,lh=1.42) if u else '')
    X=[10,290,620] if deep else [10,380]; W=[210,260,270] if deep else [270,510]
    for c,g in ch:
        y0=y; gp=[]
        for q in g:
            h,s=box(X[2],y,W[2],q[0],q[1],'np'); out+=s; gp.append(y+h/2); y+=h+12
        h,s=box(X[1],0,W[1],c[0],c[1],'soft2')
        cy=(y0+y-12-h)/2 if g else y
        if cy<y0: cy=y0
        h,s=box(X[1],cy,W[1],c[0],c[1],'soft2'); out+=s; mid=cy+h/2; pos.append(mid)
        for p in gp: out+=f'<path d="M{X[1]+W[1]} {mid:.0f}C{X[1]+W[1]+35} {mid:.0f} {X[2]-35} {p:.0f} {X[2]} {p:.0f}" fill="none" stroke="var(--ind)" stroke-width="2"/>'
        y=max(y,cy+h+12)+6
    h,s=box(X[0],0,W[0],*root,'pp'); cy=max(10,(pos[0]+pos[-1])/2-h/2); H=max(y,cy+h+14)
    h,s=box(X[0],cy,W[0],*root,'pp'); out+=s; m=cy+h/2
    for p in pos: out+=f'<path d="M{X[0]+W[0]} {m:.0f}C{X[0]+W[0]+40} {m:.0f} {X[1]-40} {p:.0f} {X[1]} {p:.0f}" fill="none" stroke="var(--saf)" stroke-width="2.5"/>'
    return svg(900,H,cap or root[0]+'の分かれ図',out)
def cycle(L,cap):
    import math
    L=[sp(l,2) for l in L]; n=len(L); W,H=900,460 if n<6 else 520; cx,cy=450,H/2; rx,ry=300,H/2-62; o=''; P=[]
    for i in range(n):
        a=-math.pi/2+2*math.pi*i/n; P.append((cx+rx*math.cos(a),cy+ry*math.sin(a)))
    o+=f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="var(--saf)" stroke-width="3" stroke-dasharray="2 9" stroke-linecap="round"/>'
    for i in range(n):
        a=-math.pi/2+2*math.pi*(i+.5)/n; x,y=cx+rx*math.cos(a),cy+ry*math.sin(a); d=math.degrees(math.atan2(ry*math.cos(a),-rx*math.sin(a)))
        o+=f'<path d="M-9 -8L9 0L-9 8z" fill="var(--saf)" transform="translate({x:.0f} {y:.0f}) rotate({d:.0f})"/>'
    for i,((x,y),(a,b)) in enumerate(zip(P,L),1):
        t=wrap(plain(a),12);u=wrap(plain(b),16) if b else []; h=24+len(t)*23+len(u)*19; w=250
        o+=f'<rect x="{x-w/2:.0f}" y="{y-h/2:.0f}" width="{w}" height="{h}" rx="12" fill="var(--np)" stroke="var(--bg)" stroke-width="4"/>'+T(x,y-h/2+30,t,17,'ind',True,lh=1.35)+(T(x,y-h/2+30+len(t)*23-2,u,14,lh=1.36) if u else '')
    if cap: o+=T(cx,cy,wrap(plain(cap),15),17,'saf',True)
    return svg(W,H,(cap or '')+'：'+' → '.join(a for a,_ in L),o)
def axis(L,cap):
    a,b=sp(L[0],2); P=[sp(l,3) for l in L[1:]]; o='<line x1="40" y1="120" x2="860" y2="120" stroke="var(--ind)" stroke-width="5" stroke-linecap="round"/><path d="M28 120l18 -10v20zM872 120l-18 -10v20z" fill="var(--ind)"/>'
    o+=T(30,160,[a],15,'mute',a='start')+T(870,160,[b],15,'mute',a='end'); mx=0
    for i,(p,t,s) in enumerate(P):
        x=70+float(p)*7.6; up=i%2==0; A=wrap(plain(t),11); B=wrap(plain(s),14) if s else []
        o+=f'<circle cx="{x:.0f}" cy="120" r="10" fill="var(--saf)" stroke="var(--bg)" stroke-width="3"/>'
        xx=min(max(x,115),785)
        if up: o+=T(xx,98-len(B)*19-(len(A)-1)*23,A,16,'ind',True)+(T(xx,100-(len(B)-1)*19,B,13.5,lh=1.4) if B else '')
        else: o+=T(xx,190,A,16,'ind',True)+(T(xx,190+len(A)*22,B,13.5,lh=1.4) if B else ''); mx=max(mx,190+len(A)*22+len(B)*19)
    return svg(900,max(mx,180)+6,cap or f'{a}から{b}への目盛り',o)
def table(L,cap):
    H=L[0].split('|'); o='<div class="tw"><table class="stack">'+(f'<caption>{cap}</caption>' if cap else '')+'<thead><tr>'+''.join(f'<th>{h}</th>' for h in H)+'</tr></thead><tbody>'
    for l in L[1:]:
        c=l.split('|'); assert len(c)==len(H),('列の数',l)
        f=lambda s:re.sub(r'^×',r'<span class="no">×</span>',re.sub(r'^○',r'<span class="yes">○</span>',s))
        o+='<tr>'+''.join(f'<td data-l="{html.escape(plain(h),quote=True)}">{f(x)}</td>' for h,x in zip(H,c))+'</tr>'
    return o+'</tbody></table></div>'
K={'反':('op','反論'),'答':('an','答え'),'定':('ok','定説'),'問':('op','問い'),'他':('op','他派'),'結':('ok','結び'),'論':('an','論点'),'例':('an','たとえ')}
def amap(L,cap,ch):
    o='<div class="amap">'+(f'<p class="cap">{cap}</p>' if cap else '')
    for l in L:
        k,t,s,n=sp(l,4); c,lab=K[k]
        o+=f'<div class="a-{c}"><span class="tag {c}">{lab}</span><b>{t}</b>{"<p>"+s+"</p>" if s else ""}{ch(n) if n else ""}</div>'
    return o+'</div>'
def render(t,ch=lambda n:''):
    out=[]
    for blk in re.split(r'\n\s*\n',t.strip()):
        L=[l for l in blk.split('\n') if l.strip()]
        if not L: continue
        m=re.match(r'!(\w+) ?(.*)',L[0])
        if not m:
            if L[0].startswith('### '): out.append(f'<h4>{L[0][4:]}</h4>'); L=L[1:]
            if L: out.append('<p>'+''.join(L)+'</p>')
            continue
        k,cap=m[1],m[2]; R=L[1:]; c=f'<p class="cap">{cap}</p>' if cap else ''
        if k=='t':
            for q in range(1,len(R)):
                if R[q].startswith('同上|'): R[q]=R[q-1].split('|',1)[0]+R[q][2:]
            out.append(table(R,cap))
        elif k=='flow':
            o=c+'<div class="flow">'; prev=False
            for l in R:
                if l[0]=='>': o+=f'<span>↓ {l[1:].strip()}</span>'; prev=False
                else:
                    a,b=sp(l,2); o+=('<span>↓</span>' if prev else '')+f'<div><b>{a}</b>{b}</div>'; prev=True
            out.append(o+'</div>')
        elif k=='chain': out.append(c+'<div class="chain">'+''.join(f'<div><b>{a}</b>{b}</div>' for a,b in (sp(l,2) for l in R))+'</div>')
        elif k=='vs': out.append(c+f'<div class="{"grid3" if len(R)>2 else "grid2"}">'+''.join(f'<div class="card"><h4>{a}{" <span class=%stag an%s>%s</span>"%(chr(34),chr(34),g) if g else ""}</h4><p>{b}</p></div>' for a,g,b in (sp(l,3) for l in R))+'</div>')
        elif k=='tree': out.append(c+tree(R,cap))
        elif k=='cycle': out.append(cycle(R,cap))
        elif k=='axis': out.append(c+axis(R,cap))
        elif k=='nest':
            o='';e=''
            for i,l in enumerate(R):
                a,b=sp(l,2); o+=f'<div class="nx n{i%2}"><b>{a}</b>{" "+b if b else ""}'; e+='</div>'
            out.append(c+'<div class="nest">'+o+e+'</div>')
        elif k=='link': out.append(c+'<div class="lnk">'+''.join(f'<div>{a}</div><span>{r}</span><div>{b}</div>' for a,r,b in (sp(l,3) for l in R))+'</div>')
        elif k=='qa': out.append(c+'<div class="qa">'+''.join(f'<div class="{"Q" if l[0]=="Q" else "A"}"><b>{"問" if l[0]=="Q" else "答"}</b><span>{l[2:]}</span></div>' for l in R)+'</div>')
        elif k=='syl': out.append(c+'<div class="syl">'+''.join(f'<div>{a}</div><div>{b}</div>' for a,b in (sp(l,2) for l in R))+'</div>')
        elif k=='map': out.append(amap(R,cap,ch))
        elif k=='pt': out.append(f'<div class="pts"><p class="cap">{cap or "要点"}</p><ol>'+''.join(f'<li>{l}</li>' for l in R)+'</ol></div>')
        elif k=='cav': out.append(f'<div class="caveat">{"".join(([cap] if cap else [])+R)}</div>')
        elif k=='pv': out.append(f'<div class="pv"><b>{cap or "要点"}</b>{"".join(R)}</div>')
        elif k=='note': out.append(f'<p class="note">{"".join(([cap] if cap else [])+R)}</p>')
        elif k=='svg': out.append(svg(900,int(cap.split(' ',1)[0]),cap.split(' ',1)[1],''.join(R)))
        else: raise SystemExit('知らない書き方 '+k)
    return '\n'.join(out)
CSS='''.hero .nav{flex-wrap:wrap;overflow:visible}.ch{scroll-margin-top:12px}.ch>.in>h2{display:flex;gap:.6em;align-items:baseline}.ch>.in>h2 .no_{flex:none;background:var(--saf);color:var(--bg);border-radius:8px;font-size:.7em;padding:.1em .55em}
.sec{margin-top:34px;scroll-margin-top:12px}.sec>h3{font-size:20px;color:var(--ind);border-left:5px solid var(--saf);padding-left:12px}h4{font:700 16px/1.5 "Noto Serif","Noto Serif JP",serif;color:var(--ind);margin:0 0 .4em}p+h4,div+h4{margin-top:20px}
.led{font-size:17px;border-bottom:1px solid var(--line);padding-bottom:14px}.in>*+div,.sec>*+div,.add>*+div,.add+.add{margin-top:16px}.sec>div+p,.add>div+p,.in>div+p{margin-top:16px}.in>.sec.sec{margin-top:42px}
.cap,caption{font-size:14px;font-weight:700;color:var(--mute);margin:18px 0 8px;text-align:left}caption{margin:0;padding:0 0 8px}
.chain{display:flex;flex-wrap:wrap;gap:26px}.chain>div{flex:1 1 150px;position:relative;background:var(--np);border-radius:12px;padding:12px 14px;font-size:14.5px;line-height:1.6}.chain b{display:block;color:var(--ind);font-size:16px}.chain>div:not(:last-child)::after{content:"→";position:absolute;right:-22px;top:50%;transform:translateY(-50%);color:var(--saf);font-weight:700;font-size:18px}
@media(max-width:640px){.chain{display:grid;gap:28px}.chain>div:not(:last-child)::after{content:"↓";right:50%;top:auto;bottom:-27px;transform:none}}
.nest{max-width:820px}.nx{border:2px solid var(--ind);border-radius:14px;padding:10px 14px;font-size:15px;background:var(--soft)}.nx .nx{margin-top:8px}.nx.n1{background:var(--bg);border-color:var(--saf)}.nx>b{color:var(--ind);margin-right:.5em}
.lnk{display:grid;grid-template-columns:1fr auto 1fr;gap:10px 12px;align-items:center;max-width:900px}.lnk>div{background:var(--np);border-radius:10px;padding:10px 14px;height:100%;font-size:15px}.lnk>div:nth-child(3n){background:var(--pp)}.lnk>span{color:var(--saf);font-weight:700;font-size:14px;text-align:center;max-width:8em}
.amap{display:grid;gap:10px;max-width:900px}.amap .cap{margin:0}.amap>div{border-left:6px solid var(--ind);background:var(--soft);border-radius:0 12px 12px 0;padding:10px 16px}.amap>.a-op{border-color:var(--saf);margin-right:clamp(0px,6vw,70px)}.amap>.a-an,.amap>.a-ok{margin-left:clamp(0px,6vw,70px)}.amap>.a-ok{border-color:var(--ok);background:var(--okbg)}.amap p{margin:.2em 0 0;font-size:15px}.amap .go{font-size:13px;white-space:nowrap}.band.alt .amap>div:not(.a-ok),.band.alt .nx.n0{background:var(--bg)}
.pts{border:2px solid var(--ok);border-radius:14px;padding:14px 20px;background:var(--okbg)}.pts .cap{margin:0 0 6px;color:var(--ok);font-size:15px}.pts ol{margin:0;padding-left:1.5em}.pts li{margin:.35em 0}
:root{--soft2:light-dark(#e9ebf5,#242a4a)}'''
