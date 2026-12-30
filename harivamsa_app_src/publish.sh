#!/bin/bash
# 使い方: bash harivamsa_app_src/publish.sh （gh-pages の作業ツリーで実行）
set -eo pipefail; export PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
C=$(python3 harivamsa_app_src/check.py); [ -z "$C" ] || { echo "$C"; exit 1; }
python3 harivamsa_app_src/build.py
python3 harivamsa_src/build.py
MSG="ハリヴァンシャ付録の対訳を更新

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01QNku3wBvcqqmV6HSrpCjQR"
git add harivamsa_src harivamsa_app_src harivamsa_*.html; git diff --cached --quiet || git commit -qm "$MSG"
for i in 1 2 3; do
  git fetch -q origin gh-pages; git merge -q --no-edit FETCH_HEAD
  python3 harivamsa_src/top_page.py
  git add index.html; git diff --cached --quiet || git commit -qm "$MSG"
  git push -q origin HEAD:gh-pages && break
done
git log --oneline -1
