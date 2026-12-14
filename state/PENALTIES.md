# Penalties (ranked by points lost ÷ fix effort): after loop 19 (Evaluator score 66)

Score 66 = Story 15, Character 18, Animation 11, Look 12, Sound 1, Code 9 (auto score 35; gates G1–G4 pass).

G4 visual check passed. The only words on screen are still the STOP plate on the guard (street sheet "crossing from
across the road" x≈65–97, y≈386–416; front face only) and the school gate sign (school sheet not re-rendered this loop;
school_exterior.json unchanged). The new classroom is wordless: classroom_report text_objects is []. The board holds a
chalk circle and triangle (s10 view x≈15–150, y≈100–170). The shape chart holds a circle, square, triangle and
rectangle in flat colours (s10 x≈233–292, y≈97–147). The pinned drawings are a house, a sun and a flower (s13
x≈610–740, y≈78–110). The clock has hands only, no numerals (back view x≈208–220, y≈664–682; see Watch G4). The room is
invented: generic mint walls, pine desks, teal chairs, with no brand, logo or real school. Harika wears her school
pinafore (no helmet indoors). The classmates wear the same uniform, with girls in pinafore and white tights and boys in
navy trousers. The teacher's skirt reaches her ankles (s10 x≈215–245, y≈190–245). No beat is scary. The crossing signs
are still pictograms (blue plate, white triangle, figure), and Coco is no longer at the crossing. s06 is unchanged
versus best: 208 px differ, max 29 levels, the same 17 sub-pixel clusters as loop 18. The helmet is on in all 8 keys,
and Coco stays on the footpath. PUBLIC_CUT is still false.

1. Look (classroom, new): Line Art turns the small key props black at distance. Harika's open sketchbook reads as a
   dark tray in s13 (x≈715–750, y≈160–170), because the cover, page and doodle are all in props_coll and each gets a
   full-weight outline. The art-table sketchbook and the pencils in their cups read as black blobs (art corner
   x≈738–790, y≈466–486). The same sketchbook is white and pink in the s11 close (x≈160–305, y≈430–500), so only the
   ink is wrong (−0.5, very low). Fix: keep only the sketchbook cover, the pencil cup and the chart rim in
   props_coll. Leave the page, the doodle and the pencils un-inked, or give the classroom Line Art a thickness that
   falls off with camera distance.
2. Code: (a) Report provenance is half paid. street_report and classroom_report now carry determinism written by
   --with-check, and the Evaluator's re-run of --check gives classroom [466, 105,846] ×2 and street [473, 59,804] ×2,
   both identical. bedroom_report.json still carries the hand-pasted "determinism_note", and
   school_exterior_report determinism is still null. (b) "Colours match style" is still False for classmate_2,
   classmate_4, guard and teacher (metrics.json). (c) s06 still builds the crossing off-camera (tris 49,674), at a
   cost on every street shot. (d) The lineup render time is still in no report (−1, low). Fix: re-render bedroom and
   school_exterior with --with-check and delete the hand-written key. Move the teacher, guard and school_trousers
   colours into style.json outfits. Let build_shot skip crossing objects outside the shot's x-range (layout.json).
   Have render_set write the lineup's render_s.
3. Look (school, old #5; G3 watch): Line Art reaches set architecture. school_exterior_report key_props_line_art
   lists door, gate_pillar and porch_roof besides sign_rim and bike_hoop, so the outline weight jumps (yard view
   x≈595–632 and 805–835, y≈368–530) (−0.5, very low). Fix: keep only sign_rim and bike_hoop in props_coll.
4. Look/Character: the jaw shadow-beard band (old #4) is still on every face. It shows on Harika in the street kerb
   view at x≈535–553, y≈105–112 (a darker band from cheek to chin inside the helmet strap). In the lineup it shows on
   the guard (x≈162–185, y≈160–167), classmate_1 (x≈372–422, y≈225–240) and the teacher (x≈1275–1322, y≈170–182)
   (−0.75, low). Fix: lift the skin shadow floor under the chin (shadow_lift on skin_*) and backface-cull the inner
   neck band, once in toon.py.
5. Look (classroom, new): the uniform shell breaks on the back in the 50 mm s11 close. A pale mint blob sits on the
   white shirt below the ponytail (x≈392–420, y≈430–465). The pinafore's back top edge is stepped like a castle wall
   (x≈380–455, y≈478–492). White shirt tabs and a skin wedge poke out at the pinafore sides (x≈335–350, y≈521–541 and
   x≈447–470, y≈541–556). The same notch shows on the classmates in s13 (x≈620–632, y≈145–165) (−0.5, low). Fix:
   keep toon shadows on white cloth in the base hue (no wall-colour tint under the classroom grade), close the back
   bib's top edge loop, and push the shirt shell 3 mm inside the pinafore at the side seams.
6. Staging (classroom, new; with old #8): every child stands in the rest A-pose in the aisles. Harika is not seated
   at her desk and is not drawing. In s11 her near arm hangs beside the desk and ends in a rounded stub with no hand
   (x≈245–280, y≈506–536). s10–s13 are Harika drawing in class with classmates seated (−1, medium). Fix: add a "sit"
   pose (hips at chair_seat_z 0.34, knees 90°, forearms on the desk) and a "draw" variant for Harika (pencil hand on
   the page, head tilted 15° down). Seat the cast on the chairs that build_desks already places. Give the hands a
   mitten shape with a thumb in the close shots.
7. Look (classroom, new): the door is a flat brown slab with no frame, skirting break or handle (art corner
   x≈578–648, y≈340–494). The easel legs poke into the corner of the back view (x≈450–480, y≈808–864). The cubby
   shelf fills the right third of the art-corner view (x≈803–960, y≈438–576) (−0.5, low). Fix: add a door frame and
   a knob, move the back-view camera to x≈3.4 or the easel 0.4 m toward the wall, and aim the art-corner camera at
   the table rather than along the shelf.
8. Look (street, new): the pictogram figure is a head on a bar with no legs, so the sign reads as "!" (a generic
   warning sign) rather than a walking person (kerb view x≈773–786, y≈33–55; s08 wide x≈48–60, y≈72–88) (−0.25,
   very low). Fix: add two leg boxes at ±15° and one forward arm on each face. The crossing uses no rng, so s06 stays
   unchanged.
9. Look (street, old #6): the centre-line dashes still run through the zebra ("crossing from across the road"
   x≈247–293, y≈481–494; s08 wide x≈197–227, y≈180–185) (−0.25, very low). Fix: skip road_dash where
   |x − crossing.x| < stripe span/2 + stop_line_back_m.
10. Look (classroom, new): the chart triangle is pale yellow on cream paper and nearly vanishes (s10 x≈244–258,
    y≈145–163) (−0.25, very low). Fix: darken shape_triangle to ≈#E9B25A or give it the chart rim ink.
11. Look (street, old #14): the bollards stand on the kerb lip and read as standing in the gutter ("crossing from
    across the road" x≈148–293, y≈467–576) (−0.25, very low). Fix: yb = side·(rw/2 + 0.45).
12. Character (guard, old #7): the plate covers his face in 3/4 (his head cuts the P of STOP at x≈65–97,
    y≈386–416), and the side-view pole still runs through him (lineup x≈139–254, y≈1160–1420) (−0.5, low). Fix:
    carry the grip forward and out to the traffic side (hold_fwd_m ≈0.15, hold_tilt_deg ≈12, plate 0.25 m lateral of
    the head), and extend sign_profile_clearance to a 3/4 view and the pole-versus-body gap.
13. Staging (street and school, old #8): Harika stands beside a bike that stands upright on its own, with no
    kickstand (street s08 wide bike x≈72–118, y≈151–230; kerb view x≈480–610, y≈128–228, near arm hanging at
    x≈507–530, y≈128–155) (−0.5, low). Fix: a "straddle_stop" pose in rider.py (one foot down, hands on the grips,
    bike leaning 8° onto that foot) for the street and school places.
14. Look (bedroom, night polish, old #9): the lamp rings are cut flat at the sill (s32 x≈538–627, y≈704–707), Coco's
    head sinks into the night floor (s31 x≈310–400, y≈760–860), and there is no warm lamp-side rim on Harika or Luna
    (−0.5, low). Fix: an ellipse per ring under the sill, pet grade shadow_lift ≈0.15, and a warm rim at blue_night.
15. Look (bedroom reverse angle, old #10): there is no front wall, so the reverse view shows sky past the floor
    (x≈770–960, y≈306–470) (−0.5, low). Fix: wall_front with skirting and a "fourth_wall": "auto" flag.
16. Look: Line Art clutter on outfits (old #11) is unchanged in the lineup: the bib "v" tick, bib tabs, waist dashes,
    cuff blobs, the jagged vest top edge and the red ticks on the teacher's drape (−1, low–medium). Fix: no-crease
    on outfit shell top rings and the bib edge, crease off on outfit shells, and close the vest's top edge loop.
17. Look (school yard, old #13): the open left gate leaf crosses classmate_1's face (x≈670–700, y≈460–469), and the
    classmates stand in the rest pose (−0.25, low). Fix: place them at y ≥ 5.5 or cut the leaf angle, and use a
    mid-stride walk pose.
18. Character (classmates, old #17, raised): the faces are clones of Harika's, and the classroom makes it worse. In
    s13 three girls share the same face, dark hair and pinafore (x≈500–620, y≈100–260 and x≈835–870, y≈120–215), so
    Harika cannot be picked out in her own class shot. In s10 the two backs at x≈0–50 and x≈350–430 are the same
    ponytail (−1, low–medium). Fix: seed eye spacing and face width ±5% plus brow shape, add two hair styles (plaits,
    short bob) and one accessory per seed (hair clip, glasses, bangle). Give Harika one signature item (her
    ponytail ribbon in her colour) that no classmate has.
19. Character (teacher, old #16, raised): s10 is the teacher's shot, and she still wears a red T-shirt over a tube
    skirt, with no pallu, no pleats and no visible bun from the front (s10 x≈200–262, y≈130–245). From the front she
    does not read as a teacher in a sari (−1, medium). Fix: add a pallu from the left shoulder to the right hip with
    teacher_border trim and 3–4 front pleats, and widen the bun so it shows past the head silhouette.
20. Animation (s06, old #12): the ponytail is rigid and the backpack is static in all 8 keys (yellow pack x≈130–137,
    y≈105–125) (−1.5, medium). Fix: a damped ponytail spring with ≈2 frames of lag, and a 0.5–1 cm backpack bounce on
    the pedal phase.
21. Look/Story (bedroom window, s01, old #15): the roofscape is one thin band (s32 x≈580–657, y≈632–644), with no
    roofs and no sun or moon disc in view (−0.5, low–medium). Fix: x_near ≈−3 m, top_z 0.8–2.3 for 2–3 house faces,
    pitched tile roofs, and aim the disc and moon into the window frustum.
22. Character (Luna, old #18): the side-view eye is a sliver (luna_turnaround x≈806–812, y≈88–97), the sitting tail
    is a stick with an open cap (luna_poses x≈585–615, y≈185–215), and the tail-wave panels barely differ (−1.5
    together, low). Fix: as before.
23. Look (s06, old #19): the skirt side-seam notch cuts the near tights leg (1134: x142, y143–145), and the Z-step at
    the top of the white remains (1098: x149, y138) (−0.5, low). Fix: 1 Corrective Smooth iteration on the skirt.
24. Look (bedroom, old #20): the sun patch is a flat parallelogram cut by the shelf (s01 x≈265–410, y≈60–140), and
    the s03 floor patch has no mullion bars (−0.25, low). Fix: project the four panes with a 2-step soft edge.
25. Animation (s06, old #21): Coco's trot is skittery (duty 0.25, slide 1.42 cm), with rigid ears and no head
    counter-bob (x≈260–330, y≈125–175) (−0.5, medium). Fix: duty 0.35–0.4, ≈1.0 m stride, ear-flop spring.
26. Small carry-overs, each −0.25, low:
    - Coco's tag is invisible, and the side ear shows a dark ring.
    - The tights outline is grey at shot distance (s06 1098/1134, x152–154, y142–150).
    - The pale-blue strap stub shows behind the neck, and the fringe wedge sits under the rim lip.
    - The skirt hem has dark tabs, and the s06 spokes are pale and un-inked.
    - The U viseme is a dot, and there are no brow panels on the expression sheet.
    - Luna's legs are stilts, and the chest patch floats in stretch.

Not ranked: from the front Harika's hair reads as a cap bob (−1). s01–s03, s08–s14 and s31–s32 exist only as set
sheets, and no shot outside s06 is rendered (~−16). Harika has no in-bed, stretch, stop-with-foot-down, bell, seated or
drawing pose. The s32 lamp-off beat is not staged. The dance and evening outfits are missing (~−2). The temp sound is
silent, P5 (−9). Narration n070 is at max_dur. deform_check_m is null for both pets. The cast has no expression sheet.

Resolved this loop (versus loop 18):
- Crossing sign (old #1), acceptance 1. plate_t 0.1 m > 2 × post_r 0.04 m. The post now ends at kh + post_h − 0.02,
  under the plate top, and its 0.04 m radius stays inside the plate's ±0.05 m half-thickness, so no post geometry
  crosses a plate face. The triangle sits at ±0.053 m and the figure at ±0.059 m from the plate centre. The kerb view
  now shows a clean blue plate with the white triangle and the figure and no grey bar (x≈762–800, y≈20–65; loop 18 had
  the post across it at x≈777–782). The s08 wide and the far-side signs are clean too (x≈38–72, y≈66–100;
  x≈383–403, y≈366–395). The figure still reads weakly (#8).
- Coco at the crossing (old #2), acceptance 2. street.json sheet.places is now harika and guard only. Coco is gone
  from all four street views, and shots.json is untouched (s08 cast [harika, crossing_guard]).
- Classroom set, acceptance 3. classroom.py (281 lines, functions only, seeded rng = seed + 19) builds a 9 × 8 m room:
  nine desks in three rows with two chairs each, a green board with a chalk circle and triangle, a wordless shape
  chart, the teacher's desk with a plant, three windows in the left wall, a door, an art corner (table, pencil cups,
  paint pots, easel, cubby bins) and pinned drawings. The teacher stands by the chart in s10, and Harika (school
  uniform) stands at her desk with her open sketchbook in s11. Four classmates stand for scale. text_objects is [],
  tris with cast are 105,846 (of 1.5 M), and the lenses follow shots.json (s10 35 mm, s11 50 mm, s13 28 mm). The
  classroom grade is calm and even, mint and cream with teal chairs, and fits the color script. Line Art stays on the
  chart, board frame, sketchbooks, pencils and easel (G3 holds).
- Determinism by code, acceptance 4. classroom_report and street_report carry determinism from --with-check
  ([466, 105,846] ×2 and [473, 59,804] ×2), and the Evaluator's re-run of --check matches both. Code #2(a) is half paid.
- Budget, acceptance 5. s06 226.2 s (0 tracebacks; frames match best) + classroom ≈29 s × 3 + street 22.6 s +
  determinism builds (≈7 s and ≈3 s each) ≈ 5.8 min, within 10 min.

Watch (G3): s06 is 226.2 s (≈5.7 s per frame) and still carries the off-screen crossing (#2c). The classroom sheet
costs ≈29 s per render, and two more set sheets land in loops 20–21, so render each sheet once per loop. The budget
holds only while s06 stays the one animated preview. Keep Line Art off architecture (#3), and keep board_frame the only
inked fixture in the classroom. The classroom is the busiest set so far (105,846 tris, up to 231 Line Art strokes); a
seated class of 5–9 children in s13 roughly doubles the cast tris, which is still far under 1.5 M.
Watch (G4): PUBLIC_CUT must be true before any public upload, and the public school name must be invented. The
classroom clock's two hands form an upright "L" at sheet scale (back view x≈212–218, y≈668–678). Set them to an
asymmetric time such as 10:08 with unequal hand lengths and add four tick dots, so it reads as a clock and not a
letter. Keep the chart, board and pinned drawings to shapes only, with no letters or numbers, even when the s12
top-down page is drawn. Keep the helmet on in every bike frame, Coco on the footpath and Luna naturalistic. When s08 is
animated, Harika crosses only after the guard steps out with the plate up and traffic has stopped. She looks left,
right and left again, and she walks the bike. Keep the guard on the kerb and his pole clear of every child. Keep the
teacher's drape ankle-length and the blouse neckline ≤ 0.045 m. Keep the home shorts knee-length in the bed shots, and
keep the night grade gentle.
