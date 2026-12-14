# Penalties (ranked by points lost ÷ fix effort): after loop 24 (Evaluator score 69)

Score 69 = Story 18, Character 19, Animation 11, Look 11, Sound 1, Code 9 (auto score 35; gates G1–G4 pass; last kept 69,
keep threshold 64; best 70).

Coordinates are view-local (x, y inside that view's 480×270 frame). Only the garden (all six views) and the dance hall
door view changed this loop (the other five dance hall views are pixel-identical to loop 23). Items from sheets not
re-rendered (street, school, bedroom, lineup, pets, classroom, music room) keep their earlier citations.

G4 visual check passed. The new views are wordless (text_objects [] for garden and dance_hall). The sketchbook's open
pages are blank pink, no marks or lettering; the door view is a plain door, frame, bench and two bell straps. No logos,
flags, religious objects or real places. Harika wears the lavender home kurta in the garden; Luna sits calmly on the
wall cap (~1.1 m) in s28, not a peril beat. s06 unchanged: helmet on, Coco on the footpath, no traceback in s06.log.
Watch items: PUBLIC_CUT still false; classroom clock still an "L"; street STOP plate and school sign remain the only
words.

Acceptance (loop 24): 1 fail (cast shadows now on the lawn and the lit lawn is base colour, but no contact shadow under
Harika's feet: s27 feet x≈265–315, y≈195–212 still hover; s26 has only her long cast streak touching the left heel,
x≈160–230, y≈195–225). 2 pass, weak (cam (−0.6, 3.6, 1.0) looking +x along the cap, lens 50 = shots.json; Luna against
the sky x≈148–215, y≈45–135, centre just right of the left-third line; she sits rather than walks). 3 partial, counted
fail (whole door with frame at about 3/4, x≈292–355, y≈16–190; both straps whole, x≈160–240, y≈168–182; no figure; but
the bench's left end runs off the frame, x=0, y≈165–218). 4 fail (floor_contact_cm and run_eval's worst/off-floor list
work, but only the garden and dance hall reports carry it; bedroom, classroom, music_room, school_exterior and street
cast entries have none, and run_eval skips them silently). 5 pass (33 shots contiguous, 300.0 s; all 31 lines inside
their shots at ≥ 0.5 s/word, n070 and t170 exactly 0.5, n290 ends on its shot's last frame; garden and dance hall
determinism identical; preview 264.6 s s06 + 94 s sets ≈ 6 min; s06 builds clean).

1. Look (garden shadows, old #1 remainder): cast shadows exist now, but there is no contact shadow under anyone (s27
   Harika x≈265–315, y≈195–212; s27 Coco paws x≈65–115, y≈205–215). The cast shadows are hard olive slabs (s25
   x≈310–480, y≈165–270; s29 x≈250–480, y≈150–230; s30 x≈380–480, y≈160–270) in the old lawn colour (144,153,97), not a
   warm mauve-amber. The lit lawn jumped to a flat bright green (145,184,97): at the same pixels saturation 0.37→0.47
   and value 0.60→0.72 against loop 23, with no golden key warmth on the ground and no value gradient. This drifts
   toward the brighter, flat picture-book look that Part D rules out (−0.75, low). Fix: contact shadows on the sun (or
   a soft dark disc under each placed character), shadow_tint into the lawn shadow, ramp_stop_scale ≈0.55 so lit lawn
   sits between the old olive and the base, warm key multiply, lawn gradient toward the wall.
2. Code (acceptance 4 remainder + old #6): floor_contact_cm is missing from five set reports (16 placements), and
   run_eval treats missing as fine, so "worst −3.05" covers two sets. The values it found are not acted on: Coco −2.13
   and Luna −3.05 sink into lawn and wall cap; all four dance hall classmates read exactly −2.0, hidden by the strict
   > 2 cm test. No hand-to-prop or palm-to-palm measure yet. Old list still open: bedroom determinism_note,
   school_exterior determinism null, "colours match style" False for classmate_2/4, guard, teacher; s06 builds the
   off-camera crossing; lineup render_s missing (−1, low). Fix: re-run the five older sets; count a missing value as a
   failure; lift the pets by their measured sink; find the classmates' 2 cm (sole offset?).
3. Look/Staging (garden framing, old #4 + #2 remainders): s28 now reads (paid in part) but the lower half is two flat
   wall faces (x≈0–450, y≈150–270), the tree trunk is a brown bar on the right edge (x≈450–480, y≈0–270) and a marigold
   pot is cut at the bottom (x≈280–360, y≈200–270). s27 canopy still a cut blob top right (x≈370–480, y≈0–30); s26 house
   corner still a pink slab with a pink smudge (x≈100–132, y≈20–130; also s25 x≈115–130, y≈75–165) (−0.5, low). Fix:
   s28 target 0.3 m left of the trunk, pot out of frame; s26 cam 0.4 m right; GI clamp for the smudge (#8).
4. Look/Story (dance hall door view, old #3 remainder): bench left end cut at x=0 (y≈165–218); the left 60 % is bare
   flat pink wall (x≈0–290, y≈0–165); a pale panel floats at the right (x≈382–480, y≈118–175) and reads as a cut ledge.
   The floor strap still reads as a dark stick from s15 (x≈255–280, y≈200–208) and the mirror corner (x≈296–322,
   y≈218–228) (−0.25, low). Fix: pan 0.5 m toward the bench end so it sits whole; barre or window on the left wall.
5. Story (garden beats, old #5): the sketchbook is now an open pink book on the cap and reads as one in s27 (x≈155–190,
   y≈100–110), only as a pink card in the wides (s25 x≈203–222, y≈112–118; s29 x≈32–68, y≈116–127); its pages are blank
   and Harika never holds it. s29 still has no floating drawings; s28 Luna sits instead of walking and hopping down;
   the finale is still in the home kurta (−1, medium). Fix: 4–6 Grease Pencil drawing cards orbiting her in s29/s30;
   pencil lines on the pages; cat_walk clip on the cap; the evening outfit.
6. Story/Staging (music room, old #7): unchanged. Palms at the chin read as praying (s20 x≈225–280, y≈75–245); s21
   cuts her head (x≈100–200, y=0) and shows a tanpura neck slice (x≈350–375, y≈0–270); Coco's head touches her feet in
   the overview (x≈190–225, y≈185–205) (−1.25, low–medium).
7. Look (s04 breakfast, old #8): flat cool-grey wall (x≈0–250, y≈0–200), grey shadow wedges (x≈270–480, y≈130–270),
   uninked table and chairs, cut foreground chair (x≈0–150, y≈175–270) (−0.75, low).
8. Character/Look (music room pets, old #9): Coco's sit blobby at the hip (s23 x≈180–200, y≈180–230); Luna cropped at
   the ears in s22 (x≈165–260, y=0); pink wall smudges (s20 x≈385–440, y≈130–200) (−0.75, low).
9. Character (hands, old #10): pataka hands brown boxes, darker than the arm (garden s26 x≈190–200, y≈113–130 and
   x≈285–295, y≈115–130, re-seen; dance hall s16 x≈150–168, y≈62–92); her hand covers the boy's face (s16 x≈300–318,
   y≈65–90); cut hand at s16 top-right (x≈465–480, y≈0–35); teacher's chin clap reads as namaste (−0.75, low).
10. Story (dance hall, old #11): teacher 1.1 m from her block; mat, block and stick empty (mirror corner x≈385–460,
    y≈176–211) (−0.25, very low).
11. Staging (classroom, old #12): no one seated; draw_reach hand ~25 px above the sketchbook (s13 x≈315–362,
    y≈120–156); s11 near arm with no hand (x≈295–340, y≈130–265) (−1, low–medium).
12. Character (classroom s13, old #13): classmate_1's raised arm reads as a second head (x≈362–378, y≈107–140) (−0.5).
13. Staging (s15, old #14): two foreground heads cropped (x≈130–165, y≈205–270; x≈235–280, y≈240–270), left children
    merge (x≈20–55, y≈150–250), her head overlaps the teacher's skirt (x≈198–228, y≈145–185) (−0.5, low).
14. Character (aramandi, old #15): toe-out still 48.8° (wants 80–90); kneel from the mirror corner (x≈255–290,
    y≈160–205); hover in the garden (#1) (−0.25, low).
15. Look (s19, old #16): foreground black disc (x≈0–155, y≈160–270), soft uninked mirror image (−1, medium).
16. Look (dance hall, old #17): pink window-wall blotch (s15 x≈150–162, y≈110–127) (−0.25, low).
17. Look (G3 watch, old #18): school_exterior inks door, gate_pillar, porch_roof (−0.5, very low).
18. Look/Character (old #19): jaw shadow-beard band under side/top light (street, lineup) (−0.75, low).
19. Look (classroom, old #20): mint blob below the ponytail, stepped bib back; flat slab door, easel legs, cubby; reuse
    the dance hall door frame (−1, low).
20. Character (old #21): classmate faces are clones (s16 x≈10–80 and x≈345–390, y≈85–235) (−1, low–medium).
21. Character (teacher, old #22): T-shirt over a tube skirt, no pallu or pleats (s17 x≈315–390, y≈40–270) (−1, medium).
22. Look (small, old #23): pale chart triangle; street "!" pictogram, zebra dashes, bollards; guard plate over his
    face, pole through him (−1.5, very low–low).
23. Staging (old #24): bike upright with no kickstand; no straddle_stop pose (−0.5, low).
24. Look (bedroom, old #25): lamp rings cut at the sill, Coco's head sinks into the floor, flat sun patch (−1.25, low).
25. Look (outfits, old #26): Line Art clutter on shells; dance top hem bar (s16 x≈205–275, y≈212–220); garden kurta hem
    bar, re-seen (s27 x≈265–330, y≈170–178) (−1, low–medium).
26. Look (school yard, old #27): gate leaf crosses classmate_1's face; yard classmates in rest pose (−0.25, low).
27. Animation (s06, old #28): rigid ponytail, static backpack (−1.5, medium).
28. Look/Story (s01, old #29): roofscape a thin band, no disc or moon (−0.5, low–medium).
29. Character (Luna, old #30): sliver eye, stick tail, flat tail-wave panels; tail hidden in s28 (−1.5, low).
30. Look (s06, old #31): skirt seam notch and Z-step (−0.5, low).
31. Animation (s06, old #32): Coco's trot skittery (−0.5, medium).
32. Small carry-overs, each −0.25, low: Coco's tag and ear ring, grey tights outline, strap stub, fringe wedge, skirt
    hem tabs, pale spokes, U viseme dot, missing brow panels, Luna's pink chest and muzzle blobs (s28 x≈190–215,
    y≈60–100).

Not ranked: front hair reads as a cap bob (s16 x≈210–265, y≈77–110; garden s27 x≈265–310, y≈50–80) (−1). Only s06 is
rendered; s01–s05, s07–s33 exist only as sheets (~−15). dog_sit is a 2-key clip not rendered as motion. Poses static,
so no beat-grid evidence. Temp sound silent, P5 (−9). No expression sheet. The timing pass is clean on paper (acc. 5)
but nothing beyond s06 plays yet, so it earns no Story or Animation points this loop.

Resolved this loop (versus loop 23):
- s28 composition (old #2, acceptance 2): low camera along the wall top, lens 50, Luna large against the sky on a
  receding cap. Framing remainder in #3.
- Garden cast shadows (old #1 part): sun at 12°, sharper shadows, lit lawn at base colour; shadows now fall on the lawn
  (s25, s26, s29, s30). Contact shadows and lawn drift in #1.
- Door view (old #3 main part, acceptance 3): whole door with its frame at about 3/4, both bell straps whole, no cut
  figure. Bench crop and bare wall in #4.
- Garden overlaps (old #4 part): Coco clear of Harika's legs in s29 (Coco x≈140–185, Harika x≈205–255); Luna off
  Harika's hand in s27 (now x≈402–416, y≈83–108).
- Sketchbook plank (old #5 part): open, cover-coloured book propped on the cap (build_sketchbook, prop_deg 30).
- World-space contact measure (old #6 part, acceptance 4 part): render_set.floor_contact_cm from evaluated meshes after
  placement; run_eval metrics.floor_contact lists Coco and Luna off the floor.

Watch (G3): garden per-view render 4.2–6.5 s (34.5 s), dance hall 8.9–11.8 s (59.4 s); garden line-art key props are
the sketchbook only. Watch (Look, Part D): golden hour must read warm and soft; do not let ramp_stop_scale push lit
ground brighter or more saturated than loop 23's sheets. Watch (G4): PUBLIC_CUT true before any public upload;
classroom clock to 10:08 with unequal hands; no lettering on the sketchbook pages (drawings only); nothing religious in
the garden; if s28's hop down is built, keep it a small soft hop from the cap to a pot or step, not a drop from
1.1 m; dance top mid-thigh, drape ankle-length.
