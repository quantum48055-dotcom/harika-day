# Penalties (ranked by points lost ÷ fix effort) — after loop 6 (Evaluator score 44)

1. Look + Character: stair-stepped kurta neckline (all 10 expression panels, chest; turnaround
   front/3/4/back) and a jagged notched seam where the kurta body meets the hem cone (turnaround
   front + back, waist) (−2, low). The shell keeps whole body faces; cut the neckline and waist
   edge with planes/bisect (as `cuts` already does for the bottom hem) or add a neckline curve
   (round or soft V) and overlap the hem cone over the shell edge so no seam line shows.
2. Look: Line Art on the outfit is dashed with dark vertex blobs (turnaround, every view: sleeve
   edges, waist, leggings cuffs, side-view arm) and still soft/doubled (−1, low–medium). Raise
   chaining/merge (Line Art chain smooth + geometry threshold), drop crease on outfit shells or set
   them to silhouette+border only; tune thickness at turnaround scale.
3. Character: hands/forearms clip through the kurta at the hips (turnaround 3/4: skin rectangle at
   waist; side view: arm sunk into the kurta with broken outlines) (−1, low). Widen A-pose arm
   angle slightly or push the hem cone/shell offset out near the wrists; add a clip check
   (hand verts inside outfit) to the report.
4. Character + Look: blink reads as two embossed dome rings with grey shadow (expressions, blink
   panel, both eyes) instead of a closed lid line (−1, low). Exclude lids from the toon shadow or
   flatten lid curvature at blink; draw a lash/lid line (lid edge as a thin dark strip) when closed.
5. Look: dark band across the lower face/jaw in every expression panel reads like a shadow beard;
   grey crescent on the right side of each eye white (expressions, all panels) (−0.5, low). Lift
   the studio fill or shift the key slightly up; eye white material shadow-free (emission mix).
6. Character appeal: hair reads as a short helmet-cap bob from the front; ponytail barely shows in
   front/3/4, bobble not readable as a colour accent (turnaround back/side) (−1, low–medium). Add
   side volume/tufts below the ears, a longer back, a brighter bobble colour from the palette, and
   let the ponytail swing out a little so it shows in the 3/4 silhouette.
7. Character: s06 still uses the gray proxy rider and proxy Coco (contact sheet s06, all frames)
   (−2, medium). Swap in the factory Harika in a riding pose (school outfit), helmet + backpack
   parented to head/chest bones.
8. Animation: unmeasured; rider legs barely change across keys (−20, medium). Crank keyed at
   wheel ÷ 2.0 with bike_sync_err_deg logged; pedal IK; Coco planted-foot trot with foot_slide_cm.
9. Character appeal: only the home outfit exists (~−7, medium–high). Next: school/dance/evening
   outfits, helmet fitted to the factory head; then Coco, Luna, teacher, crossing guard, classmates.
10. Character: visemes now pass (all > 0.04) but U (0.051) is still a dot at sheet size; no brow
    raise/furrow panels on the sheet (−0.5, low). Bump U size a touch; add brow panels.
11. Look/Story: Coco fur vs footpath/wall contrast < 2 (−1–2, low). P2 street (loop 13).
12. Narration n070 sits at max_dur at 2 words/s; trim a word if temp TTS runs long.
Sound (−9): silent temp track; no TTS here. P5.
Code (−1): README says outfits.py "cut clean hems with planes", but the neckline/waist edges are
face-boundary stair-steps; ~23 inline float constants in outfits.py (offsets, flare, segment
counts) should move into harika.json / style.json. Face report `_handles` must stay out of JSON.
Resolved this loop: shadow terminator over the right eye (frontal studio key); eye highlight past
the head in side view (now inside the outline, only a slight eyeball bulge); hair + home outfit
exist and deform with the rig.
Watch (G3): s06 preview 302 s + factory renders ~80 s per run.
Watch (G4): PUBLIC_CUT must be true (fictional sign) before any public upload.
