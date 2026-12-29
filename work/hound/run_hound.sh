#!/bin/bash
# usage: run_hound.sh 1   (step 2 only after the user has seen and approved the shape pictures)
cd /c/Users/C4/Desktop/cadd || exit 1
W=work/hound; P=$1
[ "$P" = 1 ] || { echo "only step 1 is released"; exit 2; }
echo "Read work/hound/hound-1.md and do step 1 only (grey shape and four pictures: left, front, three-quarter, top, 1600x900, as PNG in work/hound/), then STOP. Blender: tools/blender/blender-4.5.18-windows-x64/blender.exe, run with --background --factory-startup --python-exit-code 1 --python. Obey the token budget strictly." | codex exec -m gpt-6.3-astra --effort high -s workspace-write --skip-git-repo-check -C "C:/Users/C4/Desktop/cadd" -o $W/codex-summary-h$P.md - > $W/codex-log-h$P.txt 2>&1
echo "exit $?"; grep -n "^ERROR" $W/codex-log-h$P.txt | tail -2; cat $W/codex-summary-h$P.md
s=$(ls -t ~/.codex/sessions/*/*/*/*.jsonl | head -1)
echo; grep -o '"total_token_usage":{[^}]*}' "$s" | tail -1; grep -o '"used_percent":[0-9.]*,"window_minutes":[0-9]*' "$s" | tail -2
