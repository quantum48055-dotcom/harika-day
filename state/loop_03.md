# Loop 3 — P0 Foundation: walking skeleton (NEEDS-YOU check-in)

## Teacher
Read: STATE.json (loop 3, last_kept 22 @ 8346a35), loops.csv (2 rows, both KEEP), PENALTIES.md
(top: visual readability and Look unscored until frames exist; loop 2's post-score fixes to be
re-checked). No failed gate, no reverts, so this loop takes the phase item as planned.

Objective: one shot end to end. Shot s06 (street, bright morning, Harika on her bike with helmet,
Coco trotting on the footpath side, wide 28 mm tracking camera, 10 s). Build the path every later
shot reuses: sets/street.py blockout → chars/proxies.py gray proxies (Harika, Coco, bike, helmet,
backpack) → shots/cameras.py + shots/build_shot.py driven by shots.json + style.json →
render/preview.py (xvfb-run Eevee 480×270, 8 keyframes + ≤ 6 fps preview) →
render/contact_sheet.py → edit/animatic.py (300 s stub: storyboard holds for unbuilt shots,
s06 rendered, temp narration or timed silence) → eval G1/G3 read the real artifacts.
Student budget ≤ 25 min.

Acceptance checks
1. `xvfb-run -a python3 shots/build_shot.py s06` + `render/preview.py s06` run headless on a
   clean clone with no traceback; state/previews/latest/s06.log exists; 8 keyframes + preview
   mp4 + contact sheet written.
2. Budget: Eevee samples ≤ 32 (16 preview), tris ≤ 1.5 M, preview render ≤ 10 min, recorded in
   state/previews/latest/budget.json; Line Art (if built) targets the cast/key-prop collection only.
3. Shot data drives the build: frame range = shots.json start_f/dur_f (240 f), camera lens 28 mm,
   lighting + sky from the bright_morning color-script segment, helmet present on Harika in every
   keyframe, Coco on the footpath side (never on the road).
4. edit/animatic.py writes a 300 s ±2 s animatic (all 33 shots in order; s06 uses the render)
   with a temp narration track placed at narration.json start times.
5. eval gates pass and score ≥ last_kept − 5 (= 17); target > 22.

## Student
- sets/geo.py (bmesh helpers), sets/street.py + street.json: seeded invented lane, road along +X,
  footpaths, low walls with painted gates, houses, flower pots, trees (343 objects).
- chars/proxies.py: gray proxies (Harika ~4.5 heads at 1.28 m, Coco), bike with 20-inch wheels,
  helmet + backpack + bike frame in palette colours so safety reads in blockout.
- render/toon.py: Diffuse → Shader to RGB → constant ramp → Emission materials from style.json,
  sky gradient world, key sun from the color-script angle, GP v3 Line Art on the CAST collection.
- shots/cameras.py, shots/layout.json, shots/build_shot.py: s06 frames 1032–1271, 28 mm tracking
  camera, ride at 2.5 m/s, wheel angle = distance ÷ 0.254 m, Coco trot on the footpath.
- render/preview.py, render/contact_sheet.py, scripts/render_shot.sh: 40 frames (4 fps) in 299 s,
  8 keyframes, preview mp4, contact sheet, budget.json, build.json, log.
- edit/animatic.py: 300.0 s animatic at 480×270 / 6 fps; s06 rendered, 32 storyboard hold cards;
  temp narration = timed silence at 2 words/s (no TTS here) + soft subtitles + animatic.srt.
- style.json: samples_preview 16 → 8 and preview_fps 4 (software Eevee ~7 s/frame at 8 samples,
  ~12 s at 16); finals stay 32.
- eval/run_eval.py: G1 checks keyframes/preview/build/contact sheet, G2 checks the animatic
  (length, order, narration inside shots), G3 checks Line Art source = CAST, G4 checks helmet and
  Coco on the footpath from the build report. Automated score 25, gates pass.

## Evaluator (separate subagent, artifacts + rubric only)
Gates G1–G4 pass (own visual G4 check: helmet in every frame, Coco on the footpath, no peril, no
IP). Story 11, Character 1, Animation 3, Look 3, Sound 1, Code 8 → **27**.
Loop 2 fixes: contrast values confirmed; s05/s03/s25/s32/s06 changes confirmed; narration
partly: n180, n200 good, n040 half-way, n070, n260, n290 still describe the picture.
Top penalties: Line Art strokes not visible; toon shadow mix brightens dark materials (tyres) and
desaturates the frame; no crank/pedals, rigid legs; Coco foot slide ~15 cm; Coco fur too close to
footpath/wall colours.

## Decide
KEEP: gates pass, 27 > last_kept 22, acceptance 1–5 pass. Kept commit ea65a0a99df98184917fa8640b48e773cf517190. Best refreshed.

## Next
Loop 4 (P1 start): character factory. Fix first, cheaply: Line Art radius from pixels-per-metre
with a stroke-count check, toon shadow as darken/multiply. User check-in answers may change look.
