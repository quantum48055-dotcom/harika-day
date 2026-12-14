# Penalties (ranked by points lost ÷ fix effort): after loop 22 (Evaluator score 70)

Score 70 = Story 18, Character 19, Animation 11, Look 12, Sound 1, Code 9 (auto score 35; gates G1–G4 pass; previous best 68).

Coordinates are view-local (x, y inside that view's 480×270 frame) unless marked "sheet". Items from sheets not
re-rendered this loop (street, school, bedroom, lineup, pets, classroom) keep their earlier citations.

G4 visual check passed. Both sheets are wordless (text_objects [] for dance_hall and music_room). The hall stays
invented and free of statues and lettering; the bench now carries inked gold ankle bells. The music room is an invented
living room: tiled floor, striped mat, red cushion, tanpura, sruti box, shelf with plain coloured spines, lavender sofa,
plant, three framed shape drawings, a window sill where Luna sits, and a breakfast table with idli, plate and milk glass.
No logos or words. Harika wears the practice outfit in the hall and the lavender home kurta in the music room; the
teacher's drape is ankle-length; Coco and Luna are calm and handled kindly. No beat is scary. Watch items: the red disc
on a white frame reads as a national flag (s20 x≈207–243, y≈8–40; overview x≈70–100, y≈75–100); the classroom clock
still reads as an "L"; PUBLIC_CUT is still false; the street STOP plate and school sign are still the only words; s06
unchanged (helmet on, Coco on the footpath).

1. Look/Story (bells and door view, old #2 mostly paid; acceptance 2 passes): the bench bells now read (door view
   x≈60–215, y≈165–215), but the door top is cut by the frame again (x≈255–318, y=0), the bench slab fills the lower
   left (x≈0–275, y≈160–270) with bare wall above (x≈0–250, y≈0–150), and a white sliver runs down the door's right edge
   (x≈308, y≈0–185). The floor strap reads as a dark stick, bells not visible (mirror corner x≈268–297, y≈213–221; s15
   x≈255–265, y≈207–217) and it is outside the s16 frame (−0.5, very low). Fix: door view lens 24, target z 1.0 so the
   door top clears; floor strap bells-up at (0.45, 0.9) in s16's frame with a warm fill; close the door gap.
2. Look (music room frames, new): red disc centred on a white sheet reads as a national flag (see G4) (−0.25, very
   low). Fix: sun over a hill line, or offset two shapes on tinted paper.
3. Code (old #1 remainder): (a) README, poses.json and palm_gap_m are paid. (b) hand_ik_cm and foot_ik_cm are still 0.0
   by construction. (c) Coco's pose is null in music_room_report while the sheet note says she sits on the floor.
   (d) Old list: bedroom determinism_note, school_exterior determinism null, "colours match style" False for
   classmate_2/4, guard, teacher; s06 builds the off-camera crossing; lineup render_s missing (−1, low). Fix: measure
   IK residuals from bone tails; add a coco_sit clip and report its pose; then the old list.
4. Look (s04 breakfast, new): the wall behind the table is a flat cool grey (x≈0–250, y≈0–200) and the floor carries
   grey shadow wedges (x≈270–480, y≈130–270), so bright morning reads overcast; table and chairs are uninked while the
   plate and glass are inked (x≈95–345, y≈95–270); the foreground chair is cut (x≈0–150, y≈175–270) (−0.75, low).
   Fix: sun through the window onto the left wall (or warm wall fill for bright_morning), lift shadow floor to cream,
   add table/chair to key props or drop plate/glass ink so the set reads consistently; cam 0.4 m right.
5. Story/Staging (music room, new): Harika stands on the cushion clapping with palms at her chin, so tala-keeping reads
   as praying (s20 x≈225–280, y≈75–245; cushion x≈215–280, y≈215–245); the tanpura stands alone (x≈320–370,
   y≈70–245). s21 cuts her head at the top edge (x≈100–200, y=0) and shows only a tanpura neck slice (x≈350–375,
   y≈0–270). In the overview the tanpura neck crosses her face (x≈215–225, y≈100–165) and Coco's head hides her feet
   (x≈160–215, y≈185–225) (−1.25, low–medium). Fix: reframe s21 (cam z 0.9, lens 35, target between face and gourd)
   now; then a cross-legged sit pose on the cushion (hips 0.12 m) with the tanpura upright at her right shoulder and a
   tala hand on the knee; Coco 0.4 m left of the mat.
6. Character/Look (music room pets, new): Luna in s22 is cropped at the ears (x≈165–260, y=0), her body has blotchy
   dark-grey shade patches (x≈190–300, y≈80–230), and the shot gives her no line on top; Coco in s23 stands on stilt
   legs (x≈180–245, y≈150–265) with no sit pose; pink wall smudges (s20 x≈385–440, y≈135–200; s23 x≈420–450,
   y≈110–200) (−0.75, low). Fix: s22 lens 50 and 0.6 m back; lift the cat's shadow floor; coco_sit; GI clamp or
   probe offset as in old #10.
7. Character (dance hall hands, old #3 mostly paid; acceptance 3 passes): pataka hands now have fingers, thumb and a
   70.4° wrist break, but at 480 px they read as brown boxes darker than the arm (s16 x≈150–168, y≈95–125 and
   x≈300–318, y≈100–125; s17 x≈20–45, y≈165–195); Harika's right hand covers the boy's face behind her (s16 x≈300–318,
   y≈100–125). The teacher's clap is palms together at the chin and reads as a namaste; palm_gap_m 0.039 (−0.5, low).
   Fix: let the mitten ink the finger splits (crease on, intersection off), match mitten shade to the forearm; move
   that classmate 0.4 m left; teacher clap at chest height, 0.03 m apart on the off-beat.
8. Story (dance hall, old #4): teacher still at (−1.1, 1.3), 1.1 m from her block; the mat, block and stick sit empty in
   the mirror-corner view (x≈385–460, y≈176–211) (−0.25, very low). Fix: stand her on the mat edge with the stick in
   her right hand for s15–s18.
9. Staging (classroom, old #5): no one seated; Harika's draw_reach hand ends at chin height in s13 (x≈315–320,
   y≈120–128), ~25 px above the sketchbook (x≈325–362, y≈150–156); in s11 the near arm hangs with no hand
   (x≈295–340, y≈130–265) (−1, low–medium). Fix: target from a page anchor, report hand-to-page cm, then the sit pose
   from #5 (chair height variant, knees 90°).
10. Character (classroom s13, old #6): classmate_1's raised arm still reads as a second head (x≈362–378, y≈107–140)
    (−0.5, low). Fix: target x≈0.45, y≈−0.2, slight elbow bend, pataka hand above the hair line.
11. Staging (s15, old #7): two foreground heads cropped by the bottom edge (x≈130–165, y≈205–270; x≈235–280,
    y≈240–270), the two left children merge (x≈20–55, y≈150–250), Harika's head overlaps the teacher's skirt
    (x≈198–228, y≈145–185), and the mat's red bar crosses her waist (x≈185–245, y≈163–172) (−0.5, low). Fix: camera
    z≈2.7, y≈−3.4; back row 1.3 m apart with y stagger; #8 moves the teacher off Harika's line.
12. Character (aramandi framing, old #8): feet cut by the bottom edge (s16 y≈255–270); from the mirror corner the stance
    reads as a kneel (x≈255–290, y≈160–205); toe-out 48.8° (aramandi wants ~80–90°) (−0.25, low). Fix: s16 cam z 0.45
    and 0.3 m back; toe_out_deg 80.
13. Look (s19, old #9): foreground still a featureless black disc (x≈0–155, y≈160–270); the mirror image is soft and
    uninked (36 strokes); left window panes grey (x≈0–40, y≈0–150) (−1, medium). Fix: cam ≈(0.55, −0.4, 1.45), ear +
    ponytail + ribbon in the left third, hair rim light, full-res probe, soft glass grade.
14. Look (dance hall, old #10): pink window-wall blotch still there (s15 x≈150–162, y≈110–127) (−0.25, low).
    Fix: ray-trace denoise / GI clamp or probe 0.05 m off the glass; same fix as #6's smudges.
15. Look (G3 watch, old #11): school_exterior inks door, gate_pillar, porch_roof (yard view, sheet x≈595–632 and
    805–835, y≈368–530) (−0.5, very low). Dance hall beat_block, beat_stick, mirror_frame, bells and music room
    tanpura/sruti/breakfast items accepted. Fix: keep only sign_rim and bike_hoop at school.
16. Look/Character (old #12): jaw shadow-beard band under side/top light (street kerb sheet x≈535–553, y≈105–112;
    lineup guard, classmate_1, teacher) (−0.75, low). Fix: lift the skin shadow floor under the chin in toon.py.
17. Look (classroom s11, old #13): mint blob below the ponytail (x≈390–410, y≈125–160), castle-stepped bib back
    (x≈355–465, y≈155–186) (−0.5, low).
18. Character (old #14): classmate faces are clones (dance hall s16 girls x≈10–80 and x≈345–390, y≈85–235)
    (−1, low–medium). Fix: seeded face widths, two more hair styles, one accessory each.
19. Character (teacher, old #15): red T-shirt over a tube skirt, no pallu or pleats (s17 x≈315–390, y≈40–270)
    (−1, medium). Fix: pallu from the left shoulder with border trim, 3–4 front pleats.
20. Look (classroom, old #16): door is a flat slab (art corner x≈98–168, y≈34–188), easel legs poke into the back view,
    cubby fills the art-corner right third (−0.5, low). Fix: reuse dance_hall's door frame + knob code.
21. Look (classroom s10, old #17): chart triangle pale yellow on cream (x≈244–258, y≈127–145) (−0.25, very low).
    Fix: #E9B25A.
22. Look (street, old #18): "!" pictogram, dashes through the zebra, bollards in the gutter (−0.75, very low).
23. Character (guard, old #19): plate over his face in 3/4, pole through him in side view (−0.5, low).
24. Staging (old #20): bike upright with no kickstand; no straddle_stop pose (−0.5, low). Fix: add it to poses.json.
25. Look (bedroom, old #21): lamp rings cut at the sill, Coco's head sinks into the floor, no front wall, flat sun
    patch (−1.25, low).
26. Look (outfits, old #22): Line Art clutter on outfit shells; the dance top hem is a hard bar (s16 x≈205–275,
    y≈212–220) and the waist sash line (x≈205–270, y≈176–180) (−1, low–medium). Fix: crease off on shells.
27. Look (school yard, old #23): gate leaf crosses classmate_1's face; yard classmates in rest pose (−0.25, low).
28. Animation (s06, old #24): rigid ponytail, static backpack (−1.5, medium).
29. Look/Story (s01, old #25): roofscape a thin band, no disc or moon (−0.5, low–medium).
30. Character (Luna, old #26): sliver eye, stick tail, flat tail-wave panels (−1.5, low). The s22 close-up eyes now
    read as green ovals; tail still a flat tube on the sill (s22 x≈280–385, y≈205–225).
31. Look (s06, old #27): skirt seam notch and Z-step (−0.5, low).
32. Animation (s06, old #28): Coco's trot skittery (−0.5, medium).
33. Small carry-overs, each −0.25, low: Coco's tag and ear ring, grey tights outline, strap stub, fringe wedge, skirt
    hem tabs, pale spokes, U viseme dot, missing brow panels, Luna's stilt legs and chest patch.

Not ranked: front hair reads as a cap bob (s16 x≈210–265, y≈77–110; s21 x≈105–210, y≈0–75) (−1). Only s06 is
rendered; s01–s04, s08–s23, s31–s32 exist only as sheets (~−15). Garden not built. No sit pose for any character
(music practice, classroom). Evening outfit missing (−1). Poses static, so no beat-grid evidence. Temp sound silent,
P5 (−9). n070 at max_dur. Pets' deform_check_m null. No expression sheet.

Resolved this loop (versus loop 21):
- Code (old #1 a, b), acceptance 1: chars/poses.json holds all 8 poses; poses.py has no POSES dict and loads the JSON;
  README has rows for dance_hall, poses.py + poses.json and music_room; palm_gap_m reported for clap (0.039 teacher,
  0.021 Harika) and clap_open (0.252).
- Bells (old #2), acceptance 2: bell, bell_slit, bell_strap, bell_tie in key_props_line_art; r = 0.02 m, 2×5 per strap,
  torus tie loop; door view shows inked gold bells; one strap on the floor 0.65 m from Harika. Framing in #1.
- Hands (old #3), acceptance 3: pataka mesh has square fingertips, four fingers with splits, a thumb; adavu_stance
  wrist_break_deg 70.4°. Readability in #7.
- Music room (new set), acceptance 4: six views (s20, s21, s22 sill, s23, overview, s04 breakfast); tanpura, mat,
  cushion, sill, breakfast table; text_objects []; 38,864 tris; determinism identical at both times of day.
- Budget (acceptance 5): dance hall 61.7 s + music room 32.8 s + s06 226.2 s ≈ 5.3 min; G1 pass.

Watch (G3): dance hall per-view render 8.7–11.9 s, music room 4.0–6.1 s; render keys only for animated s19. Watch (G4):
PUBLIC_CUT true before any public upload; classroom clock to 10:08 with unequal hands; no flag-like frame art; keep the
hall free of statues and lettering; dance top mid-thigh, drape ankle-length; bike, crossing and night rules unchanged.
