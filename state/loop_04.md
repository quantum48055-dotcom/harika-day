# Loop 4 — P1 Characters start: look fixes + character factory (Harika body)

## Teacher
Read: STATE.json (loop 4, last_kept 27 @ ea65a0a), loops.csv (3 rows, all KEEP), PENALTIES.md
(top two are cheap look fixes: Line Art strokes invisible −3, toon shadow brightens darks −2;
largest block: character appeal −19, P1). No failed gate, no reverts. User check-in answers
arrived: keep the loop-3 look (recorded as approved in style.json + SPEC Part D) and rewrite
narration n070, n260, n290 as feeling lines.

Objective: start P1 on a sound look base. (a) Line Art visible: radius from metres-per-pixel at
the subject distance and preview scale, stroke count asserted > 0 and written to build.json.
(b) Toon shadow darkens: shadow = base × tint (multiply), luminance clamped ≤ 0.8 × base.
(c) chars/factory.py: skeleton JSON (joints + radii) → Skin modifier → smoothing → Skin
"Create Armature" → auto weights; chars/skeletons/harika.json first; turnaround render.
Small extra (user request): narration n070, n260, n290 rewritten as feeling lines.
Student budget ≤ 25 min.

Acceptance checks
1. s06 rebuilds + renders headless on a clean clone; s06_build.json has line_art_strokes > 0
   and line_art_radius_m; strokes are visible in the keyframes (Evaluator visual check).
2. Every toon material's shadow colour has luminance ≤ 0.8 × base luminance (checked in
   eval from style.json + palette, all segments).
3. `xvfb-run -a python3 chars/factory.py harika` builds a skinned mesh + armature with ≥ 15
   bones and every vertex weighted (no zero-weight verts), height 1.28 m ±3 %, ~4.5 heads;
   writes chars/out/harika_report.json and a 4-view turnaround PNG.
4. Narration n070/n260/n290 fit max_dur at 2 words/s; script.md regenerated; G2 passes.
5. Gates pass and score ≥ last_kept − 5 (= 22); target > 27.

## Student
- story/narration.json: n070 "Her heart gave a happy little skip.", n260 "Harika felt like she
  could fly.", n290 "Sleepy and happy, she wished this day could last." (IDs + timing kept, fit
  max_dur at 2 words/s); story/script.md regenerated.
- story/style.json "look_approved" + SPEC Part D: user kept the loop-3 look.
- render/toon.py: shadow_color() = base × mix(1, tint/max(tint), shadow_mix), luminance clamped
  ≤ 0.8 × base (never brighter; leaves stay saturated, tyres stay dark). line_radius() from
  metres-per-pixel at the subject distance (min 1.6 px at preview; calibrated 0.03 ≈ 2 px at
  4.7 m), stroke_count() helper.
- shots/build_shot.py: Line Art radius from camera_offset distance; build fails if 0 strokes;
  s06_build.json now has line_art_strokes (264) and line_art_radius_m (0.0249).
- chars/skeletons/harika.json + chars/factory.py: skeleton JSON → Skin → Subsurf → round head
  ball → scale to 1.28 m → Skin "Create Armature" (22 bones named after joints) → bone-heat auto
  weights (0 unweighted, nearest-bone fallback unused) → deform check (0.37 m) → 4-view
  turnaround (chars/out/). 4.55 heads.
- eval/run_eval.py: shadow-luminance check over all palette colours × segments (imports toon's
  maths), Line Art stroke check, score_character() from factory reports (≤ 4 automated).
- s06 re-rendered (40 frames, 332 s), animatic refreshed. Automated score 29, gates pass.

## Evaluator (separate subagent, artifacts + rubric only)
Gates G1–G4 pass (own visual G4: helmet in all 8 keyframes, Coco on the footpath, no IP).
Story 12, Character 3, Animation 3, Look 6, Sound 1, Code 9 → **34**. Both loop-3 look
penalties fixed (strokes visible frames 1098/1200; tyres dark, leaves green). Narration pass.
Top penalties: spokes/hub vanished (wheels read as solid discs), s06 still gray rider,
turnaround arms merge in side view + stub feet, no face/hair/outfit, animation unmeasured.

## Decide
KEEP: gates pass, 34 > last_kept 27, acceptance 1–5 pass. Kept commit 7688251b699b2c5666e93f09a1ecbe8730bcc316. Best refreshed.

## Next
Loop 5 (P1): spokes readable again (cheap), then faces.py on the factory Harika (eyes with
iris/pupil, blink keys, brows, mouth visemes) + A-pose/feet fix in harika.json.
