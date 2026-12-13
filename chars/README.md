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
- Loop 7: shells can take a `neckline` (elliptical prism of vertical planes that bisect the faces,
  so the edge follows a smooth curve, not the bone boundary); small loose islands left by cuts are
  dropped; `hand_clip_verts` in the outfit report counts hand/wrist verts inside a hem cone.
  `outfits.school` (shirt with collar + short sleeves, pinafore bib cut by planes into straps,
  skirt cone, knee socks, shoes). `build_helmet` (`--helmet`): parametric shell outside the hair
  volume (front edge above the brows), visor, two vent strips, chin strap + buckle, all on the
  head bone, from the skeleton's `helmet` block. Non-default runs write tagged files, e.g.
  `out/harika_turnaround_school_helmet.png` + `out/harika_report_school_helmet.json`.
  Line Art intersection lines are off (`style.line_art.intersections`): clothes sit just outside
  the body and intersections drew jagged seams.
- Planned: dance/evening outfits, factory Harika in shots (s06 riding pose), rigs.py (IK, tail chains),
  damped-spring ponytail in the P4 life layer.
- Loop 8: necklines are a shallow scoop (`neckline.type = "ellipsoid"`, `apply_scoop_neckline`):
  every edge crossing the ellipsoid is split exactly on it, so the edge is a smooth curve; the
  report gives `outfit.necklines.<piece>.depth_m` (G4 check in eval: ≤ 0.045 m for every outfit).
  Helmet: front edge 29° (over the fringe, above the brow), half-ellipse visor in `helmet_visor`,
  light 1.5× strap. `rider.py`: factory Harika on the bike (seat on the saddle, chest lean, arms
  and legs by analytic two-bone IK; pedals turn at crank = wheel ÷ gear_ratio, keyed every 2
  frames; reports foot_to_pedal_cm, hand_to_grip_cm, bike_sync_err_deg). Used by
  `shots/build_shot.py` when the shot's layout has `"rider": "factory"` (s06).
- Loop 9: `style.toon_overrides` lifts a material's toon shadow/highlight toward its base colour
  (`render/toon.py`; 1.0 = flat): lids (`lid_harika`) shade flat, so a closed lid has no embossed
  rings, and a `lid_edge` lash strip in the lid mesh has zero width while open and sits at
  `face.eye.lid_edge_phi_deg` when closed. Visor: own thickness (`helmet.visor.thickness_R`),
  lifted darker orange, Line Art occlusion-only (all-round ink made it a black sliver in side view).
  Hem pieces can take `thigh_blend`: the skirt front blends from the pelvis at the waist to the
  thighs at the hem, so a seated rider's knee lifts the hem. `rider.py` leans the chest up to
  `rider_lean_max_extra_deg` (8) further until the arm IK reaches the grips (s06: 22°, 0.12 cm).
- Loop 10: helmet `rim` (skeleton `helmet.rim`): a lip from the shell's outer bottom edge in to the
  head (skin at the front, hair at the sides/back), lifted visor orange, occlusion-only ink, so a
  low or side camera no longer sees the dark hollow under the brim. Lash strip: `lid_edge_offset`
  (1.03 × lid radius, no z-fight stipple) and `lid_edge_droop_deg` (6°, lower in the middle, so
  the closed line curves). School: skirt hem 2.5 cm lower with more front thigh weight, and the
  socks run to 0.40 m (hidden under the skirt standing) so the rider's raised knee reads as sock.
- Loop 11–12: shell pieces take Line Art overrides `line_art_crease_deg` (per-object crease
  threshold; 0 = no crease ink inside) and `line_art_usage` (e.g. `OCCLUSION_ONLY`: hides lines
  behind it, draws none). Loop 12 adds `corrective_smooth` (`{factor, iterations}`: a Corrective
  Smooth after the Armature, relaxing bent-joint crumple) and `hide_body_under` (`{z_max}`: a Mask
  modifier hides the body verts of the piece's bones below z_max, applied after all pieces so the
  helper group `_under_<id>` never joins the dominant-bone test; groups starting with `_` are not
  bones). School socks are now white tights (pelvis + legs, top 0.60 under the 0.66 skirt top,
  body masked below 0.56, occlusion-only ink), so on the bike no skin gap opens under the hem and
  no knee contour draws inside the leg.
- Loop 13: shells can take `outline_shell` (`{thickness_m, color}`): an inverted hull (Solidify
  outward, flipped normals, back-face-culled flat ink material `ink_outline`) gives an
  occlusion-only shell a contour-only outline; the school tights use it (0.014 m), so the legs read
  as shaped legs without Line Art drawing knee folds inside. `style.toon_overrides.outfit_school_socks`
  lifts the tights' shadow so the back view stays brighter than the sky.
- Loop 13: `pets.py` + `skeletons/coco.json`: Coco from the same factory (quadruped joints, round
  head ball, bones named after tail joints: upper leg `felbow_X`/`bknee_X`, lower leg
  `fpaw_X`/`bpaw_X`, foot `ftoe_X`/`btoe_X`, tail `tail1..3`). `build_pet` adds the `pet_face`
  block (eyes + highlights, cream muzzle, nose, floppy ears, chest patch, collar + tag, all
  bone-parented). `key_trot` keys a flying trot in armature space (diagonal pairs half a cycle
  apart, stance = `trot.duty`, paws move back at body speed in stance so they stay planted, swing
  arc, body bob on the rig's local z with paw compensation, `crouch_m` keeps the legs bent within
  reach, wagging tail) with the rider's analytic two-bone IK; `foot_slide_cm` measures stance drift
  in world space. `xvfb-run -a python3 chars/pets.py coco --turnaround` →
  `out/coco_turnaround.png` + `out/coco_report.json`. s06 uses it when layout has `"coco": "factory"`.
- Loop 13–14 `pets.py`: pets from the same factory. `build_pet(name)` adds the pet face from the
  skeleton's `pet_face` block (eyes with optional `pupil_slit`, muzzle, nose, ears as `flap` (dog) or
  `cone` (cat, with a pink inner cone), chest patch, optional collar with `lerp` toward the head).
  `key_trot` (dog flying trot), `foot_slide_cm` (loop 14: every stance sampled touch-down to lift-off
  on subframes; detail in report `foot_slide_detail`), `pose_pet` / `key_clip` (pet-pose clips from
  `motion/clips/`: body pitch about the hips joint, paw ground targets by two-bone IK, level feet,
  head counter-pitch, tail chain angles + sway). Note: the Skin root bone `hips` runs from a dummy
  head to the hips joint; pivot on its tail. `pets.py luna --turnaround` / `--poses` render
  `out/luna_turnaround.png` and `out/luna_poses.png` (stand, sit, stretch, tail wave x2).
- Loop 15 `cast.py`: teacher, crossing guard and four seeded classmates (seed 15) derived from
  `harika.json` (`derive`: body below z 0.97 stretched by `fz`, joint x by `wx`, radii by `wr`; head
  ball moved with the neck so face/hair/helmet blocks stay valid; outfit cuts/necklines/hem z mapped
  the same way). Skeletons carry `palette` (skin/hair/lid colours, read by `factory.build_character`)
  and per-outfit `colors` (else `style.json` outfits). Waist cuts sit at z ≥ 0.63 with the hip bones
  in the shell (at 0.60 the cut ran along the pelvis/hip bone border and left a ragged edge); trousers
  include the spine bone. `--lineup` renders `out/cast_lineup.png` (front, 3/4, side, back rows) and
  writes `out/<name>_report.json` per cast member plus `out/cast_report.json`.
