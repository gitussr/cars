#!/bin/bash
# usage: run_fix5.sh A|B|C   One small, fresh Codex session per part, to save tokens.
cd /c/Users/C4/Desktop/cadd || exit 1
W=work/car23; P=$1
case $P in
 A) I="ref/front.png ref/front34.png views/overlay_front.png views/compare_left.png";;
 A2) I="ref/front.png ref/front34.png views/compare_front34.png views/compare_left.png";;
 B) I="ref/rear.png ref/rear34.png views/overlay_rear.png views/compare_left.png";;
 C) I="ref/wheel.png ref/side_left.png views/compare_front34.png views/compare_rear34.png";;
 D) I="ref/rear34.png ref/front34.png views/compare_rear.png views/compare_front.png views/compare_left.png";;
 *) echo "need A, B or C"; exit 2;;
esac
args=(); for v in $I; do args+=(-i "$W/$v"); done
echo "Read work/car23/fix-5.md and do Part $P only. Attached in order: $I. Obey the token budget in that file strictly: at most 30 commands, never print whole files. Finish with a summary under 15 lines: what is fixed, what still differs." | codex exec -m gpt-6.3-astra --effort high -s workspace-write --skip-git-repo-check -C "C:/Users/C4/Desktop/cadd" -o $W/codex-summary-5$P.md "${args[@]}" - > $W/codex-log-5$P.txt 2>&1
echo "exit $?"; grep -n "^ERROR" $W/codex-log-5$P.txt | tail -2; cat $W/codex-summary-5$P.md
s=$(ls -t ~/.codex/sessions/*/*/*/*.jsonl | head -1)
echo; grep -o '"total_token_usage":{[^}]*}' "$s" | tail -1; grep -o '"used_percent":[0-9.]*,"window_minutes":[0-9]*' "$s" | tail -2
