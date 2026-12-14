# Loop 18 — P2 Sets: code cleanup, street crossing, school front

## Teacher
Read: STATE.json (loop 18, last_kept 65 @ e64b383, lock null), loops.csv (last 3: 65 KEEP, 64 REVERT, 65 KEEP),
PENALTIES.md (#1 code debt). No gate failed last loop and only one of the last two loops reverted, so full scope.
Look stays the user-approved warm soft-shadow toon (SPEC Part D).

Objective: pay penalty #1 (run_eval G2 uses story_io.resolve_cast once; render_set.py takes views, places and
outfits from each set's JSON "sheet" with lenses from shots.json; determinism check with cast at dawn,
bright_morning and blue_night; README current), then build the s08 street crossing and the s09 school front
(SCHOOL_SIGN "Monte Video", PUBLIC_CUT switch) with set sheets. Student budget <= 25 min.

Acceptance checks
1. Code: run_eval.py has no own alias lookup (calls story_io.resolve_cast, alias read once); render_set.py has no
   hardcoded VIEWS/PLACES; every sheet view naming a shot uses that shot's lens_mm; README documents
   --with-check, the night grade, the guard sign clearance, the crossing and the school front.
2. Bedroom determinism: identical object count + tris on two builds with cast at dawn, bright_morning, blue_night.
3. Street crossing sheet: zebra, stop lines, pictogram signs with no words; Harika (school uniform, helmet on)
   waits on the footpath, not on the road; guard on the kerb with the STOP plate; s06 still builds and its
   frames match best (crossing sits at x = 45 m, outside the ride).
4. School front sheet: the only text object is the gate sign reading config school_sign; <= 1.5 M tris; open
   gate, classmates walk in; nothing else identifying.
5. Total preview render this loop <= 10 min.
Score >= last_kept - 5 (= 60); target > 65.

## Student
- Code: `story_io.resolve_cast(names, alias=None)`; run_eval G2 reads `cast_alias()` once and resolves per shot.
  render_set.py lost VIEWS/PLACES: each set JSON has a `sheet` block (views, places, outfits, helmets, props,
  check_tods); views naming a shot take its lens from shots.json. check() builds set + cast twice per check tod.
  The guard gets his STOP plate wherever placed; the bike prop is fitted as in s06. README Sets section rewritten.
- Street crossing (sets/street.py build_crossing, street.json crossing + sheet): 4 zebra stripes at x = 45 m, stop
  lines, pictogram signs (blue plate, white triangle, walking figure, no words), striped bollards. No rng, so the
  seeded lane and s06 are unchanged (s06 contact sheet vs best: 208 px differ, max 29 levels).
- School front (sets/school_exterior.py + .json): road, compound wall, pillars, open teal gate, sign board with the
  config school_sign text (public_cut swaps the name), two-storey block with window grid, porch + steps, yard path,
  beds, trees, bike stand. Registered in shots/build_shot.py SET_BUILDERS.
- Renders: s06 preview 268.3 s, street sheet 31.1 s, school sheet 35.6 s, bedroom sheet 48.3 s (+ determinism:
  dawn/bright_morning 240 objects 38,106 tris, blue_night 246/38,284, identical twice). Total ~6.6 min.

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1–G4 pass. Story 14 (+1), Character 19, Animation 11, Look 12, Sound 1, Code 9 → **66** (auto 35).
All 5 acceptance checks pass. Top penalties: crossing sign post runs through the plate and hides the figure (−0.5);
Coco at the crossing though s07 sends him home (−0.5); code leftovers (hand-pasted determinism note, null
determinism for street/school, cast colours not in style.json, s06 builds the off-screen crossing; −1).
Full list: state/PENALTIES.md.

## Decide
Gates pass, 66 > last_kept 65 and all acceptance checks pass → **KEEP**. New best (loop 18).
Next: loop 19 = classroom (SPEC Part E sets run one loop late: 19 classroom, 20 dance hall + mirror, 21 music
room + garden, 22 props + lighting), with the two quick crossing fixes (sign plate, drop Coco from s08) first.
