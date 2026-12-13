> Loop 10 was REVERTED (Evaluator 56, acceptance 3 missed by 5 px). The list below is still loop 9's and matches main.
> Loop 10's fixes for #1 (side visor), #2 (knee crescent) and the lash line in #3 are in state/patches/loop10_rejected.diff;
> its Evaluator's list is in state/patches/loop10_evaluator_penalties.md. New top item: run render/contact_sheet.py every loop.

# Penalties (ranked by points lost ÷ fix effort): after loop 9 (Evaluator score 56)

G4 visual check passed this loop. The helmet is on in all 8 s06 bike frames. The home kurta and school shirt keep the
shallow smooth scoop (0.0274 m). The pinafore covers the seat and thighs in s06. Outfits are age-appropriate and the
design is original. Keep both scoop depths ≤ 0.045 m in every later outfit (dance, evening).

1. Look + Character: the side-view visor still reads near-black. Acceptance 4 failed: mean RGB in the visor box is
   about 71,47,41 (R is not > 2×B). Only the 1–2 px tip turned orange (school side view, helmet front edge, x≈640–652,
   y≈121–129). From the front, the visor band now reads darker orange (fixed). The grey strap stub still floats at the
   nape (school 3/4, behind the neck beside the ponytail) (−0.5, low). Fix: give the visor underside and the brim's
   side faces the visor material (shell orange × 0.7, toon shadow floor raised). Make sure the dark fringe shell sits
   behind and under the brim, not in front of it, in profile. Then measure the mean over the brim silhouette only.
   End the strap at the shell rim or tuck it inside the shell radius.
2. Look: the knee still shows through the skirt front. The patch is smaller and darker than in loop 8 (skin pixels in
   the knee band are down about 55–60%), and 1266 is now clean. A tan crescent with an inked edge still sits on the
   blue skirt front above the white sock in 1068 and 1098, with a thin sliver in 1134 (s06, skirt front at the near
   knee). Acceptance 3 failed (−0.5, low–medium). Fix: add 2–3 cm of hem drop or a solidify/push on the front panel
   at the knee, or raise the thigh bone's weight on the front hem ring. Then re-render the four check frames and
   confirm there are no skin pixels inside the skirt silhouette.
3. Look: there is still a shadow-beard band on the jaw (expressions, all panels; turnaround front). The thin lavender
   inner-lining sliver still shows at both neckline shoulders (expressions, neutral/A/E). The white shirt outline is
   still faint grey (school front/back, sleeves and collar). New and minor: the closed-lid lash line is a flat
   straight bar with light stipple dots in it, set low on the eye (expressions, blink panel) (−0.75, low). Fix: lift
   the shadow floor on skin under the chin, or exclude the jaw from the toon ramp. Backface-cull or delete the inner
   neck-band faces. Use the standard Line Art colour/thickness on the shirt material. Curve the lash strip slightly
   downward, and fix its z-fighting with the lid (offset it about 0.5 mm or use emission).
4. Look: the floating waist dash is unchanged (home front, 3/4 and back; school back). So are the vertex
   blobs/dashes on the sleeves, cuffs and pinafore waistband (all views, worst in the home 3/4 at the sleeve seam and
   hip) (−1, low–medium). Fix: set the hem cone's top-ring edges to no-crease/occlusion-only, turn crease off on the
   outfit shells, and raise the Line Art geometry threshold and merge chains.
5. Character: the U viseme is a dot and the sheet has no brow panels (expressions, U panel) (−0.5, low). Fix: make
   U a small rounded pucker (wider than O is tall), and add brow_raise/brow_furrow panels to the sheet.
6. Animation (s06, next measurable step): the hands are now on the grips (0.12 cm), with crank sync 0.0° and
   foot_to_pedal 0.0 cm. There is still no secondary motion: the ponytail is hidden or rigid, and the backpack keeps
   the same place on the torso in all 8 keys. Coco is still the stiff proxy with no planted-foot trot and no
   foot_slide_cm (−2 of the −18, medium). Fix: add a ponytail spring (damped, about 2 frames of lag) and a backpack
   bounce of 0.5–1 cm on the pedal phase. Build Coco's trot with planted feet and log foot_slide_cm ≤ 1.
7. Character: s06 still has the grey proxy Coco (contact sheet, all frames, footpath) (−1.5, medium). Fix: build a
   factory Coco (silhouette, face, collar, tail) and swap it in.
8. Character appeal: from the front the hair reads as a helmet-cap bob, and the ponytail and bobble are weak in the
   3/4 view (home front + 3/4) (−1, low–medium). Fix: add side tufts, a brighter bobble and a ponytail swing.
9. Character appeal: the dance and evening outfits, Luna and the supporting cast are still missing (~−4, medium–high).
   Hold the same neckline rule (≤ 0.045 m, smooth scoop) for both new outfits.
10. Look/Story: the contrast between Coco's fur and the footpath/wall is below 2 (s06, all frames, grey Coco on the
    cream wall) (−1–2, low). Planned for the P2 street pass (loop 13).
11. Look: the s06 wheel spokes are excluded from Line Art and read pale against the asphalt (s06, all frames, both
    wheels) (−0.25, low). Fix: set spokes to INCLUDE at a thinner line radius, or darken the spoke material.
12. Animation, beyond s06: dance keys against the beat grid, foot_slide on the walking shots, and the other shots
    are still unrendered (remaining ~−16, high). Follow the phase plan.
13. Narration n070 is at max_dur. Trim a word if the temp TTS runs long.
Sound (−9): the temp track is silent (P5).
Code: metrics.json code checks all pass (10/10, no notes). Scored 10 per this loop's instruction to judge code from
metrics only (loop 8 gave 9 as "unverified"). That is +1 from calibration, not from new work.

Resolved this loop:
- Blink: the closed lids are smooth skin with a dark lash line. The embossed dome rings are gone (expressions,
  blink panel, both eyes). Acceptance 2 passed.
- Eye whites: the grey/blue crescent on the lower eye white is gone (expressions, all panels; school front and 3/4).
- Front helmet: the dark band under the brim now reads as a darker orange visor band (school front, 3/4).
- Hands on grips: hand_to_grip_cm 2.39 → 0.12, foot_to_pedal_cm 0.0, bike_sync_err_deg 0.0, unreachable frames 0.
  Acceptance 5 passed.
- Knee poke-through, partly fixed: frame 1266 is clean and the patch is reduced in 1068/1098/1134 (still open, see #2).

Watch (G3): s06 preview 218.1 s (down from 256.7 s), 8 samples, 42,640 tris; within budget.
Watch (G4): PUBLIC_CUT must be true before any public upload. Keep the helmet on in every bike frame of every new
bike shot. The rider rides on the road edge beside the footpath. Keep crossing behaviour safe when s05/s07 are built.
