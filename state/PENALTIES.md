# Penalties (ranked by points lost ÷ fix effort): after loop 32 (Evaluator score 78)

Score 78 = Story 19, Character 19, Animation 17, Look 13, Sound 1, Code 9 (auto score 35; gates G1–G4 pass; last kept 77).
Changes from loop 31 (77): Story +1. The other categories did not move. 78 > 77, so the target is met. The floor (≥ 72)
is met.
Gains: the six holds that showed the opposite of their action are re-staged from data (per-view `places` in
sets/bedroom.json and sets/music_room.json: `lie`, `seat_z`, `expr`, `hold`, lamp off). The morning→bedtime arc now
reads with sound off. s01: asleep under the quilt at dawn. s02: eyes open with a smile, in bed, with Coco at the
bedside. s31: sits up in bed by a lit lamp with a sketchbook, in its own framing. s32: asleep, lamp off, both pets at
the foot of the bed in blue night. s04 is seated at the breakfast table with the sketchbook. s20/s21 are seated
cross-legged by the tanpura. The s21 push now keeps her whole head in frame. `holds_check` now fails G1 when
holds.py exists but holds_build.json is missing (I tested this on a copy). Per-shot crop moves can come from data
(holds_build.json `move`).
Losses / new: the re-staging adds a few artifacts. Her feet poke through the quilt in s01 and s32. Coco is perched
on the s32 footboard. Luna sits on her head in s04 (a tangent). The sketchbook is a plain white slab that reads as a
tablet. The s31 head touches the top edge. No pet is curled anywhere (s01, s02, s32). These keep Look at 13.

G1: two hold runs this loop (n = 7 at 85.9 s, then all 25 at 331.9 s). holds.log, which covers the last run, has
51 lines, 1 "Vulkan" warning, and no Traceback or error. holds_build.json lists 25 shots, each with its png.
s05–s07 previews are unchanged (no git diff). Pixel diffs against the loop 31 holds show changes only in s01, s02,
s04, s20, s21, s31 and s32. s08, s13, s16 and s23 differ by a few pixels of noise. All other holds are identical.
G2: 300.0 s, 33 shots. The EDL has 3 render, 25 hold and 5 card shots. Narration sits inside its shots.
G3: 8 samples, max 50,914 tris, Line Art source CAST. This loop's measured hold render is 417.8 s
(state/loop_render_s.json, 85.9 + 331.9), ≤ 600. Build seconds (37.4 s for the 25-run) are not counted. Even with
them it is ≈ 455 s plus the 7-run build, still under 600. Note that G1's note quotes only the last run (331.9 s).
G4: helmet holds (s08, s09) are pixel-identical to loop 31, so the helmet is still on. Nothing scary, no logos.
The s09 "Monte Video" board is unchanged (allowed, PUBLIC_CUT false; see Watch). The new bedroom frames are gentle
(sleeping child, pets at the foot, soft lamp).

Coordinates are (x, y) in the 576×324 hold pngs (state/previews/latest/holds/<id>.png) unless an animatic time
(t = s, 480×270) is given. The s05–s07 coordinates are in their 480×270 preview frames, as before.

Acceptance (loop 32):
1 pass. s01: she lies in bed under the red quilt at dawn, head on the pillow (x≈235–275, y≈140–165). The lids are
closed arcs, but at ≈22 px the face is barely legible (weak point). s32: she lies asleep with closed-lid arcs
(x≈220–240, y≈105–118). The lamp shade is unlit grey (x≈120–165, y≈115–175). Luna (x≈370–400, y≈95–180) and Coco
(x≈395–530, y≈85–195) are both at the foot. s02: eyes open with a smile, framed on her face (x≈240–360, y≈85–200).
Coco is at the bedside (x≈150–290, y≈235–324). s31: she sits up in bed holding a sketchbook (x≈270–325,
y≈130–165), with a lit lamp at the left and Luna at the right. Its framing is new (s02 is a top-down face close).
Shortfalls against shots.json, not against the check: pets sit upright instead of curled, Coco is not nudging her
cheek in s02, and Luna is missing from s02.
2 pass. s04: she sits on a chair behind the table (chair x≈330–415, knees under the table x≈305–345, y≈240–285) and
holds the sketchbook (x≈285–350, y≈138–175). No backpack (action). s20: she sits cross-legged on the mat
(x≈325–400, y≈150–298) with a hand on the tanpura gourd. s21: seated, crossed legs at the frame bottom
(x≈170–330, y≈290–324). s22 (Luna close) and s23 (Coco medium) do not show her, so nothing contradicts.
3 pass. Animatic end frame t 188.8: hair top at y≈32 of 270, chin y≈125. The whole head stays in frame. The hold has
hair top at y≈47.
4 pass. All 25 holds rendered headless with no traceback. G1–G4 pass. Measured hold render 417.8 s ≤ 600.
holds_check returns (False, ["holds: render/holds.py present but holds_build.json missing"]) on a copy with the
json removed.

1. Story (remaining key beats in holds, was #1): the arc now reads. Some beats are still missing (−1.0, low–medium).
   - Pets never curl. s01 Luna sits upright on the quilt (x≈295–335, y≈135–178). s32 both sit upright with their
     backs to the lens. Coco faces right, away from the bed (x≈395–530, y≈85–195).
   - s02: Coco is the back of a cropped head at the frame bottom (x≈150–290, y≈235–324), not nudging her cheek.
     Luna ("stays curled") is out of frame.
   - s04: no backpack, no pencils, no zip.
   - s03: standing beside the bed, not sitting up and stretching.
   - s21: mouth closed and palms together (x≈225–265, y≈170–225), so the singing and the clap/finger-count tala don't
     read.
   - s29: no floating drawings. s11: two blue circles on the page (x≈255–355, y≈160–210), no pencil.
   Fix: add `cat_curl` / `dog_curl` pet poses and stage them on the quilt/foot in s01/s02/s32 with the existing
   view `places`. Add Coco's chin on the mattress edge by her face in s02. Add a backpack prop to s04 `hold`.
   Use an `expr` with mouth "A" and one hand open for the s21 tala.
2. Look (new re-staging artifacts): −1.0, low.
   - Her feet push through the quilt as two brown ovals in s01 (x≈328–350, y≈155–167) and s32 (x≈343–370,
     y≈148–162).
   - s32 Coco is balanced on the footboard top, rear overhanging the edge (x≈380–455, y≈150–195). A magenta smudge
     sits under Luna on the quilt (x≈350–390, y≈168–192).
   - s04: Luna on the sill sits right on top of her head (tangent, x≈340–380, y≈5–40; same at t 26.1–34.8).
   - s31: her hair touches the top edge (x≈205–280, y≈0–8) and is cut in the animatic (t 285.8). Coco is a brown
     sliver on the bottom edge (x≈110–185, y≈305–324).
   - s02: the lamp is cut at the left edge (x≈0–50, y≈65–190).
   - The sketchbook is a featureless white box that reads as a tablet or tray (s04 x≈285–350, y≈138–175; s31
     x≈270–325, y≈130–165).
   Fix: lower the legs' quilt clearance (or raise `cover` thickness / hide feet under the quilt). Put Coco on the
   mattress, not the footboard. Shift Luna on the s04 sill 0.3 m left. Drop the s31 camera target 5 cm. Give the
   `hold` prop a cover colour plus a spine line, or open pages.
3. Character/Story (generic poses, was #3, part): s20/s21 now differ, but the fists-up aramandi still repeats in
   s16, s19, s25, s26, s27, s29 and s30 (s27 x≈265–430, y≈60–255). s17 "wobble" is the same arms-out pose as s16.
   Coco sits front-on as a statue in s20, s23, s26, s27 and s29, never bounding or howling. The s10 teacher's arms
   hang. s09 classmates face away. New: in the s02 top-down close her head reads as a bald brown egg with a thin hair
   band and no nose (x≈240–360, y≈85–200) (−1.0, low–medium). Fix: per-view `pose` overrides now exist, so use them
   for s17 (off-balance lean + `expr` laugh), s23 (Coco head up, `howl`), s27 (`bound`), s10 (point). Bring the s02
   camera lower and more side-on so the face plane shows.
4. Look/Staging (hold crops, was #2, part): s21, s02 and s31 are fixed. Still open: s11 is cut to a head-and-shoulder
   sliver at the right (x≈380–576, y≈0–324). In s19 a black disc of a head fills the lower-left (x≈0–185,
   y≈195–324). The `hold_move` window is still not clamped to a subject box (−0.5, low). Fix: re-aim the s11/s19 views
   with the same view overrides. Write a subject bbox to holds_build.json and clamp the crop to it.
5. Story/Look (s01 crane and s29 orbit as crops, was #4): s01 is still a slow 1.10× zoom into the bedroom
   (t 0.1→7.8). No rooftops, no crane (−0.5, low). Fix: render start and end cameras for crane/orbit shots and
   dissolve, or move them to full renders.
6. Code (was #9, part fixed): `holds_check` now fails on a missing build report, and per-shot staging and moves are
   in data. Still open:
   - `hold_move` keeps the inline substring table as the fallback.
   - The EDL doesn't record each hold's move or window.
   - holds.py SETS duplicates run_eval KNOWN_SETS.
   - build_s is not counted in G3, and G1's note quotes only the last run's seconds.
   - All 25 holds were re-rendered when 7 changed (`--shots` exists).
   - README documents loop 31 holds but not loop 32's view `places`/`lie`/`seat_z`/`hold`/lamp-off keys.
   - render/holds.py is still untracked, so it must be committed with a keep.
   - The held prop is a bare `geo.box`.
   - Old leftovers: face_to_camera not in gates_pass, elbow-bend report, silhouette_parts 9 vs 10, s05 literals,
     shots.json s05 "front gate", wrist IK misses, s07 stop_gap echo and ungated checks.
   Total −1, low. Fix: document the view staging keys in README, write move/window into the EDL, count build_s,
   render only the changed shots.
7. Story/Look (s05 parent, old #5): looms. ≈183 px vs Harika ≈122 px, a dark faceless figure (x≈110–175, y≈45–235).
   Stick wave arm. The hand hits the lintel (f918–990) (−1.0, low). Fix as before (state/patches/loop30_rejected.diff).
8. Story/Character (s05 wave face, old #6): near-profile, no smile during n070 (f924–978) (−0.75, low–medium).
9. Character/Story (s05 buckle, old #7): the crossed forearms read as a chin-rest, and there is no strap
   (f858–882, x≈280–320, y≈118–140) (−0.5, low).
10. Look (s33 end card, old #8): navy header on a navy band (t 296, x≈0–480, y≈0–30) (−0.25, low). Fix: light text,
    or render the s31 sketch as the s33 hold.
11. Animation/Character (s05 Coco, old #10): front-on statue, the tail tip reads as a horn (x≈225–232, y≈165–178)
    (−0.5, low).
12. Story/Staging (s07 gate, old #11): the gate doesn't read as open, and Coco doesn't go back in (−1.0,
    low–medium).
13. Look (s05 set, old #12): blank wall ≈45%, ghost shadow blob, no sky (−0.5, low).
14. Character/Animation (s07 straddle, old #13): horizontal leg under the hem (−0.75).
15. Animation (s07 Coco stop and tail, old #14): dead stop f1338→1340, pop-in wag (−0.75).
16. Animation (s05 secondary, old #15): stiff arm, front-on feet, rigid ponytail and parent arm (−0.5).
17. Staging/Look (s07 camera, old #16): face turned away for the goodbye, white box under the arm (−0.5).
18. Old sheet items still on screen (old #17), each low–medium (−13.5 total):
    - the garden cast is small (s25/s30 Harika ≈30 px tall)
    - blocky cube hands on every cast member (s21 fingers x≈220–270, y≈165–230; s31 x≈205–250, y≈150–175)
    - nobody seated in the s13 classroom
    - the flat red mat disc beside her (s20 x≈260–335, y≈260–295; s21 x≈115–190, y≈300–324)
    - soft ghost smudges on the music-room wall (s20 x≈300–330, y≈150–205; s21 x≈105–140, y≈115–175; s23
      x≈510–550, y≈90–180)
    - classmate face clones
    - teacher with no pallu
    - the "!" pictogram sign in s08
    - zebra dashes and bollards
19. Animation (s05/s06/s07, old #18): rigid ponytail, no backpack in s05 (−1.5, medium).
20. Look (bedroom etc., old #19): thin roofscape and Line Art clutter (s27 white panel x≈315–380, y≈170–210). The
    s32 lamp rings are gone now that the lamp is off. The s31 lamp-ring item is no longer visible in the new framing
    (−2.25).
21. Character (Luna, old #20): sliver eye, stick tail (−1.5, low).
22. Look/Animation (s06, old #21): skirt seam notch, skittery trot (−1.0).
23. Small carry-overs, each −0.25: Coco tag/ear ring, tights outline, strap stub, fringe wedge, hem tabs, pale spokes,
    U viseme dot, brow panels, Luna's pink blobs, hand tangent to the s05 tyre, riderless upright s08 bike, the s08
    sign pole tangent to the helmet. New: closed lids drawn as orange arcs at night (s32 x≈222–240, y≈107–115)
    instead of a dark lash line.

Not ranked: front hair cap bob (−1). The holds are layout, not animation: 25 of 33 shots are still frames with a crop
move, 5 are cards, and only s05–s07 move (Animation stays 17). No real lip sync. No beat-grid evidence. Sound is
silent, P5 (−9).

Resolved this loop (versus loop 31):
- #1 (part): s01, s02, s04, s20, s31 and s32 no longer contradict their beats. The bookends read with sound off.
- #2 (part): s21 push keeps the whole head (t 188.8). s02 and s31 are framed on her, not an arm. s31 and s32 have
  their own cameras.
- #3 (part): s20/s21 no longer reuse the palms-together standing pose (s21 still has palms together, but seated).
- #9 (part): `holds_check` fails G1 when holds_build.json is missing. Per-view moves can come from holds_build.json.

Watch (G4): the parent stays a faceless silhouette. Keep it gentle, not looming. Helmet on near the bike. Coco stays
on the footpath or garden side. PUBLIC_CUT must be true before any public upload, and the s09 "Monte Video" board
(x≈190–335, y≈112–145) must be swapped and tested on that hold too. Bedroom holds: keep the sleeping-child frames
soft and calm. Watch (Animation): don't count crop moves as animation. Watch (Look, Part D): warm and soft. Keep each
set's time of day. The new s31/s32 blue night and lit/unlit lamp are right. Don't brighten the night.
