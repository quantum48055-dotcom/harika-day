# Penalties (ranked by points lost ÷ fix effort): after loop 27 (Evaluator score 74)

Score 74 = Story 19, Character 19, Animation 15, Look 12, Sound 1, Code 8 (auto score 35; gates G1–G4 pass; last kept 72).
Changes from loop 26 (72): Story +1: s07's goodbye now reads with sound off. Harika brakes, puts a foot down, turns to
Coco and waves (f1356–f1404), and Coco turns side-on and sits facing her. Animation +2: braking sync comes from the
distance function, the planted foot does not move (shoe at x≈160–172, y≈177–186 from f1350 to f1434), the wave
shows three forearm swings in the 4 fps preview, and Coco turns, sits and wags. Character unchanged: Coco's profile
sit now reads, but the straddle pose fans the pinafore into a flat sheet and splays the right knee. Look unchanged.
Code −1: the README gained a s07 / contact section, but the s07 report dropped `wheel_parts` (so run_eval now flags
"wheel spokes/hub missing or inked"), hard-codes `stop_gap_to_gate_x_m: 0.0`, and measures Coco's slide only during
the trot.

G1: s07 built and rendered headless with 28 frames in 181.4 s. The log has no traceback, only the usual Vulkan
warning. G2: 300.0 s, 33 shots; h090 mouth keys 1320–1370 (2.1 s) fit max_dur 3.0. G3: s07 used 8 samples and
49,674 tris, with Line Art from CAST. Touched-shot render was 181.4 s. No set sheets were re-rendered this loop.
metrics.json's 407.6 s still adds s06's stale 226.2 s, and is under 600 s anyway. G4: helmet on in all 28
frames. Harika stops in her own lane, ≈0.9 m from the kerb (bike x≈135 vs kerb x≈207 at y≈185), with no traffic.
Coco stays on the footpath and sits calmly. No lettering, logos or real places. Animatic EDL s07 = "render"
(57.0 s frame checked).

Coordinates are (x, y) in the 480×270 s07 frames. Preview frame n (1-based) = film frame 1272 + 6(n−1).

Acceptance (loop 27):
1 pass. Builds and renders clean. Wheels are keyed every frame from `braking_dist_fn` (linear speed ramp from
f1315 to the halt at f1344). `pedal_legs(dist_fn=)` gives crank = wheel / 2. bike_sync_err_deg 0.0 over 15 samples,
using the same dist_fn. foot_to_pedal_cm 0.0. Minor: report lost `wheel_parts` (Code #1).
2 pass. halt_frame 1344 (3.0 s). The left foot is planted by f1350, its last leg key: at f1344 the shoe is still
coming down, at f1350 it is on the road. foot_to_ground 0.0 cm and planted slide 0.0 cm. Pixels agree: the shoe holds
at x≈160–172, y≈177–186 from f1350 to f1434, level with the tyre contact (y≈190). The bike leans toward the kerb (front
wheel top tilts screen-right). Caveat: foot_to_ground compares the ankle with the bike root z, not a ray to the road,
and no contact shade shows under the shoe.
3 pass. The wave runs f1356–f1404 (inside h090 to f1392, then 0.5 s past). Preview forearm alternates out/in at
1362/1368/1374/1380/1386/1392 (hand x≈165–180, y≈90–115). The head turns to Coco from f1350 (look_yaw 20/50°, face
profile screen-right). The right hand stays on the left bar end (x≈120–130, y≈110–115). The left hand is back on
the grip by f1410.
4 weak. Coco stops at f1319 level with gate.003 (x 6.98). The gap is 0 by construction, and the report field is
hard-coded. She turns side-on f1321–1331 and sits from f1334, and the profile sit reads, with hind legs folded at
f1344–f1434 (x≈280–335, y≈140–180). But the gate does not read. It is the same edge-on teal sliver as loop 26
(x≈293–298, y≈95–108), half behind a marigold pot and Coco's head. The pivot slides her hind paws ≈20 px outward
with no steps (f1320 paws x≈298–312 → f1332 x≈297–333). The wag is a ≈6 px tail-tip flicker along the ground (tip
alternates x≈335/343, y≈178, f1356–f1398). The 2 Hz wag is sampled at its extremes by 4 fps.
5 pass. Helmet on in every frame. `find_gate` picks an existing street gate. There is no new set geometry
(set_objects 377, tris unchanged).
Extra checks: the mouth flap is a 2–3 px dark dot, readable only in front-on f1320–1338. From f1350 on it is profile
and unreadable, and the flap runs over the braking, not the wave. The straddle (17 cm drop, 13.6 cm forward) shows no
torso-through-frame clip, but the pinafore fans sideways to her right (f1386 x≈113–142, y≈127–174), with the right
knee poking out its edge (x≈118–125, y≈147–155) and the right foot/pedal hidden. It reads as kneeling side-saddle.

1. Code (old #1 + new): the s07 build report dropped `wheel_parts`, so run_eval logs a false "wheel spokes/hub
   missing or inked (loop 4 penalty)". `stop_gap_to_gate_x_m` is a literal 0.0. Coco `foot_slide_cm` covers only
   f0..f_cstop (pivot and sit unmeasured), yet the shot's top-level foot_slide_cm reads 0.0. `foot_to_ground_cm`
   is ankle vs bike root z, not a ray to the road. Still open: README line 115 still says floor_contact_cm is
   "against its floor"; garden determinism null; run_eval.floor_contact skips None silently; contact_before_settle_cm
   ungated; "colours match style" False for classmate_2/4, guard, teacher; s06 builds the off-camera crossing (−1.5,
   low). Fix: add wheel_parts to stage_goodbye info; measure the gate gap and the pivot/sit paw slide; ray-cast the
   planted sole; always run determinism.
2. Story/Animation (s07 remainder, old #2): the gate is not readable (sliver above). Coco never trots back in
   through it (shots.json action, sfx:gate_latch). The pivot slides her paws. The wag is too small to read. The line's
   mouth flap happens while she brakes, facing forward (−1.25, medium). Fix: swing the camera 25–35° so the gate
   faces it (or a gate 1 m nearer the kerb line), with a 2–3 step turn, a wider wag (35–40°, tail raised off the
   ground), a last-1.5 s trot through the gate, and mouth keys after the head turn (f1350–1392).
3. Character/Animation (s07 straddle, new): pinafore flat fan and splayed right knee (f1356–f1434 x≈113–142,
   y≈127–174); right leg/foot on pedal hidden (−0.75, low–medium). Fix: knee pole forward (+x), not outward; a skirt
   bone/shape key that hangs between the knees; less forward slide.
4. Story/Staging (music room, old #3): s21 head off the top (x≈100–200, y≤25) and tanpura neck slice (x≈350–375); s20
   stands on the cushion, palms read as praying (x≈225–280, y≈75–245); Coco's head at her feet (−1.5, low–medium).
5. Look (garden lawn, old #4): lit lawn saturation 0.42 vs 0.37, no gradient; khaki hard shadow slabs (s25
   x≈310–480, y≈165–270); faint disc on stones (−0.5, low).
6. Look/Story (dance hall door view, old #5): bench leg cut (x≈115–150, y≈235–270), door edge-on, bells one lump,
   bare left wall, floating panel (−0.5, low).
7. Look/Staging (garden framing, old #6): s28 flat wall faces, trunk bar, cut pot; s27 canopy blob; s26 smudge (−0.5).
8. Story (garden beats, old #7): blank unheld sketchbook, no floating drawings, Luna sits, finale in home kurta (−1).
9. Look (s04 breakfast, old #8): cool-grey wall, grey wedges, uninked table, cut chair (−0.75, low).
10. Character/Look (music room pets, old #9): Coco blobby hip (s23), Luna ear crop and disc under tail (s22),
    pink smudges (s20) (−0.75, low).
11. Character (hands, old #10): pataka hands brown boxes; hand over the boy's face; cut hand; teacher namaste (−0.75).
12. Staging (school yard, old #11): gate rail across classmate_1's chin, bar through her, helmet behind
    classmate_3, rest-pose classmates (−0.5, low).
13. Story (dance hall, old #12): teacher off her block, empty mat/stick (−0.25, very low).
14. Staging (classroom, old #13): no one seated, hand above sketchbook, handless arm (−1, low–medium).
15. Character (s13, old #14): raised arm reads as a second head (−0.5).
16. Staging (s15, old #15): cropped heads, merged children, head over skirt (−0.5, low).
17. Character (aramandi, old #16): toe-out 48.8°, kneel from the mirror corner (−0.25, low).
18. Look (s19, old #17): black foreground disc, uninked mirror (−1, medium).
19. Look (dance hall, old #18): pink window-wall blotch (−0.25, low).
20. Look (G3 watch, old #19): school_exterior inks door, gate_pillar, porch_roof (−0.5, very low).
21. Look/Character (old #20): jaw shadow-beard band (street, lineup) (−0.75, low).
22. Look (classroom, old #21): mint blob, stepped bib; slab door, easel legs, cubby (−1, low).
23. Character (old #22): classmate face clones (−1, low–medium).
24. Character (teacher, old #23): T-shirt over tube skirt, no pallu (−1, medium).
25. Look (small, old #24): chart triangle, "!" pictogram, zebra dashes, bollards, guard plate/pole (−1.5).
26. Look (bedroom, old #26): lamp rings cut, flat sun patch, Coco head at bottom edge (−1.25, low).
27. Look (outfits, old #27): Line Art clutter on shells; dance and kurta hem bars (−1, low–medium).
28. Animation (s06/s07, old #28): rigid ponytail (stiff through s07's head turn, f1350–f1434 x≈140–150,
    y≈80–100), static backpack (−1.5, medium).
29. Look/Story (s01, old #29): thin roofscape, no disc or moon (−0.5, low–medium).
30. Character (Luna, old #30): sliver eye, stick tail, flat tail panels (−1.5, low).
31. Look (s06, old #31): skirt seam notch and Z-step (−0.5, low).
32. Animation (s06, old #32): Coco's trot skittery; s07's trot unjudgeable at 4 fps (−0.5, medium).
33. Small carry-overs, each −0.25: Coco tag/ear ring, tights outline, strap stub, fringe wedge, skirt hem tabs, pale
    spokes, U viseme dot, missing brow panels, Luna's pink blobs; bike has no kickstand (old #25 remainder).

Not ranked: front hair cap bob (s07 f1434 x≈105–150 under the helmet) (−1). Only s06 and s07 rendered; s01–s05,
s08–s33 are sheets or cards (~−14). No real lip sync (h090 temp flaps). No beat-grid evidence. Sound silent, P5 (−9).

Resolved this loop (versus loop 26):
- s07 parting beat (old #2 main part): braking stop by f1344, left foot planted f1350 with 0 slide, bike leaned to
  the kerb, head to Coco, 3-swing left-hand wave in h090, hand back on the grip; Coco stops level with a real set
  gate, turns side-on, sits in profile and wags.
- Straddle stop pose exists (old #25 main part).
- README section "Shots in motion" documents surface_contact/contact_shadow/settle and the s07 layout keys (part
  of old #1).
- G3 watch: only the touched shot rendered this loop (no set sheets).

Watch (G4): if the gate is moved or the trot-back is built, Coco stays on the footpath/garden side, and Harika stays
in her lane near the kerb with the helmet on. PUBLIC_CUT true before any public upload. Watch (Animation): the
wave and wag frequencies alias at 4 fps; use 6 fps or off-grid wave_hz (1.6 Hz is fine, 2.0 Hz wag is not).
Watch (Look, Part D): golden hour warm and soft; don't push the lawn further.
