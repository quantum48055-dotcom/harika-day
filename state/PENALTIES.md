# Penalties (ranked by points lost ÷ fix effort): after loop 29 (Evaluator score 77)

Score 77 = Story 19, Character 19, Animation 17, Look 12, Sound 1, Code 9 (auto score 35; gates G1–G4 pass; last kept 76).
Changes from loop 28 (76): Animation +1. s05 is now a rendered, animated shot, not a card. Its contacts are clean: shoes
fixed at x≈130–168, y≈208–228 in all 32 frames (feet drift 0.0 cm), Coco's paws fixed (0.0 cm). The arms rise on
an arc from the sides (f840→f858). The click is at f877, inside h060 (36.542 s vs 36.5–37.5), with mouth keys at f876–900.
Then one hand checks the strap while the other hangs (f888–906). The parent's arm visibly alternates diagonal/vertical
f900–990, and the end hold (f1002–1026) cuts cleanly into s06. Story, Character and Look are unchanged.
Gains: the helmet + goodbye beat is now on screen, with the front-view smiles at f912 and f1002–1026.
Losses that cancel them: Harika's face is turned away (back of head) for the whole wave, f918–990, which is most of
n070 "Her heart gave a happy little skip". The parent reads as a pictogram on a pale door. The buckle reads as
crossed forearms under the chin. The upper half of the frame is a blank façade. Sound and Code are unchanged:
README is current and the G3 per-loop accounting now matches the spec, but the new buckle metric does not measure
what it is named for.

G1: s05 built and rendered headless: 32 frames in 260.4 s, 8 keys, preview mp4 (4 fps, 8.0 s), contact sheet. The log
has no traceback. G2: 300.0 s, 33 shots; animatic EDL s05 source "render"; h060 mouth keys 876–900 fit. G3: 8 samples,
50,914 tris, Line Art from CAST. Preview this loop is 370.4 s = s05 260.4 + 110 check renders. The 110 s comes from the
hand-written state/loop_render_s.json ("about 8 s each"), not from logs. run_eval now sums touched shots only, which
matches the spec. G4: helmet on in all 32 frames (she is not riding). Kid-safe, no lettering, logos or real places.
The parent icon is not lettering, but it reads like door signage (see #2).

Coordinates are (x, y) in the 480×270 s05 frames. Preview frame n = film frame 840 + 6n.

Acceptance (loop 29):
1 pass. 8 keyframes (840…1026), 32-frame preview mp4, contact sheet, clean log. The animatic uses the render.
2 weak. The click (f877) is inside h060. Pixels: both forearms meet under the chin (x≈128–167, y≈108–125) at f858–882.
At f888–906 the right hand is at the chin and the left hangs at the hip, so the check reads. Helmet on in every
frame. But "wrist within 6 cm of the buckle" is not verified. The reported `buckle_wrist_miss_cm` 0.0 is the IK miss
to a target offset (±1.2, −5, −3.5) cm from the buckle, so ≈6.2 cm by construction. It is also computed with the
head at rest while the head pitches 14° down. No strap or buckle is visible at 480 px, and the 1.35× buckle pop is
invisible. The crossed horizontal forearms read as a chin-rest, not as buckling.
3 fail. The parent is in frame all shot, faceless and flat navy. It waves 5 cycles (data) and visibly (f900–990).
Harika's head turns 110° and her door-side right arm waves 4 swings at 1.6 Hz. But the report's face-to-camera
angle is 132° (limit 80), and the pixels show the back of the helmet and ponytail at f918–990. The cause is layout:
the door is ≈150° from the camera as seen from Harika (5 m behind, 2.4 m left), so no head turn can satisfy both.
The turn is a 110° head-and-neck twist over front-facing feet (x≈130–168, y≈208–228), with no hip step: an owl twist.
4 pass. Tail tip 26.1 cm above the hips (data). The tail is up at x≈393–405, y≈160–185 in every frame. Wag 34° at
1.5 Hz: the tip shifts ≈5–8 px, leaning right at f876 and f912 and vertical at f930–984. It reads, but small.
Paw/feet drift 0.0. Contact 0.37 / 0.19 cm. Contact shadows are visible under Harika (x≈120–185, y≈218–232) and
Coco (x≈375–440, y≈228–248).
5 weak. Kickstand visible (grey rod x≈285–292, y≈195–218). Bike upright (4° lean), wheels on the footpath. It points
+X, away from the gate: front wheel at x≈318–368, gate at x≈108–185. The layout note says this is deliberate, for
the s06 ride direction. That is a sound reason, but the check as written fails. No new G2/G3/G4 issue.
Score 77 ≥ 71 and > 76.

1. Story/Character (s05 wave, new): face turned away f918–990, through most of n070; owl twist (head 110° over
   front-facing feet) (−1.0, medium). Fix: change the geometry, not the twist limits. Move `camera_rel.eye` ≈3 m
   to +X and 1 m toward the wall, re-aim the target, and/or set `door_dx` so the doorway sits screen-left near
   her depth (e.g. the porch on the garden path 1.5 m inside the gate), so the door is ≤ 110° from camera.
   Then turn the root 25–35° with one foot step (hips lead), with the head ≤ 60° on top. Gate
   `face_to_camera_deg_waving` ≤ 80 in run_eval.
2. Story/Look (s05 parent, new): reads as a pictogram on a pale door. The doorway interior is lit cream
   (x≈78–130, y≈62–127), the disc head is detached from a block body, and the arm is a stick. The parent's arm is
   tangent to Harika's helmet and raised hand at x≈110–135, y≈65–100, f888–984 (−0.75, low). Fix: dim warm doorway
   interior plus an open door leaf. Rounder silhouette: neck, shoulders, hair or bun bump, mitten hand, elbow bend
   in the wave. Shift `door_dx` ≈0.8 m left (or Harika right) so the hand clears her helmet by ≥ 20 px.
3. Character/Story (s05 buckle, new): crossed horizontal forearms under the chin read as a chin-rest. No strap is
   visible and the click pop can't be seen (f858–882) (−0.5, low). Fix: hands at the chin sides with fingertips
   meeting (`buckle_apart_m` 0.03, `buckle_fwd_m` 0.02). Add a visible, inked dark chin strap from the helmet rim to
   the buckle. Make the buckle 2×, and add a small head nod on the click frame.
4. Story/Staging (s07 gate, old #1): the gate doesn't read as open, and Coco never goes back in through it (−1.0,
   low–medium). The same panel behind Harika in s05 (x≈108–130 and 165–185) also reads as a fence piece. Fix: swing the
   gate away from the camera's line, add hinge and latch posts, trot Coco through the gap in s07's last 1.5 s, and
   metric "opening width on screen ≥ 30 px".
5. Character/Animation (s07 straddle, old #2): horizontal right leg under the hem (x≈87–110, y≈160–172), flat pinafore
   sheet down to the hub (−0.75, low–medium). Fix: right foot on the raised pedal with the knee up; shorten the drape
   when straddling; show the left leg down to the planted shoe.
6. Animation (s07 Coco stop and tail, old #3): dead stop f1338→1340, sit tail on the ground with a pop-in/out wag,
   turn steps invisible at 4 fps (−0.75, low). Fix: ease croot over the last 0.4 s with 2 short strides; lift the
   sit tail to 35–45° and wag it in the camera plane; offset the sample frames; gate unreachable_keys.
7. Code (s05 metrics plus old #4): `buckle_wrist_miss_cm` / `check_wrist_miss_cm` are IK misses to offset targets
   computed with the head at rest, not wrist-to-buckle distances. face_to_camera is reported but not gated.
   `check_render_s` is hand-entered. Pole vectors, check offsets and 0.3/0.55 twist splits are inline literals.
   Code defaults `bike_yaw_deg` to −90 while the layout says 0. s07 leftovers: `stop_gap_to_gate_x_m` echoes the layout and
   unreachable_keys 8 is ungated; foot_to_ground is not a ray; README line 115 "against its floor"; garden
   determinism null; floor_contact skips None; contact_before_settle ungated (s05 Harika −2.0 cm) (−1, low).
   Fix: frame_set(click) and measure the evaluated wrist→buckle world distance, gated ≤ 6 cm. Gate the face
   angle. Parse check-render time from logs. Move the literals to layout.json. Return the gate panel from open_gate.
8. Staging/Look (s07 camera, old #5): Harika's face turned away for the goodbye (f1350–f1434), the same flaw as s05
   #1. Bottom 30% empty road; tight left edge (x≈5–45, f1272–f1290). White box under the arm (x≈102–110,
   y≈120–132), which also shows in s05 at f876 (x≈157–165, y≈132–148) (−0.5, low). Fix: as before. Hide the shirt side
   panel under the bib when the arm is up.
9. Look (s05 set, new): blank flat façade fills the top ≈47% (x≈35–350, y≈0–128), with no window, eave or roof line.
   Roof slivers are cut at the corners (x≈0–35, y≈0–20; x≈355–385, y≈0–25) (−0.5, low). Fix: tilt down 3–4° or lower
   the target 0.3 m. Add 2 windows with sills and an eave line. Keep the warm soft look; don't brighten.
10. Animation (s05 secondary, new): turn with locked hips. Coco is a statue apart from the tail (no head, ear or
    breath). Parent arm is a rigid stick. Ponytail is rigid in the back view (x≈160–170, y≈95–110) (−0.5, low–medium).
    Fix: hip step in the turn; Coco head tilt toward Harika on the click, an ear flick and 0.3 Hz breathing; bend
    the parent's elbow; ponytail lag (see #16).
11. Staging (s05 bike, new): points away from the gate (check 5). Coco's nose overlaps the front rim (x≈355–375,
    y≈165–200) (−0.25, very low). Fix: keep +X for s06 and amend the check. Move Coco 0.3 m right/forward.
12. Old #6–#10 (music room crops/praying palms −1.5; garden lawn −0.5; dance-hall door view −0.5; garden framing
    −0.5; garden beats: blank sketchbook, Luna sits, finale kurta −1) (−4.0, low–medium each).
13. Old #11–#16 (s04 breakfast −0.75; music-room pets −0.75; hands −0.75; school yard −0.5; dance hall −0.25;
    classroom no one seated −1) (−4.0, low).
14. Old #17–#21 (s13 arm as second head −0.5; s15 crops −0.5; aramandi toe-out −0.25; s19 black disc/uninked
    mirror −1, medium; pink blotch −0.25) (−2.5).
15. Old #22–#27 (school_exterior inks; jaw shadow band; classroom mint blob/slab door; classmate face clones;
    teacher T-shirt, no pallu; chart triangle, "!" pictogram, zebra dashes, bollards, guard plate) (−5.25 total).
16. Animation (s05/s06/s07, old #30): rigid ponytail (s05 back view f918–990, s07 f1350–f1434); static backpack
    (only a yellow strap sliver shows in s05, x≈168–172, y≈118–132) (−1.5, medium).
17. Look (bedroom, outfits, s01, old #28, #29, #31): lamp rings, sun patch; Line Art clutter on shells, hem bars; thin
    roofscape (−2.75). 18. Character (Luna, old #32): sliver eye, stick tail (−1.5, low).
19. Look/Animation (s06, old #33–#34): skirt seam notch; Coco's trot skittery (−1.0).
20. Small carry-overs, each −0.25: Coco tag/ear ring, faceted flank band (s05 x≈398–410, y≈185–225), tights
    outline, strap stub, fringe wedge, skirt hem tabs, pale un-inked spokes (s05 x≈230–370), U viseme dot, brow
    panels, Luna's pink blobs.

Not ranked: front hair cap bob (−1). Only s05–s07 rendered; s01–s04 and s08–s33 are sheets or cards (~−13). No real
lip sync (h060/h090 temp flaps). No beat-grid evidence. Sound silent, P5 (−9).

Resolved this loop (versus loop 28):
- s05 rendered and animated with a buckle, a strap check, a wave, a parent silhouette, Coco wagging, contact shadows
  and zero drift; the animatic uses it (old "s05 card" part of the not-ranked item).
- The bike now has a visible kickstand (old #35 "no kickstand").
- G3 preview time counts touched shots plus check renders per the spec, so the stale s06 seconds are gone.

Watch (G4): the parent stays a faceless silhouette; helmet on whenever near the bike; Coco on the footpath or garden
side. PUBLIC_CUT true before any public upload. Watch (Animation): 4 fps previews hide steps and fast cycles; keep
cycles off 2 Hz multiples. Watch (Look, Part D): warm and soft; don't push brighter or flatter.
