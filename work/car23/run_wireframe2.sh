#!/bin/bash
# Stage 1 of Race Car 23: exterior wireframe only.
cd /c/Users/C4/Desktop/cadd || exit 1
W=work/car23
args=(); for v in side_left top front rear front34 rear34; do args+=(-i "$W/ref/$v.png"); done
echo "Follow work/car23/wireframe-2.md (it builds on wireframe-1.md). Attached in order from work/car23/ref: side_left, top, front, rear, front34, rear34. Wireframe only. If work/car23/build_car23.py already exists, continue from it. Stop when the correction round is finished." | codex exec -m gpt-6.3-astra --effort high -s workspace-write --skip-git-repo-check -C "C:/Users/C4/Desktop/cadd" -o $W/codex-summary-2.md "${args[@]}" - > $W/codex-log-2.txt 2>&1
echo "exit $?"; grep -n "^ERROR" $W/codex-log-2.txt | tail -2; cat $W/codex-summary-2.md
