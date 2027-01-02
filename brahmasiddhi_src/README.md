# Brahmasiddhi ページの元データ

- `pNN.txt` 対訳（1ファイル=1冊）。`#`=科段の見出し、`@開始-終了`=原文ユニットの範囲、`>`=解説
- `units.json` 原文（GRETIL: S. Kuppuswami Sastri 校訂 1937、入力 Diwakar Acharya、CC BY-NC-SA 4.0）を区切ったもの
- `fix.txt` 原文の読みを改めたユニット、`gi.txt` 科段の要旨、`zu1.py`/`zu2.py` 図解の内容、`css/` 体裁
- 作り直し（`pip install indic_transliteration` が必要）。このフォルダで:

      python3 build.py . css .. && python3 buildzu.py . css .. && python3 build.py . css ..
