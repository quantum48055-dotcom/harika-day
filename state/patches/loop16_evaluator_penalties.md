# Penalties (ranked by points lost ÷ fix effort): after loop 16 (Evaluator score 64)

G4 visual check passed. The new bedroom set is gentle and original. The bed has a patchwork quilt in plain colour
blocks. The five pinned drawings are wordless doodles (sun, dog, cat, flower, house at bedroom_sheet x≈255–370,
y≈70–115). The book spines are plain colour bars, and the report lists no text objects. The view out of the window is
invented: flat parapet roofs, a water tank, round trees and sky, with nothing from a real street or map. Harika wears
her home outfit, a lilac tee with knee-length shorts. Luna sits calmly on the quilt and Coco stands beside the bed;
both pets are handled kindly. In the re-spaced lineup the only text is still STOP on the guard's sign (front
x≈31–100, y≈110–180; 3/4 x≈143–200, y≈635–700). The back of the sign is blank and there are no logos. s06 is unchanged
versus best: the same 7×7 px difference at contact sheet x1619–1625, y195–201, max 29 levels. The helmet is on in all
8 keys and Coco stays on the footpath.

1. Look (bedroom, blue night): the night views read as grey-mauve, not "moonlit blue with one warm lamp pool" (the
   style.json mood). The wall is RGB (133,129,148) at s31 sheet x30, y700 and at s32 x900, y700. The cast is not
   graded for night. Harika's shirt in s32 (x820, y800) is (108,103,160), about the same as at dawn in s01 (x340,
   y220: 114,104,150). She reads as daylight-bright against the dim room (s32 x≈790–870, y≈705–864), and neither the
   lamp nor the moon touches her (−0.75, low). Fix: at blue_night, multiply the set materials toward the segment's
   shadow_tint #2C3566 (≈0.75 value, +15% blue). Let the cast toon ramps take the segment key #9DB7FF and
   exposure_offset like the set. Add a warm rim from lamp_light on the lamp side only.
2. Look (bedroom, night): the painted lamp_pool_wall disc (r 0.6 m, centred at y 0.58 on the window wall) spills
   across the window opening. In s32 a warm half-disc sits over the glass and the rooftops (sheet x≈648–675,
   y≈687–708). In s31 it is a hard-edged half-disc cut by the curtain (x≈65–185, y≈640–700) (−0.5, very low). Fix:
   centre the pool at y≈0.25, z just above the bedside top, with r≈0.4. Clip it to below the window sill (z < 0.95)
   or outside y 0.45–1.45, and give it a soft radial alpha falloff.
3. Look/Character: the jaw shadow-beard band (old #3) is still on all seven faces. In the lineup front row it shows
   on the guard at x≈147–197, y≈160–170, on classmate_1 at x≈372–422, y≈225–240 and on the teacher at x≈1275–1322,
   y≈170–182. On the adults it reads as stubble (−0.75, low). Fix: lift the skin shadow floor under the chin
   (shadow_lift on skin_*) and backface-cull the inner neck band, once in toon.py.
4. Character (guard): in the side view the sign is still not clear of the head (acceptance 2, side part, failed).
   The plate is now edge-on in front of the face (lineup x≈185–198, y≈1152–1227). The pole runs down over the arm,
   vest and trousers to the shoe (x≈186–192, y≈1225–1432) (−0.5, low). Fix: hold the sign forward and out from
   hand_L (0.12 m along local X, 0.15 m forward) and tilt the pole about 15° outward, so the plate clears the head
   silhouette by ≥ 0.1 m in profile. Add a lineup check that the plate bbox does not overlap the head bbox in
   screen space.
5. Look (bedroom, reverse angle): there is no front (−y) wall. The reverse view shows open sky past the end of the
   floor (sheet x≈770–960, y≈306–576), and the door frame stands against the sky (x≈700–760, y≈360–470). Any
   reverse or over-the-shoulder coverage in s02/s03 will break (−0.5, low). Fix: add wall_front (and its skirting)
   to build_room. Add a "fourth_wall": "auto" flag in bedroom.json that hides it only when the camera is inside its
   half-space.
6. Code: the cast colours are still outside style.json. metrics.json shows "colours match style False" for
   classmate_2, classmate_4, guard and teacher. run_eval G2 re-reads story/shots.json inside the per-shot loop and
   re-implements the alias lookup instead of calling story_io.resolve_cast. The render_set.py docstring says views
   come from sets/<set>.json, but VIEWS and PLACES are hardcoded in code. Their lenses do not match shots.json: s02
   is 50 mm in shots.json vs 24 mm on the sheet, s03 35 vs 20, s32 35 vs 20. The determinism check builds only the
   set, only at dawn, in one process. The report's "determinism" block needs --with-check, which README does not
   mention (−0.5, low). Fix: move the teacher/guard/school_trousers colours into style.json outfits, and make
   run_eval call story_io.resolve_cast. Move views and places into bedroom.json "sheet", with lenses taken from
   shots.json. Run the check with the cast for all three times of day, and document --with-check.
7. Look: Line Art clutter (old #5) is unchanged. classmate_1's bib top is notched, with a "v" tick (lineup
   x≈380–410, y≈300–320). classmate_3's bib tabs show at x≈900–945, y≈295–310. Trouser waist dashes show on
   classmate_2 and classmate_4 (x≈520–620 and 1080–1150, y≈300–305). The vest top edge is jagged in the side view
   (x≈145–198, y≈1225–1245). Red ink ticks remain at the teacher's drape top in the side view (x≈1265–1329,
   y≈1280–1300). Harika's floating waist dash and cuff blobs remain (x≈725–790, y≈310) (−1, low–medium). Fix:
   no-crease on outfit shell top rings and the bib edge, crease off on outfit shells, a higher geometry threshold,
   and close the vest's top edge loop.
8. Animation (s06): Harika still has no secondary motion. The ponytail is rigid and the backpack is static in all 8
   keys (yellow pack at the left shoulder, x≈130–137, y≈105–125) (−1.5, medium). Fix: add a damped ponytail spring
   with about 2 frames of lag, and a backpack bounce of 0.5–1 cm on the pedal phase.
9. Look/Story (bedroom window, s01): the rooftops read as one flat terracotta band with a green blob. In s03 the
   band is at sheet x≈166–215, y≈402–407; at night it is at x≈648–690, y≈680–684. The house bodies sit below the sill
   line, there are no roof shapes, and the sun or moon disc is never in view. s01 is "crane down from rooftops to the
   bedroom window", which needs a house exterior and a readable roofscape that do not exist yet (−0.5, low–medium).
   Fix: bring x_near to about −3 m and raise top_z to 0.8–2.3 so 2–3 house faces with windows rise above the sill.
   Give a few houses pitched tile roofs, aim the dawn disc into the window frustum, and add an outer facade (eave,
   outer window frame, wall colour) for the s01 crane.
10. Character (teacher): the "practice sari" still reads as a T-shirt over a straight tube skirt, with no pallu and
    no pleats (front x≈1224–1372, y≈190–395; side view a flat slab, x≈1265–1329, y≈1250–1395). The bun shows only in
    side and back (side x≈1265–1280, y≈1160) (−0.75, medium). Fix: add a pallu from the left shoulder to the right
    hip with teacher_border trim and 3–4 front pleats, and widen the bun so it peeks out in 3/4.
11. Character (classmates): the faces are clones of Harika's. classmate_2 and classmate_4 are near-identical
    short-hair kids in white tee + navy trousers (front x≈501–646 vs x≈1033–1175) (−0.5, low–medium). Fix: seed eye
    spacing and face width ±5% plus brow shape, add one more hair style and one accessory per seed.
12. Character (Luna): in side view the eye is a green sliver on the head's front contour. It shows in the bedroom
    sheet too (s02 x≈792–797, y≈122–127; s31 x≈815–818, y≈712–716) and on luna_turnaround x≈806–812, y≈88–97
    (−0.5, low). Fix: move the eye dir forward and outward on the head ball, as was done for Coco.
13. Character (Luna): the sitting tail is a straight stick with an open tube cap and a dark tip ring (luna_poses sit
    x≈605–615, y≈205–215). There are stray ink ticks at the tail root (x≈585–592, y≈185–198), and the tip is 2 mm
    under the ground (−0.5, low). Fix: taper the last tail radius to near 0, lift the tip to +0.01, and turn crease
    ink off on the tail and body.
14. Animation (Luna): the two tail-wave panels look nearly the same from the side, with the tip moving about 7 px
    on screen (A tip y≈220, B y≈213) (−0.5, low). Fix: render the wave panels from 3/4 front, or add tail_elev
    (+15° on tail4–5 at peak).
15. Look (s06): the skirt side-seam notch cuts into the near tights leg (s06 1134: x142, y143–145; 1164 the same).
    The Z-step at the top of the white remains (1098: x149, y138) (−0.5, low). Fix: 1 Corrective Smooth iteration on
    the skirt, or crease ink off on the skirt side-panel edge.
16. Look (bedroom): the sun patch is a single flat parallelogram that does not match the window. In s01 it is cut
    off hard by the shelf side and reads as a painted wall panel (sheet x≈265–380, y≈75–135). In s03 the floor patch
    has no mullion bars (−0.25, low). Fix: project the window's four panes (subtract the cross-bar strips) and give
    the patch a 2-step soft edge.
17. Animation (s06): Coco's trot is planted but skittery (duty 0.25). The ears are rigid and there is no head
    counter-bob (Coco x≈260–330, y≈125–175). Subframe slide is 1.42 cm (−0.5, medium). Fix: duty 0.35–0.4 with a
    ≈1.0 m stride, keys every frame in stance, an ear-flop spring and head counter-rotation.
18. Small carry-overs, each −0.25, low:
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
deform_check_m is null for both pets. The cast has no expression sheet.

Resolved this loop (versus loop 15, the best):
- Lineup separation (old #2): the column scan gives 7 separate runs in every 520-px row (front x31–253, 329–465,
  501–646, 682–818, 859–995, 1033–1175, 1224–1372; 3/4 x143–338 … 1129–1255; side 7; back 7). The front and 3/4 part
  of acceptance 2 passes.
- run_eval cast parsing (most of old #1): metrics.json has no "None:" character rows. Classmate faces list all 9
  parts (the "<n>_" prefix is stripped). Acceptance 1 passes.
- Cast alias map (rest of old #1): story/shots.json has cast_alias (crossing_guard → guard, classmates →
  classmate_1..4). story_io.resolve_cast uses it, build_shot reports cast_resolved, and run_eval G2 checks every
  name has a skeleton.
- Guard sign (old #4, partly): the sign is in the outer hand and clear of the body in the front, 3/4 and back views.
  It still covers the face in profile (now #4).
- Bedroom set built (P2 item 16): bedroom.py + bedroom.json, registered in build_shot SET_BUILDERS. It has 180
  objects and 38,352 tris with the cast. Line Art is on the cast plus 8 key-prop objects only (lamp, sketchbook,
  pencil, backpack). The seeded build is identical twice ([179, 5766]), and there are no text objects. The set sheet
  has 6 views covering dawn, bright_morning and blue_night, with a warm lamp pool (floor (163,132,94)). Acceptance 3
  and 4 pass, and acceptance 5 passes (s06 builds, 0 tracebacks, preview 233.8 s + 29.5 s set renders).

Watch (G3): s06 preview is 233.8 s with 8 samples and 48,594 tris. The bedroom sheet is 29.5 s of render (6 views)
plus builds, and the bedroom with the cast is 38,352 tris. A night shot with a point lamp plus the full cast is
still far under budget. Keep total preview time under 10 min per loop as more set sheets land (loops 17–21 add 5
sets). Keep Line Art off set geometry.
Watch (G4): PUBLIC_CUT must be true before any public upload. Keep the helmet on in every bike frame, Coco on the
footpath and Luna naturalistic. Keep the bedroom drawings and book spines wordless, and the view out of the window
generic (no real skyline). Keep the guard's sign as the only text besides the school sign, with the guard on the
kerb showing the stop sign to traffic in s08. Keep the teacher's drape ankle-length and the blouse neckline
≤ 0.045 m in the dance shots. Keep Harika's home shorts knee-length in the bed shots.
