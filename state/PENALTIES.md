# Penalties (ranked by points lost ÷ fix effort): after loop 21 (Evaluator score 68)

Score 68 = Story 17, Character 19, Animation 11, Look 12, Sound 1, Code 8 (auto score 35; gates G1–G4 pass; previous best 66).

Coordinates are view-local (x, y inside that view's 480×270 frame) unless marked "sheet". Items from sheets not
re-rendered this loop (street, school, bedroom, lineup, pets) keep their loop-19 sheet citations.

G4 visual check passed. Both new sheets are wordless (text_objects [] for dance_hall and classroom). The hall stays
invented: plank floor, cream/peach walls, four-panel mirror, fans, striped mat, shoe rack, and now a plain door and a
bench with two bell straps (door-and-bench view). No statue, poster, logo or lettering, and the mirror reflects only
the set. Harika wears the practice outfit (plum top, mustard pants, barefoot), the teacher's drape is ankle-length
(s17 x≈330–390, y≈125–270), classmates wear the uniform. The clap now reads warm: palms meet in front of the chest
(s17 x≈310–335, y≈100–142; mirror corner x≈342–352, y≈119–131; s15 x≈200–218, y≈130–140), no folded arms. No beat
is scary. Watch items carry over: the classroom clock still reads as an "L" (back view x≈208–220, y≈70–88), PUBLIC_CUT
is still false, the street STOP plate and school sign are still the only words; s06 unchanged (helmet on, Coco on
the footpath).

1. Code (old #7, −2, low): (a) README still has no dance_hall row and no chars/poses.py (grep finds neither).
   (b) POSES is still a Python dict; there is no chars/poses.json. (c) hand_ik_cm and foot_ik_cm are still 0.0 by
   construction. Credit: pose_metrics now measures real bones (thigh yaw, heel gap, toe-out, wrist x), and
   determinism for both sheets comes from --with-check ([344, 103,444] ×2; [466, 105,846] ×2). (d) Old list:
   bedroom determinism_note, school_exterior determinism null, "colours match style" False for classmate_2/4, guard,
   teacher, s06 builds the off-camera crossing, lineup render_s missing. Fix: README rows; move POSES to JSON; add a
   palm_gap_m metric (mitten surface to surface) and hand-to-prop distance; then the old list.
2. Story/Look (door-and-bench view, new; acceptance 4 passes): the bells read as two rows of tiny gold pills on red
   pads (x≈140–215, y≈208–216), uninked (the view has 9 Line Art strokes; bells and bench are not in
   key_props_line_art). Half the frame is bare wall (x≈0–290, y≈0–190), the door top is cut by the frame (x≈300–395,
   y=0), and no film shot (s15–s19) shows the bells (−0.5, very low). Fix: add bell_strap/bell to key props, bells
   0.02 m with a loop tie, aim the camera ~0.4 m lower and closer to the bench; put one pair by Harika's feet in s16.
3. Character (dance hall, old #3 mostly paid): the pataka mittens read as rounded paddles continuing the arm, no
   thumb, no wrist break (s16 x≈128–150 and x≈315–335, y≈127–142; s17 x≈10–40, y≈198–215; mirror corner
   x≈285–295, y≈130–138) (−0.5, low). Fix: square the fingertip end, add a thumb notch and 3 finger creases, and tilt
   the hand up ~70° at the wrist (fingers up, palm out) as in natyarambhe.
4. Story (dance hall, old #10): teacher still at (−1.1, 1.3), 1.1 m from her block; the mat, block and stick sit
   empty in the mirror-corner view (x≈385–460, y≈176–211) (−0.25, very low). Fix: stand her on the mat edge with the
   stick in her right hand for s15–s18.
5. Staging (classroom, old #4): no one seated; Harika's draw_reach hand ends at chin height in s13 (x≈315–320,
   y≈120–128), ~25 px above the sketchbook (x≈325–362, y≈150–156); in s11 the near arm hangs with no hand
   (x≈295–340, y≈130–265) (−1, low–medium). Fix: target from a page anchor in classroom.json, report hand-to-page cm,
   then a "sit" pose (hips at 0.34 m, knees 90°).
6. Character (classroom s13, old #5): classmate_1's raised arm still reads as a second head (x≈362–378, y≈107–140)
   (−0.5, low). Fix: target x≈0.45, y≈−0.2, slight elbow bend, skin mitten above the hair line (reuse add_mittens).
7. Staging (s15, old #9): two foreground heads cropped by the bottom edge (x≈130–165, y≈205–270; x≈235–280,
   y≈240–270), the two left children merge (x≈20–55, y≈150–250), Harika's head overlaps the teacher's skirt
   (x≈198–228, y≈145–185), and the mat's edge-on red bar now crosses her waist (x≈185–245, y≈163–172) (−0.5, low).
   Fix: camera z≈2.7, y≈−3.4; back row 1.3 m apart with y stagger; #4 moves the teacher off Harika's line.
8. Character (aramandi framing, new): knees-out now reads from the front (s16 x≈190–290, y≈200–255), but the feet
   are cut by the bottom edge (s16 y≈255–270), and from the mirror corner the stance reads as a kneel (x≈255–290,
   y≈160–205). Toe-out is 48.8° (passes ≥35°, but aramandi wants ~80–90°) (−0.25, low). Fix: s16 cam z 0.45 and
   0.3 m back; toe_out_deg 80.
9. Look (s19, old #8): foreground still a featureless black disc (x≈0–155, y≈160–270); the mirror image is soft and
   uninked (36 strokes); left window panes grey (x≈0–40, y≈0–150) (−1, medium). Fix: as before (cam ≈(0.55, −0.4,
   1.45), ear + ponytail + ribbon in the left third, hair rim light, full-res probe, soft glass grade).
10. Look (dance hall, old #11, not re-confirmed at this scale): pink window-wall blotch (s15 x≈148–160, y≈108–125)
    (−0.25, low). Fix: ray-trace denoise / GI clamp or probe 0.05 m off the glass; re-check.
11. Look (G3 watch, old #12): school_exterior inks door, gate_pillar, porch_roof (yard view, sheet x≈595–632 and
    805–835, y≈368–530) (−0.5, very low). Dance hall inks beat_block, beat_stick, mirror_frame: accepted. Fix: keep
    only sign_rim and bike_hoop.
12. Look/Character (old #13): jaw shadow-beard band under side/top light (street kerb sheet x≈535–553, y≈105–112;
    lineup guard, classmate_1, teacher) (−0.75, low). Fix: lift the skin shadow floor under the chin in toon.py.
13. Look (classroom s11, old #14): mint blob below the ponytail (x≈390–410, y≈125–160), castle-stepped bib back
    (x≈355–465, y≈155–186) (−0.5, low). Fix: as before.
14. Character (old #15): classmate faces are clones (dance hall s16 girls x≈10–80 and x≈345–390, y≈85–235)
    (−1, low–medium). Fix: seeded face widths, two more hair styles, one accessory each.
15. Character (teacher, old #16): red T-shirt over a tube skirt, no pallu or pleats (s17 x≈315–390, y≈40–270)
    (−1, medium). Fix: pallu from the left shoulder with border trim, 3–4 front pleats.
16. Look (classroom, old #17): door is a flat slab (art corner x≈98–168, y≈34–188), easel legs poke into the back
    view, cubby fills the art-corner right third (−0.5, low). Fix: reuse dance_hall's door frame + knob code.
17. Look (classroom s10, old #18): chart triangle pale yellow on cream (x≈244–258, y≈127–145) (−0.25, very low).
    Fix: #E9B25A.
18. Look (street, old #19): "!" pictogram, dashes through the zebra, bollards in the gutter (−0.75, very low).
19. Character (guard, old #20): plate over his face in 3/4, pole through him in side view (−0.5, low).
20. Staging (old #21): bike upright with no kickstand; no straddle_stop pose (−0.5, low). Fix: add it to POSES.
21. Look (bedroom, old #22): lamp rings cut at the sill, Coco's head sinks into the floor, no front wall, flat sun
    patch (−1.25, low).
22. Look (outfits, old #23): Line Art clutter on outfit shells; the dance top hem is a hard bar (s16 x≈205–275,
    y≈212–220) and the waist sash line (x≈205–270, y≈176–180) (−1, low–medium). Fix: crease off on shells.
23. Look (school yard, old #24): gate leaf crosses classmate_1's face; yard classmates in rest pose (−0.25, low).
24. Animation (s06, old #25): rigid ponytail, static backpack (−1.5, medium).
25. Look/Story (s01, old #26): roofscape a thin band, no disc or moon (−0.5, low–medium).
26. Character (Luna, old #27): sliver eye, stick tail, flat tail-wave panels (−1.5, low).
27. Look (s06, old #28): skirt seam notch and Z-step (−0.5, low).
28. Animation (s06, old #29): Coco's trot skittery (−0.5, medium).
29. Small carry-overs, each −0.25, low: Coco's tag and ear ring, grey tights outline, strap stub, fringe wedge,
    skirt hem tabs, pale spokes, U viseme dot, missing brow panels, Luna's stilt legs and chest patch.

Not ranked: front hair reads as a cap bob (s16 x≈210–265, y≈77–110) (−1). Only s06 is rendered; s01–s03, s08–s19,
s31–s32 exist only as sheets (~−15). Music room and garden not built. Evening outfit missing (−1). Poses static, so no
beat-grid evidence. Temp sound silent, P5 (−9). n070 at max_dur. Pets' deform_check_m null. No expression sheet.

Resolved this loop (versus the loop-20 patch):
- Clap (old #1), acceptance 2: wrist_x ±0.06 m (own sides), mittens ±0.034 m facing each other; palms meet in s17,
  s15 and the mirror corner; clap_open exists (classmate_4). Classmate_4's folded-arm read is gone.
- Door and bench (old #2), acceptance 4: sixth view shows the door with frame and knob (x≈300–395, y≈0–218, knob
  x≈318, y≈128) and the bench with two bell straps. Quality items in #2.
- Aramandi numbers (old #3), acceptance 3: thigh yaw 74.3° each, heel gap 0.11 m, toe-out 48.8°, drop 0.135 m,
  torso tilt 0.0°; knees now splay out in s16. Hands and framing in #3 and #8.
- s16 staging (old #6) mostly paid: no second head by Harika's neck, no shoe blob between her knees; the sash sits at
  the waist. The hem line remains (#22).
- Patch re-applied (acceptance 1): classroom ink fix holds, 3 distinct classroom poses, text_objects [] on both,
  tris 103,444 / 105,846, determinism identical from --with-check. Budget (acceptance 5): s06 226.2 s (0 tracebacks)
  + classroom 38.0 s + dance hall 70.3 s ≈ 5.6 min.

Watch (G3): dance hall per-view render rose to 9.7–13.0 s (s19 slowest); an animated s19 at this rate costs ≈57 min,
so render keys only or lower ray-trace resolution. Watch (G4): PUBLIC_CUT true before any public upload; classroom
clock to 10:08 with unequal hands; keep the hall free of statues and lettering; dance top mid-thigh, drape
ankle-length; bike, crossing and night rules unchanged.
