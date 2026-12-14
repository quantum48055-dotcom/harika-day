# Penalties (ranked by points lost ÷ fix effort): after loop 20 (Evaluator score 66, REVERTED)

Loop 20 was reverted (acceptance check 3 failed and the score only equalled last_kept), so main is still loop 19. These penalties score the rejected patch in state/patches/loop20_rejected.diff (classroom small-prop ink fix, chars/poses.py standing poses, Harika's dance outfit, dance hall + mirror). Loop 21 re-applies it (git apply), fixes #1–#3 below, and scores once.


Score 66 = Story 16, Character 18, Animation 11, Look 12, Sound 1, Code 8 (auto score 35; gates G1–G4 pass).

Coordinates are view-local (x, y inside that view's 480×270 frame) unless marked "sheet". Items carried over from
sheets that were not re-rendered this loop (street, school, bedroom, lineup, pets) keep their loop-19 citations, and
those are in sheet coordinates.

G4 visual check passed. The dance hall is wordless. text_objects is [], and nothing on the mirror, walls, mat or shoe
rack reads as a letter, number, logo or statue. The hall is invented: a generic plank floor, cream and peach walls, a
four-panel mirror, ceiling fans and a striped mat. Harika wears the dance practice outfit from style.json, a plum top
(#8E3B5B) and mustard pants, and is barefoot, which is right for the class. The teacher's drape stays ankle-length
(s17 x≈335–390, y≈160–270). The classmates wear the school uniform, girls in the pinafore with white tights. No beat
is scary. However, the "clap" pose reads as arms folded on the teacher and on one boy (#1), which looks stern but not
unsafe. The classroom is still wordless, and its clock still reads as an "L" (back view x≈208–220, y≈70–88; see Watch).
The street sheet was not re-rendered, so the STOP plate and the school sign are still the only words. s06 is unchanged
(tris 49,674): the helmet is on and Coco stays on the footpath. PUBLIC_CUT is still false.

1. Character/Story (dance hall, new): the "clap" pose crosses the forearms. poses.py sends each wrist to target
   x = −0.3 arm-lengths, which mirrors to past the midline, so the arms fold instead of meeting at the palms. The
   teacher reads as arms crossed in s17 (x≈315–385, y≈125–150) and in the mirror-corner view (x≈345–370, y≈128–140).
   s15 is "the teacher claps", and s17 is "an encouraging nod", so the stern fold works against both. Classmate_4
   reads the same way (mirror-corner view x≈45–80, y≈158–170) (−0.5, very low). Fix: put clap's target at
   x ≈ +0.02 (palms just meet at the midline), y ≈ −0.55, z ≈ −0.15, with the elbow pole out and down. Add a
   "clap_open" variant (x ≈ 0.25) so s19 can alternate the two on the beat.
2. Story/Look (dance hall sheet, new; acceptance 3): the door with its frame and knob, and the bench with the ankle
   bells, are built (dance_hall.py build_room and build_furniture) but no view shows them. They sit on the +x wall,
   and every camera looks away from it. From s15 the door is ≈89° off-axis, against a ±37° half-FOV. From the
   mirror-corner view the bench is 57–70° off. The bench-like object in s16 (x≈270–405, y≈165–205) and the
   mirror-corner view (x≈180–245, y≈120–150) is the shoe rack with sandals. The bells, a key story prop for the
   swara and dance beat, are never seen (−0.5, very low). Fix: fill the sheet's empty sixth slot with a "door and
   bench" view, e.g. cam (−3.0, 0.8, 1.5) aimed at (4.8, −1.0, 0.7) at 28 mm. Optionally move the bells onto the shoe
   rack's top shelf, where s15 and s16 can see them.
3. Character (dance hall, new; acceptance 3 partial): adavu_stance reads as sitting on an invisible chair, not
   aramandi. The knees point forward at the camera, the thighs are nearly level, and the feet sit under the knees
   (s16 x≈190–290, y≈190–270; mirror-corner view x≈262–290, y≈160–205; s15 x≈205–235, y≈150–215). The arms end in
   rounded stubs with no hand (s16 x≈148–160 and x≈308–318, y≈118–137) (−0.75, medium). Fix: yaw each thigh out
   60–75° (knee_pole ≈ [1, 0, 0]), keep the heels together with the toes turned out about 90°, and drop 0.12–0.15 m
   with the torso upright. Give the hand a flat-palm mitten (pataka), fingers together and the thumb tucked, aligned
   with the forearm.
4. Staging (classroom, old #6, partly paid): the classmates now vary, with hand_raised, arms_down and hands_behind
   (3 distinct), but no one is seated. Harika's draw_reach hand does not reach the page. In s13 the hand ends at chin
   height beside her face (x≈315–320, y≈120–128), about 25 px above the open sketchbook (x≈325–362, y≈150–156), so it
   reads as hand-to-mouth. In s11 the reaching arm is hidden, and the near arm hangs straight with no hand
   (x≈295–340, y≈130–265). hand_ik_cm = 0.0 only proves the bone reached its own computed target, not the prop
   (−1, low–medium). Fix: compute the draw target from the sketchbook page's world position (a prop anchor in
   classroom.json), stand Harika 0.25 m from the desk edge facing it, and report hand-to-page distance in cm. Swap
   draw_reach to the arm on the s11 camera side. Then add "sit" (hips at chair_seat_z 0.34, knees 90°, forearms on
   the desk) and seat the class as in loop 19 #6.
5. Character (classroom, new): in s13 classmate_1's hand_raised arm reads as a second head. The upper arm goes
   straight up beside the face, the hand hides behind the hair, and the skin-coloured column with a dark top sits
   flush against the real head (x≈362–375, y≈107–135). In s10 the same pose reads fine from behind (x≈40–55,
   y≈150–190) (−0.5, low). Fix: target x ≈ 0.45, y ≈ −0.2 so the arm angles out about 25° from the head with a slight
   elbow bend, and give the hand a skin-tone mitten above the hair line.
6. Staging (dance hall s16, new): classmate_2's face pokes out beside Harika's neck (x≈248–268, y≈98–120) and reads
   as a second head on her shoulder. A dark shoe blob shows between her knees (x≈240–258, y≈212–220). The mustard
   sash sits at the kurta hem and reads as a bar strapped across her legs (x≈205–265, y≈205–215) (−0.5, low). Fix:
   move classmate_2 to x ≈ −1.3, or the s16 camera to x ≈ 0.55. Move the sash to the waist (sash_z at the pelvis top)
   and shorten the practice top to mid-thigh so the stance reads.
7. Code (new + old #2): (a) The README is not current. The sets/ row still lists dance_hall as future work, and
   neither chars/poses.py nor the loop-20 pose engine is mentioned. (b) The pose data lives in a Python dict
   (POSES) rather than in JSON clips, unlike motion/ and the pet clips. (c) hand_ik_cm and foot_ik_cm compare the
   bone tail with the target the same function computed, so they are always 0.0 and check nothing (see #4).
   (d) As before: bedroom_report still carries the hand-written determinism_note, school_exterior determinism is
   null, "colours match style" is still False for classmate_2, classmate_4, guard and teacher, s06 still builds the
   off-camera crossing, and the lineup render_s is still unreported. Credit: classroom and dance_hall determinism are
   written by --with-check, and the Evaluator's re-run of --check matches both (classroom [466, 105,846] ×2,
   dance_hall [338, 102,268] ×2) (−2 in all, low). Fix: update the README sets and chars rows. Move POSES to
   chars/poses.json. Measure IK error from the mesh hand or wrist to a named prop anchor. Then the old #2 list.
8. Look (dance hall s19, new): the over-the-shoulder foreground is a featureless black disc covering ≈17% of the
   frame (x≈0–155, y≈140–270), with no ponytail, ear, shoulder or rim. The mirror image is soft and stair-stepped,
   and it carries no Line Art, so the reflected cast looks like a different style (x≈165–430, y≈45–200). The window
   at the left edge shows grey panes, not sky (x≈0–45, y≈0–120). The mirror does show the class, which is what
   acceptance 3 asks (−1, medium). Fix: raise and move the s19 camera to about (0.55, −0.4, 1.45) so the shoulder,
   the ear and the ponytail with its ribbon frame the left third. Add a warm hair rim light. Raise the
   raytrace/planar-probe resolution to full, and lift the mirror tint and contrast slightly. For ink in the
   reflection, render a mirrored Line Art pass, or accept it and add a soft grade so the difference reads as glass.
9. Staging (dance hall s15, new): two foreground heads are cropped by the bottom edge (x≈128–168, y≈188–270 and
   x≈235–280, y≈222–270). The two children at the left merge into one silhouette (x≈25–70, y≈135–250). Harika's
   head overlaps the teacher's skirt (x≈195–235, y≈110–210), and the mat, seen edge-on, reads as a red bar through
   Harika's legs (x≈185–245, y≈163–172) (−0.5, low). Fix: raise the camera to z ≈ 2.7 and pull it back to
   y ≈ −3.4. Space the back row 1.3 m apart with one step of y stagger. Move the teacher onto her mat, which also
   pays #10.
10. Story (dance hall, new): the teacher stands 1.1 m from her beating block, at (−1.1, 1.3) against (−1.55, 2.35),
    and the mat with the block and stick sits empty in the mirror-corner view (x≈385–460, y≈175–212). s15 and s18
    are about her keeping the rhythm (−0.25, very low). Fix: place her standing on the mat edge with the stick in
    her right hand for s15–s18. A "sit_cross_legged + beat" pose can come later.
11. Look (dance hall, new): a pink blotch sits on the window wall (s15 x≈148–160, y≈108–125; mirror-corner view
    x≈468–480, y≈112–128). It looks like a ray-tracing or probe light leak, not an object (−0.25, low). Fix: enable
    ray-tracing denoise and a fast-GI clamp, or move the planar probe 0.05 m off the glass, then re-check both views.
12. Look (classroom, old #3; G3 watch): Line Art still reaches set architecture. school_exterior's
    key_props_line_art lists door, gate_pillar and porch_roof (yard view, sheet x≈595–632 and 805–835, y≈368–530)
    (−0.5, very low). The dance hall inks mirror_frame, which counts as a framed fixture like board_frame and is
    accepted. Fix: keep only sign_rim and bike_hoop in props_coll.
13. Look/Character: the jaw shadow-beard band (old #4) is still on every face. It shows on Harika in the street
    kerb view (sheet x≈535–553, y≈105–112) and in the lineup on the guard, classmate_1 and the teacher. Harika's
    face in the s16 front light is clean (x≈215–265, y≈50–110), so the band shows only under side or top light
    (−0.75, low). Fix: lift the skin shadow floor under the chin, once in toon.py.
14. Look (classroom, old #5): the uniform shell still breaks on the back in s11. A mint blob sits on the shirt below
    the ponytail (x≈390–410, y≈125–160), the bib's back edge is castle-stepped (x≈355–465, y≈155–186), and shirt tabs
    show at the sides. The same notch shows on the bib front in s13 (x≈25–35, y≈160–175) (−0.5, low). Fix: as
    before.
15. Character (classmates, old #18): the faces are still clones. In the classroom Harika is picked out only by her
    pose (s13 x≈297–320, y≈110–180 beside two near-identical girls). In the dance hall her outfit now sets her apart,
    but the three uniformed girls are the same face and hair in s16 (x≈10–80 and x≈345–390, y≈85–235) (−1, low–medium).
    Fix: as before (seeded face widths, two more hair styles, one accessory each, Harika's ribbon).
16. Character (teacher, old #19): she still wears a red T-shirt over a tube skirt with no pallu or pleats, now in
    s17 at 50 mm, where it is the largest figure on the sheet (x≈315–390, y≈40–270). The bun now reads in profile
    (x≈375–390, y≈70–80) (−1, medium). Fix: as before (pallu from the left shoulder with teacher_border trim, 3–4
    front pleats).
17. Look (classroom, old #7): the door is a flat slab with no frame or knob (art corner x≈98–168, y≈34–188). The
    easel legs poke into the back view (x≈450–480, y≈214–270), and the cubby shelf fills the right third of the
    art-corner view (x≈323–480, y≈132–270) (−0.5, low). Fix: reuse dance_hall's door frame and knob code, and
    re-aim the two cameras.
18. Look (classroom, old #10): the chart triangle is still pale yellow on cream (s10 x≈244–258, y≈127–145)
    (−0.25, very low). Fix: shape_triangle ≈ #E9B25A.
19. Look (street, old #8, #9, #11): the pictogram reads as "!", the centre dashes run through the zebra, and the
    bollards stand in the gutter (sheet citations as in loop 19) (−0.75 together, very low). Fix: as before.
20. Character (guard, old #12): the plate still covers his face in 3/4, and the side-view pole runs through him
    (−0.5, low). Fix: as before.
21. Staging (street and school, old #13): the bike stands upright on its own with no kickstand, and Harika has no
    straddle_stop pose. poses.py now provides the IK scaffolding for one (−0.5, low). Fix: add "straddle_stop" to
    the poses data.
22. Look (bedroom, old #14, #15, #24): the lamp rings are cut at the sill, Coco's head sinks into the night floor,
    there is no front wall in the reverse view, and the sun patch is a flat parallelogram (−1.25 together, low).
    Fix: as before.
23. Look (outfits, old #16): the Line Art clutter on outfit shells (bib tick, tabs, waist dashes, cuff blobs, jagged
    vest edge) is unchanged. The dance top adds a hard rectangular hem line (s16 x≈205–270, y≈168–175)
    (−1, low–medium). Fix: crease off on outfit shells, and close the top edge loops.
24. Look (school yard, old #17): the gate leaf crosses classmate_1's face, and the yard classmates stand in the
    rest pose (−0.25, low). Fix: as before, and give them hands_behind or arms_down from poses.py.
25. Animation (s06, old #20): the ponytail is rigid and the backpack static in all 8 keys (−1.5, medium). Fix: as
    before.
26. Look/Story (bedroom window s01, old #21): the roofscape is one thin band with no disc or moon (−0.5,
    low–medium). Fix: as before.
27. Character (Luna, old #22): the side-view eye is a sliver, the sitting tail is a stick, and the tail-wave panels
    barely differ (−1.5, low). Fix: as before.
28. Look (s06, old #23): the skirt seam notch and the Z-step remain (−0.5, low). Fix: as before.
29. Animation (s06, old #25): Coco's trot is skittery (−0.5, medium). Fix: as before.
30. Small carry-overs, each −0.25, low: Coco's tag and ear ring, the grey tights outline at distance, the strap stub
    and fringe wedge, the skirt hem tabs and pale spokes, the U viseme dot and missing brow panels, Luna's stilt legs
    and floating chest patch.

Not ranked: from the front Harika's hair still reads as a cap bob (s16 x≈210–265, y≈50–110) (−1). Only s06 is
rendered. s01–s03, s08–s19 and s31–s32 exist only as set sheets (~−15). The music room (swaras) and garden sets are
not built yet. The evening outfit is missing (−1). Poses are static, so dance keys on the beat grid and stamps have no
evidence yet. The temp sound is silent, P5 (−9). Narration n070 is at max_dur. deform_check_m is null for both pets.
The cast has no expression sheet.

Resolved this loop (versus loop 19):
- Sketchbook and pencil ink (old #1), acceptance 1. key_props_line_art lists art_sketchbook_cover,
  harika_sketchbook_cover and pencil_cup, with no _page, _doodle or pencil. In s13 Harika's open sketchbook now reads
  as white pages with a thin pink cover rim and blue doodles (x≈325–362, y≈148–158; loop 19 was a black tray). The
  art-table sketchbook and the pencils read as cream and colour (art corner x≈258–290, y≈160–185; pencils
  x≈255–300, y≈160–180). The s10 pencil cup shows its coloured pencils (x≈145–155, y≈245–270).
- Named poses (part of old #6), acceptance 2. chars/poses.py (86 lines, functions plus data) applies poses from
  sheet places. The classroom classmates have hand_raised, arms_down, hands_behind and arms_down (3 distinct), and
  the dance hall classmates have hands_behind, arms_down, hands_on_hips and clap (4 distinct). Harika has draw_reach
  and adavu_stance, which differ from every classmate's. Reported IK is 0.0 cm, but see #4 and #7c on what that
  measures.
- Dance hall set, acceptance 3 (partial). dance_hall.py (215 lines, functions only, seeded rng = seed + 20) and
  dance_hall.json build a 10 × 7 m hall. It has a plank floor in three tones, a four-panel mirror wall with a frame
  and a planar probe (it shows the class in s19), two tall windows, a shoe rack with six pairs of sandals, a striped
  mat with the beating block and stick (mirror-corner view x≈385–460, y≈175–212), and two fans. Harika is in the
  dance outfit colours. text_objects is [], tris with the cast are 102,268, and the lenses match shots.json (s15
  24 mm, s16 35 mm, s17 50 mm, s19 50 mm). The warm-afternoon peach and cream fits the colour script. It fails in
  part: the door and the bench with bells are not in view (#2), and the half-sit reads as a chair sit (#3).
- Determinism by code, acceptance 4. classroom_report and dance_hall_report carry determinism from --with-check, and
  the Evaluator's re-run of --check matches: [466, 105,846] ×2 and [338, 102,268] ×2.
- Budget, acceptance 5. s06 226.2 s (0 tracebacks; tris 49,674 unchanged) + classroom 28.6 s + dance hall 43.1 s
  + determinism builds ≈ 5.3 min, within 10 min. build_shot.py imports dance_hall and registers it in SET_BUILDERS.

Watch (G3): the dance hall turns on Eevee ray tracing and a planar probe. The sheet's per-view render time rose to
6.6–10.3 s, with s19 the slowest. An animated s19 push-in at 264 frames would cost ≈45 min at this rate, so render it
at reduced ray-tracing resolution or as keys only, and keep one animated preview per loop. Keep Line Art off
architecture (#12): mirror_frame and board_frame are the only inked fixtures.
Watch (G4): PUBLIC_CUT must be true before any public upload, with an invented school name. Fix the classroom clock
(back view x≈208–220, y≈70–88): set it to 10:08 with unequal hands and four tick dots. Keep the dance hall free of
statues, idols, posters and lettering, and keep the mirror's reflection free of anything off-set (no world HDRI
with real places). Fix the clap so the teacher reads warm (#1). Keep the dance outfit as practice wear (top to
mid-thigh, full-length pants) and the teacher's drape ankle-length. The bike, crossing and night rules carry over
from loop 19 unchanged.
