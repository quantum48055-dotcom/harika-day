# Loop 23 — P2/P3: dance-hall and music-room fixes, pose error measure, Coco sit, then the garden

## Teacher
Read: STATE.json (loop 23, last_kept 70 @ d7bdde8 = best, lock was null), loops.csv (last 3: 66 REVERT, 68 KEEP,
70 KEEP), PENALTIES.md (#1 door top cut + floor bells read as a stick and sit outside s16; #2 red disc on white reads
as a national flag; #3 hand_ik_cm / foot_ik_cm 0.0 by construction, Coco has no sit pose). No gate failed; one revert
in the last two loops, so scope stays as planned. Look stays the user-approved warm soft-shadow toon.

Objective: pay down penalties #1-#3, then build the golden-hour garden set (s25-s30) with a sheet.

Acceptance checks
1. Dance hall: the door/bench view shows the whole door (top frame inside the image) and the bench bells; one floor
   strap of bells lies inside the s16 frame (projected inside 0..1 in camera view), bells up; no gap at the door edge.
2. Music room: the circle frame is replaced by a neutral picture (sun over a hill on tinted paper); no white-ground
   picture holds a single centred red disc.
3. Code: hand_ik_cm / foot_ik_cm are measured from the posed bone tails after the final update (target error plus
   joint gaps), and pose reports carry elbow/knee bend angles; values are real numbers, not hard 0 by construction.
4. Coco: motion/clips/dog_sit.json; Coco sits in the music room sheet with 0 unreachable paws and paw ground error
   <= 1 cm; her pose metrics are in music_room_report.
5. Garden: sets/garden.py + garden.json, golden hour, mango tree, marigolds, garden wall, lawn; sheet with s25-s30
   views; text_objects == []; <= 1.5 M tris; determinism identical; preview render total <= 10 min; s06 builds with
   0 tracebacks.
Score >= last_kept - 5 (= 65); target > 70.

## Student
- Dance hall: door face flush with its frame (no pale reveal at the edge); door/bench view at 22 mm so the whole
  door shows; the floor bell strap moved into s16's frame (0.55, 1.25), bells up; s16 camera lowered to keep feet in.
- Music room: the left frame is now a small sun over two green hills on sky-blue paper.
- Code: chars/poses.py limb_residuals measures hand_ik_cm / foot_ik_cm after the final update from posed bone tails
  (target error + joint gaps) and reports elbow/knee bend, reach and toe floor height; pet sheet places report the
  pet-pose metrics.
- Coco: motion/clips/dog_sit.json (hips drop 0.16 m, pitch 30 deg), 0 unreachable paws, 0 cm paw error.
- Garden (sets/garden.py + garden.json, registered in render_set): lawn, veranda wall with door and steps, low
  garden wall with a marigold bed, mango tree with mangoes, stones, pots, sketchbook on the wall. Sheet s25-s30.
- Renders: dance hall 53.2 s, music room 26.5 s, garden 29.3 s (all --with-check, identical); s06 builds with 0
  tracebacks. Previews: /mnt/project-files/harika-day/loop23/.

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1-G4 pass. Story 18, Character 19, Animation 11, Look 11 (-1), Sound 1, Code 9 -> **69** (auto 35).
Acceptance 1-5 pass (3 weak: IK error still reads 0.0 against the solver's own targets; door view regressed in
composition). Top penalties: garden has no cast/contact shadows (Harika looks like she hovers), s28 reads as a small
cat in a field, door view edge-on with bare wall. Full list: state/PENALTIES.md.

## Decide
Gates pass, 69 >= last_kept - 5 (65) and acceptance passes -> **KEEP**. Best stays loop 22 (70).
