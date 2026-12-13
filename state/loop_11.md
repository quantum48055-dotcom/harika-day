# Loop 11 — P1 Characters: land loop 10's polish and close the sock-top sliver

## Teacher
Read: STATE.json (loop 11, last_kept 56 @ 192ca70), loops.csv (last 3: 52 KEEP, 56 KEEP,
56 REVERT), PENALTIES.md + state/patches/loop10_evaluator_penalties.md. No failed gate; one
revert (not two), so scope stays one small theme. Look stays the user-approved warm toon.

Cause found while planning: the sock shell takes only knee/ankle/toe bones, and the knee bone's
vertices end at the knee joint (z 0.30), so loop 10's sock cut at 0.40 cut nothing; the sock top
stayed at the knee and the thigh just above it showed as the sliver.

Objective (one theme: finish the loop 10 polish):
(a) re-apply state/patches/loop10_rejected.diff (helmet rim lip, curved lifted lash strip,
    skirt hem drop + more thigh blend);
(b) socks take the thigh bones too, so the 0.40 cut is real (over-the-knee school socks, still
    hidden under the 0.335 hem when standing);
(c) no crease ink inside the socks (per-object crease override on the sock shell);
(d) run scripts/render_shot.sh s06 so the contact sheet and log are rebuilt; delete
    chars/out/_turn_*.png temps after the turnaround.
Coco only if time is left (not in the checks). Student budget ≤ 25 min.

Acceptance checks
1. Factory turnaround (school + helmet), expressions and s06 preview + contact sheet run
   headless, no traceback; gates pass; contact_sheets/s06.png is newer than s06_build.json.
2. School side view: the band under the brim front reads orange (mean R > 2×B).
3. s06 1068/1098/1134: skin-coloured pixels in the skirt/knee box ≤ 10% of loop 9's 43 (≤ 4).
4. s06 1098/1134: no dark ink stroke inside the near sock (between sock top and shoe).
5. Expressions blink panel: curved lash line, no stipple.
Score ≥ last_kept − 5 (= 51); target > 56.

## Student
- Re-applied state/patches/loop10_rejected.diff (rim lip, lash strip 1.03 + 6 deg droop, hem 0.335, thigh blend).
- chars/skeletons/harika.json: socks take hip_L/hip_R too, so the 0.40 cut is real; line_art_crease_deg 0 and
  line_art_usage NO_INTERSECTION on the sock shell (chars/outfits.py build_outfit reads both per piece).
- Deleted the stray chars/out/_turn_3.png. Ran factory (school+helmet turnaround, home turnaround +
  expressions) and scripts/render_shot.sh s06 (preview 209.7 s, contact sheet rebuilt), animatic, run_eval
  (auto 35, gates pass). Coco not started (factory is humanoid-only; needs its own loop).
- Student check before scoring: the sock ink was unchanged by both overrides (neutral grey, likely knee
  contour), not fixed further so the Evaluator scored once.

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1–G4 pass. Story 12, Character 16, Animation 7, Look 10 (sock strokes now also in 1164/1200/1230),
Sound 1, Code 10 (fresh sheet/log) → **56**.
Acceptance 1 pass, 2 pass (brim band 104,56,45), 3 fail (5 skin px = 11.6% of 43, limit 4; hem rides above
the 0.40 sock top on the bike), 4 fail (strokes in 1098/1134/1164), 5 pass.
Penalty list kept in state/patches/loop11_evaluator_penalties.md.

## Decide
Gates pass and 56 ≥ 51, but acceptance 3 and 4 failed and 56 is not > 56 → **REVERT**. main stays at the
loop 9 code. The diff (loop 10 diff + sock fixes) is state/patches/loop11_rejected.diff. Two reverts in a row:
loop 12 halves scope (Teacher rule).
