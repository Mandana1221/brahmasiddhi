(function(g){
var V={'a':'अ','ā':'आ','i':'इ','ī':'ई','u':'उ','ū':'ऊ','ṛ':'ऋ','ṝ':'ॠ','ḷ':'ऌ','ḹ':'ॡ','e':'ए','ai':'ऐ','o':'ओ','au':'औ'};
var M={'a':'','ā':'ा','i':'ि','ī':'ी','u':'ु','ū':'ू','ṛ':'ृ','ṝ':'ॄ','ḷ':'ॢ','ḹ':'ॣ','e':'े','ai':'ै','o':'ो','au':'ौ'};
var C={'kh':'ख','gh':'घ','ch':'छ','jh':'झ','ṭh':'ठ','ḍh':'ढ','th':'थ','dh':'ध','ph':'फ','bh':'भ','k':'क','g':'ग','ṅ':'ङ','c':'च','j':'ज','ñ':'ञ','ṭ':'ट','ḍ':'ड','ṇ':'ण','t':'त','d':'द','n':'न','p':'प','b':'ब','m':'म','y':'य','r':'र','l':'ल','v':'व','ś':'श','ṣ':'ष','s':'स','h':'ह','ḻ':'ळ'};
var VIR='्';
function tok(w){var o=[],i=0;while(i<w.length){var two=w.substr(i,2),one=w[i];
 if(one=='\u0001'){i++;continue}
 if(C[two]&&two.length==2){o.push(['C',two]);i+=2;continue}
 if(two=='ai'||two=='au'){o.push(['V',two]);i+=2;continue}
 if(C[one]){o.push(['C',one]);i++;continue}
 if(V[one]){o.push(['V',one]);i++;continue}
 if(one=='ṃ'||one=='ṁ'){o.push(['X','ं']);i++;continue}
 if(one=='ḥ'){o.push(['X','ः']);i++;continue}
 if(one=='\''||one=='’'){o.push(['X','ऽ']);i++;continue}
 o.push(['X',one]);i++}return o}
function word(w){var t=tok(w.toLowerCase()),s='';
 for(var i=0;i<t.length;i++){var x=t[i];
  if(x[0]=='C'){s+=C[x[1]];var n=t[i+1];
   if(n&&n[0]=='V'){s+=M[n[1]];i++}else s+=VIR}
  else if(x[0]=='V')s+=V[x[1]];else s+=x[1]}return s}
function line(l){
 var ws=l.trim().split(/\s+/),out=[];
 for(var i=0;i<ws.length;i++){var w=ws[i];
  if(out.length&&(/^['’]/.test(w)||/[kgṅcjñṭḍṇtdnpbmyrlvśṣsh]$/i.test(out[out.length-1]))){out[out.length-1]+='\u0001'+w}
  else out.push(w)}
 return out.map(word).join(' ')}
g.iast2deva=line;
})(typeof window!=='undefined'?window:globalThis);

(function(){
  var R=document.documentElement;
  function get(k,d){try{return localStorage.getItem('mbh-'+k)||d}catch(e){return d}}
  function put(k,v){try{localStorage.setItem('mbh-'+k,v)}catch(e){}}
  var done=false;
  function toDeva(on){
    var ps=document.querySelectorAll('.sk .p');
    for(var i=0;i<ps.length;i++){var p=ps[i];
      if(on){ if(p._i===undefined){p._i=p.textContent;
          var last=!p.nextElementSibling; p._d=iast2deva(p._i)+(last?' ॥':' ।');}
        p.textContent=p._d; p.lang='sa-Deva';}
      else if(p._i!==undefined){p.textContent=p._i;p.lang='sa-Latn';}}
  }
  function setScript(s){R.setAttribute('data-script',s);put('script',s);toDeva(s==='deva');sync();}
  function anchorEl(){var vs=document.querySelectorAll('.v,.sh'),y=(document.querySelector('.bar')||{}).offsetHeight||0;
    for(var i=0;i<vs.length;i++){var r=vs[i].getBoundingClientRect();if(r.bottom>y+4)return vs[i]}return null}
  function setView(v){var a=anchorEl();R.setAttribute('data-view',v);put('view',v);sync();if(a)a.scrollIntoView({block:'start',behavior:'instant'});}
  function setTheme(t){if(t)R.setAttribute('data-theme',t);else R.removeAttribute('data-theme');put('theme',t||'');}
  function sync(){
    document.querySelectorAll('[data-set-view]').forEach(function(b){b.setAttribute('aria-pressed',String(b.getAttribute('data-set-view')===R.getAttribute('data-view')))});
    document.querySelectorAll('[data-set-script]').forEach(function(b){b.setAttribute('aria-pressed',String(b.getAttribute('data-set-script')===R.getAttribute('data-script')))});
  }
  document.addEventListener('click',function(e){
    var b=e.target.closest('[data-set-view]'); if(b){setView(b.getAttribute('data-set-view'));return}
    b=e.target.closest('[data-set-script]'); if(b){setScript(b.getAttribute('data-set-script'));return}
    if(e.target.closest('#theme')){var dark=R.getAttribute('data-theme')==='dark'||(!R.getAttribute('data-theme')&&matchMedia('(prefers-color-scheme: dark)').matches);setTheme(dark?'light':'dark')}
  });
  var sel=document.getElementById('jump');
  if(sel)sel.addEventListener('change',function(){var v=sel.value;if(!v)return;var el=document.getElementById(v);if(el){history.replaceState(null,'','#'+v);el.scrollIntoView({block:'start',behavior:'instant'})}sel.value=''});
  setTheme(get('theme',''));
  R.setAttribute('data-view',get('view','bi'));
  var sc=get('script','iast');R.setAttribute('data-script',sc);
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',function(){if(sc==='deva')toDeva(true);sync()});
  else{if(sc==='deva')toDeva(true);sync()}
})();
