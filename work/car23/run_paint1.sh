#!/bin/bash
cd /c/Users/C4/Desktop/cadd || exit 1
W=work/car23
echo "Read work/car23/paint-1.md and do it. Attached in order: livery reference strip (paint/ref01.png), our model from the front (views/front34.png), from the left (views/left.png) and from behind (views/rear34.png). Obey the token budget strictly." | codex exec -m gpt-6.3-astra --effort high -s workspace-write --skip-git-repo-check -C "C:/Users/C4/Desktop/cadd" -o $W/codex-summary-p1.md -i $W/paint/ref01.png -i $W/views/front34.png -i $W/views/left.png -i $W/views/rear34.png - > $W/codex-log-p1.txt 2>&1
echo "exit $?"; grep -n "^ERROR" $W/codex-log-p1.txt | tail -2; cat $W/codex-summary-p1.md
s=$(ls -t ~/.codex/sessions/*/*/*/*.jsonl | head -1)
echo; grep -o '"total_token_usage":{[^}]*}' "$s" | tail -1; grep -o '"used_percent":[0-9.]*,"window_minutes":[0-9]*' "$s" | tail -2
