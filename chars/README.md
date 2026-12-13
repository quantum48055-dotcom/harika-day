# chars/
Character factory (P1, loops 4–11): skeleton JSON → Skin modifier → armature → auto weights.

- `skeletons/<name>.json`: joints (pos, Skin radius, parent) + mirror list + optional `head_ball`
  (big round toon head joined to the body and weighted to the head bone).
- `factory.py`: `xvfb-run -a python3 chars/factory.py harika --turnaround` builds the body
  (Skin + Subsurf, scaled to height_m), Skin "Create Armature" (bones named after joints),
  bone-heat auto weights with a nearest-bone fallback, a deform check, and a 4-view turnaround.
  Writes `out/<name>_report.json` and `out/<name>_turnaround.png`.
- `faces.py` (loop 5): from the skeleton's `face` block (angles on the head ellipsoid, sizes as
  fractions of head radius): eyeballs with iris/pupil/highlight on Damped-Track pivots aimed at
  a look-at empty, upper lids with a `blink` shape key, brows (`brow_raise`, `brow_furrow`),
  mouth visemes `A I U E O smile`, nose, cheeks; all parented to the head bone.
  `set_expression(face, {...})` sets keys + gaze. `--expressions` renders
  `out/<name>_expressions.png` (10 panels) and logs each panel's pixel change vs neutral.
- `proxies.py`: loop-3 gray proxies still used by shots until the factory characters replace them.
  Bike wheels (loop 5): torus tyre, light hub + 3 spokes excluded from Line Art.
- Planned: hair, outfits.py, rigs.py (IK, tail chains).
