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

    xvfb-run -a python3 sets/render_set.py bedroom              # sets/out/bedroom_sheet.png + bedroom_report.json
    xvfb-run -a python3 sets/render_set.py bedroom --check      # seeded build twice: same objects + tris

`render_set.py` places Harika (home outfit), Coco and Luna (cat_sit on the bed) for scale and renders one
view per bedroom beat (s01/s02 dawn, s03 bright morning, a reverse angle, s31/s32 blue night).

Cast names in `story/shots.json` resolve through its `cast_alias` map (`story_io.resolve_cast`):
crossing_guard -> guard, classmates -> classmate_1..4; run_eval G2 checks every name has a skeleton.

## Story bible

`story/shots.json` (33 shots, 300 s) and `story/narration.json` (stable line IDs) are the
source of truth; edit them, then run `python3 story/make_script.py` to regenerate
`story/script.md`. The school sign is written as `{SCHOOL_SIGN}` and resolved from
`story/config.json` (`public_cut: true` swaps in the fictional name everywhere).

## Layout

| dir | what lives there | built in |
|---|---|---|
| story/ | beats.md, config.json, shots.json, narration.json, style.json (source data); script.md (generated by make_script.py); story_io.py (loaders, {SCHOOL_SIGN} resolver) | L1–L2 |
| chars/ | proxies.py (gray layout proxies, L3); skeletons/*.json, factory.py, faces.py, outfits.py, rider.py, pets.py (Coco, Luna), cast.py (teacher, guard, classmates) | L3, P1 (4–15) |
| motion/ | clips/*.json (pet-pose clips from L14), retarget.py, life_layer.py, beat_grid.py | L14, P4 (23–32) |
| sets/ | geo.py (mesh helpers), street.py + street.json (blockout, L3); bedroom.py + bedroom.json + render_set.py (L16); school, dance_hall, music_room, garden, props | L3, P2 (12–18) |
| shots/ | build_shot.py, cameras.py, layout.json | L3, P3 |
| render/ | probe_eevee.py, toon.py (ramp materials, sky, lights, Line Art), preview.py, contact_sheet.py | L1, L3 |
| audio/ | synth.py, swaras.py, sfx.py, mix.py, tts_temp.py | P5 (33–39) |
| edit/ | animatic.py, assemble.py, subtitles.py | L3, P5 |
| colab/ | render_l4.ipynb | stub L1, real P6 (40) |
| eval/ | run_eval.py | L1, grows each phase |
| state/ | SPEC.md, STATE.json, env.json, metrics.json, loops.csv, PENALTIES.md, BLOCKERS.md, loop_NN.md, previews/ | every loop |
| scripts/ | bootstrap.sh, render_shot.sh | L1, L3 |

## Rules in short

Functions only, no classes; content is plain JSON; fixed seeds; guard API differences with
`bpy.app.version`. Kid-safe, original-only, invented neighborhood. External assets CC0 only,
logged in ASSETS.md.
