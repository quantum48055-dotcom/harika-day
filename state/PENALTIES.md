# Penalties (ranked by points lost ÷ fix effort): after loop 18 (Evaluator score 66)

G4 visual check passed. The only words on screen are the STOP plate on the guard (street sheet "crossing from across
the road" x≈65–97, y≈386–416; front face only) and the school gate sign. The sign reads "Monte Video" (config
school_sign; school_exterior_report text_objects ["school_sign_text"]), and from the yard its back is a blank panel
(x≈595–830, y≈330–385). The crossing signs are pictograms: a blue plate and a white triangle, with no words. The
street and the school front are invented. They have generic pink and cream blocks, painted gates and round trees, and
nothing from a real street, map or brand. Harika wears her school pinafore with her helmet on in every street and
school view. She waits on the footpath at y = 3.55 m (the kerb is at 2.5 m), not on the road (street sheet x≈480–610,
y≈80–228). The guard stands on the opposite kerb at y = −2.95 m with his plate up, and his pole crosses no child.
Coco is calm on the footpath. Classmates wear the same age-appropriate uniform. The bedroom is unchanged apart from
the lenses: the drawings and book spines are still wordless, and Luna and Coco are calm. s06 is effectively unchanged
versus best. 208 px differ, in 17 sub-pixel clusters of up to 37 px (max 29 levels; the largest is at contact sheet
x135–141, y188–197). The helmet is on in all 8 keys, and Coco stays on the footpath. PUBLIC_CUT is still false.

1. Look (street, new): the crossing-sign post runs through the middle of the plate and hides the walking figure. The
   post (r 0.04 m, 0.08 m across) is thicker than the plate (0.03 m). The triangle sits 0.005 m off the plate face,
   and the figure's head and body sit inside the post radius, so both faces read as a triangle with a grey bar
   through it. Evidence: street sheet kerb view, post across the plate face at x≈777–782, y≈21–63, and s08 wide at
   x≈52–57, y≈66–98 (−0.5, very low). Fix: make the plate 0.1 m thick, or mount it on the road side of the post. Put
   the triangle and figure at ±(plate_t/2 + 0.003) from the plate centre, and end the post 0.02 m under the plate
   top.
2. Story (street sheet, new): Coco is at the crossing (s08 wide x≈0–80, y≈195–261), but s07 sends him back home and
   the s08 cast is [harika, crossing_guard] (−0.5, very low). Fix: drop coco from street.json sheet.places, or give
   the s06/s07 views their own places.
3. Code: the loop 16–17 debt is paid (see Resolved), but four smaller items remain. (a) Report provenance:
   bedroom_report.json carries a hand-pasted "determinism_note" ("views changed after"). render_set.main never
   writes that key, so the determinism block in the report does not come from the run that rendered the sheet. In
   street_report and school_exterior_report, determinism is null. The Evaluator re-ran --check, and every build is
   identical: bedroom 240/38,106 ×2 at dawn and bright_morning and 246/38,284 ×2 at blue_night, street 488/67,772
   ×2, school 255/63,736 ×2. (b) "Colours match style" is still False for classmate_2, classmate_4, guard and
   teacher (metrics.json). (c) s06 now builds the crossing off-camera: set_objects is 343 → 377 and tris 48,594 →
   49,674, which costs time on every street shot. (d) The lineup render time is still in no report (−1, low). Fix:
   render every sheet with --with-check, so the report is written by code, and delete the hand-written key. Move
   the teacher, guard and school_trousers colours into style.json outfits. Let build_shot skip crossing objects
   outside the shot's x-range (layout.json), or put them in a separate collection excluded from s05–s07. Have
   render_set write the lineup's render_s.
4. Look/Character: the jaw shadow-beard band (old #2) is still on every face. It shows on Harika in the new street
   kerb view at x≈530–560, y≈104–111 (a darker band from cheek to chin inside the helmet strap ring). In the lineup
   it shows on the guard at x≈162–185, y≈160–167, on classmate_1 at x≈372–422, y≈225–240, and on the teacher at
   x≈1275–1322, y≈170–182 (−0.75, low). Fix: lift the skin shadow floor under the chin (shadow_lift on skin_*) and
   backface-cull the inner neck band, once in toon.py.
5. Look (school, new; G3 watch): Line Art reaches set architecture. school_exterior_report key_props_line_art lists
   door, gate_pillar and porch_roof besides sign_rim and bike_hoop. The pillars are inked while the walls and block
   are not, so outline weight jumps (yard view x≈595–632 and 805–835, y≈368–530; front wide x≈160–180 and 270–285,
   y≈135–212) (−0.5, very low). Fix: keep only sign_rim and bike_hoop in props_coll. G3 allows ink on characters and
   key props only.
6. Look (street, new): the centre-line dashes run through the zebra. They show between the stripes in "crossing from
   across the road" at x≈247–293, y≈481–494, and in s08 wide at x≈197–227, y≈180–185 (−0.25, very low). Fix: skip
   road_dash where |x − crossing.x| < stripe span/2 + stop_line_back_m. It uses no rng, so s06 stays unchanged.
7. Character (guard): the plate now covers his face in 3/4. In "crossing from across the road" his head cuts the P
   of STOP (x≈65–97, y≈386–416). In s08 wide only the red back of the plate shows beside his head (x≈337–347,
   y≈98–115). The side-view pole still runs through him (old #7): lineup x≈139–254, y≈1160–1420, with the pole
   foot on his shoe in 3/4 at x≈235–245, y≈880–895 (−0.5, low). Fix: carry the grip forward and out to the traffic
   side (hold_fwd_m ≈0.15, hold_tilt_deg ≈12, plate 0.25 m lateral of the head). Extend sign_profile_clearance to
   a 3/4 view and to the pole-versus-body gap.
8. Staging (street and school, new): Harika stands in the rest A-pose next to a bike that stands upright on its
   own, with no kickstand and no hand on it. Evidence: street s08 wide bike x≈72–118, y≈151–230; kerb view bike
   x≈480–610, y≈128–228, with her near arm hanging out at x≈507–530, y≈128–155; school wide bike x≈188–222,
   y≈190–225. s08 asks for "stops at the curb with one foot down" (−0.5, low). Fix: add a "straddle_stop" pose to
   rider.py (one foot down, hands on the grips, bike leaning 8° onto that foot) and use it in the street and school
   sheet places. Otherwise add a kickstand and lean.
9. Look (bedroom, night polish, old #3) is unchanged. (a) The wall lamp rings are cut flat at the sill: s32
   x≈538–627, y≈704–707. (b) Coco's head sinks into the night floor, so only the outline separates it (s31
   x≈310–400, y≈760–860). (c) There is no warm lamp-side rim on Harika (s32 x≈850–960, y≈685–864) or on Luna
   (−0.5, low). Fix: as before, a per-ring ellipse under the sill or a fade above sill−0.1 m, pet grade shadow_lift
   ≈0.15, and a warm rim at blue_night.
10. Look (bedroom reverse angle, old #4): there is still no front wall. The reverse view shows sky past the floor
    (x≈770–960, y≈306–470), and the door frame stands against the sky (x≈700–760, y≈345–470) (−0.5, low). Fix: add
    wall_front and its skirting, with a "fourth_wall": "auto" flag that hides it only when the camera is inside its
    half-space.
11. Look: Line Art clutter (old #5) is unchanged in the lineup. classmate_1 has the bib "v" tick at x≈380–410,
    y≈300–320, classmate_3 has bib tabs at x≈900–945, y≈295–310, and there are trouser waist dashes at
    x≈520–620/1080–1150, y≈300–305. Harika has the waist dash and cuff blobs (x≈725–790, y≈310). The vest top edge
    is jagged (x≈145–198, y≈1225–1245), and the teacher's drape has red ticks (x≈1265–1329, y≈1280–1300)
    (−1, low–medium). Fix: no-crease on the outfit shell top rings and the bib edge, crease off on outfit shells, a
    higher geometry threshold, and close the vest's top edge loop.
12. Animation (s06, old #6): the ponytail is rigid and the backpack is static in all 8 keys (yellow pack x≈130–137,
    y≈105–125) (−1.5, medium). Fix: add a damped ponytail spring with ≈2 frames of lag, and a backpack bounce of
    0.5–1 cm on the pedal phase.
13. Look (school yard view, new): the open left gate leaf swings across classmate_1. Its top rail crosses her face
    at x≈670–700, y≈460–469 (the leaf spans x≈630–700, y≈458–545). Both classmates stand in the rest pose rather
    than walking in (−0.25, low). Fix: place the classmates at y ≥ 5.5 past the leaf swing, or cut the leaf's open
    angle, and use a mid-stride walk pose for them.
14. Look (street, new): the bollards stand on the kerb lip, so they read as standing in the gutter ("crossing from
    across the road" x≈148–293, y≈467–576) (−0.25, very low). Fix: put them at yb = side·(rw/2 + 0.45).
15. Look/Story (bedroom window, s01, old #8): the roofscape is still one thin band. In s32 the window shows a dark
    maroon line over a green band (x≈580–657, y≈632–644). No roof shapes and no sun or moon disc are in view, and
    s01's crane down from the rooftops has no exterior (−0.5, low–medium). Fix: as before, bring x_near to ≈−3 m and
    raise top_z to 0.8–2.3 for 2–3 house faces. Use pitched tile roofs, aim the disc and moon into the window
    frustum, and add an outer facade.
16. Character (teacher, old #9): the "practice sari" is still a T-shirt over a tube skirt, with no pallu and no
    pleats (lineup x≈1224–1372, y≈190–395). The bun shows only in side and back (−0.75, medium). Fix: add a pallu
    from the left shoulder to the right hip with teacher_border trim and 3–4 front pleats, and widen the bun.
17. Character (classmates, old #10): the faces are clones of Harika's, and the school sheet makes it plain.
    classmate_1 and classmate_3 walk in side by side in the same pinafore with the same face (yard view
    x≈662–730, y≈445–515). classmate_2 and classmate_4 are near-identical in the lineup (x≈501–646 vs 1033–1174)
    (−0.5, low–medium). Fix: seed eye spacing and face width ±5% plus brow shape, add one more hair style, and give
    each seed one accessory.
18. Character (Luna, old #11–#13): the side-view eye is a sliver on the front contour (luna_turnaround x≈806–812,
    y≈88–97). The sitting tail is a stick with an open cap and ink ticks (luna_poses x≈585–615, y≈185–215). The
    tail-wave panels barely differ (≈7 px) (−1.5 together, low). Fix: as before, move the eye forward and out, taper
    the tail tip and lift it to +0.01, turn crease ink off on the tail, and render the wave panels from 3/4 front or
    add tail_elev.
19. Look (s06, old #14): the skirt side-seam notch cuts into the near tights leg (1134: x142, y143–145), and the
    Z-step at the top of the white is still there (1098: x149, y138) (−0.5, low). Fix: 1 Corrective Smooth
    iteration on the skirt, or crease ink off on the side-panel edge.
20. Look (bedroom, old #15): the sun patch is still a flat parallelogram cut off by the shelf (s01 x≈265–410,
    y≈60–140), and the s03 floor patch has no mullion bars (−0.25, low). Fix: project the window's four panes and
    give the patch a 2-step soft edge.
21. Animation (s06, old #16): Coco's trot is skittery (duty 0.25, subframe slide 1.42 cm), his ears are rigid, and
    there is no head counter-bob (Coco x≈260–330, y≈125–175) (−0.5, medium). Fix: duty 0.35–0.4 with a ≈1.0 m
    stride, an ear-flop spring and head counter-rotation.
22. Small carry-overs, each −0.25, low:
    - Coco's tag is invisible, and the side ear shows a dark ring.
    - The tights outline is grey at shot distance (s06 1098/1134, x152–154, y142–150).
    - The pale-blue strap stub shows behind the neck, and the fringe wedge sits under the rim lip.
    - The skirt hem has dark tabs, and the s06 spokes are pale and un-inked.
    - The U viseme is a dot, and there are no brow panels on the expression sheet.
    - Luna's legs are stilts, and the chest patch floats in stretch.

Not ranked: from the front Harika's hair reads as a cap bob (−1). s01–s03, s08, s09 and s31–s32 exist only as set
sheets, and no shot outside s06 is rendered (~−16). Harika has no in-bed, stretch, stop-with-foot-down or bell pose.
The s32 lamp-off beat is not staged. The dance and evening outfits are missing (~−2). The temp sound is silent, P5
(−9). Narration n070 is at max_dur. deform_check_m is null for both pets. The cast has no expression sheet.

Resolved this loop (versus loop 17):
- Code debt (old #1), acceptance 1. run_eval G2 reads the alias map once (story_io.cast_alias() before the shot
  loop) and calls story_io.resolve_cast(cast, alias) per shot, with no alias lookup of its own. render_set.py has no
  VIEWS or PLACES. sheet_spec() reads views, places, outfits, helmets, props and check_tods from each set's JSON
  "sheet", and a view naming a shot takes that shot's lens_mm. The bedroom now renders at 24/50/35/50/35 mm
  (s01/s02/s03/s31/s32 = shots.json), street s08 at 35 mm, and school s09 at 28 mm. README documents --with-check,
  the blue_night grade, the guard's stop_sign.profile_clear_m and grip props, the crossing and the school front.
- Bedroom determinism, acceptance 2: check() builds set + cast at dawn, bright_morning and blue_night. On the
  Evaluator's re-run it gives [240, 38,106] ×2, [240, 38,106] ×2 and [246, 38,284] ×2, all identical, so the night
  lamp rings are now covered.
- s08 crossing, acceptance 3 (with #1, #2, #6 and #8 open). The zebra has 4 stripes at x = 45 m with stop lines
  3.6 m back on each approach. There are two pictogram signs and three bollards per side, and text_objects is [].
  Harika (school + helmet) waits on the footpath, and the guard stands on the opposite kerb with his plate.
  street_report tris_max is 67,772. s06 still builds (0 tracebacks), and its frames match best (above).
- s09 school front, acceptance 4. The only text object is school_sign_text = "Monte Video", and PUBLIC_CUT switches
  it to public_cut_school_sign (school_exterior.sign_text). Tris are 63,736 with the cast. The gate is open, and
  two classmates are inside facing the yard. Nothing else identifies the school.
- Render budget, acceptance 5: s06 268.3 s + street 31.1 s + school 35.6 s + bedroom 48 s ≈ 383 s, plus the
  determinism runs (≈7 s each), ≈ 6.6 min, within 10 min.

Watch (G3): s06 is 268.3 s (≈6.7 s per frame) and now carries the off-screen crossing (#3c). Three more set sheets
land in loops 19–21. At ≈35 s per sheet the budget holds only while s06 stays the one animated preview. Keep Line
Art off architecture (#5). The night grade multiplies every toon material, so check that emissive props stay out of
it in new sets.
Watch (G4): PUBLIC_CUT must be true before any public upload. Check that the public school name is an invented one.
Keep the helmet on in every bike frame, Coco on the footpath and Luna naturalistic. When s08 is animated, Harika
crosses only after the guard steps out with the plate up and traffic has stopped. She looks left, right and left
again, and she walks the bike, or rides only if the beat sheet says so. Keep the guard on the kerb and his pole clear
of every child. Keep the crossing signs and the school wordless apart from the gate sign. Keep the teacher's drape
ankle-length and the blouse neckline ≤ 0.045 m. Keep the home shorts knee-length in the bed shots, and keep the
night grade gentle.
