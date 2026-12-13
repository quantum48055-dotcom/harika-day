# Penalties (ranked by points lost ÷ fix effort) — after loop 7 (Evaluator score 46)

Watch (G4, fix first in loop 8): the home kurta V-neck is deep for an 8-year-old (front view, near
armpit level). Make it a shallow scoop (about 1/3 of today's depth) before anything else.

1. Look + Character: sawtooth V-neck (expressions, all panels, chest; turnaround front/back) (−1.5, low).
   apply_neckline only bisects faces above zcut−0.02 and front_drop is linear, so the teeth come from partial
   bisects plus a V profile. Bisect every face in the neck band, use 48+ sides, a cosine front_drop for a scoop,
   and a shallower depth (about 1/3 of today's).
2. Character + Look: helmet front reads as hair (school front/3/4, forehead) and the chin strap is invisible
   (−1.5, low). Visor in a darker shade of the shell orange (not near-black), and bring the front edge down to
   cover the fringe top (front_el below fringe_el 36° but above brow 27°). Give the strap a contrasting colour
   (the shell orange or light grey), 1.5× thicker, from the ear to under the chin; tuck the side hair inside the
   shell radius.
3. Look: floating waist dash (home front + back, school back) and vertex blobs/dashes on sleeves, cuffs and the
   pinafore waistband (all views) (−1, low–medium). Set the hem cone's top-ring edges to no-crease/occlusion-only;
   Line Art geometry threshold + chain merge; crease off on outfit shells.
4. Character + Look: blink is still two embossed dome rings (expressions, blink panel) (−1, low). Lid shadow-free
   + a dark lid-edge strip when closed.
5. Look: shadow-beard band on the jaw and a grey crescent on the eye whites (expressions, all panels) (−0.5, low).
   Unchanged from loop 6.
6. Look: white shirt outline is faint grey, not dark (school front/back, sleeves and collar) (−0.5, low). Use the
   same line colour/thickness as other materials; check the Line Art material mask on the shirt.
7. Character: s06 still has the gray proxy rider and proxy Coco (contact sheet s06, all frames) (−2, medium).
   Swap in factory Harika (school + helmet) in a riding pose; backpack on the chest bone.
8. Animation: unmeasured; rider legs barely change across keys (−20, medium). Crank at wheel ÷ 2.0 with
   bike_sync_err_deg logged; pedal IK; Coco planted-foot trot with foot_slide_cm.
9. Character appeal: the hair reads as a helmet-cap bob from the front; ponytail and bobble weak in 3/4 (−1,
   low–medium). Side tufts, brighter bobble, ponytail swing.
10. Character appeal: dance/evening outfits, Coco, Luna and the supporting cast still missing (~−5, medium–high).
11. Character: U viseme a dot; no brow panels on the sheet (−0.5, low).
12. Look/Story: Coco fur vs footpath/wall contrast < 2 (−1–2, low). P2 street (loop 13).
13. Narration n070 at max_dur; trim a word if temp TTS runs long.
Sound (−9): silent temp track (P5). Code (−1): move build_helmet/neckline inline floats to harika.json/style.json;
make the README match the shape actually cut ("round" vs V).
Resolved this loop: stair-step neckline (now a V, see 1); notched waist seam (intersections off); hand-clip
check added and reads 0; school uniform + helmet exist.
Watch (G3): s06 preview 302 s + factory ~95 s. Watch (G4): PUBLIC_CUT must be true before any public upload.
