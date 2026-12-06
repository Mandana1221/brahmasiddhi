#!/bin/bash
# usage: publish.sh NN   (builds specs/NN.txt, rebuilds previous, regenerates indexes, pushes gh-pages + dev branch)
set -e
cd /home/user/brahmasiddhi/tools_sd
N=$1; P=$(printf "%02d" $((10#$N - 1)))
python3 build.py specs/$N.txt
if [ -f specs/$P.txt ]; then python3 build.py specs/$P.txt; fi
python3 index.py
cd /home/user/gh
git add nbh_seidoku_*.html nbh_seidoku.css nbh_index.html
git commit -q -m "Nyāyabhāṣya close reading: installment $N" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01QNku3uanEfDRiED6HAKYcV"
for i in 1 2 3 4; do git push -q origin gh-pages && break || sleep $((2**i)); done
cd /home/user/brahmasiddhi
git add tools_sd nbh_seidoku_00.html
git commit -q -m "Close-reading tools/specs: installment $N" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01QNku3uanEfDRiED6HAKYcV" || true
for i in 1 2 3 4; do git push -q origin claude/festive-wozniak-u96sga && break || sleep $((2**i)); done
echo published $N
