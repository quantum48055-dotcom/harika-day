# Penalties (ranked by points lost ÷ fix effort): after loop 14 (Evaluator score 64)

G4 visual check passed. Luna is an original design: a quadruped grey cat with a white muzzle and chest patch, green
eyes, pink nose and inner ears, naturalistic proportions, no clothing and no props. That is a common real-cat coat,
and nothing in her silhouette or face resembles an existing cartoon cat. The s06 frames are unchanged apart from
Coco's head and collar. The helmet is on in all 8 keys, Coco stays on the footpath, and the scoops stay at 0.0274 m.
Keep scoop depths ≤ 0.045 m in the dance and evening outfits.

1. Code: README.md does not mention chars/pets.py, Coco, Luna, motion/clips/ or the pet-pose v1 clip format
   (0 hits for "pets", "luna", "coco", "clip"). The rubric asks for a current README (−1, very low). Fix: add the
   pets.py commands (`xvfb-run -a python3 chars/pets.py luna --turnaround | --poses`) and one paragraph on the
   pet-pose clip fields.
2. Character (Luna): in the side view the eye is a green sliver on the head's front contour, the same fault Coco had
   in loop 13 (luna_turnaround x≈806–812, y≈88–97; all pose panels x≈+105–115, y≈92–100). The muzzle white also
   runs to the silhouette edge, so the profile has no readable eye or cheek (−0.5, low). Fix: move the eye dir
   forward and outward on the head ball, as was done for Coco, so the eye sits inside the profile.
3. Character (Luna): the sitting tail reads as a straight stick with an open tube cap. A dark ring shows at the tip
   (luna_poses sit x≈605–615, y≈205–215; tail-wave A x≈1325–1335, B x≈1685–1695). There are stray ink ticks at the
   tail root and the haunch (sit x≈585–592, y≈185–198; shoulder x≈525–535, y≈158–162) (−0.5, low). The tail tip
   also sits 2 mm under the ground (tail_tip z −0.002 in sit and both wave panels). Fix: taper the last tail joint
   radius to near 0 so the Skin end caps close. Lift the tip z to +0.01. Turn crease ink off on the tail and body.
4. Animation (Luna): from the side the two tail-wave panels look nearly the same. The tip moves 12.0 cm in 3D
   (0.236 → 0.117 m on x), but almost all of that is toward the camera, so the tip moves only ≈7 px on screen
   (A tip y≈220, B y≈213). The wave lies flat on the floor, with no lift or curl (−0.5, low). Fix: render the wave
   panels from 3/4 front, or add tail_elev to the sway so the tip lifts and curls (e.g. +15° on tail4–5 at peak).
5. Animation (s06): Harika still has no secondary motion. The ponytail is rigid and the backpack is static in all 8
   keys (yellow pack at the left shoulder, x≈130–137, y≈105–125) (−1.5, medium). Fix: add a damped ponytail spring
   with about 2 frames of lag, and a backpack bounce of 0.5–1 cm on the pedal phase.
6. Look: the skirt side-seam notch cuts into the near tights leg (s06 1134: x142, y143–145, min luma 112; 1164 the
   same). The Z-step at the top of the white remains (1098: x149, y138) (−0.5, low). Fix: 1 Corrective Smooth
   iteration on the skirt, or crease ink off on the skirt side panel edge.
7. Look: Line Art clutter remains: the floating waist dash (school back; home front, 3/4 and back) and vertex blobs
   on the sleeves, cuffs and waistband (worst in the home 3/4) (−1, low–medium). Fix: set the hem cone's top ring to
   no-crease, turn crease off on the outfit shells, and raise the geometry threshold.
8. Character (Coco): the gold tag still does not show in any panel (0 gold px across coco_turnaround). In the side
   view the ear still has a dark inner oval ring, which reads as a donut on the cheek (x≈815–830, y≈75–100)
   (−0.25, low). Fix: move the tag below the collar's front, outside the neck skin. Turn crease ink off on the ear
   flap.
9. Look: the jaw shadow-beard band remains (expressions, all 10 panels, chin; school front and 3/4 turnaround).
   There are floating dark dashes on the shirt (expressions, both shoulders, x≈165 and x≈1025 per row). The white
   shirt outline is faint grey (−0.5, low). Fix: lift the skin shadow floor under the chin, backface-cull the inner
   neck band, and use the standard Line Art colour on the shirt.
10. Character: the U viseme is still a small round dot (expressions, U panel). The sheet has no brow_raise or
    brow_furrow panels, though the keys exist (−0.5, low). Fix: make U a rounded pucker, and add the two brow
    panels.
11. Animation (s06): Coco's trot is planted but skittery. At 3 Hz and duty 0.25 each paw is down 2 frames out of 8.
    The ears are rigid and there is no head counter-bob (all 8 keys, Coco x≈260–330, y≈125–175) (−0.5, medium).
    The new subframe check shows 1.42 cm slide and 1.02 cm z drift between the per-frame keys. That is not rendered
    at 24 fps, but it fails ≤ 1 cm if motion blur or a retime is ever used. Fix: duty 0.35–0.4 (or 2.5 Hz with a
    ≈1.0 m stride), and key every frame in stance. Add a 1–2 frame ear-flop spring and a head counter-rotation.
12. Look (s06): the tights outline is grey, not ink, at shot distance (1098/1134, x152–154, y142–150, luma
    111–134 vs 30–50 elsewhere) (−0.25, low). Fix: scale outline_shell thickness with camera distance.
13. Character: the pale-blue strap stub still shows behind the neck (school 3/4, x≈415–420, y≈165–178). The fringe
    wedge still sits under the rim lip (side view, x≈648–654, y≈124–128) (−0.25, low).
14. Look: small dark tabs remain on the skirt hem bottom edge (school, all four views, the hem's right end). The s06
    wheel spokes are still EXCLUDE from Line Art and read pale on the asphalt (all frames) (−0.25, low).
15. Character (Luna): the legs are long, even tubes with no paw or elbow shaping. From the front they read as two
    stilts (turnaround x≈150–210, y≈150–225), and the white chest patch floats as a blob at the elbow in stretch
    (x≈870–882, y≈180–192) (−0.25, low). Fix: add a wrist/ankle radius dip and a slightly wider paw ball, and pull
    the chest patch up onto the breast.

Not ranked: from the front the hair reads as a cap bob (−1). Luna is not yet in any shot, so the pet beats are still
unseen on screen. The dance and evening outfits and the supporting cast are missing (~−3.5). The other shots are
unrendered (~−16). The temp sound is silent, P5 (−9). Narration n070 is at max_dur. deform_check_m is null for
both pets. foot_slide_cm samples only the first 48 frames (2 s) of the 240-frame trot, and samples_per_stance_min is
taken after dropping the 2 shortest and 2 longest stances; widen it to the whole shot.

Resolved this loop (versus loop 13, the best):
- foot_slide window (old #1): the window is now touch-down to lift-off inclusive. s06_build.json lists frames
  samples_per_stance_min 3 (subframes 9) over 26 stances, slide 0.0 cm on rendered frames, and logs stance z drift.
  Acceptance 5 passed.
- Coco collar and eye (most of old #2): red collar px per panel are 319 / 200 / 251 / 0 (front, 3/4, side, back).
  The side eye now sits inside the profile with a highlight. Acceptance 4 passed. The tag and the ear ring remain
  (#8).
- Luna built: 0.42 m (target 0.42), 26 named bones, 5,760 tris, 0 zero-weight verts (acceptance 2 passed). The pose
  sheet has 0 paw ground error in all 5 panels (self-reported from the IK targets). In sit the rump is 0.094 m vs
  the chest 0.187 m. In stretch the chest is 0.130 m vs the hips 0.169 m. The tail tip moves 12.0 cm between the
  wave panels. Acceptance 3 passed.
- Acceptance 1: luna --poses rebuilt here in a clean copy under xvfb-run: rc 0, no traceback, and the report and
  PNG are byte-identical (deterministic).

Watch (G3): s06 preview 220.1 s, 8 samples, 48,594 tris. Luna adds 5,760 tris when cast. Keep total preview time
under 10 min per loop as more shots are added.
Watch (G4): PUBLIC_CUT must be true before any public upload. Keep the helmet on in every bike frame. Keep Coco on
the footpath. Keep Luna a quadruped with naturalistic cat proportions and no clothing or human gestures, so she
never drifts toward a known cartoon cat. Handle the pets kindly in the bedtime curl-up.
