#!/bin/bash
# 使い方: bash mahabharata_src/publish.sh 翻訳中の巻の訳了章（巻は VOL）
# ビルド → トップページ更新 → コミット → 作業ブランチと gh-pages へ push
set -eo pipefail
VOL=11
cd "$(dirname "$0")/.."
git fetch -q origin gh-pages; git add -A
git diff --cached --quiet || git commit -qm "マハーバーラタ対訳：第${VOL}巻第$1章まで訳を追加

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01QNku3vQh3eErYzKwHoQEML"
git merge -q --no-edit origin/gh-pages
L=$(python3 mahabharata_src/build.py); echo "$L" | grep "第${VOL}巻"
python3 -W ignore mahabharata_src/top_page.py "$1"
git add -A
git diff --cached --quiet || git commit -qm "マハーバーラタ対訳：第${VOL}巻第$1章まで公開

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01QNku3vQh3eErYzKwHoQEML"
git push -q -u origin HEAD
git push -q origin HEAD:gh-pages
git log --oneline -1
