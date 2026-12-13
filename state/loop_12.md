# Loop 12 — P1 Characters: land the loop 10/11 polish; close the sock sliver for good (halved scope)

## Teacher
Read: STATE.json (loop 12, last_kept 56 @ 192ca70), loops.csv (last 3: 56 KEEP, 56 REVERT, 56 REVERT),
PENALTIES.md + state/patches/loop11_evaluator_penalties.md. No failed gate. Loops 10 and 11 both reverted on the
same failure (sock-top skin sliver; loop 11 also knee strokes in the sock), so the scope is halved and the
failure gets a structural fix rather than a third tweak of the sock height. Look stays the user-approved warm toon.

Objective (one theme):
(a) re-apply state/patches/loop11_rejected.diff (orange helmet rim lip, curved lifted lash line, hem drop, thigh
    blend, sock crease/intersection overrides);
(b) school socks become opaque white tights (pelvis + leg bones, top cut 0.60, under the 0.66 skirt top), so no
    gap can open between hem and sock however far the hem rides up on the bike;
(c) the body under the tights is masked (z < 0.56), so the bent knee cannot show skin or its own contour through;
    Corrective Smooth after the Armature on the tights relaxes the knee crumple that drew fold contours;
(d) rebuild the s06 preview + contact sheet, the school+helmet turnaround and the expression sheet.
If (b)/(c) do not clear the strokes within ~10 min: log to BLOCKERS.md and PENALTIES.md, keep (a)+(b).
Coco is next loop. Student budget ≤ 25 min.

Acceptance checks
1. Factory turnaround (school + helmet), expressions, s06 preview + contact sheet run headless, no traceback;
   gates pass; contact_sheets/s06.png newer than s06_build.json.
2. School side view: the band under the brim front reads orange (mean R > 2×B).
3. s06 1068/1098/1134/1164: skin-coloured pixels in the skirt/knee box (x135-157, y129-150) ≤ 4.
4. s06 1098/1134/1164: no dark ink stroke inside the near tights leg (x140-150, y136-150).
5. Expressions blink panel: curved lash line, no stipple.
Score ≥ last_kept − 5 (= 51); target > 56.

## Student
- Re-applied state/patches/loop11_rejected.diff cleanly (rim lip, lash strip, hem 0.335, thigh blend, sock overrides).
- School socks -> white tights: pelvis + leg bones, top cut 0.60 (under the 0.66 skirt top).
- chars/outfits.py: `hide_body_under` (Mask modifier on the body below z 0.56 for the tights' bones, 823 verts),
  applied after all pieces; helper groups starting with `_` skipped in the dominant-bone test (first try dropped the
  shoes); `corrective_smooth` on the tights after the Armature.
- Tights + mask + smoothing removed all skin (0 px) but short knee contours still drew inside the near leg
  (1068–1164), so within the 10-minute limit the tights went OCCLUSION_ONLY (one-frame test, then full re-render).
- Rebuilt: school+helmet turnaround, home turnaround + expressions, s06 preview (277.9 s) + contact sheet, animatic,
  run_eval (auto 35, gates pass). chars/README documents the per-piece Line Art overrides, corrective_smooth and
  hide_body_under. Coco not started (next loop).

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1–G4 pass. Story 12, Character 16, Animation 7, Look 11, Sound 1, Code 10 → **57**.
Acceptance 1 pass, 2 pass (brim band 137,69,53, R/B 2.57), 3 pass (0 skin px in 1068/1098/1134/1164),
4 pass (no stroke inside the leg; edge ink dips ~3 px at the skirt corner in 1134/1164), 5 pass.
New: tights have no outline, read blobby in s06 and nearly vanish against the sky in the back turnaround.
Top penalty: contour-only outline for the tights + lift their toon shadow floor (−1, low).

## Decide
Gates pass, 57 ≥ 51, acceptance passes and 57 > 56 → **KEEP**. Best refreshed to loop 12.
