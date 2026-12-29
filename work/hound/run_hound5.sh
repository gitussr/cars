#!/bin/bash
cd /c/Users/C4/Desktop/cadd || exit 1
W=work/hound
echo "Read work/hound/hound-5.md and do it. Blender: tools/blender/blender-4.5.18-windows-x64/blender.exe, run with --background --factory-startup --python-exit-code 1 --python. Obey the token budget strictly." | codex exec -m gpt-6.3-astra --effort high -s workspace-write --skip-git-repo-check -C "C:/Users/C4/Desktop/cadd" -o $W/codex-summary-h5.md - > $W/codex-log-h5.txt 2>&1
echo "exit $?"; grep -n "^ERROR" $W/codex-log-h5.txt | tail -2; cat $W/codex-summary-h5.md
s=$(ls -t ~/.codex/sessions/*/*/*/*.jsonl | head -1)
echo; grep -o '"used_percent":[0-9.]*,"window_minutes":[0-9]*' "$s" | tail -2
