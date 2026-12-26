#!/bin/bash
# Stage 1 of Race Car 23: exterior wireframe only.
cd /c/Users/C4/Desktop/cadd || exit 1
W=work/car23
args=(); for v in side_left side_right top front rear front34 rear34 wheel; do args+=(-i "$W/ref/$v.png"); done
echo "Follow work/car23/wireframe-3.md (it builds on wireframe-1.md and wireframe-2.md). Attached in order from work/car23/ref: side_left, side_right, top, front, rear, front34, rear34, wheel. Wireframe only. If work/car23/build_car23.py already exists, continue from it. Start with the resume notes at the end of wireframe-3.md. Stop when the matching round is finished." | codex exec -m gpt-6.3-astra --effort high -s workspace-write --skip-git-repo-check -C "C:/Users/C4/Desktop/cadd" -o $W/codex-summary-3b.md "${args[@]}" - > $W/codex-log-3b.txt 2>&1
echo "exit $?"; grep -n "^ERROR" $W/codex-log-3b.txt | tail -2; cat $W/codex-summary-3b.md
