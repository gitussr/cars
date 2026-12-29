#!/bin/bash
cd /c/Users/C4/Desktop/cadd || exit 1
W=work/badge
echo "Read work/badge/badge-1.md and do it. Attached: work/badge/rear_before.png, the rear of the car today. Obey the token budget strictly." | codex exec -m gpt-6.3-astra --effort high -s workspace-write --skip-git-repo-check -C "C:/Users/C4/Desktop/cadd" -o $W/codex-summary.md -i $W/rear_before.png - > $W/codex-log-1.txt 2>&1
echo "exit $?"; grep -n "^ERROR" $W/codex-log-1.txt | tail -2; cat $W/codex-summary.md
