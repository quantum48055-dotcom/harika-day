# Loop 9 — P1 Characters: cheap polish on the face, rider skirt, visor and grip

## Teacher
Read: STATE.json (loop 9, last_kept 52 @ 58b5e01), loops.csv (last 3: 46, 46, 52, all KEEP),
PENALTIES.md (top by points ÷ effort: #1 blink rings −1 low, #2 knee through skirt + un-inked
legs −1 low–med, #4 visor near-black −0.5 low, #8 hands 2.4 cm off the grips, part of −3 med).
No failed gate, no reverts. Look stays the user-approved warm toon.

Objective (one theme: polish what loop 8 left; halve by dropping (d) if time runs short):
(a) blink: lids shade flat (no toon shadow ramp, so no embossed dome rings) and a dark lid-edge
    strip that has zero width when open and shows only when the lids close;
(b) s06 rider: the pinafore skirt front is weighted to the thighs (blend from pelvis at the
    waist to the thigh at the hem, front half only) so the hem rides over the raised knee;
    legs and socks stay in the Line Art cast;
(c) visor: own flat-lifted material (shell orange × ~0.7, shadow floor raised) so the side view
    reads orange, not near-black;
(d) hands on the grips: if the grips are out of reach the chest leans a little further (≤ +8°)
    until the two-bone arm IK reaches; hand_to_grip_cm ≤ 1.
Student budget ≤ 25 min.

Acceptance checks
1. Factory turnaround/expressions and s06 preview run headless, no traceback; gates pass.
2. Expressions blink panel: closed lids read as smooth skin with a dark lash line, no rings.
3. s06 contact sheet: no skin patch through the skirt front at the knee (frames 1068/1098/1134/1266).
4. School side view: visor reads as darker orange (mean visor RGB clearly orange, R > 2×B and
   luminance above the loop-8 near-black ~RGB 22,15,11).
5. s06 build report hand_to_grip_cm ≤ 1, foot_to_pedal_cm ≤ 2, bike_sync_err_deg ≤ 1.
Score ≥ last_kept − 5 (= 47); target > 52.

## Student
- render/toon.py: `style.toon_overrides` lifts a material's shadow/highlight toward its base
  (1.0 = flat). lid_harika and lid_edge flat, helmet_visor 0.65/0.5, eye_white shadow 0.8.
- chars/faces.py: lid mesh carries a `lid_edge` lash strip (second material slot) that has zero
  width while open and sits at phi 100–112° (lam ±75°) when the blink key is 1, so one shape key
  drives both. Lids use their own flat `lid_harika` material.
- chars/outfits.py: `thigh_blend` on hem pieces — the pinafore skirt front blends from pelvis
  at the waist to the thighs (knee_L/knee_R) at the hem, max 0.85, front half only. Visor: flat
  plate, own thickness 0.09 R, darker orange #B24E36, Line Art occlusion-only.
- chars/rider.py: if the grips are out of reach the chest leans 1° further at a time (≤ +8°)
  until the arm IK reaches; s06 lean 14° → 22°, hand_to_grip_cm 2.39 → 0.12; foot_to_pedal 0.0,
  bike_sync_err_deg 0.0.
- Factory sheets ~60 s + 15 s; s06 preview rendered once with the final code: 218.1 s
  (a first run was stopped at frame 37 after a lash-strip placement fix); animatic refreshed.
  Auto score 35 (unchanged), gates pass.

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1–G4 pass; helmet on in 8/8 frames, outfits age-appropriate. Story 12, Character 16,
Animation 7, Look 10, Sound 1, Code 10 → **56** (Code +1 was judged from metrics.json only; the
loop-8 Evaluator gave 9, so without it the total would be 55). Acceptance 1, 2, 5 pass;
3 fail (knee patch about 55–60% smaller, 1266 clean, a tan crescent still in 1068/1098 and a
sliver in 1134); 4 fail (side-view visor mean ~RGB 71,47,41, was 48,34,29; only the tip reads
orange; front view now orange).

## Decide
Gates pass, 56 ≥ 47, 56 > 52 → KEEP (acceptance 3 and 4 failed, but score > last_kept). New best.
