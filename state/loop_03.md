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
