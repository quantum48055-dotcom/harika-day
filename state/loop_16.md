# Loop 16 — P2 Sets: Harika's bedroom (plus two small cast fixes)

## Teacher
Read: STATE.json (loop 16, last_kept 65 @ 92c2a89), loops.csv (last 3: 63 KEEP, 64 KEEP, 65 KEEP),
PENALTIES.md (after loop 15). No failed gate; last loops kept, so full scope. Look stays the user-approved
warm toon. Phase item per SPEC Part E: loop 16 = bedroom set. Lock was null (loop 15 cleared it).

Objective (one theme: the cast and the first home set are ready for P3 layout):
(a) small first items (<= 5 min each): a cast alias map so shots.json names resolve to skeletons
    (crossing_guard -> guard, classmates -> classmate_1..4) used by build_shot and checked by run_eval G2;
    run_eval reads only character reports (skip reports without height_m; strip the "<n>_" face-part prefix);
    lineup spacing 1.0 m kids / 1.2 m adults and the guard's sign held out from the body (penalties 1, 2, 4).
(b) sets/bedroom.py + sets/bedroom.json: Harika's room per style.json "sets.bedroom" — bed with a patterned
    quilt, window to invented rooftops, bedside lamp, drawings pinned on the wall (no text), plus desk,
    shelf, rug, Coco's basket. Registered in build_shot SET_BUILDERS. Key props (lamp, sketchbook, backpack)
    go to the Line Art collection; set geometry does not.
(c) sets/render_set.py: set sheet with Harika (home outfit), Coco and Luna in the room for scale, one view per
    bedroom shot time of day (dawn s01/s02, bright_morning s03, blue_night s31/s32 with a warm lamp pool),
    plus a report (tris with cast, render seconds). Output sets/out/bedroom_sheet.png + bedroom_report.json.
Halve: if (b) runs long, ship the room shell + bed + window + lamp and log the rest. Student budget <= 25 min.

Acceptance checks
1. Every cast name in shots.json resolves to a skeleton through the alias map; metrics.json has no "None"
   character rows and no classmate face flagged missing.
2. Lineup front and 3/4 rows: >= 7 separate silhouettes (column scan), and the side view sign clears the head.
3. Bedroom builds headless twice with identical object count and tris (seeded), no traceback; <= 1.5 M tris
   with the cast; no text objects in the set.
4. Bedroom sheet exists with >= 4 views covering dawn, bright_morning and blue_night; the night view shows a
   warm lamp pool against blue; the window shows rooftops and sky.
5. s06 still builds (build_shot change), and the set renders take <= 10 min of preview time in total.
Score >= last_kept - 5 (= 60); target > 65.

## Student
- Cast alias: story/shots.json `cast_alias` (crossing_guard -> guard, classmates -> classmate_1..4);
  story_io.cast_alias/resolve_cast; build_shot reports `cast_resolved`; run_eval G2 fails a shot whose cast
  name has no skeleton. run_eval score_character skips reports without height_m (cast_report.json) and
  compares face parts without the "<n>_" prefix.
- Lineup: slots 1.0 m kids, 1.2 m adults, +0.35 m for the sign holder; the guard moved to the left end so
  the sign hand faces outward in front view. The sign pole stays in the hand and leans 13° outward and
  5 cm forward (hold_lean_deg, hold_fwd_m in guard.json via cast.py), so the plate sits beside the head.
  Column scan: 7 separate silhouettes in all four rows (was 6/6/7/6 after a first try with a straight
  offset, which also left the pole floating beside the hand). Side view: the plate is edge-on and still
  overlaps the face in projection (it is in front of it in depth).
- sets/bedroom.py + bedroom.json: room (back, left wall with window, right wall with the door swung out,
  ceiling, board seams, wainscot band, skirting), bed with a 5x3 patchwork quilt, pillow, rounded headboard,
  bedside table + lamp, desk, chair, sketchbook + pencil, pencil cup, shelf of books + plant, five pinned
  drawings (sun, dog, cat, flower, house; shapes only), wardrobe, rug, Coco's basket, backpack; outside:
  11 invented rooftops with tanks, trees, sun/moon disc per tod. Walls cast no shadows; the window light is
  a flat sun patch projected from the segment key direction (back wall at dawn). Night: lamp shade glows,
  90 W warm point light, painted warm pool on the wall and floor, exposure offset -0.8 (bedroom.json).
- sets/render_set.py: set sheet (6 views, 480x270 each), Harika (home), Coco, Luna (cat_sit on the bed)
  placed for scale; --check builds the set twice. Registered in build_shot (SET_BUILDERS + tod/seg kwargs).
- README: Sets section; sets/README.

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1–G4 pass. Story 13, Character 19, Animation 11, Look 11 (−1), Sound 1, Code 9 → **64** (auto 35).
Acceptance 1, 3, 4, 5 pass; 2 fails: front/3/4/back rows have 7 separate silhouettes, but in the side view
the edge-on sign still covers the guard's face (lineup x≈185–198, y≈1152–1227).
Top penalties: night views read grey-mauve, not moonlit blue, and Harika stays daylight-bright (s32
x≈790–870, y≈705–864; −0.75); the lamp's wall glow spills over the window glass (s32 x≈648–675, y≈687–708;
−0.5); jaw shadow band on all seven faces (−0.75). The rooftops out of the window read as one flat band.
Full list: state/patches/loop16_evaluator_penalties.md.

## Decide
Gates pass, 64 ≥ 60, but acceptance 2 failed and 64 is not > 65 → **REVERT**. The loop's work is not pushed;
main stays at 92c2a89 (+ this log). Text diff saved as state/patches/loop16_rejected.diff (applies cleanly to
main; regenerate PNGs with `chars/cast.py --lineup` and `sets/render_set.py bedroom`). Previews kept in the
project folder (harika-day/loop16/). Loop 17: re-apply the diff, then (1) side view: turn the sign plate to
face the camera axis of the guard's side (or drop it to chest height on the far hand) so it never overlaps the
face; (2) night: blue key + lower exposure on the cast too, lamp pool clipped off the window; then score once.
