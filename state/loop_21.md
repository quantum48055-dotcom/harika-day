# Loop 21 — P2 Sets: re-apply loop 20 (dance hall + poses), fix clap, aramandi, door/bench view

## Teacher
Read: STATE.json (loop 21, last_kept 66 @ 6e2a44d, best 66 @ 94f2cfc, no stale lock), loops.csv (last 3: 66 KEEP,
66 KEEP, 66 REVERT), PENALTIES.md (loop 20 patch scored 66; #1 clap crosses forearms, #2 door + bench with ankle bells
in no view, #3 adavu half-sit reads as a chair sit with stub hands). One revert in the last two loops, so scope stays
as planned: re-apply state/patches/loop20_rejected.diff and fix those three. Look stays the user-approved warm
soft-shadow toon.

Objective: land the dance hall (s15-s19) with readable dance-class poses and every story prop in view.

Acceptance checks
1. Patch: loop20_rejected.diff applies cleanly; its own checks still hold (classroom ink fix, >= 3 classmate poses,
   text_objects == [], <= 1.5 M tris, determinism identical from --with-check for classroom and dance_hall).
2. Clap: wrists sit in front of the chest, each on its own side of the midline (|wrist x| >= 3 cm, forearms do not
   cross in x), palms facing each other within 6 cm; "clap_open" variant exists.
3. Aramandi: knees point out (thigh yaw from forward >= 55 deg each side), heels within 12 cm of each other, toes turned
   out >= 35 deg each, pelvis drop 0.12-0.15 m, torso upright; flat pataka mitten on each hand aligned with the forearm.
4. Sheet has a sixth view that shows the door (frame + knob) and the bench with the ankle bells.
5. Preview render total <= 10 min; s06 builds with 0 tracebacks.
Score >= last_kept - 5 (= 61); target > 66.

## Student
- Re-applied state/patches/loop20_rejected.diff (git apply, clean): classroom small-prop ink fix, chars/poses.py, Harika's
  dance outfit, dance hall + mirror.
- Clap (chars/poses.py): "mid" targets put each wrist 0.15 arm-lengths from the midline (wrist x = ±0.06 m), hands aimed
  forward and up on their own ("hand_dir"), palms facing each other; new "clap_open" (classmate_4 uses it).
- Aramandi: drop 0.135 m, knees out (knee_pole [1, -0.3, 0], thigh yaw 74°), heels drawn in (gap 0.11 m), toes out 48°,
  torso upright. Flat pataka mittens (skin ellipsoids, bone-parented to hand_X) for clap and adavu poses.
  pose_metrics() writes these numbers into each cast pose report.
- Dance hall sheet: sixth view "door and bench with the ankle bells" (35 mm); bells a little larger (r 15 mm);
  classmate_2 moved out from behind Harika's neck in s16.
- Renders: dance hall sheet twice (look + final with --with-check), classroom final with --with-check, s06 build check
  (0 tracebacks, tris 49,674). About 5.6 min of preview rendering in all.
- Previews: /mnt/project-files/harika-day/loop21/ (dance_hall_sheet.png, classroom_sheet.png).

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1-G4 pass. Story 17 (+1), Character 19 (+1), Animation 11, Look 12, Sound 1, Code 8 -> **68** (auto 35).
Acceptance 1, 2, 4, 5 pass; 3 passes on numbers, partly visually (pataka hands read as paddles, feet cut off in s16).
Top penalties: README stale + POSES as a Python dict (code), door/bench view flat with tiny bells, paddle hands.
Full list: state/PENALTIES.md.

## Decide
Gates pass, 68 >= last_kept - 5 (61) and 68 > last_kept 66 -> **KEEP**. New best.
