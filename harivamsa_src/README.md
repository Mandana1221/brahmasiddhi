# ハリヴァンシャ対訳の元データ

`python3 harivamsa_src/build.py` で、リポジトリ直下の `harivamsa_*.html`（目次と各巻）を作る。HTML は直接編集せず、`ja/章.txt` を直す。体裁はマハーバーラタの対訳と同じ。

- `sanskrit.tsv.gz` … プネー校訂本（P. L. Vaidya 校訂）の本文（章・詩節・本文）。GRETIL の `sa_harivaMza.txt` から `prep.py` で作成。異本の挿入句は除いた。番号の誤植は並びから直した。
- `ja/章.txt` … `# 章|章の要約` の後に、`詩節番号|訳文` を1行ずつ。詩節がそろっていないとビルドが止まる。
- `parts.json` … 巻名、章の範囲、紹介文、ページ分け。
- `show.py 章 [終わりの章]` … 原文を表示する。
- `check.py` … 括弧の対応と、まぎれ込んだ異種文字を点検する。何も出なければよい。
- `top_page.py` … トップページの新着と叙事詩の欄を更新する。
- `publish.sh` … 点検、ビルド、トップページの更新、gh-pages への push をまとめて行う。

## 訳文の方針
マハーバーラタの対訳（`mahabharata_src/README.md`）と同じ訳語を使う。
- 詩節ごとに訳し、省略や要約をしない。〔　〕は補い、（　）は説明。
- 電子テキストに話者の表示がないので、話者が替わる詩節の先頭に `〔〜は言った。〕` を補う。その発言には括弧を付けない。文中の発言は『　』、その中は「　」。
- 語り手の地の文は「だ・である」体。

## 目次・詳しい科段
- `python3 harivamsa_src/kadan.py` で、対訳ページと、巻ごとの科段 `harivamsa_bN_kadan.html`、一覧 `harivamsa_kadan.html` をまとめて作る（publish.sh からも呼ばれる）。仕組みと体裁はマハーバーラタの科段と同じ。
- 大きな区分と段は `kadan/巻.txt`（`=開始章|区分名||要旨`、`-開始章|段の見出し`）。章の見出しは `ja/章.txt` の要旨。
- 章の中の区切りと見出しは機械で決めている。話者は訳文の〔〜は言った。〕と機械の判定により、`kadan/speakers.txt` に書いたものはそれを優先する。

## 読みもの3ページ（yomimono.py）

`harivamsa_1hour.html`（1時間でわかる）、`harivamsa_guide.html`（要約ガイド）、`harivamsa_synopsis.html`（目次と内容梗概）を作る。
本文は `yomimono/1hour.html` と `yomimono/guide.html` を直す。梗概は `ja/章.txt` の1行目をそのまま使う。
`[[章|文字]]`、`[[章-詩節|文字]]` は対訳へのリンクになる。体裁（css）はラーマーヤナの同じ3ページから写したもの。
