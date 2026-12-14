# motion/
Motion engine (P4, loops 23–32): clips/*.json (bone-space keys + contact flags), retarget.py, life_layer.py, beat_grid.py.


- Loop 14: pet-pose clips v1 for Luna: `cat_sit`, `cat_stretch`, `cat_tail_wave`. Each clip has
  `keys` (t in seconds + a pose: `pitch_deg` about the hips, `root_dy/dz` in metres, `front_paw` /
  `back_paw` ground targets as [dy, dz] offsets from the rest paw, `head_level`, per-bone
  `tail_elev_deg` / `tail_side_deg`), optional `sway` (deg, hz, lag_rad, grow) and `loop_s`.
  `chars/pets.py` `sample_clip` blends keys with smoothstep; `key_clip` keys them on a rig.
  The music scene will set `sway.hz` from the beat grid (one sway per 2 beats).
- Loop 23: `dog_sit` (Coco): same pet-pose v1 format; hips drop 0.16 m, body pitches 30 deg nose-up, back
  paws fold forward under the haunch, tail rests on the ground curving to her left.
