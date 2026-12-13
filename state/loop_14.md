# Loop 14 — P1 Characters: factory Luna the cat (sit, stretch, tail wave)

## Teacher
Read: STATE.json (loop 14, last_kept 63 @ b1ee3a4), loops.csv (last 3: 56 REVERT, 57 KEEP, 63 KEEP),
PENALTIES.md (after loop 13). No failed gate; last loop kept, so full scope. Look stays the user-approved
warm toon. Phase item per SPEC Part E: loop 14 = Luna.

Objective (one theme: the pets are on-model factory characters):
(a) small first items: pets.foot_slide_cm samples each stance from touch-down to lift-off inclusive with
    subframes (>= 2 samples per stance) and logs paw height drift; Coco's collar clears the neck at rest
    (shows in the turnaround) and the eye sits further out so the side view shows it;
(b) Luna from the character factory: chars/skeletons/luna.json (slim quadruped, small round head ball,
    5-bone tail), pet face generalised in chars/pets.py (green almond eyes with slit pupils, pointed cone
    ears, pink nose, pale muzzle + chest), a 4-view Luna turnaround;
(c) cat motion clips as JSON in motion/clips/ (cat_sit, cat_stretch, cat_tail_wave: body pitch, root
    offset, ground paw targets, tail chain angles + sway), applied by pets.pose_pet with the same
    armature-space two-bone IK; a Luna pose sheet (stand, sit, stretch, tail wave x2).
Halve: if (c) runs over ~12 min, ship sit only and log the rest. Student budget <= 25 min.

Acceptance checks
1. Luna turnaround, Luna pose sheet and Coco turnaround build headless with no traceback; gates pass.
2. Luna report: 0 zero-weight verts, all bones named, tris < 15k, height within 2 cm of target.
3. Pose sheet: in sit, all four paws within 1.5 cm of the ground and the rump lower than the chest;
   in stretch, the chest lower than the hips; the two tail-wave panels differ (tail tip moves >= 3 cm).
4. Coco turnaround: collar red pixels > 0 in at least 2 panels.
5. foot_slide_cm now takes >= 2 samples per stance (build report lists samples_per_stance >= 2) and the
   s06 value stays <= 1.0 cm.
Score >= last_kept - 5 (= 58); target > 63.

## Student
- chars/pets.py: pet face generalised (eye `material`/`scale`/`pupil_slit`, `cone` ears with a pink inner cone,
  muzzle/nose materials, optional collar with `lerp`); `tail_names` (any tail length); `foot_slide_cm` now samples
  every stance touch-down..lift-off inclusive on rendered frames (gated metric) and on 1/4 subframes (logged);
  `load_clip` / `sample_clip` / `pose_pet` / `key_clip` (pet-pose clips: body pitch about the hips joint, paw ground
  targets by two-bone IK, level feet, head counter-pitch, tail angles + sway); `_studio` shared by `turnaround` and
  the new `pose_sheet`. First pose try pivoted on the Skin root bone's dummy head (chest flew to 0.75 m); fixed to
  pivot on the `hips` bone tail. Sit pitch 38° → 34° so the front legs are not at full reach.
- chars/skeletons/luna.json (0.42 m, 26 bones, 5,760 tris, 0 zero-weight verts); motion/clips/cat_sit.json,
  cat_stretch.json, cat_tail_wave.json; palette luna_nose + luna_ear_inner.
- Coco: collar lerp 0.45 + major 0.10 (shows in front, 3/4 and side), eye dir further out.
- s06 rebuilt (220 s preview): foot slide 0.0 cm on rendered frames (3 samples/stance, 26 stances); 1.42 cm on
  subframes between per-frame keys (not rendered). Animatic refreshed. chars/README + motion/README updated.

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1–G4 pass. Story 13, Character 18, Animation 11, Look 12, Sound 1, Code 9 → **64**.
Acceptance 1–5 pass (sit paws 0.0 cm off ground, rump 0.094 < chest 0.187; stretch chest 0.130 < hips 0.169; tail tip
moves 12 cm; Coco collar red px 319/200/251/0; ≥3 samples per stance, 0.0 cm).
Top penalty: top-level README never mentions pets.py, Luna, Coco or the motion clips (−1, very low).
Also: Luna's side-view eye on the profile edge; tail reads as a stick with an open cap, tip 2 mm under the ground.

## Decide
Gates pass, 64 ≥ 58 and 64 > 63, acceptance passes → **KEEP**. Best refreshed to loop 14.
