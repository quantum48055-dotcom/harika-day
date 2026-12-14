# Penalties (ranked by points lost ÷ fix effort): after loop 17 (Evaluator score 65)

G4 visual check passed. The bedroom is the loop 16 set re-applied, and it is still gentle and original. The quilt is
plain colour blocks. The five pinned drawings are wordless doodles (bedroom_sheet x≈255–370, y≈70–115). The book
spines are plain bars, and bedroom_report.json lists no text objects (text_objects []). The view out of the window is
invented: flat roofs and round trees, with nothing from a real street or map. At night the glass shows only dark sky
and a dark roof band (s31 x135–222, y596–688; s32 x645–695, y636–700). Harika wears her home tee and knee-length
shorts in every view. Luna sits calmly on the quilt, and Coco stands by the bed. Both pets are handled kindly. In the
lineup the only text is still STOP on the front face of the guard's plate (front x≈31–100, y≈110–180; 3/4
x≈113–180, y≈635–700). The back of the plate is blank, and there are no logos. s06 is effectively unchanged versus
best: 226 px differ, in sub-pixel clusters of 6–37 px at the shoulder and backpack edge (largest at contact sheet
x1619–1625, y195–201, max 82 levels; visually identical at 4× zoom). The helmet is on in all 8 keys, and Coco stays
on the footpath.

1. Code: the loop 16 code debt is unchanged, and README did not follow loop 17. run_eval G2 still re-reads
   story/shots.json inside the per-shot loop and re-implements the alias lookup (eval/run_eval.py +132) instead of
   calling story_io.resolve_cast. render_set.py still hardcodes VIEWS and PLACES (lines 29, 41). Its lenses still do
   not match shots.json (s02 24 vs 50 mm, s03 20 vs 35, s32 20 vs 35). The determinism check still builds only the
   set, only at dawn (check() → build(set, "dawn", with_cast=False)). That is why it reports 179 objects while the
   night build has 184: the new lamp rings are never checked. bedroom_report "determinism" still needs --with-check,
   which README does not mention. README says nothing about the blue_night grade (toon.night_grade, style.json
   grade), the guard's hold_lean/hold_fwd/hold_tilt or stop_sign.profile_clear_m, or the stepped lamp rings. The cast
   colours for classmate_2, classmate_4, guard and teacher still fail "colours match style" in metrics.json (−1,
   low). Fix: call story_io.resolve_cast in G2, once, outside the loop. Move views and places into bedroom.json
   "sheet" with lenses read from shots.json. Run check() for dawn, bright_morning and blue_night with the cast.
   Document --with-check, the night grade and the sign-clearance check in README. Move the teacher, guard and
   school_trousers colours into style.json outfits.
2. Look/Character: the jaw shadow-beard band (old #3) is still on all seven faces. In the lineup front row it shows
   on the guard at x≈162–185, y≈160–167 and on classmate_1 at x≈372–422, y≈225–240, and the teacher still reads as
   stubbled at x≈1275–1322, y≈170–182 (−0.75, low). Fix: lift the skin shadow floor under the chin (shadow_lift on
   skin_*) and backface-cull the inner neck band, once in toon.py.
3. Look (bedroom, night polish): the grade works, but three edges show. (a) The wall lamp rings are cut by a hard
   horizontal line at the sill clip: s31 x≈78–120, y≈694, left of the curtain, and s32 x≈622–650, y≈716. (b) Coco
   sinks into the night floor. His head in s31 is (45,30,34) at x360, y800, against floor (57,51,76) at x300, y850.
   In s32 he is (56,42,58) at x780, y780, so only the outline separates him. (c) Neither the lamp nor the moon touches
   the cast: there is no warm lamp-side rim on Harika (s32 x≈730–860, y≈705–864) or Luna (s31 x≈300–340, y≈695–750)
   (−0.5, low). Fix: replace the flat z-clip with a per-ring ellipse that shrinks to stay under the sill, or fade the
   outer ring to the wall colour above sill−0.1 m. Give pets a grade shadow_lift (≈0.15) so dark coats keep
   separation. Add a warm rim (lamp_light colour, highlight band only) on the cast's lamp side at blue_night.
4. Look (bedroom, reverse angle): there is still no front (−y) wall (old #5). The reverse view shows open sky past
   the end of the floor (sheet x≈770–960, y≈306–576), and the door frame stands against the sky (x≈700–760,
   y≈360–470) (−0.5, low). Fix: add wall_front and its skirting to build_room. Add a "fourth_wall": "auto" flag in
   bedroom.json that hides it only when the camera is inside its half-space.
5. Look: Line Art clutter (old #7) is unchanged. classmate_1's bib top is notched, with a "v" tick (lineup
   x≈380–410, y≈300–320). classmate_3's bib tabs show at x≈900–945, y≈295–310. Trouser waist dashes show on
   classmate_2 and classmate_4 (x≈520–620 and 1080–1150, y≈300–305). Harika's floating waist dash and cuff blobs
   remain (x≈725–790, y≈310). The vest top edge is jagged in the side view (x≈145–198, y≈1225–1245). The teacher's
   drape top still has red ink ticks in the side view (x≈1265–1329, y≈1280–1300) (−1, low–medium). Fix: no-crease on
   the outfit shell top rings and the bib edge, crease off on outfit shells, a higher geometry threshold, and close
   the vest's top edge loop.
6. Animation (s06): Harika still has no secondary motion (old #8). The ponytail is rigid and the backpack is static
   in all 8 keys (yellow pack at the left shoulder, x≈130–137, y≈105–125) (−1.5, medium). Fix: add a damped ponytail
   spring with about 2 frames of lag, and a backpack bounce of 0.5–1 cm on the pedal phase.
7. Character (guard, side view, new): the plate now clears the head, but the tilted pole reads as a staff run through
   him. It goes from the plate in front of the face, down across the forearm, the vest and the trousers, and ends
   behind the heel about 35 px above the floor (lineup x≈139–254, y≈1160–1420). The hand at the hip does not visibly
   close on it. In 3/4 the pole foot touches his shoe (x≈235–245, y≈880–895) (−0.25, very low). Fix: carry the
   whole pole forward with the grip (hold_fwd_m ≈0.15 and hold_tilt_deg ≈12) so it runs in front of the torso line
   in profile. Extend sign_profile_clearance to report the pole-vs-body gap too.
8. Look/Story (bedroom window, s01): the roofscape is still one thin band (old #9). At night it is a 2–3 px dark
   maroon line (55,31,43) over a green band: s31 x135–181, y665–668, and s32 x649–688, y678–683. In s03 it is at
   x≈166–215, y≈402–407. There are no roof shapes, and the sun or moon disc is never in view. s01's "crane down from
   rooftops to the bedroom window" has no exterior to start from (−0.5, low–medium). Fix: bring x_near to about −3 m
   and raise top_z to 0.8–2.3 so 2–3 house faces with windows rise above the sill. Give a few houses pitched tile
   roofs, aim the dawn disc and the moon into the window frustum, and add an outer facade for the s01 crane.
9. Character (teacher): the "practice sari" still reads as a T-shirt over a straight tube skirt, with no pallu and
   no pleats (front x≈1224–1372, y≈190–395; side view a flat slab, x≈1265–1329, y≈1250–1395). The bun shows only in
   side and back (side x≈1265–1280, y≈1160) (−0.75, medium). Fix: add a pallu from the left shoulder to the right
   hip with teacher_border trim and 3–4 front pleats, and widen the bun so it peeks out in 3/4.
10. Character (classmates): the faces are clones of Harika's. classmate_2 and classmate_4 are near-identical
    short-hair kids in white tee and navy trousers (front x≈501–646 vs x≈1033–1174) (−0.5, low–medium). Fix: seed
    eye spacing and face width ±5% plus brow shape, add one more hair style and one accessory per seed.
11. Character (Luna): in side view the eye is a green sliver on the head's front contour. It shows in the bedroom
    sheet at s02 x≈792–797, y≈122–127 and on luna_turnaround x≈806–812, y≈88–97 (−0.5, low). Fix: move the eye dir
    forward and outward on the head ball, as was done for Coco.
12. Character (Luna): the sitting tail is a straight stick with an open tube cap and a dark tip ring (luna_poses sit
    x≈605–615, y≈205–215). There are stray ink ticks at the tail root (x≈585–592, y≈185–198), and the tip is 2 mm
    under the ground (−0.5, low). Fix: taper the last tail radius to near 0, lift the tip to +0.01, and turn crease
    ink off on the tail and body.
13. Animation (Luna): the two tail-wave panels look nearly the same from the side, with the tip moving about 7 px
    on screen (−0.5, low). Fix: render the wave panels from 3/4 front, or add tail_elev (+15° on tail4–5 at peak).
14. Look (s06): the skirt side-seam notch cuts into the near tights leg (s06 1134: x142, y143–145; 1164 the same).
    The Z-step at the top of the white remains (1098: x149, y138) (−0.5, low). Fix: 1 Corrective Smooth iteration on
    the skirt, or crease ink off on the skirt side-panel edge.
15. Look (bedroom): the sun patch is a single flat parallelogram that does not match the window. In s01 it is cut
    off hard by the shelf side and reads as a painted wall panel (sheet x≈265–380, y≈75–135). In s03 the floor patch
    has no mullion bars (−0.25, low). Fix: project the window's four panes (subtract the cross-bar strips) and give
    the patch a 2-step soft edge, matching the new lamp rings.
16. Animation (s06): Coco's trot is planted but skittery (duty 0.25). The ears are rigid and there is no head
    counter-bob (Coco x≈260–330, y≈125–175). Subframe slide is 1.42 cm (−0.5, medium). Fix: duty 0.35–0.4 with a
    ≈1.0 m stride, keys every frame in stance, an ear-flop spring and head counter-rotation.
17. Small carry-overs, each −0.25, low:
    - Coco's tag is invisible (the collar reads in the bedroom, s02 x≈835–870, y≈222–245), and the side ear shows a
      dark ring.
    - The tights outline is grey at shot distance (s06 1098/1134, x152–154, y142–150).
    - The pale-blue strap stub shows behind the neck, and the fringe wedge sits under the rim lip.
    - The skirt hem has dark tabs, and the s06 spokes are pale and un-inked.
    - The U viseme is a dot, and there are no brow_raise or brow_furrow panels on the expression sheet.
    - Luna's legs are stilts, and the chest patch floats in stretch.

Not ranked: from the front Harika's hair reads as a cap bob (−1). The bedroom exists only as a set sheet. s01–s03 and
s31–s32 are unrendered, Harika has no in-bed or stretch pose, and the s32 lamp-off beat is not staged (the sheet shows
the lamp on). The school, crossing and dance beats are unseen on screen. The dance and evening outfits are missing
(~−2). The other 32 shots are unrendered (~−16). The temp sound is silent, P5 (−9). Narration n070 is at max_dur.
deform_check_m is null for both pets. The cast has no expression sheet. The lineup render time (38.6 s) is only in the
loop log; no report file records it.

Resolved this loop (versus loop 16, reverted, and loop 15, the best):
- Loop 16 work re-applied: the cast alias map (crossing_guard → guard, classmates → classmate_1..4) and
  story_io.resolve_cast; s06_build.json reports cast_resolved [harika, coco]. The run_eval fixes are back: metrics.json
  has no "None" character rows, and classmate faces list all 9 parts. The lineup spacing is back: the column scan
  finds 7 separate runs in every 520-px row (front x31–253, 329–465, 501–646, 682–818, 859–995, 1033–1174,
  1224–1372; 3/4 x113–338, 396–512, 537–661, 686–802, 830–946, 973–1093, 1129–1255; side 7; back 7). The bedroom set
  and render_set.py are back: the seeded build is identical twice ([179, 5766] ×2, re-run by the Evaluator), with
  no text objects and 38,284 tris max with the cast. The sheet has 6 views over dawn, bright_morning and blue_night.
  s06 builds with 0 tracebacks. Acceptance 1 passes.
- Guard sign in profile (old #4): cast_report.json characters.guard.stop_sign.profile_clear_m is 0.116. In the side
  row the head spans x147–198 and the plate x223–254 over y1160–1214. The narrowest gap is 33 px at y1214, where the
  guard is ≈180 px/m, so ≈0.18 m. The plate no longer touches the face. Acceptance 2 passes. The pole crossing the
  body is new, as #7.
- Blue night (old #1): the s31/s32 wall is (71,76,129), so B−R is 58 and B−G 53 at s31 x30, y700 and s32 x900,
  y700. Harika's shirt in s32 is (56,59,139) at x820, y800, so B−R is 83 and B−G 80. Her luma is ≈67 there against
  ≈150 at dawn (s01 x340, y220: 153,139,201), so she dims with the room. One warm pool remains: shade (217,200,160),
  wall rings (150,129,110) → (133,119,117) → (115,109,122), floor (101,85,81) / (122,101,86). Acceptance 3 passes.
- Lamp glow off the glass (old #2): the only R>B+10 pixels in the window boxes are the dark roof band (median
  55,31,43; 46 px in s31, 132 px in s32). There is no lamp-coloured pixel on the glass or roofs, and the wall rings
  stop below the sill with three soft steps. Acceptance 4 passes.
- Render budget: s06 265.0 s + bedroom sheet 35.2 s + lineup 38.6 s (Student log) = 338.8 s ≈ 5.6 min, within
  10 min. Acceptance 5 passes.

Watch (G3): the s06 preview is 265.0 s (up from 233.8 s with an unchanged scene, 8 samples, 48,594 tris), about 6.6 s
per frame. Five more set sheets land in loops 18–21. At ≈35 s per sheet plus the lineup and s06, the 10-min budget
holds only if s06 stays the single animated preview. Have render_set write the lineup time to a report. Keep Line
Art off set geometry. The night grade multiplies every toon material, so new sets inherit it; check that the
emissive props (lamp, moon, screens) stay out of the grade.
Watch (G4): PUBLIC_CUT must be true before any public upload. Keep the helmet on in every bike frame, Coco on the
footpath and Luna naturalistic. Keep the bedroom drawings and book spines wordless, and the view out of the window
generic (no real skyline) when the roofscape grows (#8). Keep the guard's sign as the only text besides the school
sign, with the guard on the kerb showing the stop sign to traffic in s08. In s08 the tilted pole must not cross a
child. Keep the teacher's drape ankle-length and the blouse neckline ≤ 0.045 m in the dance shots. Keep Harika's
home shorts knee-length in the bed shots, and keep the night grade gentle (no dark, scary room) for the bedtime beat.
