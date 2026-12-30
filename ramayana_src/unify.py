#!/usr/bin/env python3
"""ラーマーヤナの固有名詞の書き方をそろえる。 python3 ramayana_src/unify.py [--write]
カタカナの一続きを単位に置き換える（長い語の一部は変えない）。何度実行しても同じ結果になる。"""
import re,sys,os,html,collections
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULE='''ラーグハヴァ ラーグヴァ ラーグァ=ラーガヴァ
ラーグ=ラグ
スィーター=シーター
カークツタ カークッツタ カークツスタ カーカクトスタ=カークトスタ
カクツタ カクッツタ=カクトスタ
ソウミトリ ソーミトリ スミトレー スミトレ=サウミトリ
ヴァーリ バーリン=ヴァーリン
スマーリ=スマーリン
マーリ=マーリン
マーヤーヴィー=マーヤーヴィン
ジャーンバヴァン=ジャーンバヴァーン
マーリヤヴァン=マーリヤヴァーン
マーリャヴァット マーリヤヴァト=マーリヤヴァット
アンシュマット=アンシュマーン
ジャターユス=ジャターユ
ヒマラヤ=ヒマーラヤ
ヒマヴァーン ヒマヴァン=ヒマヴァット
リクシャヴァト=リクシャヴァット
ヴィヴァスヴァン ヴィヴァスヴァト=ヴィヴァスヴァット
ドゥヴィヴィダ=ドヴィヴィダ
ティミドゥヴァジャ=ティミドヴァジャ
ヤヴァドゥヴィーパ=ヤヴァドヴィーパ
ケーサリー ケサリン ケーシャリン=ケーサリン
プラマーティー プラマーティ=プラマーティン
ヴェーガダルシー=ヴェーガダルシン
ジャンブーマーリン ジャンブマーリー=ジャンブマーリン
マハーマーリー=マハーマーリン
サンフラーディ=サンフラーディン
アサマンジャス=アサマンジャ
ユダージト=ユダージット
ウルミラー=ウールミラー
ジャナキー=ジャーナキー
ケーカイー=カイケーイー
マンターラー=マンタラー
ルーマー=ルマー
ターターカー=タータカー
シャバレー=シャバラー
ダヌー=ダヌ
マヌー=マヌ
ロヒニー=ローヒニー
ロヒタ=ローヒタ
ターンラー=タームラー
ターンラパルニー=タームラパルニー
シンシュパー=シンシャパー
チャヴァナ チャヤヴァナ=チヤヴァナ
ゴータマ=ガウタマ
カンドゥル=カンドゥ
クシャラジャ=リクシャラジャス
シャタクラト=シャタクラトゥ
クランチャ=クラウンチャ
マーンダータル=マーンダートリ
マーリーチ=マーリーチャ
マトゥラー=マドゥラー
ヴィドゥユッジフヴァ ヴィドユジジフヴァ=ヴィディユッジフヴァ
ヴィドゥユンマーリン=ヴィディユンマーリン
ヴィドユトケーシャ=ヴィディユトケーシャ
ヴィドユッダンシュトラ=ヴィディユッダンシュトラ
ヴィドヤーダラ ヴィドゥヤーダラ=ヴィディヤーダラ
ポーラスティヤ パウラストヤ=パウラスティヤ
カールッティケーヤ=カールティケーヤ
カールッティカ=カールティカ
ヴァータピ=ヴァーターピ
アナランニヤ=アナラニヤ
パルジャンニヤ=パルジャニヤ
ヒランニヤカシプ=ヒラニヤカシプ
ヒランヤナーバ=ヒラニヤナーバ
トリヤムバカ=トリヤンバカ
アリシュタネーミン=アリシュタネーミ
ヴァーラキルヤ=ヴァーラキリヤ
プラジャングハ=プラジャンガ
バースカカルナ=バーサカルナ
マットンマッタ=マットーンマッタ
スートゥーラシラス=ストゥーラシラス
ウパインドラ=ウペーンドラ
パカシャーサナ=パーカシャーサナ
デュマトセーナ=ディユマトセーナ
ドゥシヤンタ=ドゥシュヤンタ
ターリクシャ=タールクシャ
シャイビャ=シャイビヤ
ヴィダートゥリ=ヴィダートリ
ダートゥリ=ダートリ
ナイリタ=ナイルリタ
チャイトラタ チャイトラタラ=チャイトララタ
パウロミー=パウローミー
サーンカーシャ サーンカーシヤー=サーンカーシュヤー
サルヴァバウマ=サールヴァバウマ
ウッチャイッシュラヴァス=ウッチャイヒシュラヴァス
ヴィンデャ=ヴィンディヤ
サンデャー=サンディヤー
パーリヤートラ=パーリヤートラ
パリヤートラ=パーリヤートラ
カンボージャ=カーンボージャ
ラークシャス ラクシャス=ラークシャサ
ヴァイシャ=ヴァイシュヤ
アーディティ=アディティ'''
M={}
for l in RULE.split('\n'):
    a,b=l.split('=')
    for x in a.split(): M[x]=b
KA=re.compile('[ァ-ヴー]+');CNT=collections.Counter()
KASY={'カーシュヤパ','カシュヤパ','カーシヤパ','カシヤパ','カーシャパ','カシャパ'}
def conv(t,sk=''):
    t=re.sub('ラン力ー','ランカー',t)
    t=re.sub('マーリヤヴァーン山|マーリヤヴァン山','マーリヤヴァット山',t)
    def f(m):
        w=m[0];r=M.get(w,w)
        if w in KASY: r='カシュヤパ' if 'kaśyap' in sk and 'kāśyap' not in sk else 'カーシュヤパ' if 'kāśyap' in sk else 'カシュヤパ' if sk else r
        if w in('ダイテヤ','ダイテーヤ') and sk: r='ダイテーヤ' if 'daitey' in sk or 'daitya' not in sk else 'ダイティヤ'
        if r!=w: CNT[w+'→'+r]+=1
        return r
    return KA.sub(f,t)
def text(t,sk=''):  # タグの外だけ
    return ''.join(x if x.startswith('<') else conv(x,sk) for x in re.split('(<[^>]*>)',t))
def page(t):
    out=[];sk=''
    for p in re.split(r'(<script.*?</script>|<style.*?</style>)',t,flags=re.S):
        if p.startswith(('<script','<style')): out.append(p);continue
        q=re.split(r'(<div class="v" id="v[^>]*>.*?</p></div>)',p,flags=re.S)
        for x in q:
            m=re.match(r'<div class="v" id=.*?<div class="sk"[^>]*>(.*?)</div>',x,re.S)
            out.append(text(x,m[1]) if m else text(x))
    return ''.join(out)
if __name__=='__main__':
    F=[f'ramayana_k{k}_bilingual.html' for k in range(1,8)]+['ramayana_complete_bilingual.html','ramayana_synopsis.html','ramayana_guide.html','ramayana_1hour.html']+[f'ramayana_src/kadan/{k}.txt' for k in range(1,8)]
    for f in F:
        s=open(f'{ROOT}/{f}',encoding='utf-8').read();n=page(s) if f.endswith('html') else conv(s)
        if n!=s and '--write' in sys.argv: open(f'{ROOT}/{f}','w',encoding='utf-8').write(n)
        print(f,sum(a!=b for a,b in zip(s.split('\n'),n.split('\n'))),'行')
    print(sum(CNT.values()),'か所',' '.join(f'{k}{v}' for k,v in CNT.most_common()))
