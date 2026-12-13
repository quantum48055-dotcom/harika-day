# Loop 8 — P1 Characters: age-appropriate neckline, readable helmet, real Harika in s06

## Teacher
Read: STATE.json (loop 8, last_kept 46 @ d9e5851), loops.csv (7 rows, all KEEP), PENALTIES.md
(G4 watch first: home kurta V-neck too deep for an 8-year-old; then sawtooth V-neck −1.5 low,
helmet front reads as hair + invisible strap −1.5 low, s06 proxy rider −2 medium). No failed gate,
no reverts. Look stays the user-approved warm toon.

Objective (in this order, halve by dropping (c) if time runs short):
(a) G4 kid-safety: every neckline (home kurta and school shirt) becomes a shallow, smooth scoop
    with a clean edge, cut by an implicit ellipsoid (edges split exactly on the surface, so no
    teeth), front no deeper than ~4 cm below the neck base;
(b) helmet reads as a helmet: front edge down over the fringe top (31°, above the brow, below the
    fringe 36°), visor in a darker shell orange, chin strap in a contrasting light colour, 1.5×
    thicker, ear to under the chin;
(c) shot s06: factory Harika (school uniform + helmet) on the bike in a riding pose; feet on
    pedals that turn at crank = wheel ÷ 2.0 (analytic 2-bone leg IK), hands on the grips; log
    bike_sync_err_deg and foot_to_pedal_cm.
Student budget ≤ 25 min.

Acceptance checks
1. Factory home turnaround, school+helmet turnaround and s06 preview run headless, no traceback.
2. outfit report: neckline_depth_m ≤ 0.045 for every neckline (home + school); front view shows a
   smooth scoop well above the armpit line on both outfits (Evaluator visual, G4 coverage).
3. School+helmet turnaround front: helmet edge covers the fringe top, eyes and brows clear, a
   light chin strap visible from ear to chin.
4. s06 contact sheet: factory Harika in uniform + helmet seated on the bike, hands at the bar,
   feet at the pedals; build report foot_to_pedal_cm ≤ 2 and bike_sync_err_deg ≤ 1.
5. Gates pass and score ≥ last_kept − 5 (= 41); target > 46.

## Student
- chars/outfits.py: `apply_scoop_neckline` — the neckline is an ellipsoid around the neck base;
  every edge crossing it is split exactly on the surface (16-step bisection) and faces are split
  between the new points, so the edge is a smooth curve with no teeth. Report
  `outfit.necklines.<piece>` (edge z min/max, depth_m). harika.json: home kurta and school shirt
  use it (centre z 0.955, radii 0.09/0.085/0.075) → depth 0.0274 m, a shallow crew-scoop.
- Helmet: front edge 31° → 29° (over the fringe top at 36°, 2° above the brow top 27°), visor
  rebuilt as a true half-ellipse (the old full circle folded onto itself shaded near-black) in
  new `helmet_visor` orange, visor shorter (0.16 R) and tilted up 8°; strap light grey
  (#E9E6DF), 1.5× thicker.
- chars/rider.py (new): factory Harika (school + helmet + backpack on the chest bone) parented
  to the bike, pelvis on the saddle, 14° chest lean with the head kept upright, arms and legs by
  analytic two-bone IK; crank empty + arms + pedals keyed at crank = wheel ÷ 2.0 every 2 frames.
  chars/proxies.py `bike(seat, bar, crank_len)` fitted to her (seat −0.13/0.585, bar 0.25/0.82).
  shots/build_shot.py uses it when layout has `"rider": "factory"` (s06). s06 build:
  foot_to_pedal_cm 0.0, hand_to_grip_cm 2.39, bike_sync_err_deg 0.0, 42.6 k tris.
- eval: G4 `neckline_coverage()` (every neckline must be the scoop cut, depth ≤ 0.045 m) and
  `score_animation_auto()` (rider sync + feet on pedals, ≤ 3 points); metrics bike_sync_err_deg.
  Auto score 32 → 35, gates pass.
- s06 preview rendered twice (second after the visor fix): 256.7 s; factory runs ~18–35 s;
  animatic refreshed (s06 rendered).

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1–G4 pass; G4 visual: home kurta and school shirt shallow scoop, rider covered, helmet on in all
8 frames. Story 12, Character 15, Animation 6, Look 9, Sound 1, Code 9 → **52**. Acceptance 1–5
pass (3 minor: visor still near-black in side view; 4 notes: hands 2.4 cm off the grips, knee
clips through the stiff skirt in 1068/1098/1134/1266).

## Decide
Gates pass, 52 ≥ 41, acceptance passes, 52 > 46 → KEEP. New best.
