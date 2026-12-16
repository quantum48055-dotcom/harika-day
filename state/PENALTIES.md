# Penalties (ranked by points lost ÷ fix effort): after loop 31 (Evaluator score 77)

Score 77 = Story 18, Character 19, Animation 17, Look 13, Sound 1, Code 9 (auto score 35; gates G1–G4 pass; last kept 77).
Changes from loop 30 (77): Story −1, Look +1, the other categories did not move. The total is the same, so the target
(> 77) is missed. The floor (≥ 72) is met.
Gains: 25 of the 30 card shots are now rendered pictures in the animatic (render/holds.py, 576×324, 8 samples, Line Art
from CAST). Each one moves as an eased crop window (edit/animatic.py `hold_move`). The film now shows the colour script
from start to end: lilac-peach dawn (s01–s02), bright morning (s03, s04, s08, s09), mint classroom (s10–s13), peach
warm afternoon (s15–s23), golden hour (s25–s30) and blue night (s31–s32). With sound off you can now see all three
hobbies (sketchbook s11, dance s15–s19/s26–s30, tanpura and singing s20–s21) and both pets in their sets. The render
seconds are measured and written by the tool (this closes the old "check_render_s hand-entered" item for this loop).
Losses: the holds are generic set-sheet poses, not each shot's key pose. Six holds contradict their shot's action, and
three of them fall on the morning→bedtime bookends (s01, s31, s32), so the arc no longer reads with sound off. Before,
the cards at least said the right beat in words. s31/s32 use the same cameras as s02/s01, recoloured. A digital crop is
not a crane or an orbit, and in s21 the push-in crop cuts her head at the brow. Animation does not change: these are
still frames.

G1: holds.py built and rendered 25 holds headless. holds.log has only the usual "Unable to initialize a Vulkan 1.1
instance" warning, with no traceback or error. holds_build.json has one png for each shot. s05–s07 are unchanged
(no diff in their previews or contact sheets). G2: 300.0 s, 33 shots. The EDL has 3 render, 25 hold and 5 card shots
(s12, s14, s18, s24, s33), and every narration line sits inside its shot. G3: 8 samples, max 50,914 tris, Line Art
source CAST on all 25. Preview this loop is 205.9 s (the sum of per-shot render_s), ≤ 600. Build time (21.2 s) is not
counted, and log wall time is ≈228 s. Both are still far under 600. "All shots ever" is 667.5 s, but that is not the
per-loop gate. G4: helmet on Harika in s08 (orange shell, x≈40–75, y≈115–145) and s09 (x≈265–280, y≈183–195), and in
all s05–s07 frames. She waits on the curb and the guard holds a paddle at the zebra (s08). Pets are calm and close by.
Nothing scary. No logos. One exception for lettering: the s09 gate board reads "Monte Video" (x≈190–335, y≈112–145).
That is SPEC's SCHOOL_SIGN with PUBLIC_CUT false, which SPEC allows, so the gate passes. But it is lettering, and the
name is also a real city's, so see Watch.

Coordinates are (x, y) in the 576×324 hold pngs (state/previews/latest/holds/<id>.png) unless an animatic time
(t = s, 480×270) is given. The s05–s07 coordinates are in their 480×270 preview frames, as before.

Acceptance (loop 31):
1 pass. 25 pngs (s01–s04, s08–s11, s13, s15–s17, s19–s23, s25–s32). The log is clean. All have 8 samples, Line Art
from CAST and ≤ 50,914 tris. G1 runs `holds_check`. But `holds_check` returns pass when holds_build.json is missing
(see #9).
2 pass. The animatic is 300.0 s. The 25 holds play with moves: s01 crane down (t 0.1 vs 7.8, the window drops and zooms
1.10×), s09 push (t 70.1 vs 79.8), s21 push (t 179.1 vs 188.8), s30 crane up (t 268.1 vs 279.8). Only s12, s14, s18,
s24 and s33 are still cards, and s05–s07 are still renders. The EDL does not record each hold's move (minor).
3 pass. 205.9 s, measured and written by holds.py into state/loop_render_s.json for loop 31. Build seconds are left
out (≈21 s). That does not matter for the gate.
4 weak. The colour script is followed in all 25 ✓. Helmet on in s08/s09 ✓. Nothing scary ✓. No logos ✓. But the check
said "no lettering", and s09 shows the "Monte Video" board (allowed by SPEC, PUBLIC_CUT false). s31/s32 are night
recolours of the s02/s01 frames, with the lamp lit and Harika up (see #1).
Score 77 ≥ 72, but not > 77 (target missed).

1. Story (holds contradict their beats, new): six holds show the opposite of their action, and two more miss the key
   beat. The first and last beats are among them, so "morning→bedtime" does not read with sound off (−1.5, low–medium).
   - s01 "asleep, Luna curled on the quilt": Harika stands awake by the desk (x≈360–500, y≈130–324). The bed is empty,
     Luna sits upright (x≈310–345, y≈140–185), and a sunrise over rooftops is never shown.
   - s02 "Coco nudges her cheek, eyes flutter open": she is not in bed. Only a cropped lilac arm shows at the right edge
     (x≈490–576, y≈150–300). Luna sits upright, not curled. Coco faces the bed foot.
   - s04 "breakfast, packs sketchbook": the room is empty. A table, a plate and a glass (x≈110–420, y≈120–324), no
     Harika, no backpack. Luna sits on the sill (x≈345–375, y≈5–70).
   - s20 "sits cross-legged, plucks the tanpura": she stands with her palms together (x≈265–340, y≈70–280). The tanpura
     stands alone (x≈385–445, y≈85–295).
   - s31 "in bed by lamplight, one last sketch": the s02 framing at night. No Harika, only an arm at the right edge
     (x≈500–576, y≈180–300). No sketchbook.
   - s32 "switches the lamp off; pets curl at the foot of the bed": the lamp is on (x≈145–190, y≈135–195), Harika stands
     at the right (x≈410–560, y≈105–324), and the pets sit apart.
   - s29 "drawings float up and circle her": none are in frame. s11 "draws Coco and Luna in pencil": the page has two blue
     circles (x≈255–355, y≈160–210) and there is no pencil in her hand.
   Fix: give each hold a per-shot pose override in data (e.g. `sets/<set>.json` view → `pose: "asleep" | "sit_mat" |
   "in_bed_sketch"`, `props_on/off`, `lamp: off`). Or push s01/s31/s32 forward into full renders first. At minimum,
   s01 asleep in bed, s31 in bed with sketchbook, s32 lamp off with the pets curled: these three set the arc.
2. Look/Staging (hold crops, new): the s21 push-in ends with her head cut at the brow (t 188.8, x≈150–320, y≈0–20). The
   hold already crops the head top (x≈130–250, y≈0). Harika is cut to an arm by the right edge in s02/s31, and to a
   head-and-shoulder sliver in s11 (x≈380–576, y≈0–324). In s19 a black disc of a head fills the lower-left
   (x≈0–185, y≈195–324; old #14). s31/s32 repeat s02/s01's exact framing, recoloured (−1.0, low). Fix: clamp the
   `hold_move` window so a tracked subject box stays ≥ 8% inside the frame (put the subject bbox in holds_build.json).
   Re-aim the sheet views for s02/s11/s19/s21. Give s31 its own 50 mm close and s32 its own 35 mm wide.
3. Character/Story (generic poses, new): the same sheet pose repeats across shots. A fists-up aramandi appears in
   s16, s19, s25, s26, s27, s29 and s30 (s27 x≈265–430, y≈60–255). Palms-together appears in s20 and s21. "Wobbles and
   laughs" (s17) is the same arms-out pose as s16. Coco sits front-on in s20, s23, s26, s27 and s29, never bounding
   (s27) or howling (s23). The s10 teacher's arms hang down instead of pointing at the chart (x≈240–310, y≈135–270).
   Classmates face away in s09 instead of waving (x≈285–315, y≈180–220) (−1.0, low–medium). Fix: one keyed pose per
   shot from shots.json (`hold_pose`), reusing the existing face keys (smile, brow_raise) and a Coco `howl` / `bound`
   pose.
4. Story/Look (s01 crane and s29 orbit as crops, new): "crane down from rooftops" and "slow orbit" can't be done as a
   1.10× crop. The viewer sees a slow zoom into the same bedroom (t 0.1→7.8) (−0.5, low; part of Animation 17). Fix:
   for crane/orbit shots, render two hold frames (start and end camera from shots.json) and cross-dissolve or
   parallax them. Or mark them for full renders.
5. Story/Look (s05 parent, old #1): the parent looms. It is ≈183 px tall vs Harika ≈122 px and nearer the lens, a dark
   faceless figure filling the left third (x≈110–175, y≈45–235). Pawn legs. Straight-stick wave arm. The hand bumps the
   lintel or hides in the leaf (f918–990) (−1.0, low). Fix: put the door behind Harika's depth, so on screen the parent
   is ≤ 1.0× her height. Bend the elbow through the whole wave (no a > 100 cut-off). Cap the pivot at ≈135°. Flare a
   dress hem over two legs. (The loop 30 patch waits in state/patches/loop30_rejected.diff.)
6. Story/Character (s05 wave face, old #2): near-profile, no mouth or smile during n070 (f924–978). Harika is small in
   frame (−0.75, low–medium). Fix: end the wave with a look back to the lens and a smile (f966–1002). Use 35 mm or come
   0.8 m closer so she is ≥ 140 px. Put face_to_camera in gates_pass.
7. Character/Story (s05 buckle, old #3): crossed horizontal forearms read as a chin-rest. No strap is visible and the
   pop is invisible (f858–882, x≈280–320, y≈118–140) (−0.5, low). Fix: elbows out and down, hands at the chin sides.
   Ink a chin strap. Make the buckle 2×. Nod on f877.
8. Look (s33 end card, new in view): the card's header line is dark navy on a navy band and can't be read
   (t 296, x≈0–480, y≈0–30). The body text is low-contrast blue-on-blue (−0.25, low). Fix: light text on the night
   band, or render the s33 sketch as a hold.
9. Code (new plus old #4): `holds_check` returns (True, []) when holds_build.json is missing, so a loop that skips the
   holds still passes G1. `hold_move` keeps the move table as inline literals matched by substring
   (1.10/1.14/1.08/1.04, biases), not in data. The EDL doesn't record each hold's move or window. The holds.py SETS
   list duplicates run_eval KNOWN_SETS. G3 for a holds-only loop counts render_s but not build_s. Old leftovers:
   face_to_camera reported but not in gates_pass; elbow-bend report wrong; silhouette_parts 9 vs 10; s05 literals
   (leaf 75°, lag 8°, cut-off 100°, 0.55); shots.json s05 action still says "front gate"; wrist metrics are IK misses
   with the head at rest; s07 stop_gap echo, unreachable_keys ungated, foot_to_ground not a ray, garden determinism
   null, floor_contact skips None, contact_before_settle ungated (−1, low). Fix: fail G1 when holds are expected but
   the json is missing. Move the moves into story/style.json or shots.json (`hold_move: {zoom, bx, by}`). Write
   move and window into the EDL. Count build_s. Add face_to_camera to gates.
10. Animation/Character (s05 Coco, old #5): front-on statue, the tail tip reads as a horn (x≈225–232, y≈165–178)
    (−0.5, low). Fix: yaw 35–45° toward Harika, head tilt on the click, ear flick, breath.
11. Story/Staging (s07 gate, old #6): the gate doesn't read as open, and Coco never goes back in through it (−1.0,
    low–medium). Fix: swing the gate off the camera line, Coco trots through in the last 1.5 s.
12. Look (s05 set, old #7): blank cream wall ≈45% (x≈210–440, y≈0–125), unclear corner, ghost shadow blob
    (x≈440–470, y≈85–150), cropped canopy and fence, no sky (−0.5, low). Fix: windows with sills, a sky strip.
13. Character/Animation (s07 straddle, old #8): horizontal right leg under the hem (x≈87–110, y≈160–172), flat
    pinafore (−0.75, low–medium).
14. Animation (s07 Coco stop and tail, old #9): dead stop f1338→1340, pop-in wag (−0.75, low).
15. Animation (s05 secondary, old #10): stiff straight arm into the wave (f912–918), feet front-on under the turn,
    rigid ponytail, rigid parent arm (−0.5, low–medium).
16. Staging/Look (s07 camera, old #11): face turned away for the goodbye (f1350–f1434), white box under the arm
    (x≈102–110, y≈120–132) (−0.5, low).
17. Old sheet items, now on screen in the holds (old #12–#15): music-room crops and praying palms (s21, see #2/#3);
    garden lawn and framing (s25/s29/s30, the cast is small in a wide lawn, s25/s30 Harika ≈30 px tall at mid-frame); dance-hall
    door view; s04 breakfast (now #1); hands as blocky cubes on every cast member (s16 x≈190–215, y≈75–105; s17 teacher
    x≈378–400, y≈115–140); classroom with no one seated (s13); s13 arm like a second head; s15 crops; aramandi toe-out;
    s19 black disc / uninked mirror (now #2); the pink-red blotch under Harika on the mat (s20 x≈260–335, y≈262–295);
    school_exterior inks; classmate face clones (s13, s16); teacher T-shirt with no pallu (s10/s17); chart triangle,
    "!" pictogram sign (s08 x≈45–85, y≈58–95), zebra dashes, bollards (−13.5 total, low–medium each).
18. Animation (s05/s06/s07, old #16): rigid ponytail; no backpack in s05 (−1.5, medium).
19. Look (bedroom, outfits, s01, old #17): lamp rings on the floor and wall (s32 x≈70–260, y≈130–300; s31
    x≈0–230, y≈260–324); Line Art clutter on shells, hem bars (s27 white panel x≈315–380, y≈170–210); thin roofscape
    (−2.75). 20. Character (Luna, old #18): sliver eye, stick tail (−1.5, low).
21. Look/Animation (s06, old #19): skirt seam notch; Coco's trot skittery (−1.0).
22. Small carry-overs, each −0.25: Coco tag/ear ring, tights outline, strap stub, fringe wedge, skirt hem tabs, pale
    un-inked spokes (s05 x≈330–430), U viseme dot, brow panels, Luna's pink blobs, Harika's hand tangent to the s05 rear
    tyre (x≈318–325, y≈160–185), the s08 bike standing upright with no rider or kickstand (x≈85–145, y≈160–255), the
    s08 sign pole tangent to Harika's helmet (x≈60–70, y≈95–150).

Not ranked: front hair cap bob (−1). Holds are layout, not animation: 25 of 33 shots are still frames with a crop move,
4 are cards and only s05–s07 move (Animation stays 17; the old "~−13 not rendered" is now ≈ −9: the pictures and colour
script help Look, and the contradictions in #1 cost Story). No real lip sync (h060/h090 temp flaps). No beat-grid
evidence. Sound silent, P5 (−9).

Resolved this loop (versus loop 30):
- "s01–s04 and s08–s33 are sheets or cards" (unranked, part): 25 of those shots now play as rendered pictures with a
  move. Only s12, s14, s18, s24 and s33 are still text cards. The film-level colour script (dawn → bright morning →
  classroom → warm afternoon → golden hour → blue night) can now be seen in the animatic.
- `check_render_s` hand-entered (part of old #4): this loop's G3 seconds are measured and written by render/holds.py.
- README documents holds.py, `hold_move` and the hold/card rules (README "Rendered key-pose holds (loop 31)").

Watch (G4): the parent stays a faceless silhouette. Keep it gentle and not looming: no larger on screen than Harika,
lit doorway behind it, visible friendly wave. Helmet on whenever near the bike; Coco on the footpath or garden side.
PUBLIC_CUT true before any public upload. The s09 hold shows "Monte Video" on the gate board (x≈190–335, y≈112–145):
that is lettering, and the name is also a real city's, so the PUBLIC_CUT swap must be tested on this hold too. Holds
with Harika near the bike (s08, s09) must keep the helmet when poses change (#1/#3). Watch (Animation): 4 fps previews
hide steps and fast cycles; keep cycles off 2 Hz multiples. A crop move is not character animation: don't count holds
as animated shots. Watch (Look, Part D): warm and soft; don't push brighter or flatter. The s05 garden has already
lost the sky and tree depth that s06 keeps, so don't flatten it more. The holds' colour script is right now; any pose
re-render must keep each set's time of day (s31/s32 blue night, s01/s02 dawn).
