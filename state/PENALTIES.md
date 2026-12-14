# Penalties (ranked by points lost ÷ fix effort): after loop 23 (Evaluator score 69)

Score 69 = Story 18, Character 19, Animation 11, Look 11, Sound 1, Code 9 (auto score 35; gates G1–G4 pass; last kept 70,
keep threshold 65).

Coordinates are view-local (x, y inside that view's 480×270 frame). Items from sheets not re-rendered this loop
(street, school, bedroom, lineup, pets, classroom) keep their earlier citations.

G4 visual check passed. All three sheets are wordless (text_objects [] for dance_hall, music_room, garden). The garden is
an invented back garden: pink house wall with a veranda door, lawn, stepping stones, low wall with a marigold bed, a
fruit tree with orange mangoes, pots, an open field beyond; no lettering, logos, flags or religious objects, no real
place. The red-disc frame is gone: the music room now shows a sun over a green hill on pale-blue paper (s20 x≈207–243,
y≈8–40), a blue triangle and a green square. Harika wears the practice outfit in the hall and the lavender home kurta
in the music room and garden; the teacher's drape is ankle-length. Coco sits calmly beside Harika; Luna sits on the
garden wall top (~1.1 m), calm, not a peril beat. Watch items: PUBLIC_CUT is still false; classroom clock still reads
as an "L"; street STOP plate and school sign are still the only words; s06 unchanged (helmet on, Coco on the footpath).

Acceptance (loop 23): 1 pass (door top inside at y≈16, no edge gap, bench bells visible but cropped; floor strap in
s16 bells-up and gold, x≈165–265, y≈242–262). 2 pass. 3 pass, weak (residuals now taken from posed bone tails after
the update, elbow/knee bend and reach reported, but every limb still reports 0.0: see #6). 4 pass (dog_sit.json; Coco
sits in s20/s23/overview; unreachable 0, paw_ground_err_cm 0.0, hips_z 0.163 in music_room_report). 5 pass (garden.py
+ garden.json, golden_hour, 6 views s25–s30, text_objects [], 58,552 tris, determinism identical, preview ≈ 109 s sets
+ 226 s s06 ≈ 5.6 min, G1 pass). Look problems in the new set are ranked below.

1. Look (garden lighting, new): no cast or contact shadows anywhere at golden hour, though garden.json says long
   shadows run left. Harika, Coco, tree, wall and pots cast nothing (s25 lawn x≈0–480, y≈150–270; s30 tree base
   x≈410–425, y≈160–175). With no contact shadow Harika's aramandi reads as a hover (s27 feet x≈265–315, y≈195–212;
   s26 x≈215–255, y≈210–235). The lawn is one flat olive tone. This drifts toward the flat picture-book look that Part D
   rules out (−0.75, low). Fix: give the golden-hour sun shadows (soft angle 2–3°, elevation 8–12° from +x), turn on
   contact shadows, and use a warm mauve-amber shadow floor (not grey) on the lawn ramp; add a light lawn value gradient
   toward the wall.
2. Look/Story (s28 Luna on the wall, new): the shot reads as a small cat standing in a green field. The lower half is
   the foreshortened pink wall face (x≈0–480, y≈150–270), the wall cap is a thin band, and Luna is tiny at the centre
   (x≈225–255, y≈110–172) with a stick tail (x≈250–270, y≈165). "Walks the wall like a stage" does not read (−0.5,
   low). Fix: camera low beside the wall looking along its top (≈(−0.6, 3.6, 1.0) toward +x, lens 50) so the cap
   recedes like a stage with Luna in the left third against the sky; or put the camera below the cap looking up.
3. Look/Story (dance hall door view, old #1 remainder): the door top is now inside and there is no edge gap, but the
   door is seen edge-on with no frame (x≈240–270, y≈16–207), the left half is bare wall (x≈0–235, y≈0–270), and the
   bench bells are cropped by the bottom edge (x≈160–240, y≈215–270). Last loop's bells read better. The floor strap
   still reads as a dark stick from s15 (x≈255–280, y≈200–208) and the mirror corner (x≈296–322, y≈218–228) (−0.5,
   low). Fix: camera 0.8 m further along the wall so the door sits at 3/4 in the right third, target z 0.7, bench and
   both straps whole in the lower third; add the door frame from the classroom fix (#20).
4. Staging (garden, new): Coco's head and body overlap Harika's legs in s29 (x≈180–230, y≈195–240); Luna sits on
   Harika's raised right hand in s27 (x≈330–345, y≈85–105); the tree canopy is a cut blob in the s27 top right
   (x≈370–480, y≈0–35); in s26 the house corner is a flat pink slab filling the left fifth (x≈0–100, y≈0–165) (−0.5,
   low). Fix: Coco to x≈−1.25; Luna 1.2 m further along the wall for s27, or s27 cam 0.3 m left; s26 cam 0.4 m right.
5. Story (garden beats, new): the sketchbook (the garden's only inked key prop) is a grey plank on the wall top
   (s25 x≈205–217, y≈115–119; s29 x≈40–65, y≈124–127) and Harika never holds it. s29 has no floating drawings
   (shots.json: pencil Coco, Luna, butterflies, stars). Harika dances the finale in her home kurta, so the evening
   outfit is still missing (−1, medium). Fix: an open, cover-coloured sketchbook propped at 30° on the wall cap facing
   camera; 4–6 Grease Pencil drawing cards orbiting her in s29/s30; the evening outfit (old unranked item).
6. Code (acceptance 3 remainder + old #3): hand_ik_cm and foot_ik_cm are now measured from posed tails, but against
   the solver's own targets, so all 12 limbs report 0.0 and toe_floor_cm −0.0. Nothing yet measures contact with the
   world (hand to page, palm to palm, foot to floor). Old list still open: bedroom determinism_note, school_exterior
   determinism null, "colours match style" False for classmate_2/4, guard, teacher; s06 builds the off-camera
   crossing; lineup render_s missing (−1, low). Fix: add contact residuals (hand_to_prop_cm against a named prop
   anchor, foot_floor_cm in world z for every pose); then clear the old list.
7. Story/Staging (music room, old #5): unchanged. Harika on the cushion clapping with palms at her chin still reads as
   praying (s20 x≈225–280, y≈75–245); s21 cuts her head at the top (x≈100–200, y=0) and shows only a tanpura neck
   slice (x≈350–375, y≈0–270); in the overview Coco's head now touches her feet (x≈190–225, y≈185–205) (−1.25,
   low–medium). Fix: s21 cam z 0.9, lens 35, target between face and gourd; cross-legged sit on the cushion (hips
   0.12 m), tanpura upright at her right shoulder, tala hand on the knee; Coco 0.4 m left of the mat.
8. Look (s04 breakfast, old #4): unchanged. Flat cool-grey wall (x≈0–250, y≈0–200), grey shadow wedges on the floor
   (x≈270–480, y≈130–270), uninked table and chairs beside inked plate and glass, cut foreground chair (x≈0–150,
   y≈175–270) (−0.75, low). Fix: sun patch or warm wall fill for bright_morning, cream shadow floor, consistent ink,
   cam 0.4 m right.
9. Character/Look (music room pets, old #6 partly paid): Coco now sits (stilt legs gone), but the sit reads blobby:
   crumpled ink at the hip (s23 x≈180–200, y≈180–230) and dark shade patches on the body (x≈195–285, y≈155–250). Luna
   in s22 is still cropped at the ears (x≈165–260, y=0) with blotchy shading (x≈190–300, y≈80–230). Pink wall smudges
   remain (s20 x≈385–440, y≈130–200; s23 x≈425–455, y≈75–130) (−0.75, low). Fix: s22 lens 50 and 0.6 m back; lift the
   pets' shadow floor; crease off on the haunch; GI clamp or probe offset (#15).
10. Character (hands, old #7): pataka hands still read as brown boxes darker than the arm, now in the garden too (s26
    x≈185–200, y≈113–135 and x≈285–300, y≈115–135; dance hall s16 x≈150–168, y≈62–92). Harika's right hand still
    covers the boy's face behind her (s16 x≈300–318, y≈65–90); a cut hand intrudes at the s16 top-right edge
    (x≈465–480, y≈0–35). The teacher's chin clap still reads as namaste (−0.75, low). Fix: ink the finger splits and
    match mitten shade to the forearm; move that classmate 0.4 m left; teacher clap at chest height.
11. Story (dance hall, old #8): teacher still 1.1 m from her block; mat, block and stick sit empty (mirror corner
    x≈385–460, y≈176–211) (−0.25, very low). Fix: stand her on the mat edge with the stick in her right hand.
12. Staging (classroom, old #9): no one seated; draw_reach hand ~25 px above the sketchbook (s13 x≈315–362,
    y≈120–156); s11 near arm with no hand (x≈295–340, y≈130–265) (−1, low–medium). Fix: page-anchor target, report
    hand-to-page cm (#6), sit pose.
13. Character (classroom s13, old #10): classmate_1's raised arm reads as a second head (x≈362–378, y≈107–140) (−0.5,
    low).
14. Staging (s15, old #11): two foreground heads cropped (x≈130–165, y≈205–270; x≈235–280, y≈240–270), the left
    children merge (x≈20–55, y≈150–250), Harika's head overlaps the teacher's skirt (x≈198–228, y≈145–185) (−0.5, low).
    Fix: cam z≈2.7, y≈−3.4; back row 1.3 m apart.
15. Character (aramandi, old #12 partly paid): s16 feet are now in frame; toe-out still 48.8° (aramandi wants 80–90°)
    and the stance reads as a kneel from the mirror corner (x≈255–290, y≈160–205) and as a hover in the garden (#1)
    (−0.25, low). Fix: toe_out_deg 80.
16. Look (s19, old #13): foreground black disc (x≈0–155, y≈160–270), soft uninked mirror image, grey left panes (−1,
    medium). Fix: cam ≈(0.55, −0.4, 1.45), ear + ponytail + ribbon in the left third, rim light.
17. Look (dance hall, old #14): pink window-wall blotch (s15 x≈150–162, y≈110–127) (−0.25, low). Fix with #9.
18. Look (G3 watch, old #15): school_exterior inks door, gate_pillar, porch_roof (−0.5, very low).
19. Look/Character (old #16): jaw shadow-beard band under side/top light (street, lineup) (−0.75, low).
20. Look (classroom, old #17 + #20): mint blob below the ponytail, stepped bib back (s11); flat slab door, easel legs,
    cubby in the art corner (−1, low). Fix: reuse the dance hall door frame.
21. Character (old #18): classmate faces are clones (s16 girls x≈10–80 and x≈345–390, y≈85–235) (−1, low–medium).
22. Character (teacher, old #19): T-shirt over a tube skirt, no pallu or pleats (s17 x≈315–390, y≈40–270) (−1,
    medium).
23. Look (small, old #21–#23): classroom chart triangle pale on cream; street "!" pictogram, zebra dashes, bollards in
    the gutter; guard plate over his face, pole through him (−1.5, very low–low).
24. Staging (old #24): bike upright with no kickstand; no straddle_stop pose (−0.5, low).
25. Look (bedroom, old #25): lamp rings cut at the sill, Coco's head sinks into the floor, no front wall, flat sun
    patch (−1.25, low).
26. Look (outfits, old #26): Line Art clutter on outfit shells; dance top hem a hard bar (s16 x≈205–275, y≈212–220);
    garden kurta hem bar (s27 x≈265–315, y≈168–176) (−1, low–medium). Fix: crease off on shells.
27. Look (school yard, old #27): gate leaf crosses classmate_1's face; yard classmates in rest pose (−0.25, low).
28. Animation (s06, old #28): rigid ponytail, static backpack (−1.5, medium).
29. Look/Story (s01, old #29): roofscape a thin band, no disc or moon (−0.5, low–medium).
30. Character (Luna, old #30): sliver eye, stick tail, flat tail-wave panels; garden tail is a stick again (s28
    x≈250–270, y≈165) (−1.5, low).
31. Look (s06, old #31): skirt seam notch and Z-step (−0.5, low).
32. Animation (s06, old #32): Coco's trot skittery (−0.5, medium).
33. Small carry-overs, each −0.25, low: Coco's tag and ear ring, grey tights outline, strap stub, fringe wedge, skirt
    hem tabs, pale spokes, U viseme dot, missing brow panels, Luna's chest patch.

Not ranked: front hair reads as a cap bob (s16 x≈210–265, y≈77–110; garden s27 x≈265–310, y≈50–80) (−1). Only s06 is
rendered; s01–s04, s08–s30 exist only as sheets (~−15). The dog_sit clip is a 2-key stand-to-sit, not yet rendered as
motion. Poses static, so no beat-grid evidence. Temp sound silent, P5 (−9). n070 at max_dur. No expression sheet.

Resolved this loop (versus loop 22):
- Flag-like frame (old #2), acceptance 2: sun over a hill on pale-blue paper; no white sheet holds a centred red disc.
- Floor bells (old #1 part), acceptance 1: strap of gold bells, bells up, inside s16 (x≈165–265, y≈242–262); door top
  inside the door view; no white sliver at the door edge. Composition remainder in #3.
- Coco sit (old #3c, #6 part), acceptance 4: motion/clips/dog_sit.json; Coco sits in s20, s23 and the overview;
  music_room_report and garden_report carry her pose (unreachable 0, paw error 0.0 cm).
- IK measure (old #3b), acceptance 3: limb_residuals() measures from posed tails after the final update and reports
  elbow/knee bend, reach and toe_floor_cm. Remaining gap in #6.
- Garden (unranked "Garden not built"), acceptance 5: golden-hour set with six views s25–s30. Problems in #1, #2, #4,
  #5.

Watch (G3): garden per-view render 3.5–5.4 s, dance hall 7.7–9.8 s, music room 3.2–4.9 s; key_props_line_art for the
garden is only the sketchbook (keep house, wall and tree uninked). Watch (G4): PUBLIC_CUT true before any public upload;
classroom clock to 10:08 with unequal hands; keep frame art non-flag; no statues or lettering in the hall; nothing
religious in the garden (marigolds stay a flower bed, no lamps or garlands on the wall); Luna stays calm on the wall,
no jump from height in s28 without a soft landing beat; dance top mid-thigh, drape ankle-length.
