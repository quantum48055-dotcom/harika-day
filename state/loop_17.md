# Loop 17 — P2 Sets: bedroom re-applied, guard sign clear in profile, moonlit night

## Teacher
Read: STATE.json (loop 17, last_kept 65 @ 92c2a89, lock null), loops.csv (last 3: 64 KEEP, 65 KEEP, 64 REVERT),
PENALTIES.md + state/patches/loop16_evaluator_penalties.md. Loop 16 reverted on acceptance 2 (side-view sign over
the guard's face), not a gate; one revert in the last two loops, so full scope. Look stays the user-approved warm toon.

Objective: re-apply state/patches/loop16_rejected.diff (cast alias map, run_eval fixes, lineup spacing, bedroom set +
render_set.py), then fix the three loop-16 night/sign penalties: (a) the STOP plate clears the guard's head in the
side view, with a measured check; (b) blue_night reads moonlit blue on set and cast (Harika dims with the room);
(c) the lamp's wall glow stays off the window glass and gets a soft stepped edge. Student budget <= 25 min.

Acceptance checks
1. Loop 16 checks 1, 3, 4, 5 still hold (alias map resolves every cast name; bedroom seeded build identical twice,
   no text objects, <= 1.5 M tris; sheet with >= 4 views over dawn, bright_morning, blue_night; s06 builds).
2. Lineup: >= 7 separate silhouettes in the front and 3/4 rows, and in the side view the plate does not overlap the
   head: cast_report.json stop_sign.profile_clear_m >= 0.1 and visually clear.
3. Night views: wall and Harika's shirt are clearly blue (B channel > R and G by >= 20 levels), Harika no brighter
   than at dawn, one warm lamp pool against blue.
4. No warm lamp glow on the window glass or the rooftops in s31/s32.
5. Total preview render this loop <= 10 min.
Score >= last_kept - 5 (= 60); target > 65.

## Student
- `git apply state/patches/loop16_rejected.diff` (clean).
- Guard sign (chars/cast.py, guard.json via write_all): new `hold_tilt_deg` 22 tilts the pole forward about the grip
  (rot = outward lean about Y after forward tilt about X); plate, rim, back disc and word follow the same rotation,
  grip stays in the hand. New `sign_profile_clearance` measures the plate-to-head gap along the forward axis (head
  ball + 3 cm nose/hair margin, only where heights overlap) and reports it as stop_sign.profile_clear_m: 0.116 m.
- Night grade (render/toon.py `night_grade`, story/style.json blue_night.grade {mul #8E9BE0, amount 1}): every toon
  band (shadow/base/highlight) of set and cast is multiplied toward moonlit blue. Lamp shade, pools and moon are flat
  glows and stay warm/bright. bedroom.json exposure offset unchanged (-0.8).
- Lamp pool (sets/bedroom.py + bedroom.json lamp.pool): three stepped rings on the wall (ellipses around the shade,
  clipped 3 cm below the window sill) and three on the floor; ring colours mix the lamp colour into the night-graded
  wall/floor (`graded_hex`) at 0.22/0.42/0.62. Moved the wall rings in front of the wainscot (they sat inside it,
  which is why only the part over the window opening showed in loop 16).
- Renders: lineup 38.6 s wall (4 views), bedroom sheet 35.2 s render (6 views) + determinism [179, 5766] x2,
  s06 preview 265.0 s. Total preview render ~5.6 min.

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1–G4 pass. Story 13, Character 19, Animation 11, Look 12 (+1), Sound 1, Code 9 → **65** (auto 35).
All 5 acceptance checks pass: lineup 7 silhouettes per row, side-view plate 33 px (~0.18 m) clear of the head
(profile_clear_m 0.116); night wall (71,76,129) and Harika's shirt (56,59,139), shirt brightness ~67 at night vs ~150
at dawn; no lamp glow on glass or rooftops; preview render ~5.6 min (s06 265.0 s + bedroom 35.2 s + lineup 38.6 s).
Top penalties: code (run_eval G2 doesn't call story_io.resolve_cast, render_set VIEWS/PLACES hardcoded with lenses off
shots.json, determinism check only dawn without cast, README misses night grade/--with-check; −1); jaw shadow band on
all faces (−0.75); night polish (wall rings end in a hard line at the sill, Coco sinks into the dark floor, no warm
lamp rim on the cast; −0.5). New: the tilted pole crosses the guard's body in profile (−0.25).
Full list: state/PENALTIES.md.

## Decide
Gates pass, 65 ≥ 60 and all acceptance checks pass → **KEEP**. 65 equals best (loop 15), so best stays loop 15;
last_kept moves to loop 17. Next: loop 18 per SPEC Part E, street crossing + school exterior (P2), with the small
code fixes from penalty 1 first if they fit.
