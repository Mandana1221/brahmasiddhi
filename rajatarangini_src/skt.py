"""サンスクリット処理：京都ハーヴァード式テキスト → IAST・デーヴァナーガリー、韻律判定、詩脚分割"""
import re, unicodedata
KH={'A':'ā','I':'ī','U':'ū','R':'ṛ','M':'ṃ','H':'ḥ','G':'ṅ','J':'ñ','T':'ṭ','D':'ḍ','N':'ṇ','Z':'ś','S':'ṣ','z':'ś'}
def kh2iast(s):
    s=s.replace('RR','ṝ').replace('lR','ḷ')
    return ''.join(KH.get(c,c) for c in s)
V={'a':'','ā':'ा','i':'ि','ī':'ी','u':'ु','ū':'ू','ṛ':'ृ','ṝ':'ॄ','ḷ':'ॢ','e':'े','ai':'ै','o':'ो','au':'ौ'}
VI={'a':'अ','ā':'आ','i':'इ','ī':'ई','u':'उ','ū':'ऊ','ṛ':'ऋ','ṝ':'ॠ','ḷ':'ऌ','e':'ए','ai':'ऐ','o':'ओ','au':'औ'}
C={'k':'क','kh':'ख','g':'ग','gh':'घ','ṅ':'ङ','c':'च','ch':'छ','j':'ज','jh':'झ','ñ':'ञ','ṭ':'ट','ṭh':'ठ','ḍ':'ड','ḍh':'ढ','ṇ':'ण','t':'त','th':'थ','d':'द','dh':'ध','n':'न','p':'प','ph':'फ','b':'ब','bh':'भ','m':'म','y':'य','r':'र','l':'ल','v':'व','ś':'श','ṣ':'ष','s':'स','h':'ह'}
TOK=re.compile(r'ai|au|[kgcjṭḍtdpb]h|.',re.S)
def toks(s): return TOK.findall(s)
def deva(s):
    out=[];prev=False
    for t in toks(s):
        if t in C:
            if prev: out.append('्')
            out.append(C[t]);prev=True
        elif t in V:
            out.append(V[t] if prev else VI[t]);prev=False
        else:
            if prev: out.append('्');prev=False
            out.append({'ṃ':'ं','ḥ':'ः',"'":'ऽ','|':'।','‖':'॥','0':'०','1':'१','2':'२','3':'३','4':'४','5':'५','6':'६','7':'७','8':'८','9':'९'}.get(t,t))
    if prev: out.append('्')
    return ''.join(out)
def aksaras(s):
    """音節の列。各要素は (文字列, 重さ)。空白は直前の音節に付ける。"""
    ts=toks(s); syl=[];cur='';n=len(ts);i=0;idx=[]
    # 母音位置で切る
    res=[];buf=''
    i=0
    while i<n:
        t=ts[i]
        if t in V:
            buf+=t;i+=1
            while i<n and ts[i] in ('ṃ','ḥ'): buf+=ts[i];i+=1
            # 語末子音（次が空白か終わり）は前に付ける
            j=i
            while j<n and ts[j] in C: j+=1
            if j>=n or ts[j]==' ':
                if j>=n or all(k in C for k in ts[i:j]): buf+=''.join(ts[i:j]);i=j
            if i<n and ts[i]==' ': buf+=' ';i+=1
            res.append(buf);buf=''
        else: buf+=t;i+=1
    if buf:
        if res: res[-1]+=buf
        else: res=[buf]
    w=[]
    longv={'ā','ī','ū','ṝ','e','ai','o','au'}
    for k,a in enumerate(res):
        tt=[x for x in toks(a) if x not in (' ',"'",'-')]
        vi=next((q for q,x in enumerate(tt) if x in V),None)
        if vi is None: w.append('L');continue
        heavy=tt[vi] in longv or any(x in 'ṃḥ' for x in tt[vi+1:])
        if not heavy:
            c=sum(x in C for x in tt[vi+1:])
            if k+1<len(res):
                for x in toks(res[k+1]):
                    if x in C:c+=1
                    elif x in V:break
            heavy=c>=2
        w.append('G' if heavy else 'L')
    return res,''.join(w)
G=dict(m='GGG',n='LLL',b='GLL',y='LGG',j='LGL',r='GLG',s='LLG',t='GGL',g='G',l='L')
def P(x): return ''.join(G[c] for c in x)
MET={'Indravajrā':'ttjgg','Upendravajrā':'jtjgg','Rathoddhatā':'rnrlg','Svāgatā':'rnbgg','Śālinī':'mttgg','Dodhaka':'bbbgg','Vātormī':'mbtgg',
'Vaṃśastha':'jtjr','Indravaṃśā':'ttjr','Drutavilambita':'nbbr','Toṭaka':'ssss','Bhujaṅgaprayāta':'yyyy','Pramitākṣarā':'sjss','Vaiśvadevī':'mmyy','Jaladharamālā':'mbsm','Mañjubhāṣiṇī':'sjsjg','Praharṣiṇī':'mnjrg','Rucirā':'jbsjg','Mattamayūra':'mtysg','Vasantatilakā':'tbjjgg','Mālinī':'nnmyy','Śikhariṇī':'ymnsblg','Pṛthvī':'jsjsylg','Hariṇī':'nsmrslg','Mandākrāntā':'mbnttgg','Narkuṭaka':'njbjjlg','Śārdūlavikrīḍita':'msjsttg','Mattebhavikrīḍita':'sbrnmylg','Sragdharā':'mrbnyyy','Suvadanā':'mrbnyblg','Citralekhā':'mbnyyy','Kusumitalatāvellitā':'mtnyyy','Pañcacāmara':'jrjrjg','Aparājitā':'nnrslg','Praharaṇakalikā':'nnbnlg','Mahāmālikā':'nnrrrr','Rathoddhatā*':'rnrlg','Prabhā':'nnrr','Kāmadattā':'nnry','Lalitā':'tbjr','Bhramaravilasitā':'mbnlg'}
MET={k.strip('*'):P(v) for k,v in MET.items()}
HALF={'Puṣpitāgrā':('nnry','njjrg'),'Viyoginī':('ssjg','sbrlg'),'Aupacchandasika（Mālabhāriṇī）':('ssjgg','sbry'),'Aparavaktra':('nnrlg','njjr')}
HALF={k:(P(a),P(b)) for k,(a,b) in HALF.items()}
def eq(a,p): return len(a)==len(p) and a[:-1]==p[:-1]
def mora(w): return sum(2 if c=='G' else 1 for c in w)
def analyse(h1,h2):
    """二つの半詩節から (韻律名, [[脚a,脚b],[脚c,脚d]]) を返す。脚は音節列"""
    A,wa=aksaras(h1);B,wb=aksaras(h2)
    for nm,p in MET.items():
        n=len(p)
        if len(wa)==2*n==len(wb):
            pads=[wa[:n],wa[n:],wb[:n],wb[n:]]
            if sum(eq(x,p) for x in pads)>=3: 
                if n==11 and nm in('Indravajrā','Upendravajrā') or n==12 and nm in('Vaṃśastha','Indravaṃśā'):
                    if not all(eq(x,p) for x in pads): continue
                return nm,[[A[:n],A[n:]],[B[:n],B[n:]]]
    for nm,(p,q) in HALF.items():
        n=len(p)
        if len(wa)==len(wb)==n+len(q):
            pads=[(wa[:n],p),(wa[n:],q),(wb[:n],p),(wb[n:],q)]
            if sum(eq(x,y) for x,y in pads)>=3: return nm,[[A[:n],A[n:]],[B[:n],B[n:]]]
    for n,ns,label in((11,('Indravajrā','Upendravajrā'),'Upajāti'),(12,('Vaṃśastha','Indravaṃśā'),'Upajāti（Vaṃśastha・Indravaṃśā）')):
        if len(wa)==2*n==len(wb) and sum(any(eq(x,MET[k]) for k in ns) for x in(wa[:n],wa[n:],wb[:n],wb[n:]))>=3:
            return label,[[A[:n],A[n:]],[B[:n],B[n:]]]
    if len(wa)==16 and len(wb)==16: return 'Śloka',[[A[:8],A[8:]],[B[:8],B[8:]]]
    # āryā 類
    def cut(S,w,t):
        s=0
        for i,c in enumerate(w):
            s+=2 if c=='G' else 1
            if s>=t: return [S[:i+1],S[i+1:]] if s==t else None
    ma,mb=mora(wa),mora(wb)
    ma2=ma+(wa[-1]=='L');mb2=mb+(wb[-1]=='L')
    for nm,x,y in(('Āryā',30,27),('Gīti',30,30),('Upagīti',27,27),('Udgīti',27,30),('Āryāgīti',32,32)):
        if x in(ma,ma2) and y in(mb,mb2):
            c1,c2=cut(A,wa,12),cut(B,wb,12)
            if c1 and c2: return nm,[c1,c2]
            return nm,[[A],[B]]
    if 15<=len(wa)<=18 and 15<=len(wb)<=18: # 音節の増減があるシュローカ
        return 'Śloka',[[A[:8],A[8:]] if len(wa)==16 else [A],[B[:8],B[8:]] if len(wb)==16 else [B]]
    return None,[[A],[B]]
