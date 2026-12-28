#!/bin/bash
# usage: run_interior.sh D|E|S|C
cd /c/Users/C4/Desktop/cadd || exit 1
W=work/car23; P=$1; mkdir -p $W/interior
case $P in
 D) I="ref/dashboard.png ref/cockpit.png";;
 E) I="ref/dashboard.png i1/interior/dash_front.png i1/interior/cockpit.png";;
 S) I="ref/seat.png";;
 C) I="ref/cockpit.png ref/side_left.png";;
 *) echo "need D, E, S or C"; exit 2;;
esac
args=(); for v in $I; do args+=(-i "$W/$v"); done
echo "Read work/car23/interior-1.md and do Part $P only. Attached in order: $I. Obey the token budget strictly." | codex exec -m gpt-6.3-astra --effort high -s workspace-write --skip-git-repo-check -C "C:/Users/C4/Desktop/cadd" -o $W/codex-summary-i$P.md "${args[@]}" - > $W/codex-log-i$P.txt 2>&1
echo "exit $?"; grep -n "^ERROR" $W/codex-log-i$P.txt | tail -2; cat $W/codex-summary-i$P.md
s=$(ls -t ~/.codex/sessions/*/*/*/*.jsonl | head -1)
echo; grep -o '"total_token_usage":{[^}]*}' "$s" | tail -1; grep -o '"used_percent":[0-9.]*,"window_minutes":[0-9]*' "$s" | tail -2
