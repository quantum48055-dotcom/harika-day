# Loop 31 — P4: rendered key-pose holds replace the storyboard text cards

## Teacher
Read: STATE.json (loop 31, last_kept 77 @ d1ab5c0, best 77, lock null), loops.csv (last rows: 76 KEEP, 77 KEEP,
77 REVERT), PENALTIES.md (after loop 30). No gate failed; one revert, not two: full scope, one objective.
Ranked by points ÷ effort, the biggest open item is the unranked "only s05–s07 rendered; s01–s04 and s08–s33 are
sheets or cards (~−13)": 30 of 33 shots play as text cards in the animatic, so most beats do not read with sound off.
s05 #1 (parent looms, −1.0) and #2 (−0.75) are worth less than even a few of those points, and two animation loops
are left (31–32). The set sheets already frame 26 of those shots from their film cameras with the cast in poses (the
frames the user saw at the loop 25 check-in), but the animatic never used them. Loop 30's s05 patch waits in
state/patches/loop30_rejected.diff for loop 32 or P7.

Objective: render one key-pose frame per card shot from its set-sheet view (render/holds.py) and play it in the
animatic with the shot's camera move as an eased crop window, so pictures replace text cards.

Acceptance checks
1. Every card shot with a sheet view (25: s01–s04, s08–s11, s13, s15–s17, s19–s23, s25–s32) renders headless with
   no traceback (holds.log clean, holds_build.json, one png each), samples ≤ 32, Line Art from CAST; G1 checks it.
2. The animatic is 300 ±2 s and plays those 25 as holds with a move; only s12, s14, s18, s24 and the end card s33
   stay cards; s05–s07 stay full renders.
3. G3: this loop's measured render seconds (written by holds.py, not by hand) ≤ 600.
4. Holds follow the color script (dawn → bright morning → classroom → warm afternoon → golden hour → blue night)
   and G4 holds on every frame (helmet on Harika in the street frames, nothing scary, no logos or lettering).
Score ≥ last_kept − 5 (= 72); target > 77.

## Student
- render/holds.py (new, functions only): for every shot with no animated render but a set-sheet view naming it,
  build the set at the view's time of day with the sheet cast/poses, render one frame at 1.2x preview size
  (576x324) with Line Art from CAST; holds_build.json, holds.log, contact_sheets/holds.png; measured render
  seconds written to state/loop_render_s.json for G3.
- edit/animatic.py: `hold_move` / `hold_frames` play a hold with its shots.json camera move as an eased crop window
  (push, pan/track, crane up/down, orbit; static drifts 4%); EDL lists hold_shots and card_shots.
- eval/run_eval.py: `holds_check` in G1; G3 counts this loop's measured renders when no shot is touched.
- Results: 25 holds (s01–s04, s08–s11, s13, s15–s17, s19–s23, s25–s32), 205.9 s render + 21.2 s build, 0
  tracebacks; animatic 300.0 s, 3 renders + 25 holds + 5 cards (s12, s14, s18, s24, s33).
- Note: the loop was cut off by a usage limit after the Student step; the Evaluator ran when it resumed.

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1–G4 pass. Story 18 (−1), Character 19, Animation 17, Look 13 (+1), Sound 1, Code 9 -> **77**.
Acceptance: 1 pass, 2 pass, 3 pass, 4 weak (colour script and helmets hold; the s09 gate board lettering).
Top penalties: six holds contradict their beats with generic set-sheet poses (s01 standing not asleep, s02/s31 only
an arm at the edge, s04 empty breakfast table, s20 standing not cross-legged, s32 lamp on and standing), so the
morning-to-bedtime arc reads worse with sound off (−1.5); crop/framing (s21 push cuts her brow at t 188.8, edge crops
s02/s31/s11, s19 black head disc now on screen, s31/s32 reuse s02/s01 framings) (−1.0); repeated generic poses
(fists-up aramandi s16–s30, Coco front-on sitting, s10 teacher not pointing, s09 classmates face away) (−1.0).

## Decide
Gates pass and 77 >= 72, but 77 is not > last_kept 77 and acceptance 4 is weak -> **REVERT**. main stays at
d1ab5c0 content (loop 29). Code diff in state/patches/loop31_rejected.diff (README, edit/animatic.py,
eval/run_eval.py, render/holds.py); the 25 hold frames are kept outside the repo in the project files
(harika-day/loop31/holds/). Next loop (32): re-apply the patch and add per-shot cast overrides for the holds that
contradict their beats (s01/s32 asleep or in bed, s02/s31 framed on Harika, s04 at the table, s20 seated), cap the
s21 push so the head stays in frame, then render only those holds.
