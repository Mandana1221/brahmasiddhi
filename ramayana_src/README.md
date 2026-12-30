# ラーマーヤナの道具
- `python3 ramayana_src/unify.py --write`：固有名詞の書き方をそろえる（対訳7ページ、梗概、ガイド、科段の区分）。規則はファイルの先頭の表。何度実行しても同じ結果。
- `python3 ramayana_src/kadan.py`：対訳ページから、巻ごとの目次・詳しい科段（`ramayana_kN_kadan.html`、一覧 `ramayana_kadan.html`）を作る。区分は `kadan/巻.txt`。訳文を直したら、これも実行する。
