# Brahmasiddhi ページの元データ

- `pNN.txt` 対訳（1ファイル=1冊）。`#`=科段の見出し、`@開始-終了`=原文ユニットの範囲、`>`=解説
- `units.json` 原文（GRETIL: S. Kuppuswami Sastri 校訂 1937、入力 Diwakar Acharya、CC BY-NC-SA 4.0）を区切ったもの
- `fix.txt` 原文の読みを改めたユニット、`gi.txt` 科段の要旨、`zu1.py`/`zu2.py` 図解の内容、`css/` 体裁
- 作り直し（`pip install indic_transliteration` が必要）。このフォルダで:

      python3 build.py . css .. && python3 buildzu.py . css .. && python3 build.py . css ..

## シャンカパーニ注（`sankhapani/`）

- `cu.json` 注の原文（刊本第二部の OCR を文ごとに区切ったもの）、`cb.json` 本文ブロックと科段の対応
- `t/NN.txt` 訳（`@開始-終了|本文ブロック`、`=番号|誤|正` は原文の直し、`>` は解説）、`extra.txt` 追加の直し
- `parts.txt` 各冊の題と導入、`chap.txt` 章の要旨、`zu1.py`/`zu2.py` 図解の内容
- 作り直し。`sankhapani/` の中で:

      python3 bc.py .. ../.. && python3 buildzu.py . ../css ../.. && python3 bc.py .. ../..

- 本文側のページは `sp_of_block.json`（bc.py が書き出す）を使って注へリンクするので、注を直したあとに作り直す

## ローマ字版（`brahmasiddhi_translit/`）

- 対訳ページの原文から `python3 brahmasiddhi_src/translit.py` で作る（KH と IAST、本文と注の4ファイル）
