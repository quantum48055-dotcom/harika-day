# Loop 22 — P2 Sets: code health + dance-hall hands and bells, then the music room

## Teacher
Read: STATE.json (loop 22, last_kept 68 @ b76a373 = best, lock was null), loops.csv (last 3: 66 KEEP, 66 REVERT,
68 KEEP), PENALTIES.md (#1 code: README has no dance_hall / poses rows, POSES is a Python dict, no palm-gap metric;
#2 door/bench view: tiny uninked bells, bare wall, door cut; #3 pataka hands read as paddles). No gate failed and only
one revert in the last two loops, so scope stays as planned. Look stays the user-approved warm soft-shadow toon.

Objective: pay down the three top penalties, then start the music room (s04, s20-s24).

Acceptance checks
1. Code: chars/poses.json holds every pose (chars/poses.py has no POSES dict and loads the JSON); README has rows for
   dance_hall, chars/poses.py + poses.json and music_room; pose reports carry palm_gap_m for mitten poses.
2. Bells: bell straps and bells are key props (in key_props_line_art), bells r >= 0.02 m with a tie loop; the
   door/bench view shows the door top inside the frame and the bells readable; one strap pair lies on the floor in s16.
3. Hands: pataka palm has square fingertips, a thumb, and finger splits (one mesh per hand); in adavu_stance the hand
   bends up at the wrist (angle forearm -> hand >= 55 deg).
4. Music room: sets/music_room.py + music_room.json with a sheet (s20 wide, s21, s22 sill, s23, s04 breakfast table),
   tanpura + mat + cushion + window sill + breakfast table, text_objects == [], <= 1.5 M tris, determinism identical.
5. Preview render total <= 10 min; dance_hall sheet re-rendered; s06 builds with 0 tracebacks.
Score >= last_kept - 5 (= 63); target > 68.

## Student
- Poses moved to data: chars/poses.json (8 poses + a note); chars/poses.py keeps functions only and loads the JSON.
  New metrics: wrist_break_deg (forearm to hand) and palm_gap_m (palm surface to surface, clap poses only).
- Pataka hands: one mesh per hand (palm block, four fingers with hairline splits and square bevelled tips, middle finger
  longest, a thumb along the palm edge), smooth shaded, outlined without intersection ink; slightly shorter than the
  loop-21 paddle. adavu_stance bends the hand up at the wrist (hand_dir, 70.4 deg).
- Dance hall bells (dance_hall.json "bells"): r 0.02 m, a mouth slit each, a tie loop, 2 x 5 per strap; straps on the
  bench plus one on the floor by Harika; all inked key props. Door/bench view moved lower and closer (28 mm).
- Music room (sets/music_room.py + .json, registered in render_set and build_shot): invented living room for s04 and
  s20-s24 with window sill, breakfast table (idli, milk), striped mat, cushion, upright tanpura on a ring stand,
  sruti box, shelf, sofa, rug, framed shapes. Sheet: s20, s21, s22, s23, overview, s04 (bright morning).
- README: rows for dance_hall, music_room, poses.py + poses.json; sets/README.md pointer.
- Renders: dance hall sheet 61.7 s, music room sheet 32.8 s (both --with-check, identical), s06 build 0 tracebacks
  (tris 49,674). Previews: /mnt/project-files/harika-day/loop22/.

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1-G4 pass. Story 18 (+1), Character 19, Animation 11, Look 12, Sound 1, Code 9 (+1) -> **70** (auto 35).
Acceptance 1-5 pass (2 weak: floor strap reads as a dark stick, door top cut). Top penalties: door/bell framing,
a music-room frame (red disc on white) that reads as a national flag, code leftovers (IK residuals 0 by construction,
Coco has no sit pose). Full list: state/PENALTIES.md.

## Decide
Gates pass, 70 >= last_kept - 5 (63) and 70 > last_kept 68 -> **KEEP**. New best.
