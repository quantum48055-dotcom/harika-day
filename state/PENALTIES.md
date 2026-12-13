# Penalties (ranked by points lost ÷ fix effort): after loop 12 (Evaluator score 57)

G4 visual check passed. The helmet is on in all 8 s06 keys. The shirt and kurta scoops are 0.0274 m. The longer
skirt (hem 0.335) and the white school tights are age-appropriate, and the design is original. Keep scoop depths
≤ 0.045 m in the dance and evening outfits.

1. Look + Character: the white tights draw no Line Art (OCCLUSION_ONLY). In the turnaround the legs have no outline
   in any view. In the back view they almost vanish: leg RGB 209,228,255 vs background 216,238,250 (school back,
   x≈915–975, y≈300–345). In s06 the near leg's right edge merges into the white shirt and frame, so the leg reads
   as a white blob or trousers rather than a shaped leg (1068/1098, x≈140–165, y≈130–155) (−1, low). Fix: give the
   tights an outline: usage INCLUDE with crease 0° (contour only, no crease ink), or a thin solidify-flip
   outline shell. Lift the toon shadow floor on the white tights so the back view stays clearly brighter than the
   sky. Then re-check acceptance 4 (no stroke inside x140–150, y136–150).
2. Look: there is a sawtooth notch where the skirt panel edge meets the leg's left contour. Ink jogs about 3 px
   into the white (1134: x140–142, y145–148, min luma 52; 1164: same spot, min 64). There is also a Z-step at the
   top of the white where the hem corner cuts in (1068/1098, x≈147–153, y≈135–138) (−0.25, low). Fix: smooth the
   skirt side seam: add a little more hem drop at the side panel, or add 1 Corrective Smooth iteration on the skirt.
3. Code: run_eval G1 still checks only that contact_sheets/<shot>.png exists, not that it is newer than
   <shot>_build.json (eval/run_eval.py gate_g1). It passed this loop by hand: sheet 04:46:05, build 04:41:26
   (risk −1, very low). Fix: compare the mtimes in gate_g1 and fail G1 when the sheet is older.
4. Look: the jaw shadow-beard band remains (expressions, all 10 panels, chin; turnaround front). The floating dark
   dashes remain on the shirt (expressions, both shoulders, x≈165 and x≈1025 per row). The white shirt outline is
   faint grey (school front/back) (−0.5, low). Fix: lift the skin shadow floor under the chin or exclude the jaw from
   the toon ramp. Backface-cull the inner neck band. Use the standard Line Art colour on the shirt.
5. Character: the pale-blue strap stub still shows behind the neck (school 3/4, x≈415–420, y≈165–178). The dark
   fringe wedge still sits under the rim lip (side view, x≈648–654, y≈124–128, near-black 1a100c) (−0.25, low).
   Fix: end the strap at the shell rim, and push the fringe tip behind and under the rim lip.
6. Look: small dark tabs sit on the skirt hem bottom edge (school, all four views, one per view at the hem) (−0.25,
   low). Fix: check whether these are the pinafore strap ends or Line Art chain ends; end the straps at the waistband
   or merge the hem chains.
7. Character: the U viseme is still a small round dot (expressions, U panel). The sheet has no brow_raise or
   brow_furrow panels (−0.5, low). Fix: make U a rounded pucker that is wider than O is tall, and add the two brow
   panels.
8. Look: the s06 wheel spokes are still excluded from Line Art and read pale on the asphalt (all frames, both
   wheels) (−0.25, low). Fix: set the spokes to INCLUDE at a thinner radius, or darken the spoke material.
9. Look: Line Art clutter remains: the floating waist dash (home front, 3/4 and back; school back) and vertex blobs
   on the sleeves, cuffs and waistband (worst in the home 3/4) (−1, low–medium). Fix: set the hem cone's top ring
   to no-crease, turn crease off on the outfit shells, and raise the geometry threshold.
10. Character + Look: s06 still uses the grey proxy Coco (all 8 keys, footpath). Coco's contrast on the cream wall
    is below 2 (−1.5 to −3, medium). Fix: build a factory Coco (silhouette, face, collar, tail) and give it fur
    that contrasts with the wall.
11. Animation (s06): the sync is exact (hands 0.12 cm, crank 0.0°, feet 0.0 cm). There is still no secondary motion:
    the ponytail is rigid, the backpack is static in all 8 keys, and Coco has no trot (−2, medium). Fix: add a
    damped ponytail spring with about 2 frames of lag and a backpack bounce of 0.5–1 cm on the pedal phase. Build a
    planted-foot trot for Coco and log foot_slide_cm ≤ 1.

Not ranked: from the front the hair reads as a cap bob (−1). The dance and evening outfits, Luna and the supporting
cast are missing (~−4). The other shots are unrendered (~−16). The temp sound is silent, P5 (−9). Narration n070 is
at max_dur.

Resolved this loop (versus loop 9, the best):
- Knee skin under the hem: 0 skin px in x135–157, y129–150 in all 8 keys (loop 11 had 5). Acceptance 3 passed.
- Strokes inside the sock or leg: none at x143–150, y137–150 in 1098/1134/1164 (loop 11 had "7"/dash strokes).
  Acceptance 4 passed. See #2 for the contour notch at x140–142.
- Side-view brim: the band under the brim reads orange, mean RGB 137,69,53 (R/B 2.57) over x640–658, y120–126.
  Acceptance 2 passed.
- Blink: the lash line now curves (droops at the ends), with no stipple. Acceptance 5 passed.

Watch (G3): s06 preview 277.9 s (up from 218 s at loop 9), 8 samples, 41,541 tris. Keep total preview time under
10 min per loop as more shots are added.
Watch (G4): PUBLIC_CUT must be true before any public upload. Keep the helmet on in every bike frame of every new bike
shot. Keep crossing behaviour safe when s05 and s07 are built.
