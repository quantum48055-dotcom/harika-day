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

## Layout

| dir | what lives there | built in |
|---|---|---|
| story/ | beats.md, config.json, script.md, narration.json, shots.json, style.json | L1–L2 |
| chars/ | skeletons/*.json, factory.py, faces.py, outfits.py, rigs.py | P1 (4–11) |
| motion/ | clips/*.json, retarget.py, life_layer.py, beat_grid.py | P4 (23–32) |
| sets/ | bedroom, street, school, dance_hall, music_room, garden, props | P2 (12–18) |
| shots/ | build_shot.py, cameras.py | L3, P3 |
| render/ | probe_eevee.py, preview.py, contact_sheet.py | L1, L3 |
| audio/ | synth.py, swaras.py, sfx.py, mix.py, tts_temp.py | P5 (33–39) |
| edit/ | animatic.py, assemble.py, subtitles.py | L3, P5 |
| colab/ | render_l4.ipynb | stub L1, real P6 (40) |
| eval/ | run_eval.py | L1, grows each phase |
| state/ | SPEC.md, STATE.json, env.json, metrics.json, loops.csv, PENALTIES.md, BLOCKERS.md, loop_NN.md, previews/ | every loop |
| scripts/ | bootstrap.sh | L1 |

## Rules in short

Functions only, no classes; content is plain JSON; fixed seeds; guard API differences with
`bpy.app.version`. Kid-safe, original-only, invented neighborhood. External assets CC0 only,
logged in ASSETS.md.
