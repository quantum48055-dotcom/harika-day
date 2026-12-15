# Penalties (ranked by points lost ÷ fix effort): after loop 26 (Evaluator score 72)

Score 72 = Story 18, Character 19, Animation 13, Look 12, Sound 1, Code 9 (auto score 35; gates G1–G4 pass; last kept 69,
keep threshold 64; best 70).
Changes from loop 24 (69): Animation +2: s07 is the second rendered shot (ride-on with sync 0 and feet on the pedals
throughout; Coco trot, stop and dog_sit, with 0.0 cm foot slide on frames). Look +1: lit lawn drift about halved,
soft contact shadows now ground the cast in all seven sets, and s07 matches the approved s06 street look. A
worse s21 crop, a weaker door view and a sill shadow that sits off Luna's paws hold the Look gain to +1. Story,
Character, Sound and Code unchanged. s07 plays now, but its parting beat (stop, wave, wag, back through the
gate) is missing, so Story gains nothing. Code gained floor_contact_cm for all seven sets and lost the garden
determinism record and README currency.

G3 counted on touched shots only (SPEC HARD RULES "(touched shots only)"): s07 rendered 196.9 s this loop. s06 was
rebuilt but not re-rendered, and metrics.json still adds its earlier 226.2 s, giving 423.1 s. Either figure is under
600 s, so G3 passes. The set sheets are not shots. The reports give 433 s for them (the Student claims 472 s plus
reruns). Counted with the sheets, all preview rendering this loop was ≈ 670 s, over 10 min. Watch item below.
Samples 8, max 49,674 tris, s07 Line Art from CAST.

Coordinates are view-local (x, y inside that view's 480×270 frame); s07 keys are 480×270 frames named by frame number.
All seven set sheets were re-rendered this loop. Except for the garden and dance hall door view, they differ from
their last sheets only by the settle heights and the contact discs.

G4 visual check passed. s07: helmet on in all 28 frames. Harika rides on the left of the carriageway (her left), near the
kerb, with no traffic. Coco stays on the footpath the whole shot and sits calmly. No words, logos or real places.
All set text_objects are [] except the school sign. "Monte Video" stays (user, loop 25 check-in). Harika wears the
lavender kurta in the garden. Luna sits calmly on the wall cap (~1.1 m), not a peril beat.

Acceptance (loop 26):
1 pass. All 7 reports carry floor_contact_cm for every placed character (ray cast to the first set surface,
cast skipped, in render_set.surface_contact). The worst is music room Harika at −0.67 cm, and none is off by
more than 2 cm. Coco stands on the stepping stone in s27 (x≈65–115, y≈190–215), no longer inside it. The bike
prop has no value (street, school_exterior), and garden determinism is null.
2 pass, weak. The garden contact disc shows under Harika: s27 x≈275–310, y≈213–215, lawn (146,185,97) →
(121,122,97); s26 x≈215–245, y≈226–228. The music-room sill disc exists but lies under Luna's tail (s22
x≈290–380, y≈222–236, (195,118,72) → (147,93,70)), not under her front paws (x≈195–245, y≈218–230,
unchanged). Under Coco on the stone it is almost invisible (s27 x≈80, y≈218: 187 → 181).
3 pass. Cast shadows still lie on the lawn (s25 x≈310–480, y≈165–270, now (151,144,101)). The lit lawn is
(152,173,101), against (145,184,97) in loop 24: hue 0.242 → 0.215 (warmer), saturation 0.476 → 0.416.
4 partial, counted fail. Door with frame and no figure. The bench top is whole at both ends, but its near leg
runs off the bottom edge (x≈115–150, y≈235–270).
5 pass, weak. Helmet on; bike_sync_err 0.0°, foot_to_pedal 0.0 cm. Coco trots at 1.68 Hz on the footpath,
stops at f1344 (3.0 s) and runs dog_sit from f1347. foot_slide 0.0 cm on frames (1.4 cm between subframes).
The animatic EDL lists s07 as source "render", and the frame at 55.5 s is the render. But there is no
readable corner or gate where Coco stops (f1434 x≈285–312, y≈110–160, open footpath among pots), and the
front-on sit reads as a stand.

1. Code (old #2 remainder + new): garden_report determinism is null, though loop 24 had it identical (render_set only
   runs check() with --with-check). README not current for loop 26: no surface_contact / surface_z_below /
   contact_shadow / settle, no stage_corner or layout.json s07 keys, and it still says floor_contact_cm is "against its
   floor". run_eval.floor_contact still skips a missing value silently (bike entries None). floor_contact_cm is
   measured after the settle, so it is ~0 by construction; contact_before_settle_cm is the real placement error and
   nothing gates it. The music room report says settled 10.37 cm / residual −0.67, not the 12.5 / 2.15 claimed.
   Still open: "colours match style" False for classmate_2/4, guard, teacher; s06 builds the off-camera crossing;
   lineup render_s missing (−1, low). Fix: always run the determinism check (or record why not); a README paragraph
   for loop 26; count None as a failure for characters; gate contact_before_settle_cm in the report.
2. Story/Animation (s07 beat, new): the shot gives the ride-on and Coco's stop/sit only. Harika rides straight at the
   camera at constant speed and never slows, puts a foot down, looks back or waves (f1386–f1434 x≈95–245,
   y≈50–245). h090 "See you after school!" (55–58 s) plays over a closed mouth with no wave, while Coco is still
   trotting until 56 s. Coco's sit is front-on, so the folded hind legs never show and it reads as a stand
   (f1362–f1434 x≈285–312, y≈115–155). After the 3-frame settle she holds still for ~3 s with no visible wag.
   There is no garden fence corner or gate in frame (only a far teal sliver at x≈312–318, y≈95–110), so she
   cannot trot back in (−1.5, medium). Fix: decelerate to a straddle stop with one foot down near f1380, a wave
   clip on h090 with mouth visemes, and the camera 30–40° to Coco's side so the sit reads in profile. Add a gate
   in the wall beside her and the trot back through it in the last 2 s, plus tail wag on the sit.
3. Story/Staging (music room, old #6 + new): settling Harika 10 cm up made s21 worse. Her head now runs off the top
   (hair above y=0, eyes at y≈25, x≈100–200), plus the tanpura neck slice (x≈350–375, y≈0–270). In s20 she stands
   on the cushion (x≈220–280, y≈200–255) rather than sitting to sing, and her palms at the chin still read as
   praying (x≈225–280, y≈75–245). Coco's head still touches her feet in the overview (x≈190–225, y≈185–205)
   (−1.5, low–medium). Fix: seat her (cross-legged pose) on the cushion; s21 camera 0.1 m up / target on the
   face; tala hands, not palms together.
4. Look (garden lawn, old #1 remainder): the lit lawn is still above loop 23 (saturation 0.42 vs 0.37, value 0.68 vs
   0.60 at s25 x≈200, y≈250) and has no gradient toward the wall. Cast shadows are still hard slabs, now khaki
   (151,144,101) rather than a warm mauve-amber (s25 x≈310–480, y≈165–270; s29 x≈250–480, y≈150–230; s30 x≈380–480,
   y≈160–270). The contact disc is almost invisible on the pale stones (−0.5, low). Fix: shadow_tint toward mauve
   in the golden-hour segment; lawn value gradient; stronger disc opacity on light surfaces.
5. Look/Story (dance hall door view, old #4 + new): the bench's near leg is cut at the bottom edge (x≈115–150,
   y≈235–270). The door is now nearly edge-on and thin (x≈345–385, y≈15–170). The bells read as one dark lump
   (x≈283–335, y≈157–177), where loop 24 showed two straps. The left ~70 % is bare flat pink wall (x≈0–340,
   y≈0–215), and the pale panel still floats at the right (x≈395–480, y≈110–160) (−0.5, low). Fix: camera
   0.3 m higher or tilt down 3° so the leg lands; swing 15° toward the door face; barre or window on the left
   wall.
6. Look/Staging (garden framing, old #3): unchanged. s28 lower half is two flat wall faces (x≈0–450, y≈150–270), the
   trunk a brown bar at the right edge (x≈450–480), a marigold pot cut at the bottom (x≈280–360, y≈200–270). s27
   canopy a cut blob top right (x≈370–480, y≈0–30). s26 house corner a pink slab with a smudge (x≈100–132,
   y≈20–130) (−0.5, low).
7. Story (garden beats, old #5): sketchbook pages blank and never held (s27 x≈155–190, y≈100–110). s29 has no floating
   drawings. s28 Luna sits instead of walking/hopping. The finale is in the home kurta (−1, medium).
8. Look (s04 breakfast, old #7): flat cool-grey wall (x≈0–250, y≈0–200), grey shadow wedges (x≈270–480, y≈130–270),
   uninked table and chairs, cut foreground chair (x≈0–150, y≈175–270) (−0.75, low).
9. Character/Look (music room pets, old #8): Coco's sit blobby at the hip (s23 x≈180–200, y≈180–230); Luna cropped
   at the ears in s22 (x≈165–260, y=0); the s22 contact disc lies under her tail (x≈290–380, y≈222–236), not her paws
   (x≈195–245, y≈218–230); pink wall smudges (s20 x≈385–440, y≈130–200) (−0.75, low).
10. Character (hands, old #9): pataka hands are brown boxes darker than the arm (garden s26 x≈190–200, y≈113–130; dance
    hall s16 x≈150–168, y≈62–92). Her hand covers the boy's face (s16 x≈300–318, y≈65–90). Cut hand at s16 top
    right (x≈465–480, y≈0–35). The teacher's chin clap reads as namaste (−0.75, low).
11. Staging (school yard, old #26 + new): moving classmate_1 did not clear the gate. The leaf's top rail still crosses
    her chin (yard view x≈188–221, y≈158–163) and a bar runs through her body (x≈200, y≈160–215). Lowering
    Harika 10 cm put her helmet and shoulder behind classmate_3 (yard x≈245–262, y≈135–175; wide view
    x≈235–250, y≈160–180). Yard classmates are in rest pose (−0.5, low).
12. Story (dance hall, old #10): teacher 1.1 m from her block; mat, block and stick empty (−0.25, very low).
13. Staging (classroom, old #11): no one seated; draw_reach hand ~25 px above the sketchbook (s13 x≈315–362,
    y≈120–156); s11 near arm with no hand (x≈295–340, y≈130–265) (−1, low–medium).
14. Character (classroom s13, old #12): classmate_1's raised arm reads as a second head (x≈362–378, y≈107–140) (−0.5).
15. Staging (s15, old #13): two foreground heads cropped (x≈130–165, y≈205–270; x≈235–280, y≈240–270), left children
    merge (x≈20–55, y≈150–250), her head overlaps the teacher's skirt (x≈198–228, y≈145–185) (−0.5, low).
16. Character (aramandi, old #14): toe-out still 48.8° (wants 80–90); kneel from the mirror corner (x≈255–290,
    y≈160–205) (−0.25, low). Garden hover resolved.
17. Look (s19, old #15): foreground black disc (x≈0–155, y≈160–270), soft uninked mirror image (−1, medium).
18. Look (dance hall, old #16): pink window-wall blotch (s15 x≈150–162, y≈110–127) (−0.25, low).
19. Look (G3 watch, old #17): school_exterior inks door, gate_pillar, porch_roof (−0.5, very low).
20. Look/Character (old #18): jaw shadow-beard band under side/top light (street, lineup) (−0.75, low).
21. Look (classroom, old #19): mint blob below the ponytail, stepped bib back; flat slab door, easel legs, cubby
    (−1, low).
22. Character (old #20): classmate faces are clones (s16 x≈10–80 and x≈345–390, y≈85–235) (−1, low–medium).
23. Character (teacher, old #21): T-shirt over a tube skirt, no pallu or pleats (s17 x≈315–390, y≈40–270) (−1, medium).
24. Look (small, old #22): pale chart triangle; street "!" pictogram, zebra dashes, bollards; guard plate over his
    face, pole through him (−1.5, very low–low).
25. Staging (old #23): bike upright with no kickstand; no straddle_stop pose (also needed for #2) (−0.5, low).
26. Look (bedroom, old #24): lamp rings cut at the sill, flat sun patch; Coco's head low at the reverse view's bottom
    edge (x≈130–215, y≈215–270), re-check after the +1.2 cm settle (−1.25, low).
27. Look (outfits, old #25): Line Art clutter on shells; dance top hem bar (s16 x≈205–275, y≈212–220); garden kurta hem
    bar (s27 x≈265–330, y≈170–178) (−1, low–medium).
28. Animation (s06/s07, old #27): rigid ponytail, static backpack; s07 adds none (−1.5, medium).
29. Look/Story (s01, old #28): roofscape a thin band, no disc or moon (−0.5, low–medium).
30. Character (Luna, old #29): sliver eye, stick tail, flat tail-wave panels; tail hidden in s28 (−1.5, low).
31. Look (s06, old #30): skirt seam notch and Z-step (−0.5, low).
32. Animation (s06, old #31): Coco's trot skittery; s07's trot cannot be judged at the 4 fps preview (−0.5, medium).
33. Small carry-overs, each −0.25, low: Coco's tag and ear ring, grey tights outline, strap stub, fringe wedge, skirt
    hem tabs, pale spokes, U viseme dot, missing brow panels, Luna's pink chest and muzzle blobs (s28 x≈190–215,
    y≈60–100).

Not ranked: front hair reads as a cap bob (s16 x≈210–265, y≈77–110; garden s27 x≈265–310, y≈50–80; s07 f1434
x≈105–150, y≈55–75 under the helmet) (−1). Only s06 and s07 are rendered; s01–s05 and s08–s33 exist only as sheets or
cards (~−14). No lip sync on any rendered line (h090). Poses static, so no beat-grid evidence. Temp sound silent, P5
(−9). No expression sheet.

Resolved this loop (versus loop 24):
- Contact measure on every set (old #2 main part, acceptance 1): floor_contact_cm in all 7 reports from a downward ray
  to the real surface (rug, mat, stone, sill, wall cap); characters settled by the gap; worst −0.67 cm. Coco and Luna
  no longer sink into lawn, stone or wall cap; classmates' 2 cm sole offset settled; school_exterior determinism and
  bedroom determinism now recorded.
- Contact shadows (old #1 part, acceptance 2): soft discs under Harika in the garden (s26, s27) and on the music-room
  sill. Still open: the sill disc lies under Luna's tail, not her paws (#9), and the disc is faint on the stones (#4).
- Lawn drift (old #1 part, acceptance 3): lit lawn warmer and less saturated than loop 24, cast shadows kept.
- Music room Harika no longer sunk 12 cm into the cushion (staging side effects in #3).
- s07 title card replaced by a render (acceptance 5): ride-on, Coco trot, stop, dog_sit; sync 0; foot slide 0.0 cm on
  frames; the animatic uses the render.
- Garden hover in old #14 (aramandi) resolved by the settle.

Watch (G3): if the set sheets count, all preview rendering this loop was ≈ 670 s, over 10 min. Re-render only the
sheets a loop touches (this loop re-rendered all seven), and keep shot previews ≤ 10 min. s07 at 7.0 s per frame at
480×270 makes a full 6 fps preview of a 7 s shot ≈ 300 s. Watch (Look, Part D): golden hour must read warm and soft;
the lit lawn is still brighter and more saturated than loop 23, so don't push it further. Watch (Animation): s07 Coco
subframe slide 1.4 cm, which matters if motion blur or a higher frame rate samples between keys. Watch (G4):
PUBLIC_CUT true before any public upload. Classroom clock to 10:08 with unequal hands. No lettering on the
sketchbook pages. Nothing religious in the garden. If s28's hop down is built, keep it a small soft hop. Dance top
mid-thigh, drape ankle-length. In s07's next pass Harika must stop on the road edge or footpath, not mid-carriageway,
and keep the helmet on through the wave.
