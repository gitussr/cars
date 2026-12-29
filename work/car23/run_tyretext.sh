#!/bin/bash
cd /c/Users/C4/Desktop/cadd || exit 1
W=work/car23
echo "Read work/car23/tyre-text-1.md and do it. Attached in order: current tyre close-up, current front angle with the door lettering style. Obey the token budget strictly." | codex exec -m gpt-6.3-astra --effort high -s workspace-write --skip-git-repo-check -C "C:/Users/C4/Desktop/cadd" -o $W/codex-summary-w1.md -i $W/t1/paint/tyre.png -i $W/t1/paint/front34.png - > $W/codex-log-w1.txt 2>&1
echo "exit $?"; grep -n "^ERROR" $W/codex-log-w1.txt | tail -2; cat $W/codex-summary-w1.md
s=$(ls -t ~/.codex/sessions/*/*/*/*.jsonl | head -1)
echo; grep -o '"total_token_usage":{[^}]*}' "$s" | tail -1; grep -o '"used_percent":[0-9.]*,"window_minutes":[0-9]*' "$s" | tail -2
