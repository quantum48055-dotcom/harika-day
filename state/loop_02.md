# Loop 2 — P0 Foundation: story bible

## Teacher
Read: STATE.json (loop 2, last_kept 12), loops.csv (1 row, KEEP), PENALTIES.md (top item:
script.md / narration.json / shots.json missing; style.json undefined). No failed gate, no
reverts, so this loop takes the phase item as planned.

Objective: expand story/beats.md into the story bible: story/shots.json (~30 shots of 6–12 s,
sum 300 s), story/narration.json (stable line IDs, fits the TTS pipeline), story/style.json
(palette, color script, line weights) and story/script.md rendered from the two JSON files so
they cannot drift. Grow eval/run_eval.py so it checks the bible for real. Student budget ≤ 25 min.

Acceptance checks
1. shots.json: 25–35 shots, each 6–12 s, contiguous from 0, total 300 s ±2 s, every shot has
   set, cast, camera, action, audio; every beat window of beats.md is covered by its shots.
2. narration.json: unique stable line IDs, every line sits inside one shot and fits at the
   spec's fallback rate of 2 words/s; every `vo:` cue in shots.json names an existing line.
3. Kid-safe + original: helmet in every bike shot, safe crossing (stop, look, guard), no peril
   or IP words; the school sign is a {SCHOOL_SIGN} placeholder resolved from story/config.json
   so PUBLIC_CUT swaps it in one place.
4. style.json covers every time-of-day segment that shots.json uses, with palette, toon ramp,
   key/fill light and line weights (characters + key props only).
5. eval gates pass and score > 12.
