# Penalties (ranked by points lost ÷ fix effort): after loop 13 (Evaluator score 63)

G4 visual check passed. The helmet is on in all 8 s06 keys. The shirt and kurta scoops are 0.0274 m. The longer
skirt and the white school tights are age-appropriate. Coco is an original design (a brown floppy-eared dog with a
cream muzzle, white chest patch and red collar), stays on the footpath in all 8 keys, and never enters the road.
Keep scoop depths ≤ 0.045 m in the dance and evening outfits.

1. Code: the foot_slide_cm metric is empty at this gait. At 24 fps, 3 Hz and duty 0.25 a stance lasts 2 frames.
   The window (10–90 % of stance, chars/pets.py foot_slide_cm) therefore sees one frame per stance and reports
   0.0 by construction. An independent per-frame check this loop found 0 drift over the whole stance (paw world-y
   identical at phases 0, 0.125 and 0.25 for all four legs), so this is risk only (risk −1, very low). Fix: sample
   the stance from touch-down to lift-off inclusive (0 ≤ ph ≤ duty), or use subframes (scene.frame_set(f,
   subframe=…)). Require at least 2 samples per stance, and also log the paw height above the ground at contact.
2. Character: in coco_turnaround.png the collar and tag do not show in any panel (0 red px, 0 gold px across the
   1440×300 strip). The torus is buried inside the neck at rest pose (in s06 the trot crouch exposes it). In the side
   view the eye is only a 2 px dot on the head's front edge (x≈795–800, y≈75–80), and the ear reads as a ringed donut
   on the cheek (x≈815–830, y≈75–100) (−0.75, low). Fix: raise the collar major radius or move it toward the head
   (lerp 0.3 → 0.45) so the torus clears the neck skin at rest. Move the eye dir forward and outward so it sits
   inside the profile silhouette. Hang the ear as a flat flap with crease ink off so no inner ring draws.
3. Look: the skirt side-seam notch now cuts into the near tights leg. There is a 3 px dark tick 2 px inside the
   leg's left contour (1134: x142, y143–145, min luma 112; 1164: same spot, min 122), with white on both sides. The
   Z-step at the top of the white also remains (1098: x149, y138, luma 146). This fails acceptance 2 under its strict
   region x140–150 (−0.5, low). Fix: add 1 Corrective Smooth iteration on the skirt, or a little more hem drop at the
   side panel. Alternatively turn crease ink off on the skirt side panel edge so only the silhouette inks there.
4. Animation (s06): Harika still has no secondary motion. The ponytail is rigid and the backpack is static in all 8
   keys (identical yellow pack at the left shoulder, x≈130–137, y≈105–125) (−1.5, medium). Fix: add a damped
   ponytail spring with about 2 frames of lag, and a backpack bounce of 0.5–1 cm on the pedal phase.
5. Look: Line Art clutter remains: the floating waist dash (school back, centre of bib at the waist; home front,
   3/4 and back) and vertex blobs on the sleeves, cuffs and waistband (worst in the home 3/4) (−1, low–medium).
   Fix: set the hem cone's top ring to no-crease, turn crease off on the outfit shells, and raise the geometry
   threshold.
6. Look: the jaw shadow-beard band remains (expressions, all 10 panels, chin; school front and 3/4 turnaround).
   The floating dark dashes remain on the shirt (expressions, both shoulders, x≈165 and x≈1025 per row). The white
   shirt outline is faint grey (school front/back) (−0.5, low). Fix: lift the skin shadow floor under the chin or
   exclude the jaw from the toon ramp. Backface-cull the inner neck band. Use the standard Line Art colour on the
   shirt.
7. Character: the U viseme is still a small round dot (expressions, U panel). The sheet has no brow_raise or
   brow_furrow panels, though the keys exist (−0.5, low). Fix: make U a rounded pucker that is wider than O is
   tall, and add the two brow panels.
8. Look (s06): the new tights outline is grey, not ink, at shot distance. The near/far leg contour reaches only
   luma 111–134 (1098/1134, x152–154, y142–150), against 30–50 for the rest of the character ink. The 0.014 m hull
   is sub-pixel at 480×270 (−0.25, low). Fix: scale outline_shell thickness with camera distance, matching
   toon.line_radius (≈0.02 m in s06), or give the shot its own thickness.
9. Character: the pale-blue strap stub still shows behind the neck (school 3/4, x≈415–420, y≈165–178). The dark
   fringe wedge still sits under the rim lip (side view, x≈648–654, y≈124–128) (−0.25, low). Fix: end the strap at
   the shell rim, and push the fringe tip behind and under the rim lip.
10. Look: small dark tabs still sit on the skirt hem bottom edge (school, all four views, one per view at the
    hem's right end) (−0.25, low). Fix: check whether these are the pinafore strap ends or Line Art chain ends.
    End the straps at the waistband or merge the hem chains.
11. Look: the s06 wheel spokes are still excluded from Line Art and read pale on the asphalt (all frames, both
    wheels) (−0.25, low). Fix: set the spokes to INCLUDE at a thinner radius, or darken the spoke material.
12. Animation (s06): Coco's trot is planted but skittery. At 3 Hz and duty 0.25 each paw is down 2 frames out of 8,
    with a 5 cm lift. The ears are rigid on the head bone, and there is no head counter-bob (all 8 keys, Coco
    x≈260–330, y≈125–175) (−0.5, medium). Fix: use duty 0.35–0.4 (or 2.5 Hz with a ≈1.0 m world stride). Add a
    1–2 frame ear-flop spring and a small head counter-rotation against the body bob.

Not ranked: from the front the hair reads as a cap bob (−1). The dance and evening outfits, Luna and the supporting
cast are missing (~−4). The other shots are unrendered (~−16). The temp sound is silent, P5 (−9). Narration n070 is
at max_dur. Coco's factory deform check is not run (deform_check_m null).

Resolved this loop (versus loop 12, the best):
- Tights outline (old #1): the inverted-hull outline gives the tights a contour in all four turnaround views
  (ink luma 50–60 at the leg edges). In s06 the near leg is now separated from the far leg and the shirt (see #8
  for the weak value).
- School back view: tights mean luma 241.9 vs sky 232.8 (+9.1, x918–972, y305–340). Acceptance 3 passed.
- G1 mtime (old #3): gate_g1 now fails when contact_sheets/<shot>.png is older than <shot>_build.json. This loop:
  sheet 05:03:07, build 04:59:29.
- Grey proxy Coco (old #10): a factory Coco (head, ears, eyes with highlights, muzzle, nose, chest patch, red
  collar and tag, 3-bone tail) is on screen in all 8 keys. Mean fur vs cream wall WCAG contrast is 3.9–4.5
  (bright-fur p90 3.2–3.6). Acceptance 4 passed.
- Coco trot (part of old #11): flying trot with a wagging tail. Build foot_slide_cm 0.0, independently verified
  per frame at 0 drift over the whole stance (see #1). Acceptance 5 passed.

Watch (G3): s06 preview 217.4 s (down from 277.9 s), 8 samples, 48,594 tris (up from 41,541; Coco is 5,296).
Keep total preview time under 10 min per loop as more shots are added.
Watch (G4): PUBLIC_CUT must be true before any public upload. Keep the helmet on in every bike frame of every new bike
shot. Keep crossing behaviour safe when s05 and s07 are built, and keep Coco on the footpath, never running into
the road beside the bike.
