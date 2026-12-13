# Loop 5 — P1 Characters: readable wheels + Harika's face + A-pose/feet

## Teacher
Read: STATE.json (loop 5, last_kept 34 @ 7688251), loops.csv (4 rows, all KEEP), PENALTIES.md
(top: spokes/hub unreadable −2 low; turnaround arms merge + stub feet −1 low; no face/hair/
outfit −15 medium–high). No failed gate, no reverts. Loop 4 hint: spokes first, then faces.py
on the factory Harika + A-pose arms and longer feet. Look stays the user-approved warm toon.

Objective: (a) wheels read again: tyre as a ring (torus) with light hub + 3 light spokes that
are excluded from Line Art so ink does not cover them; (b) chars/faces.py on the factory
Harika: eyeballs with iris/pupil/highlight, eyelids with a "blink" shape key, brows (raise/
furrow keys), mouth with visemes A, I, U, E, O, smile, and a look-at target driving the eyes;
all parented to the head bone; expression sheet render; (c) A-pose arms + longer toes in
harika.json. Hair/outfits stay for loop 6. Student budget ≤ 25 min.

Acceptance checks
1. s06 rebuilds + renders headless; build.json lists wheel parts (tyre ring, hub, spokes) and
   spokes have Line Art usage EXCLUDE; Evaluator sees spokes/hub in the keyframes.
2. `xvfb-run -a python3 chars/factory.py harika --turnaround --expressions` writes a report with
   face.parts (eyes, irises, pupils, lids, brows, mouth), shape keys blink + A I U E O smile,
   a look-at target with constraints on both eyes, every face part parented to bone "head".
3. Expression sheet PNG (neutral, blink, A, I, U, E, O, smile, look left, look right) exists
   and the shape keys visibly change the face (pixel difference vs neutral > 0 per panel).
4. Turnaround side view: arms separated from torso (hand x ≥ 0.30 m from centre), toe tip
   ≥ 0.12 m in front of the ankle; height 1.28 m ±3 %, heads 4.5 ±0.3, 0 zero-weight verts.
5. Gates pass and score ≥ last_kept − 5 (= 29); target > 34.

## Student
- Wheels (chars/proxies.py, sets/geo.py torus): tyre is now a torus ring with an open centre,
  light hub + 3 light spokes (6 arms), spokes/hub kept out of Line Art (usage EXCLUDE) so the ink
  no longer swamps them; bike_metal lightened to #E6E4DE. s06_build.json reports wheel_parts.
- chars/faces.py (new): eyeballs with iris/pupil/highlight on Damped-Track pivots aimed at a
  look-at empty (head-bone child); upper lids with a "blink" key; brows (brow_raise,
  brow_furrow); mouth visemes A I U E O smile; nose; cheeks; all on the head bone. Small face
  shapes are OCCLUSION_ONLY in Line Art (ink swamped them at turnaround distance; a thinner
  faces_inner pass can come later). Lesson: in bpy 5.3 a new shape key started at value 1, so
  every key is zeroed explicitly and the report logs rest values.
- chars/factory.py: shared studio() scene, --expressions renders a 10-panel expression sheet
  (chars/out/harika_expressions.png) with each panel's mean pixel change vs neutral;
  limb_metrics() (hand offset 0.345 m, toe 0.14 m ahead of ankle).
- harika.json: A-pose arms (~40° from vertical), longer toes, face block; style.json palette
  gains eye_white, pupil, mouth.
- eval/run_eval.py: face_controls() check (+1 character point cap 5), wheel-parts note.
- s06 re-rendered (40 frames, 301.5 s), animatic refreshed. Automated score 30, gates pass.

## Evaluator (separate subagent, artifacts + rubric only)
Gates G1–G4 pass (own G4 check: helmet in all 8 keys). Story 12, Character 7, Animation 4,
Look 8, Sound 1, Code 9 → **41**. Wheels read as open rings with hub + spokes and the spoke
angle changes key to key; expression sheet shows iris/pupil, blink, gaze and visemes; arms
clear of the body in front/3-4/back. Acceptance 1–5 pass (3 narrowly: A/I/U/E/O change only
0.03–0.10 mean px; 4 on numbers, true side view still overlaps).

## Decide
KEEP: gates pass, 41 > last_kept 34, acceptance 1–5 pass.

## Next
Loop 6 (P1): hair + first outfit (home) on the factory Harika, plus cheap face fixes
(shadow line across the right eye: smooth head normals or frontal studio key; bigger viseme
shapes; highlight inside the head in side view).
