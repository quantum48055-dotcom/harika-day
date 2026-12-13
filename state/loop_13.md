# Loop 13 — P1 Characters: tights outline + factory Coco trotting in s06

## Teacher
Read: STATE.json (loop 13, last_kept 57 @ 11ff997), loops.csv (last 3: 56 REVERT, 56 REVERT, 57 KEEP),
PENALTIES.md (after loop 12). No failed gate; last loop kept, so full scope. Look stays the user-approved
warm toon.

Phase note: P1 (loops 4–11) ran 2 loops long on Harika. Shift recorded in SPEC.md Part E: loop 13 Coco,
14 Luna, 15 teacher + crossing guard + seeded classmates (one factory pass), P2 sets 16–21, P3 22–24
(compressed), loop 25 re-plan check-in unchanged, P4–P7 as planned. Total stays 50.

Objective (one theme: s06's cast reads as shaped characters):
(a) small first item: white tights get a contour-only outline from an inverted-hull shell (Solidify,
    flipped normals, back-face-culled ink material), keeping Line Art OCCLUSION_ONLY so no knee strokes
    return; lift the tights' toon shadow toward white so the back view stays brighter than the sky;
(b) Coco from the character factory: chars/skeletons/coco.json (quadruped joints + round head ball), a
    pet face (eyes, nose, cream muzzle, floppy ears, collar) in chars/pets.py, fur darkened to read on
    the cream wall; a 4-view Coco turnaround;
(c) s06: factory Coco replaces the grey proxy with a planted-foot flying trot (diagonal pairs, analytic
    two-bone leg IK in armature space, wagging tail); report foot_slide_cm.
Halve: if (c) runs over ~15 min, keep Coco standing-trot-free and log it. Student budget ≤ 25 min.

Acceptance checks
1. Coco turnaround, school+helmet turnaround and s06 preview + contact sheet build headless, no traceback;
   gates pass; contact_sheets/s06.png newer than s06_build.json.
2. s06 and the turnaround: the near tights leg has a dark outline on its outer edge (ink along the leg
   contour in 1098/1134), with still no stroke inside the leg (x140–150, y136–150 at 1098/1134/1164).
3. School back view: tights mean luma at least 8 above the sky behind them.
4. s06: Coco is the factory dog (head ball, ears, eyes, collar, tail), on screen in all 8 keys, fur vs wall
   WCAG contrast ≥ 2.
5. s06 build report: coco foot_slide_cm ≤ 1.0 during stance.
Score ≥ last_kept − 5 (= 52); target > 57.

## Student
- chars/outfits.py: `outline_shell` (inverted hull: Solidify outward 0.014 m, flipped normals, back-face-culled
  flat ink material) on the tights; Line Art stays OCCLUSION_ONLY. `toon_overrides.outfit_school_socks` lifts the
  tights' shadow (0.55).
- chars/skeletons/coco.json + chars/pets.py: Coco from factory.build_character (24 bones, 0 unweighted verts,
  5.3k tris) + pet face (eyes, highlights, muzzle, nose, floppy ears, chest patch, collar + tag). Fur darkened to
  #A36A3C (palette note in style.json). First build had the face parts at the origin (matrix_world read before a
  view-layer update), fixed; body made stockier.
- s06 (layout `"coco": "factory"`, trot 3.0 Hz): flying trot, duty 0.25, crouch 0.035 m, armature-space two-bone
  IK, 240 keys, 0 unreachable (first try at 2.6 Hz / duty 0.35: 244 unreachable, 5.5 cm slide). foot_slide_cm 0.0.
- eval/run_eval.py: G1 fails when the contact sheet is older than the build; metrics.foot_slide_cm from build reports.
- Rebuilt: school+helmet turnaround, Coco turnaround, s06 preview (217.4 s, 48.6k tris) + contact sheet, animatic.
- SPEC.md Part E: phase shift (Luna 14, supporting cast 15, P2 16–21, P3 22–24, loop 25 unchanged).

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1–G4 pass. Story 13, Character 17, Animation 10, Look 12, Sound 1, Code 10 → **63**.
Acceptance 1 pass; 2 outline pass, interior fail (3 px skirt-seam tick at x142, y143–145 in 1134/1164);
3 pass (+9.1 luma); 4 pass (contrast 3.9–4.5); 5 pass (0.0 cm, verified frame by frame with bpy).
Top penalty: foot_slide_cm samples only one frame per 2-frame stance, so it cannot detect slide (−1, very low).
Also: Coco's collar hidden in the turnaround, side-view eye tiny, ear reads as a ring.

## Decide
Gates pass, 63 ≥ 52 and 63 > 57 → **KEEP**. Best refreshed to loop 13.
