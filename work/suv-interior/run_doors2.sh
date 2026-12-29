#!/bin/bash
cd /c/Users/C4/Desktop/cadd || exit 1
W=work/suv-interior
echo "Read work/suv-interior/doors-2.md and do it. Attached in order: fix_outside.png, fix_panels.png, cockpit.png (the approved cabin). Obey the token budget strictly." | codex exec -m gpt-6.3-astra --effort high -s workspace-write --skip-git-repo-check -C "C:/Users/C4/Desktop/cadd" -o $W/codex-summary-D2.md -i $W/fix_outside.png -i $W/fix_panels.png -i $W/cockpit.png - > $W/codex-log-D2.txt 2>&1
echo "exit $?"; grep -n "^ERROR" $W/codex-log-D2.txt | tail -2; cat $W/codex-summary-D2.md
s=$(ls -t ~/.codex/sessions/*/*/*/*.jsonl | head -1)
echo; grep -o '"used_percent":[0-9.]*,"window_minutes":[0-9]*' "$s" | tail -2
