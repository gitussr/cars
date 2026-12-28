#!/bin/bash
cd /c/Users/C4/Desktop/cadd || exit 1
W=work/hound
echo "Read work/hound/hound-2.md and do it, then STOP. Attached in order: round 1 left, front, three-quarter, top. Blender: tools/blender/blender-4.5.18-windows-x64/blender.exe, run with --background --factory-startup --python-exit-code 1 --python. Obey the token budget strictly." | codex exec -m gpt-6.3-astra --effort high -s workspace-write --skip-git-repo-check -C "C:/Users/C4/Desktop/cadd" -o $W/codex-summary-h2.md -i $W/h1/left.png -i $W/h1/front.png -i $W/h1/three-quarter.png -i $W/h1/top.png - > $W/codex-log-h2.txt 2>&1
echo "exit $?"; grep -n "^ERROR" $W/codex-log-h2.txt | tail -2; cat $W/codex-summary-h2.md
s=$(ls -t ~/.codex/sessions/*/*/*/*.jsonl | head -1)
echo; grep -o '"total_token_usage":{[^}]*}' "$s" | tail -1; grep -o '"used_percent":[0-9.]*,"window_minutes":[0-9]*' "$s" | tail -2
