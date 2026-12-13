# Penalties (ranked by points lost ÷ fix effort): after loop 15 (Evaluator score 65)

G4 visual check passed for the new cast. The teacher, crossing guard and four classmates come out of Harika's
factory: chunky toon proportions, round heads, dot eyes with a highlight, smiles and cheek blush. They are kind,
age-appropriate and original, and no costume, hairstyle or face resembles an existing cartoon character. Outfits
are modest: a terracotta blouse with a long teal drape to the ankle; a long-sleeved shirt, trousers and hi-vis vest;
white tees with a pinafore + tights or navy trousers. Neckline depths run 0.0097–0.0283 m. The only text anywhere
is STOP on the round-cornered octagon (cast_lineup front x≈1150–1245, y≈55–150). The sign's back is a blank
octagon, and there are no logos. Skin tones and hair colours vary across the cast. s06 is unchanged versus best (a
7×7 px difference at contact sheet x1619–1626, y195–202, max 29 levels). The helmet is on in all 8 keys and Coco
stays on the footpath.

1. Code: run_eval.py misreads the cast reports. metrics.json now has 4 "None:" character rows (cast_report.json
   and other non-character reports parsed as characters). Every classmate face is flagged "missing [brows, eyeball,
   iris, lids, mouth, pupil]" because the parts are named "1_brows" etc. guard, classmate_2 and classmate_4 report
   "colours match style False" because the cast colours live in cast.py, not story/style.json. shots.json casts
   "crossing_guard" and "classmates" (s08–s19, 10 shots), but the skeletons are guard and classmate_1..4, and no
   alias map exists yet, so P3 build_shot will miss them (−1, low). Fix: skip reports without "height_m", strip the
   "<n>_" prefix before the face-part check, move the teacher/guard/school_trousers colours into style.json
   outfits, and add a cast alias map (crossing_guard→guard, classmates→classmate_1..4) used by build_shot.
2. Character: the lineup's front and 3/4 rows are not separated (acceptance 4 failed). A column scan gives 2
   connected blobs in the front row (x41–814, 816–1407) and 1 in the 3/4 row (x159–1284). Hands touch at
   classmate_1/classmate_2 (x≈425–440, y≈330–340) and classmate_2/Harika (x≈620–630, y≈335). classmate_4's hand
   meets the guard's pole (x≈1190–1200, y≈340). The back row shows the same chain (y≈1880–1900) (−0.5, very low).
   Fix: raise x spacing from 0.78 m to ≈1.0 m (adults 1.2 m), or drop the arms 25° to an A-pose for sheets, and
   move the sign to the guard's outer hand.
3. Look/Character: the jaw shadow-beard band (old #9) is now on all seven faces. Lineup front: teacher x≈115–180,
   y≈130–155; classmate_1 x≈300–375, y≈200–225; guard x≈1265–1320, y≈130–160. On the adults it reads as stubble
   (−0.75, low). Fix: lift the skin shadow floor under the chin (shadow_lift on skin_*), and backface-cull the inner
   neck band, once in toon.py so it covers every cast skin.
4. Character (guard): in the side view the sign plate and pole pass through the guard's own head and body. The
   plate edge cuts the face (lineup x≈1302–1312, y≈1092–1182), and the pole runs through the shoulder and arm
   (x≈1303–1307, y≈1185–1490) (−0.5, low). Fix: offset the sign 0.12–0.15 m outward from the hand along the hand
   bone's local X and 0.05 m forward, parented to hand_L, so it clears the head in every view.
5. Look: Line Art clutter, old #7 now also on the new outfits. The pinafore bib top edge is notched, with a stray
   "v" tick (classmate_1 x≈300–365, y≈270–340; classmate_3 x≈875–925, y≈275–325). There are trouser waist dashes
   (classmate_2 x≈490–565, y≈325). The vest top edges are jagged in the side view (x≈1262–1270, y≈1225–1240). Red
   ink ticks sit at the teacher's drape top corners in the side view (x≈123 and 165, y≈1315). Harika's floating
   waist dash and sleeve/cuff blobs remain (−1, low–medium). Fix: no-crease on outfit shell top rings and the bib
   edge, crease off on outfit shells, raise the geometry threshold, and close the vest's top edge loop.
6. Animation (s06): Harika still has no secondary motion. The ponytail is rigid and the backpack is static in all 8
   keys (yellow pack at the left shoulder, x≈130–137, y≈105–125) (−1.5, medium). Fix: add a damped ponytail spring
   with about 2 frames of lag, and a backpack bounce of 0.5–1 cm on the pedal phase.
7. Character (teacher): the "practice sari" reads as a T-shirt over a straight tube skirt. There is no pallu or
   drape over the shoulder and no pleats; the hem trim is the only sari cue (front x≈85–195, y≈265–455; side view
   it is a flat slab, x≈105–185, y≈1310–1510). From the front the hair reads as a short cap; the low bun shows only
   in side and back (side x≈100–115, y≈1180) (−0.75, medium). Fix: add a pallu piece from the left shoulder to the
   right hip with teacher_border trim, 3–4 front pleat folds below the waist, and widen the bun so it peeks past the
   head outline in the 3/4 view.
8. Character (classmates): the faces are clones of Harika's (same eye size and spacing, nose and mouth). Only skin,
   hair and height vary. classmate_2 and classmate_4 are near-identical short-hair kids in white tee + navy trousers
   (front x≈470–575 vs x≈1020–1100) (−0.5, low–medium). Fix: seed eye spacing and face width ±5%, plus brow shape.
   Add one more hair style (curls or side part) and one accessory (hair clip, round glasses or a sweater vest) per
   seed.
9. Character (Luna): in the side view the eye is a green sliver on the head's front contour (luna_turnaround
   x≈806–812, y≈88–97; pose panels x≈+105–115, y≈92–100). The muzzle white runs to the silhouette edge (−0.5, low).
   Fix: move the eye dir forward and outward on the head ball, as was done for Coco.
10. Character (Luna): the sitting tail reads as a straight stick with an open tube cap, with a dark ring at the tip
    (luna_poses sit x≈605–615, y≈205–215; wave A x≈1325–1335, B x≈1685–1695). There are stray ink ticks at the tail
    root and haunch (sit x≈585–592, y≈185–198). The tip is 2 mm under the ground (−0.5, low). Fix: taper the last
    tail radius to near 0, lift the tip z to +0.01, and turn crease ink off on the tail and body.
11. Animation (Luna): the two tail-wave panels look nearly the same from the side. The tip moves 12.0 cm in 3D but
    only about 7 px on screen (A tip y≈220, B y≈213), and the wave lies flat (−0.5, low). Fix: render the wave
    panels from 3/4 front, or add tail_elev so the tip lifts and curls (+15° on tail4–5 at peak).
12. Look (s06): the skirt side-seam notch cuts into the near tights leg (s06 1134: x142, y143–145, min luma 112;
    1164 the same). The Z-step at the top of the white remains (1098: x149, y138) (−0.5, low). Fix: 1 Corrective
    Smooth iteration on the skirt, or crease ink off on the skirt side-panel edge.
13. Animation (s06): Coco's trot is planted but skittery (duty 0.25: 2 of 8 frames down). The ears are rigid and
    there is no head counter-bob (Coco x≈260–330, y≈125–175). Subframe slide is 1.42 cm (−0.5, medium). Fix: duty
    0.35–0.4 or 2.5 Hz with a ≈1.0 m stride, key every frame in stance, and add an ear-flop spring and head
    counter-rotation.
14. Small carry-overs, each −0.25, low:
    - Coco's tag is still invisible, and the side ear shows a dark ring (x≈815–830, y≈75–100).
    - The tights outline is grey at shot distance (s06 1098/1134, x152–154, y142–150).
    - The pale-blue strap stub shows behind the neck (school 3/4, x≈415–420, y≈165–178), and the fringe wedge sits
      under the rim lip (side, x≈648–654, y≈124–128).
    - The skirt hem has dark tabs, and the s06 spokes are pale and un-inked.
    - The U viseme is a dot, and there are no brow_raise or brow_furrow panels on the expression sheet.
    - Luna's legs are stilts (turnaround x≈150–210, y≈150–225), and the chest patch floats in stretch.

Not ranked: from the front Harika's hair reads as a cap bob (−1). Luna and the new cast are in no rendered shot yet,
so the school, crossing and dance beats are unseen on screen. The dance and evening outfits are missing (~−2). The
other 32 shots are unrendered (~−16). The temp sound is silent, P5 (−9). Narration n070 is at max_dur.
deform_check_m is null for both pets. The cast has no expression sheet (face keys exist; "sheet no").

Resolved this loop (versus loop 14, the best):
- README (old #1): README.md now has "Pets and motion clips (loops 13–14)" and cast.py sections, and the layout
  table lists pets.py, cast.py and clips/*.json. chars/README.md documents cast.py. Acceptance 5 passed.
- Supporting cast built (part of the "missing cast" item). Heights match targets exactly. Adults are 6.02 and 6.2
  heads, kids 4.45–4.70. All 6 have 0 zero-weight verts, 22 bones and a rig-deformed outfit. cast.py --write is
  deterministic (md5 identical on rerun). The lineup rebuild runs in a clean copy: rc 0, no traceback, 54 s,
  identical cast_report.json. Acceptance 1, 2 and 3 passed; acceptance 4 failed (#2).
- The factory.py and toon.py diffs are small and additive (a per-skeleton palette fallback, lid_* shading falls
  back to lid_harika). Harika's build is unchanged.

Watch (G3): s06 preview 252.8 s (up from 220.1 s), 8 samples, 48,594 tris. A classroom shot with the teacher +
4 classmates + Harika adds about 6 × 17k ≈ 100k tris before sets. Keep total preview time under 10 min per loop.
Watch (G4): PUBLIC_CUT must be true before any public upload. Keep the helmet on in every bike frame. Keep Coco on
the footpath. Keep Luna naturalistic. Keep the guard's sign as the only text besides the school sign, and keep the
guard on the kerb and showing the stop sign to traffic in s08. Keep the teacher's drape ankle-length and the
blouse neckline ≤ 0.045 m in the dance shots.
