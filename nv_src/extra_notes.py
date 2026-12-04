"""NV 対訳ページの解説欄に加える研究ノート。

キーは (ページのファイル名, ブロックの id)。値は解説欄の末尾に加える HTML。
nv_src/apply.py が読み込んで差し込む。
"""

KATAOKA = '片岡 [1999d]'

REF = ('<p class="lit-ref">文献：片岡啓 [1999d]「永遠のダルマと顕在化――祭事教学ミーマーンサーにおける「ダルマ開顕説」再建に向けて――」'
       '『インド哲学仏教学研究』6，東京大学大学院人文社会系研究科インド哲学仏教学研究室。'
       '赤松明彦 [1991]「ウッディヨータカラの思想 NV研究(2)，apūrva をめぐって」『伊原照蓮博士古稀記念論文集』377–398。'
       'Halbfass, W. [1980] “Karma, Apūrva, and ‘Natural’ Causes,” in <i>Karma and Rebirth in Classical Indian Traditions</i>, '
       'ed. W. D. O’Flaherty, Berkeley, 268–302.</p>')


def box(body):
    return f'<div class="lit"><span class="lbl">研究ノート（{KATAOKA}）</span>{body}</div>'


NOTES = {
    ('nyayavarttika-2-taiyaku.html', 'u79'): box(
        f'<p>{KATAOKA} は、この反論者がアプールヴァを、天界・神格と並ぶ超感覚的なもの（<i>atīndriya</i>）で、'
        '教示（<i>upadeśa</i>）によってのみ知られるものと考えている点に注目しています。'
        'また、<i>āpta</i> を「適切な」と取る同格の複合語の解釈は、『サーンキヤ・カーリカー』第5頌（<i>āptaśrutir āptavacanaṃ tu</i>）の伝統的な一解釈にも見られるので、'
        'この反論のすべてをミーマーンサー学派に帰するのは無理かもしれない、と注記しています。'
        'ヒンディー訳がこれをサーンキヤの反論とすることと合う指摘です。</p>'),

    ('nyayavarttika-2-taiyaku.html', 'u80'): box(
        f'<p>{KATAOKA} は、Uddyotakara がここで挙げる性質（何かに依存すること・他のためにあること・事物であること・教えの対象であること・無常であること）から、'
        '反論者の考えるアプールヴァの性質を逆に推し量っています。'
        'ミーマーンサー学派も認める「事物であること」「教えの対象であること」を除くと、反論者のアプールヴァは、'
        '何にも依存しない（基体をもたない）、他のためのものでない（主要なものである）、永遠である、ということになります。'
        'このうち「永遠である」は次のブロックで反論者自身がはっきり述べ、'
        '「基体をもたない」はジャヤンタ『ニヤーヤ・マンジャリー』の「祭式と天界の間にあり、存続し、基体をもたないアプールヴァ」'
        '（<i>svargayāgāntarālavartinaḥ sthirasya nirādhārasyāpūrvasya</i>）という記述で確かめられる、としています。</p>'),

    ('nyayavarttika-2-taiyaku.html', 'u81'): box(
        f'<p>このブロックで反論者が説く「永遠のアプールヴァを、行為が顕現させる」という考えを、{KATAOKA} は、'
        'ミーマーンサー学派の古い学説「ダルマ開顕説」（<i>dharma-abhivyakti-vāda</i>、片岡の仮称）として再建しています。'
        'Halbfass [1980] がこの箇所を、クマーリラ以前のアプールヴァ説（祭式によって呼び出され顕現する、基体をもたない非人格的な力）への批判として指摘し、'
        '赤松 [1991] がこの部分を和訳・検討しましたが、Uddyotakara が批判する学説の具体像は、まだ明らかにされていませんでした。</p>'
        f'<p>{KATAOKA} によれば、この説の骨組みは次のとおりです。'
        'ダルマは永遠で、常にそこにある（<i>avasthita eva</i>）。それが、アグニホートラ献供やソーマ祭などの具体的な祭祀行為によって開顕し（<i>abhivyakti</i>）、果報をもたらす。'
        '「ダルマが開顕する」の代わりに「アプールヴァが開顕する」とも言われる。'
        'この場合の <i>apūrva</i>（「新たなもの」）は、「ヴェーダからのみ新たに知られる」という認識のうえでの新しさではなく、'
        '具体的な行為によってこの場に新たに立ち現れる、という存在のうえでの新しさと解しうる。'
        'そのアプールヴァは基体をもたず（<i>nirādhāra</i>）、しばらく存続し（<i>sthira</i>）、果報をもたらす（<i>phalaprada</i>）。'
        '一つで永遠であっても、開顕させる人の違いによって（<i>vyañjakabhedāt</i>）、開顕させた人にだけ果報をもたらす。'
        'このブロックの反論者の言葉「永遠のアプールヴァでも、それを顕現させる者に果報がある。そして行為は顕現のためのものである」'
        '（<i>nityam apy apūrvaṃ yo ’bhivyanakti tasya phalam, abhivyaktyarthā ca kriyā</i>）は、まさにこの考えを伝えています。'
        '行為は開顕のためのものなので、行為が無意味になる（<i>kriyālopa</i>）という過失も避けられる、というのが反論者の論理です。</p>'
        '<p>同じ考えは、ほかの学派の文献にも見られます。'
        'バルトリハリ（『ヴァーキヤパディーヤ』自注、『マハーバーシャ・ディーピカー』の「ダルマは常にある。それはアグニホートラなどによって開顕される」）、'
        'バーヴィヴェーカ『中観心論』（「新たなものも、行為によって開顕される」）、'
        'シンハスーリ（『ナヤチャクラ』注。アプールヴァを「まだ見られていない特殊なダルマ」<i>adṛṣṭo dharmaviśeṣaḥ</i> と言い換える）です。'
        'また、クマーリラは「新たに生じるもの」（<i>apūrvajanman</i>）をダルマとする説を退けており、'
        'ジャヤンタはこれを「祭式などの行為によって実現されるアプールヴァなるダルマ」とする「古ミーマーンサー学者」（<i>vṛddhamīmāṃsaka</i>）の説として紹介しています。</p>'
        f'<p>{KATAOKA} は、この説が少なくとも5世紀後半にさかのぼり、シャバラ以前からクマーリラの時代（7世紀前半）まで、ミーマーンサー学派の主流の説だったと推定しています。'
        'シャバラのように祭祀行為そのものをダルマとすると、ダルマは行為とともにすぐ滅び、果報との間にアプールヴァをはさむ必要があります。'
        'これに対して「ダルマ開顕説」では、ダルマの永遠性を保ちながら、ダルマから直接に果報が生じることを説明できます。</p>'
        + REF),

    ('nyayavarttika-2-taiyaku.html', 'u83'): box(
        '<p>反論者の「アプールヴァは一つであっても、顕現させるものの違いに従うので、あたかも違うもののようになる」'
        '（<i>ekam apy apūrvaṃ vyañjakabhedānuvidhānād bhinnam iva bhavati</i>）という言葉を、'
        f'{KATAOKA} は「ダルマ開顕説」の要約として重視しています。'
        '同じく顕現の例とされる永遠の音素が一つであること（『ミーマーンサー・スートラ』1.1.15）から見て、永遠のダルマも一つと考えられていたとするのが妥当だ、とします。'
        'そして存在のあり方として整理すると、永遠のダルマが普遍（<i>sāmānya</i>）、開顕させる具体的な祭祀行為が個物（<i>vyakti</i>）、'
        '行為に限定されて立ち現れるダルマ（アプールヴァ）が特殊（<i>viśeṣa</i>）にあたる、と説明しています。'
        '一つの顔が剣や鏡に映って違って見えるというこのブロックのたとえも、この構図に沿ったものです。</p>'),
}

CSS = ('.mula .exp .lit{margin-top:10px;padding-top:10px;border-top:1px dashed var(--line)}'
       '.mula .exp .lit .lbl{color:#4F6B3A}'
       '.mula .exp .lit .lit-ref{font-size:.88em;color:var(--muted,#7E7265)}')


# ---- スートラ 1.1.8 の詳しい解説（図と表） ----

def guide(body):
    return f'<div class="gd"><span class="lbl">詳しい解説（図と表）</span>{body}</div>'


_G118 = '''
<p class="gd-lead">スートラ1.1.8「それ（証言）は、見られた対象をもつものと見られない対象をもつものとで、二種である」は、認識手段の定義のプラカラナ（スートラ1.1.3–1.1.8）の最後のスートラです。Uddyotakara の注は短いですが、次の四つのことを述べています。</p>
<ol class="gd-points">
<li><b>「二種」は限定のため</b>：さまざまな証言も、知覚の対象か推理の対象かのどちらかに収まる。</li>
<li><b>もう一つの読み方</b>：話し手が対象を知覚で知ったか、推理で知ったかによる二種。</li>
<li><b>話し手を限定しない</b>：聖仙・アーリヤ人・異国人に共通の定義である。</li>
<li><b>四つの認識手段のまとめ</b>：四つの認識手段によって、神々・人間・動物の営みが成り立つ。</li>
</ol>

<h5 class="gd-h">1．注釈の重なり</h5>
<figure class="gd-fig"><div class="gd-scroll">
<svg viewBox="0 0 640 410" role="img" aria-label="スートラ1.1.8に対する四つの注釈の重なり">
<defs><marker id="gd8a" viewBox="0 0 10 10" refX="5" refY="9" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,0 L5,10 z" class="gd-ah"/></marker></defs>
<rect x="20" y="10" width="600" height="56" rx="6" class="gd-box gd-box-s"/>
<text x="36" y="33" class="gd-th">ニヤーヤ・スートラ 1.1.8</text>
<text x="36" y="55" class="gd-t">「それ（証言）は、見られた対象・見られない対象をもつので、二種である」</text>
<line x1="320" y1="66" x2="320" y2="88" class="gd-ln" marker-end="url(#gd8a)"/>
<rect x="20" y="92" width="600" height="70" rx="6" class="gd-box"/>
<text x="36" y="115" class="gd-th">ヴァーツヤーヤナ『バーシュヤ』</text>
<text x="36" y="137" class="gd-t">対象がこの世で見られる証言 ／ 対象があの世で理解される証言</text>
<text x="36" y="155" class="gd-ts">目的：見られない対象をもつ証言（ヴェーダ）も認識手段であることを示す</text>
<line x1="320" y1="162" x2="320" y2="184" class="gd-ln" marker-end="url(#gd8a)"/>
<rect x="20" y="188" width="600" height="104" rx="6" class="gd-box gd-box-v"/>
<text x="36" y="211" class="gd-th">ウッディヨータカラ『ヴァールッティカ』（このブロック）</text>
<text x="36" y="233" class="gd-t">① 限定のため　② 話し手の違いによる二種</text>
<text x="36" y="255" class="gd-t">③ 聖仙・アーリヤ人・異国人に共通　④ 四つの認識手段で営みが成り立つ</text>
<text x="36" y="277" class="gd-ts">「認識手段の定義のプラカラナ」をここで閉じる</text>
<line x1="320" y1="292" x2="320" y2="314" class="gd-ln" marker-end="url(#gd8a)"/>
<rect x="20" y="318" width="290" height="80" rx="6" class="gd-box"/>
<text x="36" y="341" class="gd-th">ヴァーチャスパティ『ティーカー』</text>
<text x="36" y="363" class="gd-ts">①をバーシュヤの説、②を自説として解説</text>
<text x="36" y="383" class="gd-ts">②で「語り手」の語が補われる理由を説明</text>
<rect x="330" y="318" width="290" height="80" rx="6" class="gd-box"/>
<text x="346" y="341" class="gd-th">ウダヤナ『パリシュッディ』</text>
<text x="346" y="363" class="gd-ts">スートラを引き、認識手段の部を</text>
<text x="346" y="383" class="gd-ts">結びの詩節で閉じる</text>
</svg></div>
<figcaption>図1　スートラ1.1.8に対する注釈の重なり。下の書物が、すぐ上の書物を解説する。</figcaption>
</figure>

<h5 class="gd-h">2．「二種」は限定のため（<i>niyama</i>）</h5>
<p>Uddyotakara はまず「『それは二種である』とは、限定のためである」と言います。証言にはさまざまな種類がありますが（「さまざまに分かれる証言」）、それが語る対象は、知覚の対象であるか、推理の対象であるか、のどちらかに必ず収まる、ということです。図2のように、どんな証言も、この二つの箱のどちらかに入ります。</p>
<figure class="gd-fig"><div class="gd-scroll">
<svg viewBox="0 0 640 250" role="img" aria-label="さまざまな証言が、知覚の対象と推理の対象の二つに収まる">
<defs><marker id="gd8b" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" class="gd-ah"/></marker></defs>
<text x="20" y="24" class="gd-th">さまざまに分かれる証言</text>
<rect x="20" y="40" width="200" height="40" rx="6" class="gd-box"/><text x="120" y="66" text-anchor="middle" class="gd-t">日常の言葉</text>
<rect x="20" y="96" width="200" height="40" rx="6" class="gd-box"/><text x="120" y="122" text-anchor="middle" class="gd-t">医学書などの教え</text>
<rect x="20" y="152" width="200" height="40" rx="6" class="gd-box"/><text x="120" y="178" text-anchor="middle" class="gd-t">ヴェーダの祭式の規定</text>
<line x1="220" y1="60" x2="396" y2="72" class="gd-ln" marker-end="url(#gd8b)"/>
<line x1="220" y1="116" x2="396" y2="80" class="gd-ln" marker-end="url(#gd8b)"/>
<line x1="220" y1="116" x2="396" y2="168" class="gd-ln gd-dash" marker-end="url(#gd8b)"/>
<line x1="220" y1="172" x2="396" y2="176" class="gd-ln" marker-end="url(#gd8b)"/>
<rect x="400" y="40" width="220" height="70" rx="6" class="gd-box gd-box-s"/>
<text x="510" y="68" text-anchor="middle" class="gd-th">見られた対象をもつ</text>
<text x="510" y="92" text-anchor="middle" class="gd-ts">対象は知覚でも確かめられる</text>
<rect x="400" y="140" width="220" height="70" rx="6" class="gd-box gd-box-v"/>
<text x="510" y="168" text-anchor="middle" class="gd-th">見られない対象をもつ</text>
<text x="510" y="192" text-anchor="middle" class="gd-ts">対象は推理でしか近づけない</text>
<text x="20" y="238" class="gd-ts">左の三つは説明のための例。どんな証言の対象も、右の二つのどちらかに収まる（第三の種類はない）。</text>
</svg></div>
<figcaption>図2　「限定のため」の意味。証言は二種で尽きる。</figcaption>
</figure>

<h5 class="gd-h">3．二つの読み方</h5>
<p>Uddyotakara は「あるいは」と言って、もう一つの読み方を示します。「見られた対象をもつ・見られない対象をもつ」を、話し手の側から読むのです。知覚によって知られた対象が「見られた対象」、推理によって知られた対象が「見られない対象」です。</p>
<div class="gd-tw"><table class="gd-tb">
<caption>表1　スートラ1.1.8の二つの読み方</caption>
<thead><tr><th scope="col">観点</th><th scope="col">バーシュヤの読み（第一の読み）</th><th scope="col">話し手の違いによる読み（第二の読み）</th></tr></thead>
<tbody>
<tr><th scope="row">何で分けるか</th><td>証言が語る<b>対象</b>のあり方</td><td>話し手が対象を<b>どう知ったか</b></td></tr>
<tr><th scope="row">見られた対象をもつ</th><td>対象がこの世で見られる証言</td><td>対象を知覚で知った話し手の証言</td></tr>
<tr><th scope="row">見られない対象をもつ</th><td>対象があの世で理解される証言（天界など）</td><td>対象を推理で知った話し手の証言</td></tr>
<tr><th scope="row">論じる相手</th><td>見られた対象の証言だけを認める人</td><td>（特定の相手はない）</td></tr>
<tr><th scope="row">ヴァーチャスパティの補足</th><td>天界と祭式の関係などは、信頼できる人が作ったという徴表で正しさが推理された証言だけから知られる</td><td>「語り手」の語を補うと、理由が証言（主題）の性質になる。聖仙は「見た話し手」にだけ入る</td></tr>
</tbody></table></div>

<h5 class="gd-h">4．話し手を限定しない</h5>
<p>次に Uddyotakara は、バーシュヤ（スートラ1.1.7の注）の「これは聖仙・アーリヤ人・異国人に共通の定義である」という言葉を受けて、「すべての人に証言による営みが見られるので、（話し手についての）限定はない」と言います。信頼できる人かどうかは、身分や出自ではなく、事物を知っているか、正しく伝えようとしているかで決まります。</p>
<figure class="gd-fig"><div class="gd-scroll">
<svg viewBox="0 0 640 230" role="img" aria-label="聖仙・アーリヤ人・異国人に共通の、信頼できる人の条件">
<defs><marker id="gd8c" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" class="gd-ah"/></marker></defs>
<rect x="20" y="20" width="170" height="44" rx="6" class="gd-box"/><text x="105" y="48" text-anchor="middle" class="gd-t">聖仙（ṛṣi）</text>
<rect x="20" y="92" width="170" height="44" rx="6" class="gd-box"/><text x="105" y="120" text-anchor="middle" class="gd-t">アーリヤ人（ārya）</text>
<rect x="20" y="164" width="170" height="44" rx="6" class="gd-box"/><text x="105" y="192" text-anchor="middle" class="gd-t">異国人（mleccha）</text>
<line x1="190" y1="42" x2="256" y2="104" class="gd-ln" marker-end="url(#gd8c)"/>
<line x1="190" y1="114" x2="256" y2="114" class="gd-ln" marker-end="url(#gd8c)"/>
<line x1="190" y1="186" x2="256" y2="124" class="gd-ln" marker-end="url(#gd8c)"/>
<rect x="260" y="40" width="360" height="150" rx="6" class="gd-box gd-box-v"/>
<text x="280" y="68" class="gd-th">共通の定義：信頼できる人（āpta）</text>
<text x="280" y="98" class="gd-t">・事物を直接に知っている</text>
<text x="280" y="126" class="gd-t">・見たとおりに伝えようとする</text>
<text x="280" y="154" class="gd-t">・教示する（語る）</text>
<text x="280" y="178" class="gd-ts">身分や出自は条件に入らない</text>
</svg></div>
<figcaption>図3　「聖仙・アーリヤ人・異国人に共通の定義」。三つの条件は、ヒンディー訳の注が挙げる「信頼できる人」の特徴による。</figcaption>
</figure>

<h5 class="gd-h">5．四つの認識手段のまとめ</h5>
<p>最後に Uddyotakara は「このように、これら四つの認識手段があり、それらによって神々・人間・動物の言語活動（日常の営み）が成り立つ」と述べて、認識手段の定義のプラカラナを閉じます。スートラ1.1.3で挙げた四つの認識手段の定義が、ここで出そろったことになります。</p>
<div class="gd-tw"><table class="gd-tb">
<caption>表2　認識手段の定義のプラカラナで定義された四つの認識手段</caption>
<thead><tr><th scope="col">スートラ</th><th scope="col">認識手段</th><th scope="col">定義（要点）</th></tr></thead>
<tbody>
<tr><th scope="row">1.1.4</th><td>知覚（<i>pratyakṣa</i>）</td><td>感官と対象との接触から生じた知で、言葉で言い表されず、逸脱せず、確定的なもの</td></tr>
<tr><th scope="row">1.1.5</th><td>推理（<i>anumāna</i>）</td><td>知覚にもとづく。前件をもつもの・残余をもつもの・一般的に見られたもの、の三種</td></tr>
<tr><th scope="row">1.1.6</th><td>類比（<i>upamāna</i>）</td><td>よく知られたものとの共通性から、論証されるべきものを論証すること</td></tr>
<tr><th scope="row">1.1.7</th><td>証言（<i>śabda</i>）</td><td>信頼できる人の教示</td></tr>
<tr><th scope="row">1.1.8</th><td>証言の二種</td><td>見られた対象をもつものと、見られない対象をもつもの</td></tr>
</tbody></table></div>
<figure class="gd-fig"><div class="gd-scroll">
<svg viewBox="0 0 640 170" role="img" aria-label="四つの認識手段によって、神々・人間・動物の営みが成り立つ">
<defs><marker id="gd8d" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" class="gd-ah"/></marker></defs>
<rect x="20" y="20" width="120" height="40" rx="6" class="gd-box"/><text x="80" y="46" text-anchor="middle" class="gd-t">知覚</text>
<rect x="160" y="20" width="120" height="40" rx="6" class="gd-box"/><text x="220" y="46" text-anchor="middle" class="gd-t">推理</text>
<rect x="300" y="20" width="120" height="40" rx="6" class="gd-box"/><text x="360" y="46" text-anchor="middle" class="gd-t">類比</text>
<rect x="440" y="20" width="180" height="40" rx="6" class="gd-box gd-box-s"/><text x="530" y="46" text-anchor="middle" class="gd-t">証言（二種）</text>
<line x1="80" y1="60" x2="300" y2="104" class="gd-ln" marker-end="url(#gd8d)"/>
<line x1="220" y1="60" x2="310" y2="104" class="gd-ln" marker-end="url(#gd8d)"/>
<line x1="360" y1="60" x2="330" y2="104" class="gd-ln" marker-end="url(#gd8d)"/>
<line x1="530" y1="60" x2="345" y2="104" class="gd-ln" marker-end="url(#gd8d)"/>
<rect x="120" y="108" width="400" height="48" rx="6" class="gd-box gd-box-v"/>
<text x="320" y="138" text-anchor="middle" class="gd-th">神々・人間・動物の営み（言語活動）</text>
</svg></div>
<figcaption>図4　四つの認識手段によって、あらゆる生き物の営みが成り立つ。</figcaption>
</figure>

<h5 class="gd-h">6．四つの注釈の比較</h5>
<div class="gd-tw"><table class="gd-tb">
<caption>表3　スートラ1.1.8について、四つの注釈が述べること</caption>
<thead><tr><th scope="col">注釈</th><th scope="col">主な内容</th></tr></thead>
<tbody>
<tr><th scope="row">バーシュヤ</th><td>この世で対象が見られる証言と、あの世で理解される証言。こうして聖仙の言葉と世俗の言葉が分けられる。見られない対象をもつ証言も、対象を推理させるので認識手段である</td></tr>
<tr><th scope="row">ヴァールッティカ</th><td>限定のため。話し手の違いによる二種。聖仙・アーリヤ人・異国人に共通。四つの認識手段で営みが成り立つ</td></tr>
<tr><th scope="row">ティーカー</th><td>①をバーシュヤの説、②を自説として解説。「語り手」の語を補う理由（理由が主題の性質になるため）。詳しい検討は吟味の段（第二篇）へ</td></tr>
<tr><th scope="row">パリシュッディ</th><td>スートラを引き、認識手段の部を結びの詩節で閉じる</td></tr>
</tbody></table></div>
<p class="gd-rel">関連：<a href="../nbh_zenyaku_01a.html#n8">NBh 全訳 8（スートラ1.1.8）</a>　／　<a href="../nvtt_zenyaku_01c.html#n8-2">NVTT 全訳 8.2 詳しい解説</a>　／　<a href="../nvtp_zenyaku_01c.html#n2-22-19">NVTP 全訳 2.22.19</a></p>
'''

NOTES[('nyayavarttika-2-taiyaku.html', 'u86')] = guide(_G118)

CSS += ('.mula .exp .gd{margin-top:10px;padding-top:10px;border-top:1px dashed var(--line)}'
        '.mula .exp .gd .lbl{color:var(--accent)}'
        '.mula .exp .gd p{margin:0 0 .7em}'
        '.gd .gd-points{padding-left:1.4em;margin:0 0 .8em}'
        '.gd .gd-h{font-size:1rem;color:var(--accent);margin:1.4em 0 .5em;padding-bottom:.2em;border-bottom:1px solid var(--line)}'
        '.gd .gd-fig{margin:.6em 0 1em;background:var(--card);border:1px solid var(--line);border-radius:6px;padding:.7em}'
        '.gd .gd-scroll{overflow-x:auto}'
        '.gd .gd-fig svg{width:100%;min-width:560px;height:auto;display:block}'
        '.gd .gd-fig figcaption{font-size:.82rem;color:var(--muted);margin-top:.4em}'
        '.gd .gd-box{fill:var(--paper);stroke:var(--line);stroke-width:1.2}'
        '.gd .gd-box-s{fill:var(--gold-soft);stroke:var(--gold)}'
        '.gd .gd-box-v{fill:var(--accent-soft);stroke:var(--accent);stroke-width:1.6}'
        '.gd .gd-t{fill:var(--ink);font-size:15px}'
        '.gd .gd-th{fill:var(--accent);font-size:15px;font-weight:700}'
        '.gd .gd-ts{fill:var(--muted);font-size:13px}'
        '.gd .gd-ln{stroke:var(--muted);stroke-width:1.6;fill:none}'
        '.gd .gd-dash{stroke-dasharray:5 4}'
        '.gd .gd-ah{fill:var(--muted)}'
        '.gd .gd-tw{overflow-x:auto;margin:.5em 0 1em}'
        '.gd .gd-tb{border-collapse:collapse;width:100%;min-width:520px;font-size:.86rem;line-height:1.7;background:var(--card)}'
        '.gd .gd-tb caption{text-align:left;font-size:.82rem;color:var(--muted);padding-bottom:.3em}'
        '.gd .gd-tb th,.gd .gd-tb td{border:1px solid var(--line);padding:.35em .55em;vertical-align:top;text-align:left}'
        '.gd .gd-tb thead th{background:var(--accent-soft)}'
        '.gd .gd-tb tbody th{background:var(--band);white-space:nowrap}'
        '.gd .gd-rel{font-size:.84rem;color:var(--muted);border-top:1px dashed var(--line);padding-top:.5em}'
        '.gd .gd-tb tbody th{min-width:6.5em}')
