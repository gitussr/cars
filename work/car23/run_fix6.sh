#!/bin/bash
# usage: run_fix6.sh T|F
cd /c/Users/C4/Desktop/cadd || exit 1
W=work/car23; P=$1
case $P in
 T) I="paint/ref_tread.png l1/paint/front34.png l1/paint/rear34.png l1/paint/exhaust_flame.png";;
 F) I="ref/front34.png ref/rear34.png l1/paint/light_front.png l1/paint/light_rear.png l1/paint/front34.png";;
 *) echo "need T or F"; exit 2;;
esac
args=(); for v in $I; do args+=(-i "$W/$v"); done
echo "Read work/car23/fix-6.md and do Part $P only. Attached in order: $I. Obey the token budget strictly." | codex exec -m gpt-6.3-astra --effort high -s workspace-write --skip-git-repo-check -C "C:/Users/C4/Desktop/cadd" -o $W/codex-summary-6$P.md "${args[@]}" - > $W/codex-log-6$P.txt 2>&1
echo "exit $?"; grep -n "^ERROR" $W/codex-log-6$P.txt | tail -2; cat $W/codex-summary-6$P.md
s=$(ls -t ~/.codex/sessions/*/*/*/*.jsonl | head -1)
echo; grep -o '"total_token_usage":{[^}]*}' "$s" | tail -1; grep -o '"used_percent":[0-9.]*,"window_minutes":[0-9]*' "$s" | tail -2
