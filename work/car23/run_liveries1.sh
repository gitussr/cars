#!/bin/bash
cd /c/Users/C4/Desktop/cadd || exit 1
W=work/car23
echo "Read work/car23/liveries-1.md and do it. Attached in order: reference sheet for liveries 02 to 05, and our painted car with livery 01. Obey the token budget strictly." | codex exec -m gpt-6.3-astra --effort high -s workspace-write --skip-git-repo-check -C "C:/Users/C4/Desktop/cadd" -o $W/codex-summary-c1.md -i $W/paint/ref02-05.png -i $W/paint/front34.png - > $W/codex-log-c1.txt 2>&1
echo "exit $?"; grep -n "^ERROR" $W/codex-log-c1.txt | tail -2; cat $W/codex-summary-c1.md
s=$(ls -t ~/.codex/sessions/*/*/*/*.jsonl | head -1)
echo; grep -o '"total_token_usage":{[^}]*}' "$s" | tail -1; grep -o '"used_percent":[0-9.]*,"window_minutes":[0-9]*' "$s" | tail -2
