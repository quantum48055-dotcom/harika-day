# Penalties (ranked by points lost ÷ fix effort): after loop 11 (Evaluator score 56, REVERTED)

G4 visual check passed: helmet on in all 8 s06 keys; shirt scoop 0.0274 m; longer skirt (hem 0.335) and
over-the-knee white socks are age-appropriate; design original. Keep scoop depths ≤ 0.045 m in later outfits.

1. Look: dark strokes inside the near white sock (acceptance 4 failed). 1098 grey dash x142–144 y146–147;
   1134 and 1164 "7" stroke x145–146 y138–142; 1200/1230 faint "1" line. Crease override 0 deg and
   NO_INTERSECTION did not remove them: likely contour lines where the sock folds over the bent knee (−1, low).
   Fix: Corrective Smooth after the Armature on the sock shell, or 2 edge loops at the knee with knee/hip
   weights blended over ~4 cm; if a stroke survives, sock OCCLUSION_ONLY with the outline drawn from the leg.
2. Look: sock-top sliver still 5 px strict (11.6% of 43; limit 4), tan patch between hem and sock top at
   x≈148–153 y≈135–138 in 1068/1098, also 1200/1230. With the hip bones added the 0.40 cut now works, but on
   the bike the thigh_blend hem rides above 0.40 (−0.5, low). Fix: sock top 0.46–0.48 (still hidden under the
   0.335–0.66 skirt when standing) or lower thigh_blend max on the near leg. Target ≤ 4 px in x135–157 y129–150.
3. Code: run_eval does not fail G1 when contact_sheets/<shot>.png is older than <shot>_build.json; chars/README
   lacks the per-piece line_art_crease_deg / line_art_usage overrides (risk −1, very low).
4. Look: jaw shadow-beard band (expressions, turnaround front); lavender inner-lining sliver at the neckline
   shoulders (expressions neutral/A/E); faint grey shirt outline (school front/back) (−0.5, low).
5. Character: pale-blue strap stub behind the neck (school 3/4 x≈415–420 y≈165–178); small dark fringe wedge
   under the rim lip (side view x≈644–650 y≈123–127) (−0.25, low). Fix: end the strap at the rim; push the
   fringe tip behind the rim lip.
6. Character: U viseme is a dot; no brow_raise/brow_furrow panels on the sheet (−0.5, low).
7. Look: s06 wheel spokes excluded from Line Art, pale on asphalt (−0.25, low).
8. Look: Line Art clutter on outfits (floating waist dash; vertex blobs on sleeves/cuffs/waistband, worst home
   3/4) (−1, low–medium).
9. Character: s06 still uses grey proxy Coco; contrast on cream wall < 2 (−1.5 to −3, medium). Build factory Coco.
10. Animation (s06): sync exact (hands 0.12 cm, crank 0.0 deg, feet 0.0 cm) but no secondary motion: rigid
    ponytail, static backpack, Coco has no trot (−2, medium).

Not ranked: hair reads as a cap bob from the front (−1); dance/evening outfits, Luna, supporting cast (~−4);
other shots unrendered (~−16); temp sound silent, P5 (−9).

Resolved in this (reverted) loop's diff: helmet rim lip (brim band 104,56,45; R > 2×B), curved lash line, knee
skin down 85–95% from loop 9, fresh contact sheet + log, _turn_* temps deleted, preview 209.7 s.
