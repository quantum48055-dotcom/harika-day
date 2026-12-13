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
- `outfits.py` (loop 6): `build_hair` makes a parametric hair cap on the head ellipsoid (hairline
  follows the skeleton's `hair` curve: scalloped fringe above the brows, sides past the ears,
  longer back; Solidify thickness) plus a low ponytail as a Skin chain with a hair bobble, all on
  the head bone. `build_outfit` reads the skeleton's `outfits.<name>.pieces`: `shell` pieces copy
  the weighted body (vertex groups come along, so an Armature modifier deforms them with the rig),
  keep the listed bones, cut clean hems with planes (`cuts`), push out along normals; `hem`
  pieces are a flared open cone (kurta skirt) weighted to one bone, with an optional trim band.
  Colours come from `story/style.json` `outfits.<name>.colors`. `factory.py harika --outfit home`
  (default from the skeleton's `default_outfit`).
- Studio sheets (turnaround, expressions) use `style.render.studio_key_angle_deg`, a near-frontal
  key, so the shadow terminator stays off the face; shots keep their colour-script key.
- Planned: school/dance/evening outfits, helmet on the factory head, rigs.py (IK, tail chains),
  damped-spring ponytail in the P4 life layer.
