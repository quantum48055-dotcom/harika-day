# Loop 1 — P0 Foundation

## Teacher
Objective: create the repo layout, scripts/bootstrap.sh, state files and an eval harness stub;
commit the user's spec as state/SPEC.md and complete its cut-off part (P2 end through P7,
check-in loops). Prove push to main works.

Acceptance checks
1. `bash scripts/bootstrap.sh` on a clean clone finishes in < 5 min and writes state/env.json
   with a working preview engine.  → PASS (7–21 s; Eevee 5.3.1 via xvfb-run + Mesa)
2. `python3 eval/run_eval.py --loop 1` exits 0 with G1–G4 passing (G2/G3 pending) and writes
   state/metrics.json.  → PASS (score 12)
3. Every directory in the spec's REPO LAYOUT exists; README lists it.  → PASS
4. state/SPEC.md holds the user's spec verbatim plus a clearly marked Claude-drafted completion
   (P2–P7, NEEDS-YOU loops 3, 25, 40, 50).  → PASS
5. A commit lands on origin/main.  → PASS

## Student
- bpy 5.3.1 from pip (official download blocked). Eevee fails with no EGL (libEGL.so.1 missing),
  works under `xvfb-run -a` with Mesa. Cycles CPU also works (proxy fallback).
- eval/run_eval.py: gates G1–G4 (pending where artifacts don't exist yet), story points for the
  bible files, code health (no classes via AST, JSON parses, README lists layout, seeded
  randomness, STATE schema). Negative test: a 250 s shots.json with a helmetless bike shot and a
  narration line over a cut fails G2 and G4 as expected.
- colab/render_l4.ipynb stub: mounts Drive, finds the existing Blender on the L4 runtime
  (installs nothing), clones the repo.

## Evaluator
Score 12/100 (story 2: beat sheet only · code health 10 · all other categories pending
artifacts). Gates pass. No frames exist, so no contact sheet this loop.

## Decide
KEEP (first loop; gates pass; acceptance passes).

## Next
Loop 2: story bible — script.md, narration.json (stable line IDs), shots.json (~30 shots of
6–12 s summing to 300 s), style.json (palette, color script, line weights).
