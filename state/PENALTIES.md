# Penalties (ranked by points lost ÷ fix effort): after loop 28 (Evaluator score 76)

Score 76 = Story 19, Character 19, Animation 16, Look 12, Sound 1, Code 9 (auto score 35; gates G1–G4 pass; last kept 74).
Changes from loop 27 (74): Animation +1: Coco's turn no longer skates. Over the turn (f1344→f1356) her paws hold at
x≈320–355, y≈180–185 while the body swings from front-on to 3/4-left. In loop 27 the hind paws slid ≈20 px. The report
measures turn slide 0.1 cm and sit-hold drift 0.0 cm. The wag now visibly changes the tail between sit frames: the tip
alternates hidden / ≈15–20 px out, at x≈355–378, y≈175–183, f1380–f1434. Code +1: `wheel_parts` is back, so run_eval
no longer flags the wheel penalty. `stop_gap_to_gate_x_m` is read from the animated root. Shot `foot_slide_cm` now
covers trot, turn, sit hold and the planted foot. The README documents open_gate, key_step_turn and paw_drift_cm.
Story, Character and Look unchanged. The new 3/4 street camera makes the garden gate visible, but it reads as a closed
picket section. Harika's straddle still has a horizontal leg poking out under the hem. Her face turns away from
camera for the whole goodbye.

G1: s07 built and rendered headless with 28 frames in 180.9 s. The log has no traceback, only the usual Vulkan
warning. G2: 300.0 s, 33 shots; h090 mouth keys 1320–1370 still fit. G3: s07 used 8 samples and 49,782 tris (+108 for
the picket gate, which is CAST and gets Line Art as the key prop). Line Art from CAST. Preview total 407.1 s, which
still adds s06's stale 226.2 s, so it is under 600 s. G4: helmet on in all 28 frames. Harika stops in her own lane
next to the kerb with no traffic. Coco stays on the footpath and sits in front of the gate. No lettering, logos or
real places.

Coordinates are (x, y) in the 480×270 s07 frames. Preview frame n (0-based) = film frame 1272 + 6n.

Acceptance (loop 28):
1 pass. Builds and renders clean. The report has `wheel_parts` (torus ring, hub, 6 spokes, EXCLUDE), and
metrics.json's look note is clean. `stop_gap_to_gate_x_m` 1.1 is read from croot at f_cstop. Caveat: croot is keyed
to `gate_x + coco_stop_past_gate_m`, so the "measurement" just echoes the layout value. `gate_x` is also the closed
panel's centre (6.98), not the open gate or opening.
2 weak. Report: open_deg 70 and face_to_camera_deg 22.5. The gate is clearly visible beside Coco: red picket panel
at x≈311–383, y≈103–162, inked, with the lawn showing through, f1272–f1434. But it does not read as open. The
camera looks across the opening, so the swung panel's silhouette fills the gap between the wall end (x≈300–310) and
the right wall/pot (x≈375–410). It reads as a closed gate or a fence section. No hinge post, no visible gap and no
angled edge show. The criteria pull against each other: open ≥ 60° into the garden and face-on to this camera.
3 pass (from data; steps unverifiable at 4 fps). key_step_turn runs 1340–1360 with 4 diagonal-pair stages plus a
closing step. Planted slide 0.1 cm, sit-hold drift 0.0 cm, shot foot_slide_cm 0.1 covers all phases. Pixels show no
skating: paws stay at x≈320–355 across f1344/1350/1356. The preview samples land on stage boundaries (1344, 1356),
or on mid-stage 1350 with no visible lifted paw, so no step reads. The report's `unreachable_keys: 8` (planted legs
over-reached, IK miss 0.43 cm) is not gated.
4 weak. 38° at 1.5 Hz is not aliased at 4 fps (135° phase step), and the tip visibly changes from frame to frame.
But the tail still lies on or near the ground (tip y≈177–183 vs paw soles y≈182, f1374–f1434). The swing is mostly
toward and away from this camera, so it reads as a tail popping in and out behind the rump (hidden at f1392 and
f1410), not a side-to-side wag. The 20° lift only shows while she stands (f1362–1368, tail up at x≈355–365,
y≈130–150).
5 weak. Drop 13.0 cm (< 17), forward 10.4 cm. The left shoe is planted at x≈128–138, y≈185–195, f1356–f1434
(report 0.0/0.0). Helmet on in every frame. But the right leg still shows as a horizontal white tube under the
pinafore hem at x≈87–110, y≈160–172, f1368–f1434. The pinafore hangs as one flat blue sheet from chest to the front
hub (x≈88–130, y≈125–165), and no standing legs read. It reads as perched or kneeling on the bike, not standing over it.
Extra checks: a white box shows under her raised right arm (x≈102–110, y≈120–132, f1368–f1434). It looks like
shirt side or lining showing through. Harika is tight to the left edge in f1272–f1290 (body x≈5–45), though not
cut. The bottom ≈30% of the frame is empty road (y≈190–270). From f1350 her face is profile or back-3/4, so the
wave and smile read only from the arm. Coco stops dead from mid-trot: the root keys are linear, and her stride goes
to the stand pose in 2 frames (f1338→1340). The trot's last sampled frame, f1338, is mid-stride at x≈320–350.

1. Story/Staging (s07 gate, old #2 main part): the gate doesn't read as open (above), and Coco never goes back in
   through it (shots.json action, sfx:gate_latch) (−1.0, low–medium). Fix: keep the camera and swing the gate *away*
   from the camera's line (hinge at the +X end, or open toward the garden on the far side). Then the wall gap and lawn
   show beside the panel's edge. Add a hinge post / latch post (2 boxes). Then, in the last 1.5 s, trot Coco through
   the gap. Replace the "face-on" metric with "opening width visible on screen ≥ 30 px".
2. Character/Animation (s07 straddle, old #3): horizontal right leg below the hem (x≈87–110, y≈160–172), flat pinafore
   sheet to the hub, no standing read (−0.75, low–medium). Fix: put the right foot on the raised pedal, with the
   knee forward and up under the bar. Shorten the pinafore drape when straddling (shape key or skirt bone that
   follows the thighs). Let a little left leg show below the hem down to the planted shoe.
3. Animation (s07 Coco stop + tail, new/old #2 rest): dead stop from mid-trot (linear root, 2-frame stride-to-stand,
   f1338→1340). Sit tail on the ground, wag reads as pop-in/out (f1374–f1434). Turn steps invisible at 4 fps
   (−0.75, low). Fix: ease the croot over the last 0.4 s, with 2 shortening strides. Lift the sit tail to 35–45° and
   swing it in the camera plane. Render s07 at 6 fps or offset the sample frames so a mid-stage lifted paw shows.
   Gate `unreachable_keys` (8) in the turn.
4. Code (old #1 remainder): `stop_gap_to_gate_x_m` echoes the layout value and uses the closed-panel centre.
   open_gate mutates the hidden set gate's rotation and location ("kept in step"), not a separate panel reference.
   The turn's `unreachable_keys` 8 is not gated. `foot_to_ground_cm` is ankle vs bike root z, not a ray to the road
   (−1, low). Still open: README line 115 still says floor_contact_cm is "against its floor"; garden determinism null;
   run_eval.floor_contact skips None silently; contact_before_settle_cm ungated; "colours match style" False for
   classmate_2/4, guard, teacher; s06 builds the off-camera crossing. Fix: report the gap to the opening's far
   post, from the evaluated paw or root position. Return the panel object from open_gate for gate_face_deg. Gate
   unreachable_keys in run_eval. Ray-cast the planted sole. Always run determinism.
5. Staging/Look (s07 camera, new): Harika's face is turned away for the whole goodbye (f1350–f1434). The bottom ≈30%
   is empty road. Harika is tight to the left edge at the start (x≈5–45, f1272–f1290). White box under her arm
   (x≈102–110, y≈120–132) (−0.5, low). Fix: target 0.5 m lower and 0.4 m toward the road, or pan 10° left so
   Harika enters with a margin. Let her head turn bring her face toward the camera (look_yaw so the face is 3/4 to
   the lens). Check the shirt side panel under the raised arm.
6. Story/Staging (music room, old #4): s21 head off the top (x≈100–200, y≤25) and tanpura neck slice (x≈350–375); s20
   stands on the cushion, palms read as praying (x≈225–280, y≈75–245); Coco's head at her feet (−1.5, low–medium).
7. Look (garden lawn, old #5): lit lawn saturation 0.42 vs 0.37, no gradient; khaki hard shadow slabs (s25
   x≈310–480, y≈165–270); faint disc on stones (−0.5, low).
8. Look/Story (dance hall door view, old #6): bench leg cut (x≈115–150, y≈235–270), door edge-on, bells one lump,
   bare left wall, floating panel (−0.5, low).
9. Look/Staging (garden framing, old #7): s28 flat wall faces, trunk bar, cut pot; s27 canopy blob; s26 smudge (−0.5).
10. Story (garden beats, old #8): blank unheld sketchbook, no floating drawings, Luna sits, finale in home kurta (−1).
11. Look (s04 breakfast, old #9): cool-grey wall, grey wedges, uninked table, cut chair (−0.75, low).
12. Character/Look (music room pets, old #10): Coco blobby hip (s23), Luna ear crop and disc under tail (s22),
    pink smudges (s20) (−0.75, low).
13. Character (hands, old #11): pataka hands brown boxes; hand over the boy's face; cut hand; teacher namaste (−0.75).
14. Staging (school yard, old #12): gate rail across classmate_1's chin, bar through her, helmet behind
    classmate_3, rest-pose classmates (−0.5, low).
15. Story (dance hall, old #13): teacher off her block, empty mat/stick (−0.25, very low).
16. Staging (classroom, old #14): no one seated, hand above sketchbook, handless arm (−1, low–medium).
17. Character (s13, old #15): raised arm reads as a second head (−0.5).
18. Staging (s15, old #16): cropped heads, merged children, head over skirt (−0.5, low).
19. Character (aramandi, old #17): toe-out 48.8°, kneel from the mirror corner (−0.25, low).
20. Look (s19, old #18): black foreground disc, uninked mirror (−1, medium).
21. Look (dance hall, old #19): pink window-wall blotch (−0.25, low).
22. Look (G3 watch, old #20): school_exterior inks door, gate_pillar, porch_roof (−0.5, very low).
23. Look/Character (old #21): jaw shadow-beard band (street, lineup) (−0.75, low).
24. Look (classroom, old #22): mint blob, stepped bib; slab door, easel legs, cubby (−1, low).
25. Character (old #23): classmate face clones (−1, low–medium).
26. Character (teacher, old #24): T-shirt over tube skirt, no pallu (−1, medium).
27. Look (small, old #25): chart triangle, "!" pictogram, zebra dashes, bollards, guard plate/pole (−1.5).
28. Look (bedroom, old #26): lamp rings cut, flat sun patch, Coco head at bottom edge (−1.25, low).
29. Look (outfits, old #27): Line Art clutter on shells; dance and kurta hem bars (−1, low–medium).
30. Animation (s06/s07, old #28): rigid ponytail (stiff through s07's head turn, new camera f1350–f1434
    x≈104–112, y≈85–102), static backpack (−1.5, medium).
31. Look/Story (s01, old #29): thin roofscape, no disc or moon (−0.5, low–medium).
32. Character (Luna, old #30): sliver eye, stick tail, flat tail panels (−1.5, low).
33. Look (s06, old #31): skirt seam notch and Z-step (−0.5, low).
34. Animation (s06, old #32): Coco's trot skittery; s07's trot unjudgeable at 4 fps (−0.5, medium).
35. Small carry-overs, each −0.25: Coco tag/ear ring, tights outline, strap stub, fringe wedge, skirt hem tabs, pale
    spokes, U viseme dot, missing brow panels, Luna's pink blobs; bike has no kickstand (old #25 remainder).

Not ranked: front hair cap bob (s07 f1434 x≈105–150 under the helmet) (−1). Only s06 and s07 rendered; s01–s05,
s08–s33 are sheets or cards (~−14). No real lip sync (h090 temp flaps). No beat-grid evidence. Sound silent, P5 (−9).

Resolved this loop (versus loop 27):
- s07 report: `wheel_parts` restored (run_eval wheel flag gone); gap read from the animated root; Coco turn and
  sit-hold paw slide measured; shot foot_slide_cm covers trot, turn, sit hold and planted foot (old #1 s07 part).
- Coco's root pivot replaced by a stepping turn with no visible paw skating (old #2 pivot part).
- Wag frequency moved off the 4 fps alias (2.0 → 1.5 Hz) and widened (18° → 38°), and it now changes visibly
  between frames (old #2 wag part, partly).
- The gate is now a visible, inked picket gate beside Coco, not an edge-on sliver (old #2 gate part, partly).
- Straddle pelvis drop down from 17 to 13 cm (old #3, partly).

Watch (G4): if the gate swing or the trot-back changes, Coco stays on the footpath or garden side, and Harika stays in
her lane near the kerb with the helmet on. PUBLIC_CUT true before any public upload. Watch (Animation): 4 fps
previews hide steps and fast cycles; keep cycles off 2 Hz multiples. Watch (Look, Part D): golden hour warm and
soft; don't push the lawn further.
