# Loop 20 — P2 Sets: small-prop ink fix, varied standing poses, dance hall + mirror

## Teacher
Read: STATE.json (loop 20, last_kept 66 @ 6e2a44d, best 66 @ 94f2cfc, lock null, so no stale lock to clear),
loops.csv (last 3: 65 KEEP, 66 KEEP, 66 KEEP), PENALTIES.md (#1 Line Art blackens sketchbooks/pencils at distance,
#6 every child stands in the A-pose so Harika is hard to pick out). No gate failed and no recent reverts, so full
scope. Look stays the user-approved warm soft-shadow toon.

Objective: fix penalty #1 (ink only the sketchbook cover and pencil cup), give the cast named standing poses so the
classmates vary and Harika stands out (#6, part), then build the dance hall set with its mirror (s15-s19) with a
set sheet. Student budget <= 25 min.

Acceptance checks
1. Classroom: sketchbook pages, doodles and pencils are not in the Line Art collection (key_props_line_art lists
   sketchbook covers and pencil_cup, not "_page", "_doodle" or "pencil"); the s13 view shows no black tray or blobs.
2. Poses: chars/poses.py applies named poses from the sheet places; at least 3 different poses among the classmates
   in each sheet; hand IK error <= 1 cm; Harika's pose differs from every classmate's.
3. Dance hall sheet: plank floor, a long mirror wall that shows the class in the s19 over-the-shoulder view, windows,
   door with frame + knob, bench with ankle bells, shoe rack, teacher's mat with the beating block + stick; Harika in
   the dance outfit (style.json outfits.dance colours) in an adavu half-sit with arms out; text_objects == [];
   <= 1.5 M tris with cast; views take shots.json lenses for s15, s16, s17, s19.
4. Determinism written by code: classroom and dance_hall reports carry determinism from --with-check, identical.
5. Total preview render this loop <= 10 min; s06 still builds with 0 tracebacks (build_shot imports the new set).
Score >= last_kept - 5 (= 61); target > 66.

## Student
- Classroom ink fix (sets/classroom.py): sketchbook() and pencil_cup() take plain_coll; only the cover and the cup stay
  in the Line Art collection, pages, doodles and pencils do not. Same rng order, so the room is unchanged otherwise.
- chars/poses.py: named poses (arms_down, hands_behind, hand_raised, hands_on_hips, clap, draw_reach, adavu_stance)
  by two-bone IK on the arms and a half-sit that lowers the rig and keeps the ankles on the floor. render_set.add_cast
  applies a place's "pose" to factory characters. Classroom: one classmate's hand raised, arms down, hands behind;
  Harika reaches toward her sketchbook.
- Harika "dance" outfit in harika.json: the home kurta + leggings pieces recoloured to style.json outfits.dance.
- Dance hall (sets/dance_hall.py + .json, registered in render_set and build_shot): plank floor, four-panel mirror wall
  (metallic material + planar light probe + Eevee ray tracing; the class shows in it), windows, door with frame and
  knob, bench with ankle bells, shoe rack with sandals, striped mat with beating block + stick, ceiling fans. 5 views
  (s15, s16, s17, s19 lenses + a mirror-corner view). 102,268 tris with cast, text [].
- Renders: dance hall sheet 3 iterations + final with check, classroom final with check; about 5.3 min in all. s06
  build-only check: 0 tracebacks, tris 49,674 unchanged.
- Previews: /mnt/project-files/harika-day/loop20/ (dance_hall_sheet.png, classroom_sheet.png).

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1-G4 pass. Story 16 (+1), Character 18, Animation 11, Look 12, Sound 1, Code 8 (-1) -> **66** (auto 35).
Acceptance 1, 2, 4, 5 pass; 3 fails in part (door + bench with bells built but in no view; the half-sit reads as a
chair sit). Top penalties: clap pose crosses the forearms (reads as arms folded), door/bench not in any view, half-sit
knees forward with stub hands. Full list: state/PENALTIES.md.

## Decide
Gates pass and 66 >= last_kept - 5 (61), but acceptance check 3 failed and 66 is not > last_kept 66 -> **REVERT**.
Patch saved as state/patches/loop20_rejected.diff. Loop 21 re-applies it and fixes the top three penalties.
