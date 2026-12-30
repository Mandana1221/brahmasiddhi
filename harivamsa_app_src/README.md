# ハリヴァンシャ付録I 対訳の元データ

プネー校訂本の付録I（Appendix I、本文から外された59篇・9,854詩節）の梵和対訳。`python3 harivamsa_app_src/build.py` で、リポジトリ直下の `harivamsa_app_*.html` を作る。HTML は直接編集せず、`ja/篇_部分.txt` を直す。

- `sanskrit.tsv.gz` … 原文（篇・部分・行・話者・本文）。GRETIL の番号つきの版（`hv_appau.htm`）から `prep.py` で作成。同じ本文の `sa_harivaMza-app1` には行番号がないため。異本の挿入句は除いた。
- `ja/篇_部分.txt` … `# 篇_部分|要旨` の後に、`行番号|訳文` を1行ずつ。行がそろっていないとビルドが止まる。
- `titles.json` … 篇の題、入る場所、説明。`groups.json` … ページ分け。
- `show.py 篇_部分…` … 原文を表示する。`check.py` … 括弧の対応と異種文字の点検（何も出なければよい）。
- `publish.sh` … 点検、ビルド、トップページの更新、gh-pages への push をまとめて行う。

訳文の方針は `harivamsa_src/README.md` と同じ。校閲はしていない。読みの不確かな語は推定で訳した。第41篇のヨーガと宇宙論の部分に、とくに推定が多い。
