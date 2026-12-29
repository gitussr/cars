#!/bin/bash
cd /c/Users/C4/Desktop/cadd || exit 1
W=work/car23
echo "Read work/car23/chocolate-1.md and do it. Attached: the car in livery 01, front and rear. An earlier run was stopped by low PC memory after the code (paint_car23.py --livery option), liveries.json and paint/art/chocolate_*.png were written, and before any picture was made: keep that work, do not rewrite it, go straight to rendering, one view per command, then judge and correct. Obey the token budget strictly." | codex exec -m gpt-6.3-astra --effort high -s workspace-write --skip-git-repo-check -C "C:/Users/C4/Desktop/cadd" -o $W/codex-summary-ch1.md -i $W/w1/paint/rear34.png -i $W/w1/paint/front34.png - > $W/codex-log-ch1.txt 2>&1
echo "exit $?"; grep -n "^ERROR" $W/codex-log-ch1.txt | tail -2; cat $W/codex-summary-ch1.md
s=$(ls -t ~/.codex/sessions/*/*/*/*.jsonl | head -1)
echo; grep -o '"total_token_usage":{[^}]*}' "$s" | tail -1; grep -o '"used_percent":[0-9.]*,"window_minutes":[0-9]*' "$s" | tail -2
