# Loop 6 — P1 Characters: Harika's hair + home outfit + face fixes

## Teacher
Read: STATE.json (loop 6, last_kept 41 @ 29c3665), loops.csv (5 rows, all KEEP), PENALTIES.md
(top: shadow terminator over the right eye −1 low; visemes subtle −1 low; eye highlight past the
head in side view −0.5 low; no hair/outfits ~−10 medium–high). No failed gate, no reverts. Loop 5
hint: hair + home outfit (outfits.py) plus the cheap face fixes. Look stays the user-approved warm
toon.

Objective: chars/outfits.py with (a) Harika's hair: cap on the head with a fringe above the
brows, sides, longer back, low ponytail with a bobble, all on the head bone; (b) the home outfit
from style.json (lilac kurta with sleeves + flared hem + cream trim, deeper-lilac leggings,
bare feet indoors), deforming with the rig; (c) face fixes: near-frontal studio key, exaggerated
visemes, eye highlight kept inside the head. Student budget ≤ 25 min.

Acceptance checks
1. `xvfb-run -a python3 chars/factory.py harika --turnaround --expressions` runs headless with no
   traceback; report has `hair` (objects on head bone, fringe_el > brow_top_el) and `outfit`
   (home, every piece has an Armature modifier on the rig, colours == style.json outfits.home).
2. Turnaround shows hair (fringe, sides, back, ponytail) and the outfit in all 4 views; no skin
   gap between kurta and leggings; no stair-step hems.
3. Expression sheet: no shadow terminator across the eyes; visemes A/I/U/E/O each change the
   mouth (mean pixel change vs neutral > 0.04 each).
4. Side view: eye highlight stays inside the head silhouette.
5. Gates pass and score ≥ last_kept − 5 (= 36); target > 41.

## Student
- chars/outfits.py (new): `build_hair` — parametric hair cap (pole + rings per azimuth column down
  to a hairline curve: 7-clump scalloped fringe at 36°, sideburns, sides to −24°, back to −50°;
  volume on top/back; Solidify) + low ponytail as a Skin chain + marigold bobble; all on the head
  bone. First try deleted sphere vertices and gave stair-step hairlines; the parametric grid fixed it.
- `build_outfit` — shells copied from the weighted body (groups come along → Armature modifier),
  bone filter + plane cuts for clean neck/waist/sleeve hems (first try without cuts: jagged
  edges and a skin gap at the waist), flared hem cone weighted to the pelvis with a cream trim
  band (first try measured the hem width with the hands included → lampshade; now torso/hip bones
  only).
- harika.json: `hair`, `outfits.home`, `default_outfit`; visemes exaggerated (I wide/thin-open,
  U pucker, O round, E mid-open); eye protrude 0.42→0.32, highlight_dist 0.97→0.9.
- style.json: render.studio_key_angle_deg [22, 15] (studio sheets only); home leggings #9D8BC4.
- factory.py: hair + outfit wired into build_character, `--outfit` flag; eval: hair_outfit()
  check (+1 character point, cap 6). No shot touched (s06 keeps its proxy rider until the helmet
  + riding pose loop). Factory run ~55 s. Automated score 31, gates pass.

## Evaluator (separate subagent, artifacts + rubric only)
Gates G1–G4 pass. Story 12, Character 10 (+3: hair, outfit, clearer visemes), Animation 4, Look 8
(eye terminator and highlight fixed; new deductions for a stair-stepped neckline, dashed Line Art
on outfit edges, domed blink lids, jaw shadow band), Sound 1, Code 9 → **44**. Acceptance 1, 3,
4, 5 pass; 2 fails (stair-stepped neckline and waist seam, hands clip the kurta in 3/4 and side).

## Decide
Gates pass, 44 ≥ 36 and 44 > 41 → KEEP (acceptance 2 failed, but score > last_kept). New best.

## Next (loop 7)
Cheap polish from PENALTIES.md first (neckline/waist plane cuts + overlap, hands off the kurta,
outfit Line Art), then the helmet fitted to the factory head + school uniform so s06 can swap the
proxy rider for the factory Harika.
