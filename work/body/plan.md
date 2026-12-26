PAUSED 2026-12-25 evening: the user stopped this car. Do not run run_rear.sh. Work moved to Race Car 23 in work/car23, wireframe first. Resume here only when the user asks.

# Work queue (user, 2026-12-25: "keep fixing other parts. when everything will get finished. I will check")

Codex does all modelling. After each part Claude checks the model against the photos, saves a new backup folder, writes the next review and relaunches. No per-part approval is needed. If Codex hits its usage limit, wait for the reset and continue.

1. [x] Headlight corner: finished 17:15, round 38, backup v6. The user has not seen it yet. Leftovers for part 5: lamp bar about 6 px too far inboard in 03, ledge narrower and darker than the photo, ribbed guide too wide in 23, flat pale studio patches on the surround, corners a little too sharp.
2. [x] Wheels: finished 17:41, round 46, backup v7. Leftovers for part 5: spoke ends slightly too wide, centre cap plain (add a neutral mark), tyre sidewall lacks sheen, amber marker looks pale and flat, slightly too little front brake visible in 23. The rolling parts use 370k of quads in total, so the light build needs a simple wheel.
3. [ ] (not started: Codex hit its limit at 17:42, resets 9:49 PM; relaunch with run_rear.sh, review-7.md, codex-log-10.txt) Rear bumper (ends abruptly at the wheel), exhaust, rear lights, spoiler.
4. [ ] Mirrors, door gaps, handles, windows, roof.
5. [ ] Leftovers: front stance in photo 03, plain side reflections. Whole-car check in all eight views.
6. [ ] Then the rest of the module in the order in prompt.md and memory: cabin, storm look, light driving car, ThreeJS export.

Note 2026-12-25 evening: after the headlight corner and wheels were reported finished, the user replied "looks good". No change requests.

Codex usage (read from its session records, 2026-12-25): each part takes 100 to 180 steps and every step re-sends about 110k tokens (99% cached). Wheels used 52% of a 5-hour window and 8% of the week. Weekly allowance was 59% used at 17:41; it resets 31 December. Keep Codex runs short: search report.md and build_body.py instead of reading them whole, batch commands, short output (run_rear.sh now says this). User's preview page: C:\Users\C4\Desktop\cadd\car-preview.html
