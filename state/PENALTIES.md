# Penalties (ranked by points lost ÷ fix effort) — after loop 5 (Evaluator score 41)

1. Look: hard shadow terminator crosses the right eye in every expression panel; dark patch over
   the left eye in the blink panel (−1, low). Smooth sphere normals on the head ball (normal
   transfer) or a more frontal studio key.
2. Character: visemes too subtle at panel size: I ≈ E, U and O tiny (−1, low). Exaggerate the
   viseme shapes in harika.json; add brow raise/furrow panels to the expression sheet.
3. Look: turnaround side view: eye highlight pokes past the head front (−0.5, low). Lower
   eye.protrude or keep the highlight inside the head surface.
4. Look: turnaround outlines soft/doubled; stray vertical crease lines at the armpits (front view,
   chest in the expression sheet) (−1, low–medium). Tune Line Art radius at turnaround scale and
   crease threshold; a thinner faces_inner Line Art pass for eyes in close-ups.
5. Character: s06 still uses the gray proxy rider (−2, medium). Swap in the factory Harika
   (riding pose), helmet + backpack parented to head/chest bones.
6. Animation: unmeasured; rider legs barely change across keys (−20, medium). Crank keyed at
   wheel ÷ 2.0 with bike_sync_err_deg logged; pedal IK; Coco planted-foot trot with foot_slide_cm.
7. Character appeal: no hair or outfits yet (~−10, medium–high). Loop 6: hair + home outfit,
   then school/dance/evening outfits, helmet fitted to the factory head; then Coco, Luna,
   teacher, crossing guard, classmates.
8. Look/Story: Coco fur vs footpath/wall contrast < 2 (−1–2, low). P2 street (loop 13).
9. Narration n070 sits at max_dur at 2 words/s; trim a word if temp TTS runs long.
Sound (−9): silent temp track; no TTS here. P5.
Code: face report keeps live object handles under "_handles" in memory (excluded from JSON) —
fine for now, keep it out of any serialised report.
Watch (G3): s06 preview 302 s + factory renders ~80 s per run.
Watch (G4): PUBLIC_CUT must be true (fictional sign) before any public upload.
