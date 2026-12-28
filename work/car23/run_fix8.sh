#!/bin/bash
cd /c/Users/C4/Desktop/cadd || exit 1
W=work/car23
echo "Read work/car23/fix-8.md and do it. Attached in order: speckling close-ups, current livery 01 front, current rear. Obey the token budget strictly." | codex exec -m gpt-6.3-astra --effort high -s workspace-write --skip-git-repo-check -C "C:/Users/C4/Desktop/cadd" -o $W/codex-summary-8.md -i $W/paint/ref_speckle.png -i $W/b1/paint/front34.png -i $W/b1/paint/rear34.png - > $W/codex-log-8.txt 2>&1
echo "exit $?"; grep -n "^ERROR" $W/codex-log-8.txt | tail -2; cat $W/codex-summary-8.md
s=$(ls -t ~/.codex/sessions/*/*/*/*.jsonl | head -1)
echo; grep -o '"total_token_usage":{[^}]*}' "$s" | tail -1; grep -o '"used_percent":[0-9.]*,"window_minutes":[0-9]*' "$s" | tail -2
