# Harika's Day

A 5-minute pencil-line toon short made in Blender (5.2 / 5.3), built by 50 hourly
Teacher → Student → Evaluator loops. The run spec is `state/SPEC.md`; run state is
`state/STATE.json` (`loop` = next loop to run).

## Quick start (any fresh machine)

    git clone https://github.com/quantum48055-dotcom/harika-day && cd harika-day
    bash scripts/bootstrap.sh          # bpy, Eevee headless probe, ffmpeg -> state/env.json
    python3 eval/run_eval.py --loop N  # gates G1–G4 + rubric -> state/metrics.json

On machines without a display, Eevee runs through `xvfb-run -a python3 ...` (see
`state/env.json` → `eevee_launch`). Final 1080p renders run on Colab L4 via
`colab/render_l4.ipynb`, which reuses the Blender already installed there.

## One shot end to end (walking skeleton, loop 3)

    bash scripts/render_shot.sh s06    # build shot + Eevee preview + keyframes + contact sheet
    python3 edit/animatic.py           # 300 s animatic: rendered shots + storyboard holds
    python3 eval/run_eval.py --loop N --touched s06

`shots/build_shot.py` reads the shot from `story/shots.json`, its look from `story/style.json`
(color-script segment, toon ramp, Line Art) and its staging from `shots/layout.json`, then
builds the set (`sets/street.py` + `sets/street.json`) and gray proxies (`chars/proxies.py`).
Outputs land in `state/previews/latest/`: `<shot>_preview.mp4` (4 fps), `<shot>_keys/`
(8 PNG), `contact_sheets/<shot>.png`, `<shot>_build.json`, `<shot>.log`, `budget.json`,
`animatic.mp4` + `animatic.srt` + `animatic_edl.json`. Temp narration is timed silence
(no TTS here yet) with the lines as subtitles.

## Characters (P1, from loop 4)

    xvfb-run -a python3 chars/factory.py harika --turnaround --expressions

Skeleton JSON (`chars/skeletons/harika.json`) → Skin modifier → Subsurf → Skin "Create
Armature" → auto weights; report + 4-view turnaround in `chars/out/`. The look is
user-approved (loop 3): warm toon with soft shadows; shadows darken by multiply and Line Art
radius comes from metres-per-pixel at the subject distance (`render/toon.py`).

## Pets and motion clips (loops 13–14)

    xvfb-run -a python3 chars/pets.py coco --turnaround
    xvfb-run -a python3 chars/pets.py luna --turnaround
    xvfb-run -a python3 chars/pets.py luna --poses

`chars/pets.py` builds the pets from the same factory (`chars/skeletons/coco.json`, `luna.json`:
quadruped joints, round head ball, tail chain) and adds the pet face (eyes, muzzle, nose, flap or
cone ears, chest patch, collar). Coco trots in s06 (`key_trot`: planted-paw flying trot by two-bone
IK; `foot_slide_cm` samples every stance on subframes). Pet poses come from JSON clips in
`motion/clips/` (`cat_sit`, `cat_stretch`, `cat_tail_wave`, format `pet-pose v1`: body pitch about
the hips, root offset, paw ground targets, head counter-pitch, tail chain angles + sway), applied
by `pets.pose_pet` / `key_clip`. Field list in `motion/README.md`.

## Supporting cast (loop 15)

    python3 chars/cast.py --write                 # derive the cast skeleton JSONs (no bpy)
    xvfb-run -a python3 chars/cast.py --lineup    # build all + Harika -> chars/out/cast_lineup.png

`chars/cast.py` derives the teacher, the crossing guard and four seeded classmates (seed 15) from
`harika.json` by plain functions: the body below the neck stretches (adults ~6 heads tall), joint x
and radii scale, the head-relative face and hair follow the head ball, and outfit cut planes and
hem heights are mapped the same way. Each skeleton carries its own `palette` (skin, hair, lids)
and outfit `colors`. The guard holds a STOP sign (the only text on the cast; no logos). The lineup
sheet has four rows: front, 3/4, side, back. Edit `cast.py`, not the generated JSON files.

## Sets (P2, from loop 16)
`sets/bedroom.py` + `sets/bedroom.json`: Harika's upstairs bedroom (invented house): bed with a patchwork
quilt, window in the left wall over invented rooftops (sun or moon disc per time of day), bedside lamp
(lit at blue_night, with a painted warm pool on wall and floor), desk + chair + sketchbook, shelf of books,
children's drawings pinned on the back wall (shapes only, no text), wardrobe, door ajar, rug, Coco's
basket, backpack. Walls cast no shadows (an even toon set); the window light is a flat sun patch projected
from the colour-script key direction. Key props (lamp, sketchbook, backpack) go to the Line Art collection,
set geometry does not. Registered in `shots/build_shot.py` (SET_BUILDERS; gets the shot's tod + segment).

Loop 17 night: at blue_night every toon band of set and cast is multiplied toward moonlit blue
(`render/toon.py` night_grade, `story/style.json` segment `grade`); the lamp shade, lamp pool and moon
are flat glows and stay warm. The lamp pool is three stepped rings on the wall (clipped below the window
sill) and three on the floor, each mixing the lamp colour into the graded wall/floor (`lamp.pool`).

`sets/street.py` + `street.json` (loop 3, crossing loop 18): the invented leafy lane of s05–s08. Loop 18
adds a zebra crossing at `crossing.x` = 45 m (well past the s06 ride, so s06 is unchanged): stripes, stop
lines, striped bollards and pictogram crossing signs (blue plate, white triangle, a walking figure; no
words). The crossing uses no rng, so the seeded street around it does not move. Loop 19: the plate is
`plate_t` = 0.1 m thick (the post is 0.08 m across) and the post stops `post_top_below_m` under the plate
top, so the triangle and figure sit clear of the post on both faces. Coco is not on the crossing sheet
(s07 sends him home; the s08 cast is harika + crossing_guard).

`sets/school_exterior.py` + `school_exterior.json` (loop 18): the front of the school for s09. Compound
wall, open teal gate between two pillars under the sign board, two-storey block with a window grid, porch
and steps, yard path, flower beds, trees and a bike stand. The board reads `story/config.json`
school_sign ("Monte Video"); with `public_cut: true` it reads `public_cut_school_sign` instead. That sign
is the only text in the set (report `text_objects`).

`sets/classroom.py` + `classroom.json` (loop 19): Harika's classroom for s10–s14. The class faces the board
wall (+y): a chalk board with a chalk circle and triangle, a shape chart (circle, square, triangle,
rectangle in flat colours), the teacher's desk with a plant, and a clock with hands only. Nine pupil desks
in three rows with two chairs each (`desks.harika_desk` holds her open sketchbook and pencil cup), three
windows in the left wall, the door in the right wall, an art corner at the back right (table, pencil cups,
paint pots, an easel turned by its yaw, a cubby shelf with colour bins) and shape drawings pinned on the
back wall. No words or numbers anywhere (`text_objects` is []). Line Art goes on the chart, board frame,
sketchbooks, pencils and easel only. The cast has no seated pose yet (P4), so the sheet stands the
children in the aisles.

    xvfb-run -a python3 sets/render_set.py bedroom              # sets/out/bedroom_sheet.png + bedroom_report.json
    xvfb-run -a python3 sets/render_set.py street               # the crossing sheet
    xvfb-run -a python3 sets/render_set.py school_exterior      # the school front sheet
    xvfb-run -a python3 sets/render_set.py classroom --with-check  # the classroom sheet (+ determinism)
    xvfb-run -a python3 sets/render_set.py bedroom --check      # determinism only (no render)
    xvfb-run -a python3 sets/render_set.py bedroom --with-check # sheet, then determinism into the report

Each set JSON has a `sheet` block: `views` (label, tod, cam, target; a view naming a `shot` takes its lens
from `story/shots.json`, others give `lens_mm`), `places` for the cast (at, turn, optional pet `pose`),
`outfits`, `helmets`, `props` (the bike, fitted as in s06) and `check_tods`. `render_set.py` has no set
data of its own. Loop 24: each placed character's report carries `floor_contact_cm` (lowest evaluated mesh
point against its floor, world space, after placement; > 0 floats, < 0 sinks); `run_eval` lists everyone off by > 2 cm
under `metrics.floor_contact`. The determinism check builds the set with its cast twice at every `check_tods` time of
day (bedroom: dawn, bright_morning, blue_night) and compares scene object count and tris. The guard is
built with his STOP plate wherever he is placed; `chars/cast.py` measures `stop_sign.profile_clear_m`
(plate-to-head gap in profile; the lineup check wants >= 0.1 m). His grip is tuned in the guard skeleton
props (`hold_lean`, `hold_fwd`, `hold_tilt_deg`).

`sets/dance_hall.py` + `dance_hall.json` (loops 20-22): the school's dance hall for s15-s19 at warm afternoon.
Plank floor, one long wall of four mirror panels (+y, real reflections: Eevee ray tracing + a planar probe),
tall windows in the left wall, a door and a bench on the right, a shoe rack, ceiling fans, and the teacher's
corner (striped mat, wooden beating block and stick). Loop 22: practice ankle bells (`bells`: r 0.02 m, a mouth
slit each, a tie loop) lie on the bench and one pair on the floor by Harika; bells, straps and ties are inked key
props. No words, numbers or statues (`text_objects` is []).

`sets/music_room.py` + `music_room.json` (loop 22): the living room of Harika's invented house for s04
(breakfast by the window, bright morning) and s20-s24 (music practice, warm afternoon). Tiled floor, a window
with a deep sill in the left wall (Luna's perch in s22), the breakfast table with idli and a glass of milk, the
music corner (striped floor mat, cushion, the tanpura upright on a ring stand with four strings and pegs, a sruti
box), a low shelf of books, a sofa, a rug and framed shape drawings (loop 23: the left one is a small sun over
two hills on sky-blue paper). Inked key props: tanpura parts, sruti box, plate, idli, glass. Coco sits on the
floor (`dog_sit`). No words, numbers, logos or religious objects.

`sets/garden.py` + `garden.json` (loop 23): the back garden for the golden-hour finale, s25-s30. Lawn with
seeded tufts and stepping stones, the house's back wall (veranda door, steps, two windows) on the left, a low
garden wall along the back with a marigold bed in front (Luna walks it in s28), a mango tree with a clustered
canopy and mangoes, pots, and the sketchbook on the wall cap (inked key prop). Sheet: Harika in the adavu stance,
Coco sitting, Luna on the wall. No words, numbers, logos or religious objects.
Loop 24: the golden-hour segment in `story/style.json` raises the sun to 12 deg, sharpens its shadows
(`sun_angle_deg` 0.5, `shadow_filter_radius` 0.3) and scales the toon ramp stops (`ramp_stop_scale` 0.40), because
a grazing sun lit the lawn below the base stop and no cast shadow could show. The sketchbook now stands open on the
wall cap, propped back `prop_deg` from vertical and facing the lawn. s28 looks along the wall top (lens 50).

    xvfb-run -a python3 sets/render_set.py dance_hall --with-check
    xvfb-run -a python3 sets/render_set.py music_room --with-check
    xvfb-run -a python3 sets/render_set.py garden --with-check

## Poses (loops 20-22)

`chars/poses.py` (functions) applies named standing poses from `chars/poses.json` (data, loop 22) to any
factory character: arm IK targets in arm lengths from the shoulder (`mid`: x from the body midline),
`hand_dir` for a wrist break, `mitten` for a pataka hand (palm block, four fingers with hairline splits and
square tips, a thumb along the palm edge; one mesh per hand, outlined but no intersection ink), and the
adavu half-sit (`half_sit_m`, `heel_x_m`, `knee_pole`, `toe_out_deg`). Each pose report carries
`metrics` the Evaluator reads: thigh yaw, heel gap, toe-out, torso tilt, wrist x, `wrist_break_deg`,
and `palm_gap_m` (palm surface to surface along the palm normal) for poses whose palms face each other.
Loop 23: `hand_ik_cm` / `foot_ik_cm` are measured by `limb_residuals` after the final update from the posed
bone tails (end tail to target, plus joint gaps), with `ik.elbow_bend_deg`, `ik.knee_bend_deg`, `ik.reach`
(target distance / chain length), `ik.toe_floor_cm` and `ik.limits_ok`. Pet sheet places report the pet-pose
metrics (`unreachable`, `paw_miss_cm`, `paw_ground_err_cm`); Coco's sit is `motion/clips/dog_sit.json`.
Poses: arms_down, hands_behind, hand_raised, hands_on_hips, clap, clap_open, draw_reach, adavu_stance.

Cast names in `story/shots.json` resolve through its `cast_alias` map (`story_io.resolve_cast`):
crossing_guard -> guard, classmates -> classmate_1..4; run_eval G2 calls `story_io.resolve_cast` (alias map read
once) and checks every name has a skeleton.

## Shots in motion (P4, loops 26-29)

- Contact (loop 26, `sets/render_set.py`): `surface_contact()` casts a ray down from each placed character's
  lowest vertices onto the first set surface under them (rug, mat, stone, sill, wall cap; cast skipped), settles
  the character by that gap and `contact_shadow()` lays a soft disc there. Set reports carry
  `contact_before_settle_cm` (the real placement error), `settled_cm` and `floor_contact_cm` (after the settle).
- s07 (`shots/build_shot.py` `stage_goodbye`, layout keys in `shots/layout.json` s07; loop 27): Harika rides at
  `speed_mps`, brakes from `brake_s` and halts at `halt_s` 0.3 m short of the street set's gate nearest
  `stop_near_x` (`find_gate`). Wheel = braking distance / r and crank = wheel / 2 throughout
  (`rider.braking_dist_fn`, `pedal_legs(dist_fn=)`, `bike_sync_error(dist_fn=)`). At the halt
  `rider.stop_and_wave` slides her forward off the saddle (`foot_down_fit` finds the smallest drop that lets
  the left leg reach the road at `stop_tilt_deg`), leans the bike toward the kerb, plants the left foot (world
  level), sits her up, turns her head to Coco (`look_yaw_deg`) and waves the left hand (`wave_hz`, `wave_s`)
  before the hand goes back to the grip. `key_mouth` keys temp syllables over h090 and a smile (real lip sync
  is P5). Coco trots to the gate, pivots side-on (`coco_turn_f`), sits with `dog_sit` and wags (`coco_wag`).
  Loop 26's `stage_corner` is kept. The report's `rider.stop` block has the drop, lean, foot-to-ground,
  planted-foot slide and wave swing counts.
- s07, loop 28: `open_gate` hides the street set's flat gate panel and builds a slatted picket gate (rails +
  pickets, CAST so it gets Line Art) swung `gate_open_deg` into the garden; the report's `gate` block has
  `face_to_camera_deg` (0 = face-on). Coco stops `coco_stop_past_gate_m` past the gate centre (measured
  `stop_gap_to_gate_x_m`) and turns with `pets.key_step_turn` (diagonal pairs step in `coco_turn_steps` stages
  plus a closing step; planted paws held in world space by IK; `turn.planted_paw_slide_cm` measured on rendered
  frames), then sits; `pets.paw_drift_cm` measures the sit hold. Shot `foot_slide_cm` = max of trot, turn, sit
  hold and Harika's planted foot. `coco_tail_lift_deg` lifts the sit tail so the wag reads; the pedal knee's
  pole turns in during the straddle (`stop_knee_pole_R`). `wheel_parts` is back in the report.
- s05, loop 29 (`stage_helmet`, layout keys in `shots/layout.json` s05): on the footpath in front of the open
  garden gate s07 uses, Harika stands beside her bike, parked on a kickstand (`bike_lean_deg`, `bike_yaw_deg`).
  Positions (`harika_at`, `bike_at`, `coco_at`, camera) are relative to the gate centre and the wall line.
  `timing_s` drives the beats: she looks down and raises both hands to the helmet buckle (armature-space
  `_reach` two-bone IK to the buckle), the buckle pops at `click` inside h060, she looks up for the line, the
  right hand checks the strap (tug and release) while the left drops, then a chest/neck/head twist
  (`_head_pose`, capped by `look_limits_deg`) turns her to the doorway and `_wave` waves the door-side hand.
  `doorway_with_parent` adds a lit doorway on the house front (`door_dx`) and a parent seen only as a dark
  silhouette whose arm waves on a pivot (`parent_wave`). Coco stands with the tail up (`coco_tail_elev_deg`)
  and wags (`coco_wag`). `clear_view` hides trees on the camera's lines and pots on cast spots; `_settle` uses
  `render_set.surface_contact` and lays contact shadows. The report has the click frame vs the h060 window,
  wrist-to-buckle misses, the look twist, face-to-camera angle while waving, feet and paw drift.

## Rendered key-pose holds (loop 31)
`xvfb-run -a python3 render/holds.py [--shots s01,s02]` renders one frame for every shot that has no animated
render yet but has a set-sheet view naming it (`sets/<set>.json` "sheet" views): the set at the view's time of day,
the cast in their sheet poses (the frames reviewed at the loop 25 check-in), at 1.2x preview size. Output:
`state/previews/latest/holds/<id>.png`, `holds_build.json`, `holds.log`; the measured render seconds go to
`state/loop_render_s.json` for G3 (no hand-entered numbers). `edit/animatic.py` plays a hold with the shot's
camera move from `story/shots.json` as an eased crop window inside the frame (`hold_move`: push in, pan/track,
crane up/down, orbit; static shots drift 4%), so no text card stays where a picture exists. Eval G1 checks the
holds (`holds_check`). Holds are layout, not animation: shots move to full renders (`shots/build_shot.py`) as
their staging is written. Shots with no view (s12, s14, s18, s24) and the end card s33 are still cards.
Loop 32: a sheet view can stage its own shot. `"places"` overrides the set's cast for that view (null leaves a
character out) and a place may carry `lie` + `lie_z` (on the back, head toward the turn), `seat_z` (hips on a seat,
for the `sit_*` poses in `chars/poses.json`), `expr` (face shape keys) and `hold` (a prop between the wrists). The
view may also give `cover` (a quilt over a sleeper), `lamp_off` and its own crop `move` ([zoom, x_bias, y_bias],
recorded in holds_build.json). Every hold run in a loop is summed for G3; G1 fails if render/holds.py exists but
holds_build.json is missing.

## Music bed (P5, loop 33)
`python3 audio/synth.py && python3 audio/mix.py && python3 edit/animatic.py` gives the animatic a soundtrack.
`audio/cues.json` maps every `music:` cue in `story/shots.json` to a recipe (tanpura gain, melody / counter on a
raga scale, percussion pattern, fades, tail, level); `synth.py` fails if a cue is unmapped. All sound is numpy
synthesis from the film seed (no samples): one free-running tanpura (Pa, Sa, Sa, low Sa, tonic D = 146.83 Hz) faded
per cue, original phrases walking the scale on the beat grid (A A' B A' per 8-beat cycle, phrase ends on Sa or Pa),
light percussion (Adi tala click: clap / finger / wave per beat, soft mridangam-like pattern, ride shaker).
Consecutive shots with the same cue are one region, so a theme never restarts at a cut; each region is balanced to
its `lufs` (loop 34: K-weighted gated loudness, `audio/loudness.py`, with an optional `ramp_db` tilt, so the lullaby
softens and the bare drone sits under the finale); a look-ahead limiter keeps peaks `limit_over_rms_db` (12.5) over the
music's RMS and reports per region how long it holds more than 3 dB; the music dips by `duck.db` in every
narration window. `mix.py` measures with ffmpeg ebur128 and applies one linear gain to -14 LUFS (true peak capped
at -1.5 dBTP). `motion/beat_grid.py` is the one grid (72 bpm = 20 frames per beat at 24 fps, Adi tala 8 beats with
the hand action per beat) that dance, tala hands and swaras will read. Output: `audio/out/` (wav, not committed),
`state/previews/latest/audio_build.json` (regions, click times, duck windows, sha256, mix loudness). Eval
`score_sound` decodes the animatic: LUFS + true peak, Sa/Pa over the spectrum in tanpura shots, tala clicks vs the
grid (beat_offset_f), music dip under narration, per-shot LUFS balance, and the swaras.

## Swaras (P5, loop 34)
`audio/swaras.py` sings sarali varisai 1–3 (Mayamalavagowla, second speed = 2 swaras per beat, one Adi tala cycle per
line) in s21–s23 from cues.json `swaras`: the first line starts on the first downbeat in s21 (t 180.0) and the next
follow straight on to t 200.0 (48 notes). No TTS here, so the voice is the spec's formant-synth fallback: harmonics of
f0 shaped by child vowel formants ("a", "i"), hiss / nasal hum / a short burst before the vowel, so the vowel onset
lands on the grid slot; Sa = 146.83 × 2 = 293.66 Hz, equal-tempered. The drone dips by `duck.sing_db` under the
singing. Stem `audio/out/swaras.wav`; note events (t, frame, syllable, Hz, tala hand action) in audio_build.json
`swaras.notes` for lip sync (loop 37). Eval: YIN pitch per note on the stem (±10 cents), vowel onsets on the animatic
(±1 frame).

## Story bible

`story/shots.json` (33 shots, 300 s) and `story/narration.json` (stable line IDs) are the
source of truth; edit them, then run `python3 story/make_script.py` to regenerate
`story/script.md`. The school sign is written as `{SCHOOL_SIGN}` and resolved from
`story/config.json` (`public_cut: true` swaps in the fictional name everywhere).

## Layout

| dir | what lives there | built in |
|---|---|---|
| story/ | beats.md, config.json, shots.json, narration.json, style.json (source data); script.md (generated by make_script.py); story_io.py (loaders, {SCHOOL_SIGN} resolver) | L1–L2 |
| chars/ | proxies.py (gray layout proxies, L3); skeletons/*.json, factory.py, faces.py, outfits.py, rider.py, pets.py (Coco, Luna), cast.py (teacher, guard, classmates); poses.py + poses.json (standing poses, pataka hands, L20–22) | L3, P1 (4–15), L20–22 |
| motion/ | clips/*.json (pet-pose clips from L14), beat_grid.py (L33), retarget.py, life_layer.py | L14, P4–P5 |
| sets/ | geo.py (mesh helpers), street.py + street.json (blockout, L3); bedroom.py + bedroom.json + render_set.py (L16); street crossing + school_exterior.py (L18); classroom.py (L19); dance_hall.py (L20–23); music_room.py (L22–23); garden.py (L23); props | L3, P2 (12–22) |
| shots/ | build_shot.py, cameras.py, layout.json | L3, P3 |
| render/ | probe_eevee.py, toon.py (ramp materials, sky, lights, Line Art), preview.py, contact_sheet.py | L1, L3 |
| audio/ | cues.json + synth.py (music bed), mix.py (-14 LUFS) from L33; loudness.py (LUFS levels) + swaras.py (sung sarali varisai) L34; tts_temp.py, sfx.py next | P5 (33–39) |
| edit/ | animatic.py, assemble.py, subtitles.py | L3, P5 |
| colab/ | render_l4.ipynb | stub L1, real P6 (40) |
| eval/ | run_eval.py | L1, grows each phase |
| state/ | SPEC.md, STATE.json, env.json, metrics.json, loops.csv, PENALTIES.md, BLOCKERS.md, loop_NN.md, previews/ | every loop |
| scripts/ | bootstrap.sh, render_shot.sh | L1, L3 |

## Rules in short

Functions only, no classes; content is plain JSON; fixed seeds; guard API differences with
`bpy.app.version`. Kid-safe, original-only, invented neighborhood. External assets CC0 only,
logged in ASSETS.md.
