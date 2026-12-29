#!/bin/bash
# usage: run_interior2.sh A|Q|X|B|L
cd /c/Users/C4/Desktop/cadd || exit 1
W=work/car23; P=$1
case $P in
 A) I="ref/cockpit.png i7/interior/cockpit.png i7/interior/seat.png";;
 Q) I="j1/interior/paint_dash.png j1/interior/paint_cockpit.png j1/interior/paint_seat.png";;
 X) I="ref/cockpit.png j2/interior/paint_cockpit.png j2/interior/paint_dash.png";;
 L) I="j4/interior/car_closed.png j4/interior/car_front34_open.png";;
 B) I="paint/chocolate_rear34.png i7/interior/doors_open.png j3/interior/paint_cockpit.png";;
 *) echo "need A, Q, X, B or L"; exit 2;;
esac
args=(); for v in $I; do [ -f "$W/$v" ] || { echo "missing $v"; exit 3; }; args+=(-i "$W/$v"); done
echo "Read work/car23/interior-2.md and do Part $P only. Attached in order: $I. Obey the token budget strictly." | codex exec -m gpt-6.3-astra --effort high -s workspace-write --skip-git-repo-check -C "C:/Users/C4/Desktop/cadd" -o $W/codex-summary-j$P.md "${args[@]}" - > $W/codex-log-j$P.txt 2>&1
echo "exit $?"; grep -n "^ERROR" $W/codex-log-j$P.txt | tail -2; cat $W/codex-summary-j$P.md
s=$(ls -t ~/.codex/sessions/*/*/*/*.jsonl | head -1)
echo; grep -o '"total_token_usage":{[^}]*}' "$s" | tail -1; grep -o '"used_percent":[0-9.]*,"window_minutes":[0-9]*' "$s" | tail -2
