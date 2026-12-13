# Loop 10 — P1 Characters: finish loop 9's polish (side visor, knee patch, lash line)

## Teacher
Read: STATE.json (loop 10, last_kept 56 @ 192ca70), loops.csv (last 3: 46, 52, 56, all KEEP),
PENALTIES.md (top by points ÷ effort: #1 side-view visor near-black + nape strap stub −0.5 low,
#2 knee crescent through the skirt front −0.5 low–med, #3 lash line flat/stippled −0.75 low).
No failed gate, no reverts. Look stays the user-approved warm toon.

Scope halved per the hint: the three fixes first; Coco only if time is left (not counted in the
acceptance checks).

Objective (one theme: close out loop 9's polish items):
(a) helmet profile: a rim lip closes the gap between the shell edge and the head/hair, so the
    dark helmet interior and hair no longer show under the brim in side view; rim in the lifted
    visor orange, occlusion-only ink; strap ends tucked inside the shell radius;
(b) s06 rider: no skin inside the skirt silhouette at the knee (2–3 cm hem drop on the front
    panel and/or more thigh weight on the front hem ring);
(c) lash strip: curved slightly downward and lifted ~0.5 mm off the lid (no z-fight stipple).
Student budget ≤ 25 min.

Acceptance checks
1. Factory turnaround (school + helmet), expressions and s06 preview run headless, no traceback;
   gates pass.
2. School side view: the brim region reads orange: mean RGB over the dark band under the brim
   front has R > 2×B (was ~71,47,41).
3. s06 contact sheet: no tan skin crescent on the skirt front in 1068/1098/1134 (skin-coloured
   pixels inside the skirt box ≤ 10% of loop 9's count).
4. Expressions blink panel: lash line is a curved dark line with no stipple dots.
Score ≥ last_kept − 5 (= 51); target > 56.

## Student
- chars/outfits.py: helmet `rim` lip (skeleton `helmet.rim`) from the shell's outer bottom edge
  in to the head (inner 0.03 R front, 0.12 R sides, 0.15 R back), lifted visor orange,
  occlusion-only ink.
- chars/faces.py: lash strip `lid_edge_offset` 1.03 (was 1.006) and `lid_edge_droop_deg` 6.
- School outfit: skirt hem z_bot 0.36 → 0.335, thigh_blend max 0.95 / front_gain 1.8; socks cut
  0.33 → 0.40 (hidden under the skirt when standing).
- Factory sheets ran clean; s06 preview 293.9 s (40 frames); animatic refreshed. Auto score 35.
- Miss: render/contact_sheet.py was not re-run, so the s06 contact sheet and s06.log in
  previews/latest were loop 9's.

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1–G4 pass. Story 12, Character 16, Animation 7, Look 11 (+1: side helmet orange, knee crescent
gone, lash stipple gone; −0.25 new stray ink in the sock at 1098/1134), Sound 1, Code 9 (−1:
stale contact sheet, stray chars/out/_turn_3.png) → **56**.
Acceptance 1 pass (caveat), 2 pass (box mean 67,41,35 → 105,57,47), 3 fail by a hair (5 skin px
vs 43 = 11.6%, limit 10%; a 2–3 px sliver at the sock top in 1068/1098), 4 pass.
Its penalty list is kept in state/patches/loop10_evaluator_penalties.md.

## Decide
Gates pass and 56 ≥ 51, but acceptance 3 failed and 56 is not > 56 → **REVERT** per the spec.
main stays at the loop 9 code. The loop's diff is saved as state/patches/loop10_rejected.diff
so loop 11 can re-apply it (`git apply`), run render/contact_sheet.py after the preview, and
close the sock-top sliver.
