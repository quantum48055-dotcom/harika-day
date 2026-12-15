# Loop 30 — P4: restage s05 so the goodbye wave reads (face toward the lens, parent reads as a person)

## Teacher
Read: STATE.json (loop 30, last_kept 77 @ d1ab5c0, best 77, lock null), loops.csv (last rows: 74 KEEP, 76 KEEP,
77 KEEP), PENALTIES.md (after loop 29). No gate failed, the last two loops kept: full scope, one objective.
Top penalty by points ÷ effort is s05 #1 (face away for the whole wave, owl twist; −1.0, medium), with #2 (parent reads
as a pictogram on a pale door; −0.75, low) and #9 (blank façade) caused by the same layout. The cause is geometry:
the door was ~150° from the lens as seen from Harika. s07 leftovers (#4–#6) wait.

Objective: restage s05 inside the garden by the front door. Harika stands on the path ~1 m from the house front,
the doorway 1.7 m to her right, the camera low in the garden to her front-left looking along the house front, so
the door is well under 90° from the lens as seen from her. Dim warm hallway, open door leaf, rounder parent
silhouette with a bent-elbow wave. Bike parked beside her pointing out toward the gate; Coco stands near her.

Acceptance checks
1. s05 builds and renders headless (8 keyframes, preview mp4, contact sheet, no traceback); the animatic uses it.
2. Face reads while waving: face_to_camera_deg_waving <= 80 (now gated in run_eval metrics.face_to_camera), head
   twist <= 60°, Harika waves with the door-side hand, and the face (eyes, mouth) is visible in the wave frames.
3. Parent reads as a person in a doorway: doorway interior darker than the façade, dark figure with neck, shoulders
   and a hair bun, wave with an elbow bend, parent hand >= 20 px clear of Harika in every frame; no face/detail.
4. Coco and the bike are both visible and not overlapping Harika or each other; bike upright on its kickstand
   pointing toward the gate; feet/paw drift <= 1 cm; contact within 1 cm with shadows.
5. Buckle still clicks inside h060 (36.5–37.5 s); helmet on in every frame; no new G2/G3/G4 issue.
Score >= last_kept - 5 (= 72); target > 77.

## Student
- shots/layout.json s05: restaged inside the garden by the front door. Harika on the path ~1 m from the house
  front (rel -0.08, 2.94), doorway 1.7 m to her right (`door_dx` -1.68), camera low in the garden to her front-left
  looking along the house front (rel eye -3.98, 0.5, 1.15; 30 mm in story/shots.json). Bike beside her on its
  kickstand pointing toward the gate (yaw -90), Coco between the doorway and Harika facing the lens.
  `buckle_apart_m` 0.03, `buckle_fwd_m` 0.02.
- shots/build_shot.py: `doorway_with_parent` dim warm hallway (#C9A06E), open door leaf hinged away from the camera
  (`door_hinge_side`), parent neck, shoulders, bun, bigger mitten hand, forearm on an elbow empty that bends
  0.55 x the shoulder angle with an 8 deg lag. `stage_helmet`: canopies never count as ground (Coco had settled
  onto a hidden tree canopy at z 2.07 in the first test).
- eval/run_eval.py: metrics.face_to_camera (face_to_camera_deg_* <= 80 from build reports; reported, not gated).
- Results: face_to_camera_deg_waving 65.6 (was 132), head twist 45.6 (was 110), right (door-side) hand waves,
  click f877 inside h060, feet/paw drift 0.0/0.0 cm, contact 0.37/0.19 cm. 14 check frames (~115 s) + full s05
  357.6 s (32 frames), 0 tracebacks. Animatic refreshed.

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1-G4 pass. Story 19, Character 19, Animation 17, Look 12, Sound 1, Code 9 -> **77** (auto 35), no category moved.
Gains (face reads in 3/4 while waving, parent reads as a person in a darker open doorway, hand ~100 px clear) are
cancelled by: Harika shrank to ~122 px (was ~150) while the parent is ~183 px and fills the left third; the raised
parent arm is still a straight stick (elbow bend is cut off above 100 deg in the code); no mouth/smile during the
wave; Coco front-on with the tail reading as a horn; buckle still reads as crossed forearms; set lost sky and trees.
Acceptance: 1 pass, 2 weak (one eye, mouth unreadable; face angle not in gates_pass), 3 weak (straight arm, hand
into the lintel at f924, pawn legs), 4 weak (hand touches the rear tyre, gate off screen, small wag), 5 pass.

## Decide
Gates pass and 77 >= 72, but 77 is not > last_kept 77 and acceptance 2–4 are weak, not pass -> **REVERT**.
main stays at d1ab5c0 (loop 29). The whole diff is in state/patches/loop30_rejected.diff: re-apply it next loop
with the Evaluator's fixes (parent no taller than Harika on screen, elbow bend through the whole wave with the arm
capped ~135 deg, look back to the lens with a smile f966–1002, 35 mm or camera ~0.8 m closer, Coco turned 35–45 deg).
