#!/bin/bash
cd /c/Users/C4/Desktop/cadd || exit 1
W=work/suv-interior
echo "Read work/suv-interior/steel-1.md and do it. Attached: work/suv-interior/cockpit_leather.png. Obey the token budget strictly." | codex exec -m gpt-6.3-astra --effort high -s workspace-write --skip-git-repo-check -C "C:/Users/C4/Desktop/cadd" -o $W/codex-summary-S.md -i $W/cockpit_leather.png - > $W/codex-log-S.txt 2>&1
echo "exit $?"; grep -n "^ERROR" $W/codex-log-S.txt | tail -2; cat $W/codex-summary-S.md
s=$(ls -t ~/.codex/sessions/*/*/*/*.jsonl | head -1)
echo; grep -o '"used_percent":[0-9.]*,"window_minutes":[0-9]*' "$s" | tail -2
