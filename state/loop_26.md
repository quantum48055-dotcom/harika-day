# Loop 26 — P4 start: contact on the real surface + first title card animated (s07)

## Teacher
Read: STATE.json (loop 25 on origin, last_kept 69 @ a84d716, best 70 @ d7bdde8, lock null), loops.csv (last rows: 70 KEEP,
69 KEEP, 69 REVERT), PENALTIES.md (after loop 24). Loop 25 (the check-in) also reverted at 69, but its log commit and its
patch never reached origin (no push event after loop 24's log; the commit it named is not on GitHub), so loop 25's fixes are
redone here from state/patches/loop24_rejected.diff. User at the check-in: no changes to sets, outfits or pets; carry on
with the plan (animation 26-32, sound 33-39, renders 40+, polish 46-50); "Monte Video" stays. Last two loops reverted, so
the scope is halved: one title-card shot animated, not the whole morning sequence.

Objective: re-apply loop 24, settle every placed character on the surface actually under it (rug, mat, stone, sill, wall
cap) with a soft contact shadow there, fix the bench crop and the lawn drift, and turn the s07 title card into an
animated shot.

Acceptance checks
1. Every set report (all 7) carries floor_contact_cm for every placed character, measured against the first set surface
   under its lowest points (ray cast, cast excluded); none off by > 2 cm; Coco no longer inside a stepping stone.
2. A soft contact shadow lies on that surface under each character (visible in garden s26/s27 and on the music-room sill).
3. Garden: cast shadows still on the lawn; lit lawn warmer and less saturated than loop 24's (145,184,97).
4. Dance hall door view: bench whole, door with frame, no cut figure.
5. s07 renders headless as an animated shot: Harika rides on (helmet on, wheel/crank sync 0), Coco trots beside her,
   stops at the corner and sits (dog_sit); foot_slide <= 1 cm; the animatic uses the render instead of the card.
Score >= last_kept - 5 (= 64); target > 69.

## Student
- Re-applied loop24_rejected.diff (clean).
- sets/render_set.py: surface_contact() casts a ray down from 0.5 m above each of the character's lowest evaluated
  vertices (cast objects skipped) and takes the smallest gap, so paws on a sill count and a hanging tail does not; the
  character is then settled by that gap. contact_shadow() lays a soft disc (radial alpha, time-of-day shadow tint, not
  inked) on that surface. Reports carry floor_contact_cm, contact_before_settle_cm, settled_cm, contact_shadow.
  Settled: garden Coco +2.99 (stone), Luna +3.05 (wall cap); bedroom Luna +3.05; classmates +2.0 (sole offset);
  school_exterior Harika -10.0 (was floating), music room Harika +12.5 (now on the cushion, residual 2.15).
- school_exterior: classmate_1 moved off the gate rail line (0.3, 4.4) -> (0.25, 5.05).
- Garden: lawn #8DB35E -> #93A862, tuft #76A04E -> #7E9752; ramp_stop_scale stays 0.40 (0.55 lost the cast shadows).
- Dance hall door view: camera (2.9, 2.6, 1.15) -> (4.9, 0.6, 0.8), 24 mm.
- s07 (shots/build_shot.py stage_corner, shots/layout.json s07): factory Harika rides at 1.4 m/s; factory Coco trots at
  1.68 Hz beside her, stops at 3.0 s and sits with dog_sit (3-frame settle), static 50 mm camera on the footpath ahead.
  Not yet: Harika's stop with a foot down and the wave; Coco trotting back through the gate.
- Renders (final runs): sets 472 s (garden 61, bedroom 58, classroom 72, dance hall 108, music room 55, school 57,
  street 61), s07 197 s (28 frames) -> 669 s; s06 rebuilt (no render), sync 0.0, 0 tracebacks. Over the 10 min intent
  by ~70 s because all seven sheets were re-rendered for the contact check.

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1-G4 pass (G3 counted on touched shots: s07 196.9 s; set sheets ~470 s more, ~670 s in all, logged as a watch item).
Story 18, Character 19, Animation 13, Look 12, Sound 1, Code 9 -> **72** (auto 35).
Acceptance: 1 pass (all 7 reports, worst -0.67 cm, Coco on the stone), 2 pass weak (sill disc sits under Luna's tail),
3 pass (lit lawn (152,173,101), hue 0.242 -> 0.215, saturation 0.476 -> 0.416, cast shadows kept), 4 fail partial (bench
top whole, near leg cut at the bottom edge), 5 pass weak (no gate visible where Coco stops; front-on sit reads as a stand).
Top penalties: code (garden determinism null, README not updated for loop 26); s07 parting beat missing (no stop, look
back or wave; Coco's sit faces camera); music room Harika raised 10 cm cuts her head in s21. Full list: PENALTIES.md.

## Decide
Gates pass, 72 >= 64 and 72 > last_kept 69 -> **KEEP**; new best (was 70).
