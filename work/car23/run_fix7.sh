#!/bin/bash
# usage: run_fix7.sh A|B
cd /c/Users/C4/Desktop/cadd || exit 1
W=work/car23; P=$1
case $P in
 A) I="paint/ref_drips.png paint/chocolate_plain_front34.png";;
 B) I="paint/light_front.png w1/paint/rear34.png ref/rear34.png w1/paint/front34.png paint/chocolate_plain_bonnet.png";;
 *) echo "need A or B"; exit 2;;
esac
args=(); for v in $I; do args+=(-i "$W/$v"); done
echo "Read work/car23/fix-7.md and do Part $P only. Attached in order: $I. Obey the token budget strictly." | codex exec -m gpt-6.3-astra --effort high -s workspace-write --skip-git-repo-check -C "C:/Users/C4/Desktop/cadd" -o $W/codex-summary-7$P.md "${args[@]}" - > $W/codex-log-7$P.txt 2>&1
echo "exit $?"; grep -n "^ERROR" $W/codex-log-7$P.txt | tail -2; cat $W/codex-summary-7$P.md
s=$(ls -t ~/.codex/sessions/*/*/*/*.jsonl | head -1)
echo; grep -o '"total_token_usage":{[^}]*}' "$s" | tail -1; grep -o '"used_percent":[0-9.]*,"window_minutes":[0-9]*' "$s" | tail -2
