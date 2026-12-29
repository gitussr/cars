#!/bin/bash
# usage: run_hound6.sh A|L|G
cd /c/Users/C4/Desktop/cadd || exit 1
W=work/hound; P=$1
case $P in A) I="m1/silver.png m1/silver_head.png";; L) I="k1/muscle_left.png k1/silver_head.png k1/gold.png";; G) I="silver.png legs_grey.png eyes_on.png";; *) echo "need A, L or G"; exit 2;; esac
args=(); for v in $I; do args+=(-i "$W/$v"); done
echo "Read work/hound/hound-6.md and do Part $P only. Attached in order: $I. Blender: tools/blender/blender-4.5.18-windows-x64/blender.exe, run with --background --factory-startup --python-exit-code 1 --python. Obey the token budget strictly." | codex exec -m gpt-6.3-astra --effort high -s workspace-write --skip-git-repo-check -C "C:/Users/C4/Desktop/cadd" -o $W/codex-summary-h6$P.md "${args[@]}" - > $W/codex-log-h6$P.txt 2>&1
echo "exit $?"; grep -n "^ERROR" $W/codex-log-h6$P.txt | tail -2; cat $W/codex-summary-h6$P.md
s=$(ls -t ~/.codex/sessions/*/*/*/*.jsonl | head -1)
echo; grep -o '"total_token_usage":{[^}]*}' "$s" | tail -1; grep -o '"used_percent":[0-9.]*,"window_minutes":[0-9]*' "$s" | tail -2
