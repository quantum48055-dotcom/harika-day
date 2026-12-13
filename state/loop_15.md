# Loop 15 — P1 Characters: dance teacher, crossing guard, seeded classmates (one factory pass)

## Teacher
Read: STATE.json (loop 15, last_kept 64 @ c67157a), loops.csv (last 3: 57 KEEP, 63 KEEP, 64 KEEP),
PENALTIES.md (after loop 14). No failed gate; last loops kept, so full scope. Look stays the user-approved
warm toon. Phase item per SPEC Part E: loop 15 = teacher + crossing guard + 3–5 seeded classmates.

Objective (one theme: the supporting cast comes out of the same factory):
(a) small first item: top-level README section for chars/pets.py, Coco, Luna and motion/clips (penalty 1);
(b) chars/cast.py: derive skeleton JSONs from harika.json by plain functions (vertical body stretch below the
    neck, width scale, head-relative face/hair kept; outfit z/x values mapped the same way), with a fixed seed
    for classmates (height, skin tone, hair colour and style, uniform variant). Writes chars/skeletons/
    teacher.json, guard.json, classmate_1..4.json. Adults ≈6 heads tall; kids 4.4–4.7.
    Teacher: long practice sari-style drape (teacher_sari + teacher_border trim), blouse, low bun, barefoot.
    Guard: long-sleeved shirt, trousers, hi-vis vest, cap-free short hair, a hand-held round-cornered
    octagon stop sign (word STOP, no logo). Classmates: the school uniform (pinafore or shirt + trousers).
(c) a group lineup sheet (front and 3/4) with Harika for scale: chars/out/cast_lineup.png.
Halve: if (b) runs over ~15 min, ship teacher + guard + 2 classmates and log the rest. Student budget ≤ 25 min.

Acceptance checks
1. cast.py writes all skeletons deterministically (two runs → identical JSON); each builds headless, no traceback.
2. Each character's factory report: 0 zero-weight verts, height within 2 cm of target, tris < 60k incl. outfit;
   adults heads_tall 5.6–6.4, kids 4.3–4.8.
3. G4 for the new cast: every outfit neckline depth ≤ 0.045 m; no logo/text except the word STOP on the sign.
4. Lineup sheet exists with ≥ 6 characters visibly separated (no overlapping silhouettes) and Harika included.
5. README mentions pets.py, Luna, Coco, motion/clips and cast.py.
Score ≥ last_kept − 5 (= 59); target > 64.

## Student
- chars/cast.py (new, functions only): `derive` builds a cast skeleton from harika.json (body below z 0.97
  stretched by fz, joint x by wx, radii by wr, head ball moved with the neck; outfit cuts, necklines and hem z
  mapped the same way); seeded classmates (seed 15: height, build, skin tone without repeats, hair colour and
  style, uniform with pinafore or trousers); teacher (terracotta blouse, teal practice sari to the ankle with a
  gold border, low bun, barefoot); guard (blue long-sleeved shirt, navy trousers, marigold vest with a light
  band, short hair, hand-held STOP sign red on both sides, word on the front only). `--write` (no bpy) and
  `--lineup` (front, 3/4, side, back rows + per-character reports).
- First lineup showed ragged waist edges: at z 0.60 the cut ran along the pelvis/hip bone border. Fixed with
  waist cuts at ≥ 0.63 with the hip bones in the shell and the spine bone in the trousers. Dropped a stepped
  front panel on the sari.
- chars/factory.py: skeleton `palette` feeds mat_fn; an outfit block may carry its own `colors`.
  render/toon.py: `lid_<name>` materials shade flat like `lid_harika`. Existing names unchanged; s06 rebuilt
  (252.8 s) and unchanged. README: pets/motion clips section + cast section (penalty 1 of loop 14).
- The loop paused 05:42–09:50 UTC on an API usage limit before the Evaluator; no other loop ran meanwhile.

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1–G4 pass. Story 13, Character 19, Animation 11, Look 12, Sound 1, Code 9 → **65**.
Acceptance 1, 2, 3, 5 pass; 4 fails (hands touch between neighbours in the front and 3/4 rows, so silhouettes join).
Top penalty: run_eval.py misreads the cast reports ("None" rows, classmate faces flagged missing) and shots.json
names `crossing_guard` / `classmates` match no skeleton (−1, low).

## Decide
Gates pass, 65 ≥ 59 and 65 > 64 → **KEEP**. Best refreshed to loop 15.
