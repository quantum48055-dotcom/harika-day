# Penalties (ranked by points lost ÷ fix effort) — after loop 8 (Evaluator score 52)

G4 visual check passed this loop. Home kurta and school shirt now have shallow, smooth scoops (2.74 cm, well above
the armpit line). The pinafore stays over the seat in s06, and the helmet is on in all 8 bike frames.
Keep it this way: the two scoop depths must stay ≤ 0.045 m in every later outfit (dance, evening).

1. Character + Look: the blink is still two embossed dome rings (expressions, blink panel, both eyes) (−1, low).
   Make the lid shadow-free (emission or a flat ramp) and add a dark lid-edge strip that shows only when the lids
   are closed.
2. Look: the rider's knee pokes through the rigid pinafore skirt on the up-stroke. A skin patch sits on the skirt
   front (s06 frames 1068, 1098, 1134, 1266, skirt front at the knee). The socks and shins look un-inked next to the
   inked arms and head (all frames, lower legs) (−1, low–medium). Fix: weight the front skirt panel to the thigh
   bones (or bind a simple-deform/lattice on the hem to the thigh) so the hem drapes over the raised knee. Check that
   the leg and sock meshes are in the Line Art cast collection and not excluded.
3. Look: floating waist dash (home front, 3/4 and back; school back) and vertex blobs/dashes on the sleeves, cuffs
   and pinafore waistband (all views, worst in the home 3/4 at the sleeve seam and hip) (−1, low–medium). Unchanged.
   Set the hem cone's top-ring edges to no-crease/occlusion-only, raise the Line Art geometry threshold and merge
   chains, and turn crease off on the outfit shells.
4. Character + Look: the visor still reads near-black, not a darker shell orange (school side view, helmet front
   edge, about RGB 22,15,11). A loose grey strap stub floats at the nape (school 3/4, behind the neck beside the
   ponytail) (−0.5, low). Give the visor its own material (shell orange × about 0.7, toon shadow floor raised), and
   end the strap at the shell rim or tuck it inside the shell radius.
5. Look: shadow-beard band on the jaw and a grey crescent on the eye whites (expressions, all panels; turnaround
   front) (−0.5, low). Unchanged since loop 6. Exclude the jaw from the toon shadow ramp, or lift the shadow floor
   on skin under the chin. Make the eye whites shadow-free.
6. Look: the white shirt outline is faint grey, not dark (school front/back, sleeves and collar). A thin lavender
   inner-lining sliver also shows at the neckline shoulders (expressions, neutral/A/E panels, both sides of the
   neck) (−0.5, low). Use the same line colour and thickness as the other materials. Check the shirt's Line Art
   material mask, and hide the inner shell faces (backface culling, or delete the inside faces in the neck band).
7. Character: the U viseme is a dot and the sheet has no brow panels (expressions, U panel) (−0.5, low).
8. Animation (s06, next measurable step): the hands hover near the grips (hand_to_grip_cm 2.39, target ≤ 1). There
   is no secondary motion: the ponytail and backpack are rigid across all 8 frames. Coco is still the stiff proxy
   with no planted-foot trot and no foot_slide_cm (−3 of the −19, medium). Solve the arm IK to the grip empties.
   Add a ponytail spring (damped, about 2 frames of lag) and a small backpack bounce on the pedal phase. Build
   Coco's trot with planted feet and log foot_slide_cm ≤ 1.
9. Character: s06 still has the gray proxy Coco (contact sheet, all frames, footpath) (−1.5, medium). Build a
   factory Coco (silhouette, face, collar) and swap it in.
10. Character appeal: from the front the hair reads as a helmet-cap bob, and the ponytail and bobble are weak in
    3/4 (home front + 3/4) (−1, low–medium). Add side tufts, a brighter bobble and a ponytail swing.
11. Character appeal: the dance and evening outfits, Luna and the supporting cast are still missing (~−5, medium–high).
    Hold the same neckline rule (≤ 0.045 m, smooth scoop) for both new outfits.
12. Look/Story: the contrast between Coco's fur and the footpath/wall is below 2 (s06, all frames, Coco on the cream
    wall) (−1–2, low). Planned for P2 street (loop 13).
13. Animation, beyond s06: dance keys against the beat grid, foot_slide on walking shots, other shots unrendered
    (remaining ~−16, high). Follows the phase plan.
14. Narration n070 is at max_dur. Trim a word if the temp TTS runs long.
Sound (−9): the temp track is silent (P5).
Code (−1): unverified from artifacts. Move build_helmet/neckline inline floats into harika.json/style.json, and
update the README to describe the scoop neckline and the rider IK (gear ratio 2.0, 2-bone leg IK).

Resolved this loop:
- G4 watch: the home kurta V-neck was too deep. It is now a shallow smooth scoop, 2.74 cm (home + school, all views).
- Sawtooth V-neck (expressions/turnarounds): the edge is now clean.
- The helmet front no longer reads as hair. The orange shell comes down over the fringe top, and brows and eyes are
  clear (school front/3/4).
- Invisible chin strap: a light grey strap now shows from the ear to under the chin (school front/3/4/side).
- s06 gray proxy rider: factory Harika in school uniform + helmet is seated with hands at the bar and feet on the
  pedals, and the legs change across keys. Crank sync is measured: bike_sync_err_deg 0.0, foot_to_pedal_cm 0.0.

Watch (G3): s06 preview 256.7 s, total preview in budget. Watch (G4): PUBLIC_CUT must be true before any public upload.
