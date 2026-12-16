# Loop 32 — P4 (last animation loop): key-pose holds, each staged for its own shot

## Teacher
Read: STATE.json (loop 32, last_kept 77 @ d1ab5c0, best 77, lock null), loops.csv (last rows: 77 KEEP, 77 REVERT,
77 REVERT), PENALTIES.md (after loop 31). No gate failed. The last 2 loops reverted, so the scope is halved: no new
system, only the loop 31 holds patch re-applied plus the fix its Evaluator named first (#1 holds contradict their
beats, −1.5) and the s21 crop from #2. Loop 31's hint is the plan.

Objective: re-apply state/patches/loop31_rejected.diff and stage the contradicting holds per shot in data (sheet
view overrides: cast places, poses, lying/seated staging, a quilt over the sleeper, lamp off), so the
morning-to-bedtime bookends and the music corner show each shot's beat; give s21 its own gentler push.

Acceptance checks
1. s01 and s32: Harika lies asleep in bed under the quilt (eyes closed); s32 has the lamp off and both pets at the
   foot of the bed. s02: she lies in bed with eyes open and Coco at the bedside, framed on her face (not an arm).
   s31: she sits up in bed with a sketchbook, own framing (not s02's).
2. s04: Harika seated at the breakfast table with the sketchbook. s20: she sits cross-legged on the mat beside the
   tanpura (s21–s23 match: seated, not standing).
3. s21: the push keeps her whole head in frame at the end of the shot (animatic end frame).
4. All 25 holds render headless with no traceback; G1–G4 pass; this loop's measured hold render seconds ≤ 600;
   holds_check fails when holds_build.json is missing.
Score ≥ last_kept − 5 (= 72); target > 77.

## Student
- Re-applied the loop 31 patch (render/holds.py, edit/animatic.py hold moves, eval holds_check, README).
- sets/render_set.py: `place_tuple` (places carry per-shot extras), `view_places` (a sheet view may override the
  cast for its own shot, null removes a character), `stage_extras` (lie on the back with lie_z, sit with hips at
  seat_z, a held prop between the wrists); expressions set from data via faces.set_expression.
- chars/poses.py `sit_legs` + chars/poses.json: asleep, sit_long_sketch, sit_chair_reach, sit_cross_pluck,
  sit_cross_clap.
- render/holds.py: staged views build on their own (`stage_view`: quilt cover, lamp_off); each view may give its
  own crop move ([zoom, bx, by]) recorded in holds_build.json and read by edit/animatic.py; every hold run this
  loop is summed into state/loop_render_s.json for G3.
- eval/run_eval.py holds_check: fails G1 when render/holds.py exists but holds_build.json is missing.
- Data: sets/bedroom.json s01/s02/s31/s32 and sets/music_room.json s04/s20–s23 views staged; s02, s31, s32 get
  their own cameras; s21 move [1.06, 0, 0.3].
- Results: 2 hold runs (7 shots 85.9 s while staging, then all 25 in 331.9 s) = 417.8 s measured; 0 tracebacks;
  animatic 300.0 s, 3 renders + 25 holds + 5 cards.

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1–G4 pass. Story 19 (+1), Character 19, Animation 17, Look 13, Sound 1, Code 9 -> **78**.
Acceptance: 1 pass (s01 eyes only ~22 px), 2 pass (no backpack in s04), 3 pass (s21 end frame: hair top y≈32 of 270),
4 pass (holds_check fails on a copy without holds_build.json).
Top penalties: beats still missing in holds (pets sit upright instead of curling, Coco not nudging in s02, no backpack
s04, s21 singing does not read, s29 no floating drawings, s11 no pencil) (−1.0); staging artifacts (feet poke through
the quilt s01/s32, Coco on the s32 footboard, Luna on top of her head in s04, s31 head at the frame top, sketchbook
reads as a tablet) (−1.0); repeated generic poses (fists-up dance stance s16/s19/s25–s30, Coco front-on) (−1.0).

## Decide
Gates pass, 78 >= 72, acceptance passes and 78 > last_kept 77 -> **KEEP**, new best. Commit 46fc29eee16c6ed810d1175488c5566be74cc2b7 (main).
Next loop (33, P5 sound starts): score + tanpura drone (audio/synth.py) mixed into the animatic; Sound is 1/10.
