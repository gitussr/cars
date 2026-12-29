#!/bin/bash
# usage: run_suv.sh F|C|G
cd /c/Users/C4/Desktop/cadd || exit 1
W=work/suv-interior; P=$1
case $P in
 F) I="work/car23/interior/paint_cockpit.png work/hound/night_car.png";;
 C) I="work/car23/interior/paint_cockpit.png $W/cockpit_wire.png work/hound/night_car.png";;
 G) I="$W/cockpit.png";;
 *) echo "need F, C or G"; exit 2;;
esac
args=(); for v in $I; do [ -f "$v" ] || { echo "missing $v"; exit 3; }; args+=(-i "$v"); done
echo "Read work/suv-interior/suv-1.md and do Part $P only. Attached in order: $I. Obey the token budget strictly." | codex exec -m gpt-6.3-astra --effort high -s workspace-write --skip-git-repo-check -C "C:/Users/C4/Desktop/cadd" -o $W/codex-summary-$P.md "${args[@]}" - > $W/codex-log-$P.txt 2>&1
echo "exit $?"; grep -n "^ERROR" $W/codex-log-$P.txt | tail -2; cat $W/codex-summary-$P.md
s=$(ls -t ~/.codex/sessions/*/*/*/*.jsonl | head -1)
echo; grep -o '"total_token_usage":{[^}]*}' "$s" | tail -1; grep -o '"used_percent":[0-9.]*,"window_minutes":[0-9]*' "$s" | tail -2
