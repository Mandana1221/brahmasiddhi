
{
const parts=__PARTS__;
const sub=__SUB__;
const t1=document.getElementById('t1'),t2=document.getElementById('t2'),lb=document.getElementById('lb');
const seg=([id,n,a,b,pg,c])=>`<a href="#${id}" data-n="${n}" data-a="${a}" data-b="${b}" data-p="${pg}" style="left:${a}%;width:${b-a}%;background:${c}" title="${n} ${pg}"><b>${n}</b><s>${pg}</s></a>`;
t1.innerHTML=parts.map(seg).join('');t2.innerHTML=sub.map(seg).join('');
const l0=document.getElementById('l0');
function lay(){
 for(const [tier,box,up] of [[t1,l0,1],[t2,lb,0]]){
  const tot=box.clientWidth,Q=[],L=[];
  for(const el of tier.children){
   const fit=el.clientWidth>=Math.max(el.querySelector('b').scrollWidth,el.querySelector('s').scrollWidth)+12;
   el.querySelectorAll('b,s').forEach(x=>x.style.visibility=fit?'':'hidden');
   if(!fit){const a=+el.dataset.a,b=+el.dataset.b,t=el.dataset.n,w=t.length*12+12,x=a/100*tot,rt=x+w>tot;Q.push({a,b,t,rt,k:rt?b/100*tot:x,l:rt?b/100*tot-w:x,e:rt?b/100*tot:x+w})}
  }
  if(!up) Q.reverse();
  for(const q of Q){q.r=0;for(const o of L) if(q.l<o.e+6&&o.l<q.e+6) q.r=Math.max(q.r,o.r+1);L.push(q)}
  const n=Math.max(0,...L.map(q=>q.r+1));box.style.height=(n*19+(up?0:4))+'px';
  box.innerHTML=L.map(({rt,a,b,r,t})=>`<span class="${rt?'r':''}" style="${rt?'right:'+(100-b):'left:'+a}%;${up?'top':'bottom'}:${up?r*19+'px':'auto'};${up?`height:${(n-r)*19}px`:`top:0;padding-top:${r*19}px`}">${t}</span>`).join('');
 }
}
const mx=Math.max(...parts.map(p=>p[3]-p[2]));const rw=(p,k)=>`<a class="rw ${k}" href="#${p[0]}"><span>${p[1]}</span><span><i style="width:${(p[3]-p[2])/mx*100}%;background:${p[5]}"></i></span><em>${p[4]}</em></a>`;
document.getElementById('rows').innerHTML=parts.map((p,i)=>rw(p,'')+sub.filter(q=>q[0].startsWith(p[0]+'-')||q[0]===p[0]).map(q=>rw(q,'s')).join('')).join('');
const ro=new ResizeObserver(lay);ro.observe(t1);
const tree=document.getElementById('tree');
const btns=[...document.querySelectorAll('[data-d]')];
function depth(d){for(const el of tree.querySelectorAll('details')){const lv=+el.parentElement.className.match(/d(\d+)/)[1];el.open=lv<d;}btns.forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.d===d)));}
btns.forEach(b=>b.addEventListener('click',()=>depth(+b.dataset.d)));
document.getElementById('san').addEventListener('change',e=>tree.classList.toggle('nosan',!e.target.checked));
const items=[...tree.querySelectorAll('li')];
const tts=items.map(li=>li.querySelector(':scope>details>summary .tt, :scope>.row .tt'));
const orig=tts.map(x=>x.innerHTML);
const q=document.getElementById('q');
q.addEventListener('input',()=>{
 const s=q.value.trim().toLowerCase();
 items.forEach((li,i)=>{tts[i].innerHTML=orig[i];li.classList.remove('hide');});
 if(!s) return;
 const hit=new Set();
 items.forEach((li,i)=>{ if(tts[i].textContent.toLowerCase().includes(s)){ let p=li; while(p&&p!==tree){ if(p.tagName==='LI') hit.add(p); if(p.tagName==='DETAILS') p.open=true; p=p.parentElement;} li.querySelectorAll('li').forEach(c=>hit.add(c)); tts[i].innerHTML=('>'+orig[i]+'<').replace(/>([^<]+)</g,(m,x)=>'>'+x.replace(new RegExp(s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),'gi'),y=>'<mark>'+y+'</mark>')+'<').slice(1,-1); }});
 items.forEach(li=>{ if(!hit.has(li)) li.classList.add('hide'); });
});
}
