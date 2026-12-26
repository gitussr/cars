#!/bin/bash
# Exact 2D trace of the user's drawings. No Blender.
cd /c/Users/C4/Desktop/cadd || exit 1
W=work/car23; mkdir -p $W/trace
args=(); for v in side_left top front rear front34 rear34; do args+=(-i "$W/ref/$v.png"); done
echo "Follow work/car23/trace-2.md. Attached in order from work/car23/ref: side_left, top, front, rear, front34, rear34. 2D tracing only, no Blender. Stop when the clean-up is finished." | codex exec -m gpt-6.3-astra --effort high -s workspace-write --skip-git-repo-check -C "C:/Users/C4/Desktop/cadd" -o $W/codex-summary-trace2.md "${args[@]}" - > $W/codex-log-trace2.txt 2>&1
echo "exit $?"; grep -n "^ERROR" $W/codex-log-trace2.txt | tail -2; cat $W/codex-summary-trace2.md
