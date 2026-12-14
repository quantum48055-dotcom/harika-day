# Loop 19 — P2 Sets: crossing fixes + classroom

## Teacher
Read: STATE.json (loop 19, last_kept 66 @ 94f2cfc, lock null before this loop), loops.csv (last 3: 64 REVERT,
65 KEEP, 66 KEEP), PENALTIES.md (#1 sign post hides the figure, #2 Coco at the crossing). No gate failed last loop
and only one of the last two loops reverted, so full scope. Look stays the user-approved warm soft-shadow toon.

Objective: fix penalties #1 and #2 on the street crossing, then build the classroom set (s10–s14) with a set sheet.
Student budget <= 25 min.

Acceptance checks
1. Crossing sign: plate thicker than the post (plate_t > 2 × post_r), post ends below the plate top, triangle and
   figure sit outside the plate faces (offset > plate_t/2), so no post geometry crosses the plate face; the street
   sheet kerb view shows the walking figure.
2. Coco is not in the street sheet (places = harika, guard); s08 cast in shots.json is unchanged ([harika,
   crossing_guard]).
3. Classroom sheet: desks in rows, a wordless shape chart (circle, square, triangle), a board, an art corner with
   pencils/sketchbooks, windows; teacher by the chart, Harika (school uniform) at her desk, classmates for scale;
   text_objects == []; <= 1.5 M tris with cast; shots.json lenses for s10, s11, s13.
4. Determinism written by code: street and classroom reports carry determinism from --with-check, identical twice.
5. Total preview render this loop <= 10 min; s06 still builds with 0 tracebacks.
Score >= last_kept - 5 (= 61); target > 66.

## Student
- Crossing sign (sets/street.py, street.json crossing): `plate_t` 0.1 m (post 0.08 m across), post ends
  `post_top_below_m` 0.02 m under the plate top, triangle + figure at ±(plate_t/2 + 0.003). Coco dropped from the
  street sheet places (s07 sends him home). Street report now written by --with-check (473 / 59,804 ×2).
- Classroom (sets/classroom.py + classroom.json, registered in render_set BUILDERS and build_shot SET_BUILDERS):
  board with chalk circle + triangle, wordless shape chart (circle, square, triangle, rectangle), teacher desk +
  plant, hands-only clock, 9 desks × 2 chairs, Harika's open sketchbook + pencil cup, 3 windows, door, art corner
  (table, pencil cups, paint pots, easel with a sun sheet turned by yaw, cubby with colour bins), pinned shape
  drawings. 5 views (s10 35 mm, s13 28 mm, s11 50 mm, art corner, back wide). 105,846 tris with cast, text [].
  Fixed during build: chart/house triangles pointed sideways (cone's first vertex is local +y); easel faced away.
- Renders: s06 226.2 s (frames match best), classroom sheet ~29 s ×3 iterations, street 22.6 s; ≈ 5.8 min total.

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1–G4 pass. Story 15 (+1), Character 18 (−1: clone classmates, all A-pose, Harika hard to pick out in s13),
Animation 11, Look 12, Sound 1, Code 9 → **66** (auto 35). All 5 acceptance checks pass. Top penalties: Line Art
blackens sketchbooks/pencils at distance (s13); code leftovers (bedroom hand-pasted determinism note, school report
without determinism, colour mismatches, s06 builds the off-camera crossing, lineup render time); Line Art on school
architecture. Full list: state/PENALTIES.md.

## Decide
Gates pass, 66 ≥ last_kept − 5 (61) and all acceptance checks pass → **KEEP**. Equals best (loop 18), so best stays.
Next: loop 20 = dance hall + mirror (s15–s18), with the quick Line Art fix first (no Line Art on small props
beyond a distance, or thinner lines for sketchbooks/pencils).
