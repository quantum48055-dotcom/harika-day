# Loop 24 — P3: garden light, s28 framing, door view, world contact measure, timing pass

## Teacher
Read: STATE.json (loop 24, last_kept 69 @ a84d716, best 70 @ d7bdde8, lock null), loops.csv (last 3: 68 KEEP,
70 KEEP, 69 KEEP), PENALTIES.md (#1 no cast/contact shadows at golden hour, Harika hovers in s27; #2 s28 reads as
a small cat in a field; #3 door seen edge-on beside bare wall; #4 garden staging overlaps; #5 sketchbook a grey
plank; #6 IK residuals 0.0 against the solver's own targets). No gate failed, no recent reverts: scope as planned.
Look stays the user-approved warm soft-shadow toon.

Objective: pay down #1-#4 (and the sketchbook part of #5), add a world-space contact measure (#6), and do the
full-film timing pass so loop 25 can render review frames.

Acceptance checks
1. Garden at golden hour shows cast shadows on the lawn (tree, wall, cast) and a contact shadow under Harika's
   feet in s26/s27; the lit lawn reads as base colour, not the shadow band.
2. s28: camera low beside the wall looking along its top; Luna in the left third against the sky on a receding
   wall cap; lens from shots.json.
3. Dance hall door view: whole door with its frame, seen about 3/4 (not edge-on), bench and both bench bell
   straps uncropped, no cut figure at the frame edge.
4. Code: every placed character in a set report carries floor_contact_cm (lowest evaluated mesh point vs its floor,
   world space, after placement); run_eval reports the worst value and who is off the floor by > 2 cm.
5. Timing: 33 shots contiguous and summing to 300 s; every narration line starts and ends inside its shot and has
   >= 0.5 s per word; garden and dance hall determinism identical; preview render <= 10 min; s06 builds clean.
Score >= last_kept - 5 (= 64); target > 70.

## Student
- Garden light: the golden-hour sun (8 deg) lit the lawn below the toon ramp's base stop, so lit lawn and cast
  shadow both drew in the shadow band (measured Shader-to-RGB: ~0.14 shadowed, ~0.18 lit, base stop 0.42). Sun
  raised to 12 deg, ramp stops x0.40 for that segment (style.json ramp_stop_scale), sun angle 0.5 deg and shadow
  filter 0.3: tree, wall and cast shadows now show on the lawn.
- s28: camera (-0.6, 3.6, 1.0) along the wall top toward +x, lens 50 (shots.json); Luna moved to x 2.4 on the wall.
- Garden staging: Coco to x -1.25, s26 camera 0.4 m right; sketchbook stands open on the wall cap (prop_deg 30).
- Dance hall door view: camera (1.8, 1.15, 1.15) -> (4.9, -0.72, 0.78), 24 mm: door with frame about 3/4.
- Code: render_set.floor_contact_cm (lowest evaluated mesh vertex vs floor, world space); run_eval
  metrics.floor_contact. Garden: Harika -0.0, Coco -2.13, Luna -3.05 cm; dance hall classmates -2.0 cm.
- Timing pass: 33 shots contiguous, 300.0 s, every narration line inside its shot at >= 0.5 s/word (no changes).
- Renders: garden 34.5 s, dance hall 59.4 s (both --with-check, identical), s06 264.6 s, 0 tracebacks.

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1-G4 pass. Story 18, Character 19, Animation 11, Look 11, Sound 1, Code 9 -> **69** (auto 35).
Acceptance: 1 fail (cast shadows show but no readable contact shadow under her feet in s27; lawn drifted brighter
and more saturated), 2 pass weak, 3 fail (bench end cut at the left edge), 4 fail (only garden + dance hall reports
carry floor_contact_cm; missing values count as fine; Coco/Luna sink 2-3 cm), 5 pass. Full list: PENALTIES.md.

## Decide
Gates pass and 69 >= 64, but acceptance fails and 69 is not > last_kept 69 -> **REVERT**. Diff saved in
state/patches/loop24_rejected.diff (re-apply with git apply). Loop 25 is the check-in.
