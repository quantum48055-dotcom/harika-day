# Penalties (ranked by points lost ÷ fix effort) — after loop 4 (Evaluator score 34)

1. Look/Animation: wheel spokes + hub no longer read; wheels look like solid dark discs in
   s06 frames 1068–1266, so the spin is invisible (−2, low). Likely thicker Line Art over thin
   spokes and/or darker shadow: give spokes/hub a light material excluded from the shadow clamp,
   or exclude spokes from Line Art. Loop 5, first.
2. Character: s06 still uses the gray proxy rider (−2, low–medium). Swap in the factory Harika
   (riding pose on the rig), parent helmet + backpack to head/chest bones.
3. Character: turnaround side view merges arms into torso; feet are stubs (−1, low). A-pose arms
   (shoulder/elbow out), longer toe joints in chars/skeletons/harika.json.
4. Character appeal: no face, hair or outfit (−15, medium–high). P1: faces.py (eyes with
   iris/pupil, blinks, brows, visemes, look-at), hair, outfits (home, school, dance, evening),
   helmet fitted to the factory head. Then Coco, Luna, teacher, crossing guard, classmates.
5. Animation: unmeasured (−20, medium). Crank keyed at wheel ÷ 2.0 with bike_sync_err_deg logged;
   pedal IK + Coco planted-foot trot with foot_slide_cm in P4 (loop 3's items 3–4 still open).
6. Look/Story: Coco fur vs footpath/wall contrast ratios < 2 (−1–2, low). P2 street (loop 13).
7. Narration n070 sits exactly at max_dur at 2 words/s (3.5 s); trim a word if temp TTS runs long.
Sound (−9): silent temp track; no TTS here. P5.
Watch (G3): s06 preview 332 s (ran alongside factory renders); turnaround ~30 s.
Watch (G4): PUBLIC_CUT must be true (fictional sign) before any public upload.
