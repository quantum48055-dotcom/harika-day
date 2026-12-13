# Penalties (ranked by points lost ÷ fix effort) — after loop 3 (Evaluator score 27)

1. Look: Line Art strokes not visible at 480×270 (−3, low). Radius from pixels-per-metre and
   preview_scale (≈1.5–2 px), assert stroke count > 0, write it to build.json. Loop 4.
2. Look: toon shadow = mix(base, shadow_tint) brightens dark bases (tyres, future hair) and
   desaturates leaves (−2, low). Darken/multiply toward the tint, clamp ≤ base luminance; check
   lit faces land in the base band. Loop 4, before hair/skin are judged.
3. Animation: no crank/pedals, rigid legs (−3, low–medium). Crank keyed at wheel ÷ 2.0, two-bone
   leg IK to pedals, log bike_sync_err_deg. Crank now; IK in P4 (loop 25 bike rig).
4. Animation: Coco foot slide ~15 cm per step (−3, medium). Stride-driven trot with planted feet,
   cadence matched to speed, measured foot_slide_cm. P4.
5. Look/Story: Coco fur #E3B886 vs footpath #D9CBB4 (1.15) and wall #F4E6D0 (1.49) (−1–2 later,
   low). Darker/cooler footpath or a darker collar/patch; ratios ≥ 2. P2 street (loop 13).
6. Story: narration n070, n260, n290 still describe the picture; animatic cards are text only
   (−2, low–medium). Rewrite the 3 lines (user check-in may weigh in); proxy stills per shot P3.
7. Animation/Look: statue rider, rigid camera offset (−2, medium). Pelvis bob, head turn to Coco,
   camera ease/lag. P3/P4.
8. Character appeal: gray proxies only (−19, high). P1 character factory, loops 4–11.
Sound (−9): silent temp track; no TTS here. P5.
Watch (G3): 299 s of preview for one shot; render only touched shots each loop.
Watch (G4): PUBLIC_CUT must be true (fictional sign) before any public upload.
