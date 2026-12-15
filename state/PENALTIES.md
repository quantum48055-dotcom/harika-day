# Penalties (ranked by points lost ÷ fix effort): after loop 30 (Evaluator score 77)

Score 77 = Story 19, Character 19, Animation 17, Look 12, Sound 1, Code 9 (auto score 35; gates G1–G4 pass; last kept 77).
Changes from loop 29 (77): no category moved. Gains and losses in s05 cancel out. s05 is restaged in the garden by the door.
Gains: the goodbye now reads with sound off. Harika turns toward the door (root −20°, head 45.6°, no owl twist) and
waves with the door-side hand. Her face is a 3/4-to-profile view (one eye) instead of the back of her head. The parent
now has a bun, neck and shoulders in a darker doorway with an open leaf. The parent's hand is ≈100 px clear of Harika.
Contacts are still clean: drift 0.0 / 0.0 cm, contact 0.37 / 0.19 cm.
Losses: Harika shrank to ≈122 px tall (y≈100–222, was ≈150), so the buckle and smile beats are smaller. The parent is
≈183 px tall (y≈45–228), nearer the lens than she is, so a dark faceless figure dominates the left third. The parent's
raised arm is a straight stick: the code sets elbow bend 0 when the shoulder angle is > 100°, which is the whole wave.
The mouth and smile are not visible during n070 (f924–978). Coco faces the lens like a statue, and the tail reads as a
horn on its head. The buckle still reads as crossed forearms. The set lost its sky and trees and is mostly flat cream
wall. Sound is unchanged. Code is unchanged: the face angle is reported but not gated, and new inline literals were added.

G1: s05 built and rendered headless: 32 frames in 357.6 s, 8 keys, preview mp4 (4 fps, 8.0 s), contact sheet. The log
has no traceback or error. G2: 300.0 s, 33 shots; the animatic EDL s05 source is "render" (35.0 s, 8 s, h060 + n070).
G3: 8 samples, 51,466 tris, Line Art from CAST. Preview this loop is 472.6 s = 357.6 + 115 check renders, ≤ 600. The
115 s is hand-entered in state/loop_render_s.json. G4: helmet on in all 32 frames. Kid-safe, no lettering, logos or
real places. The parent is faceless with no features. The silhouette is not unsafe, but it is large and dark and near
the lens (see #2, Watch).

Coordinates are (x, y) in the 480×270 s05 frames. Preview frame n = film frame 840 + 6n.

Acceptance (loop 30):
1 pass. 8 keyframes (840…1026), 32-frame mp4, contact sheet, clean log. The animatic uses the render.
2 weak. face_to_camera_deg_waving 65.6 ≤ 80. run_eval adds metrics.face_to_camera, but it is not in gates_pass, so it
is reported, not gated. Head twist 45.6° (chest 13.7, neck 25.1) ≤ 60, over a 20° root turn. She waves with the
door-side right hand, 4 swings at 1.6 Hz. Pixels at f924–978: one eye shows (x≈290–296, y≈112–118). The face is
near-profile and no mouth or smile is readable (cheek x≈285–305, y≈118–132). So "eyes, mouth visible" is half met.
3 weak. The doorway interior is darker than the façade (luma 165 vs 226) ✓. Neck, shoulders and bun read ✓. No face ✓.
Hand clearance ≈100 px ✓. Elbow bend fails: `bend = 0 if a > 100`, so the raised arm is straight at f918–990
(x≈150–170, y≈15–110). The hand ball hits the lintel (x≈150–172, y≈15–35) and goes into the leaf edge at f924. The legs
are a single column with a rounded foot (x≈120–150, y≈190–235): a chess pawn, not a dress or two legs.
4 weak. No overlaps: Coco x≈218–255, Harika x≈280–325, bike x≈322–432. Her screen-right hand is tangent to the rear
tyre (x≈318–325, y≈160–185, f840 and f1020). Kickstand visible (x≈364–368, y≈190–210), lean 4°. The bike points
screen-right. The layout puts the gate behind the camera, so "toward the gate" cannot be checked on screen.
Drift 0.0 / 0.0 cm, contact 0.37 / 0.19 cm, soft contact shadows under both. Coco's wag barely reads (tail behind the head).
5 pass. Click f877 = 36.542 s, inside h060 [36.5, 37.5]. Helmet on in every frame. No new G2/G3/G4 issue. But
buckle_apart 0.03 / fwd 0.02 did not change the read: still crossed forearms (f858–882, x≈280–320, y≈118–140).
Score 77 ≥ 72, but not > 77 (target missed).

1. Story/Look (s05 parent, new): the parent looms. It is ≈183 px tall vs Harika ≈122 px and nearer the lens, a dark
   faceless figure filling the left third (x≈110–175, y≈45–235). Pawn legs. Straight-stick wave arm. The hand bumps the
   lintel or hides in the leaf (f918–990) (−1.0, low). Fix: put the door behind Harika's depth, not in front of her,
   e.g. `door_dx` and camera so that on screen the parent is ≤ 1.0× her height. Or push the camera 1.5 m back and to the
   right along the wall. Bend the elbow through the whole wave (`bend = 25 + 15·sin(...)`, no a > 100 cut-off). Cap the
   pivot at ≈135° so the hand stays ≥ 12 px under the lintel and in front of the leaf. Flare a dress hem over two legs.
2. Story/Character (s05 wave face, was #1, part resolved): near-profile, no mouth or smile during n070 "happy little
   skip" (f924–978). Harika is small in frame (−0.75, low–medium). Fix: end the wave with a look back to the lens
   and a smile (head −45° → −10° at ≈5.6 s, smile key, f966–1002). Or move the eye 1 m toward +X so
   face_to_camera ≤ 50. Use 35 mm or come 0.8 m closer so she is ≥ 140 px. Put face_to_camera in gates_pass.
3. Character/Story (s05 buckle, old #3): crossed horizontal forearms read as a chin-rest. No strap is visible and the
   pop is invisible (f858–882, x≈280–320, y≈118–140). Smaller in frame now (−0.5, low). Fix: elbows out and down,
   hands at the chin sides (wrist targets ±4 cm lateral, forearms ≥ 35° from horizontal). Add an inked dark chin strap.
   Make the buckle 2×. Add a head nod on f877.
4. Code (s05 new plus old #7): face_to_camera is labelled "gated" but sits outside gates_pass. The report says
   "elbow_bend 0.55 x shoulder angle" while the bend is 0 for the whole raised wave. silhouette_parts reports 9, but
   10 meshes are built. New inline literals: leaf 75°, lag 8°, cut-off 100°, 0.55. shots.json s05 action still says
   "At the front gate". `check_render_s` is hand-entered. The wrist metrics are IK misses to offset targets with the
   head at rest. s07 leftovers: stop_gap echo, unreachable_keys ungated, foot_to_ground not a ray, README line 115,
   garden determinism null, floor_contact skips None, contact_before_settle ungated (s05 −2.0 cm) (−1, low). Fix: add
   face_to_camera to gates. Report the measured elbow angle. Move the literals to layout.json. Parse check-render
   time from logs. Measure the evaluated wrist→buckle distance at the click, gated ≤ 6 cm.
5. Animation/Character (s05 Coco, new): front-on statue. No head turn toward Harika, no ear or breath. The tail tip
   reads as a horn above the head (x≈225–232, y≈165–178). Near-tangent to the door leaf edge (x≈213–220) (−0.5, low).
   Fix: yaw Coco 35–45° toward Harika so the tail and wag show in profile. Head tilt on the click, ear flick, 0.3 Hz
   breath. Move Coco 0.2 m right.
6. Story/Staging (s07 gate, old #4): the gate doesn't read as open, and Coco never goes back in through it (−1.0,
   low–medium). Fix: swing the gate off the camera line, hinge and latch posts, Coco trots through in the last
   1.5 s, metric "opening ≥ 30 px".
7. Look (s05 set, was #9, changed): blank cream wall fills ≈45% (x≈210–440, y≈0–125) with no window or sill. There are
   two flat wall planes with an unclear corner (x≈330). A ghost tree-shadow blob on the right wall (x≈440–470,
   y≈85–150). A cropped canopy sliver (x≈474–480, y≈40–80) and a fence cropped at the right edge (x≈440–480). No sky.
   The gate is off screen (−0.5, low). Fix: 2 windows with sills on the front, and a strip of sky or roof line. Hide
   or move the canopy so its shadow lands as a full soft shape. Keep the warm soft look; don't brighten.
8. Character/Animation (s07 straddle, old #5): horizontal right leg under the hem (x≈87–110, y≈160–172) and a flat
   pinafore sheet (−0.75, low–medium). Fix: right foot on the raised pedal with the knee up; shorter drape.
9. Animation (s07 Coco stop and tail, old #6): dead stop f1338→1340, pop-in wag, invisible turn steps (−0.75, low).
   Fix: ease croot over 0.4 s with 2 strides; sit tail at 35–45°; offset the sample frames.
10. Animation (s05 secondary, old #10, changed): a stiff straight horizontal arm on the way into the wave
    (f912–918, x≈250–290, y≈125–135). Feet stay front-on under the 20° root turn. Rigid ponytail in profile
    (x≈305–315, y≈115–135). Rigid parent arm (see #1) (−0.5, low–medium). Fix: raise the arm on an arc with the elbow
    leading; one small foot step on the turn; ponytail lag (see #16).
11. Staging/Look (s07 camera, old #8): face turned away for the goodbye (f1350–f1434). Empty road; tight left edge.
    White box under the arm (x≈102–110, y≈120–132) (−0.5, low). Fix: reuse the s05 restage idea (subject between
    lens and target, target ≤ 90° from lens). Hide the shirt side panel when the arm is up.
12. Old #6–#10 (music room crops/praying palms −1.5; garden lawn −0.5; dance-hall door view −0.5; garden framing
    −0.5; garden beats: blank sketchbook, Luna sits, finale kurta −1) (−4.0, low–medium each).
13. Old #11–#16 (s04 breakfast −0.75; music-room pets −0.75; hands −0.75; school yard −0.5; dance hall −0.25;
    classroom no one seated −1) (−4.0, low).
14. Old #17–#21 (s13 arm as second head −0.5; s15 crops −0.5; aramandi toe-out −0.25; s19 black disc/uninked
    mirror −1, medium; pink blotch −0.25) (−2.5).
15. Old #22–#27 (school_exterior inks; jaw shadow band, also on s05 at f1002–1026, x≈283–300, y≈126–132; classroom
    mint blob/slab door; classmate face clones; teacher T-shirt, no pallu; chart triangle, "!" pictogram, zebra dashes,
    bollards, guard plate) (−5.25 total).
16. Animation (s05/s06/s07, old #30): rigid ponytail (s05 profile f924–978, s07 f1350–f1434); the backpack is not
    visible at all in s05 now (−1.5, medium).
17. Look (bedroom, outfits, s01, old #28, #29, #31): lamp rings, sun patch; Line Art clutter on shells, hem bars; thin
    roofscape (−2.75). 18. Character (Luna, old #32): sliver eye, stick tail (−1.5, low).
19. Look/Animation (s06, old #33–#34): skirt seam notch; Coco's trot skittery (−1.0).
20. Small carry-overs, each −0.25: Coco tag/ear ring, tights outline, strap stub, fringe wedge, skirt hem tabs, pale
    un-inked spokes (s05 x≈330–430), U viseme dot, brow panels, Luna's pink blobs, Harika's hand tangent to the
    s05 rear tyre (x≈318–325, y≈160–185).

Not ranked: front hair cap bob (−1). Only s05–s07 rendered; s01–s04 and s08–s33 are sheets or cards (~−13). No real
lip sync (h060/h090 temp flaps). No beat-grid evidence. Sound silent, P5 (−9).

Resolved this loop (versus loop 29):
- The back of the head for the whole wave and the owl twist (old #1): now a 3/4-to-profile face, head 45.6° over a 20°
  root turn, face_to_camera 65.6 (the leftover is #2).
- The pale pictogram door (old #2): a darker hallway, an open door leaf, and a bun/neck/shoulders silhouette. The
  parent's hand is no longer tangent to Harika's helmet (≈100 px clear). New problems are in #1.
- Coco's nose over the front rim (old #11): no overlap now.
- `bike_yaw_deg` code default vs layout mismatch (part of old #7): both −90 now. Canopies are no longer taken as
  ground in `_settle` / `ground_at`.

Watch (G4): the parent stays a faceless silhouette. Keep it gentle and not looming: no larger on screen than Harika,
lit doorway behind it, visible friendly wave. Helmet on whenever near the bike; Coco on the footpath or garden side.
PUBLIC_CUT true before any public upload. Watch (Animation): 4 fps previews hide steps and fast cycles; keep cycles
off 2 Hz multiples. Watch (Look, Part D): warm and soft; don't push brighter or flatter. The s05 garden has already
lost the sky and tree depth that s06 keeps, so don't flatten it more.
