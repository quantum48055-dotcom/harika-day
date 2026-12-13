# Penalties (ranked by points lost ÷ fix effort): after loop 10 (Evaluator score 56)

G4 visual check passed this loop. The helmet is on in all 8 s06 bike keys (s06_keys 1032–1266, fresh renders). The
home kurta and school shirt keep the shallow smooth scoop (0.0274 m). The pinafore covers the seat and thighs in s06,
and the skirt hem is a little longer in the school turnaround. Outfits are age-appropriate and the design is original.
Keep both scoop depths ≤ 0.045 m in every later outfit (dance, evening).

1. Code: the s06 contact sheet was not regenerated. state/previews/latest/contact_sheets/s06.png is pixel-identical to
   loop 9's sheet (dated 03:54, before this loop's 04:05 render), and state/previews/latest/s06.log is still loop 9's
   log (218.1 s). The fresh run log (/tmp/s06.log, 293.9 s) ends at PREVIEW with no CONTACT_SHEET line. The keyframes
   in s06_keys are fresh, so this Evaluator judged from those. There is also a stray chars/out/_turn_3.png (−1, very
   low). Fix: make the preview step always rebuild contact_sheets/<shot>.png from the new keys and copy its log into
   state/previews/latest. Have run_eval fail G1 when the sheet is older than s06_build.json. Delete the _turn_* temp
   renders after the turnaround is assembled.
2. Look: the knee is almost clean. The tan crescent from loop 9 is gone in 1068/1098/1134 (0 skin pixels where it
   was, x≈142–147, y≈139–144). A 2–3 px dark-tan sliver is still there at the top of the white sock (1068 and 1098,
   x≈150–152, y≈136–138). That is 5 skin pixels against loop 9's 43 in the skirt box, or 11.6%, so acceptance 3
   failed by a hair (target ≤ 10%). New this loop: stray ink strokes inside the white sock at the near knee (1098, a
   short grey dash; 1134, a "7"-shaped stroke) (−0.5, low). Fix: drop the front hem 1 cm more, or set the sock top
   ring to occlusion-only and turn crease off on the socks. Then re-measure the three frames and refresh the contact
   sheet.
3. Look: there is still a shadow-beard band on the jaw (expressions, all panels; turnaround front). The thin lavender
   inner-lining sliver still shows at both neckline shoulders (expressions, neutral/A/E). The white shirt outline is
   still faint grey (school front/back, sleeves and collar) (−0.5, low). Fix: lift the shadow floor on skin under the
   chin, or exclude the jaw from the toon ramp. Backface-cull or delete the inner neck-band faces. Use the standard
   Line Art colour/thickness on the shirt material.
4. Character: a pale-blue strap/collar stub still floats behind the neck beside the ponytail (school 3/4, x≈415–420,
   y≈165–178; unchanged from loop 9). Strap ends were meant to tuck inside the shell. A thin dark fringe wedge still
   shows under the new orange rim at the forehead (school side view, x≈641–648, y≈122–128) (−0.25, low). Fix: end the
   strap at the shell rim, or hide it behind the hair from the 3/4 view. Push the fringe tip back behind the rim lip.
5. Character: the U viseme is a dot and the sheet has no brow panels (expressions, U panel). The brow_raise and
   brow_furrow keys exist but are not shown (−0.5, low). Fix: make U a small rounded pucker (wider than O is tall),
   and add brow_raise/brow_furrow panels to the sheet.
6. Look: the s06 wheel spokes are excluded from Line Art and read pale against the asphalt (s06, all frames, both
   wheels) (−0.25, low). Fix: set spokes to INCLUDE at a thinner line radius, or darken the spoke material.
7. Look: the floating waist dash is unchanged (home front, 3/4 and back; school back). So are the vertex
   blobs/dashes on the sleeves, cuffs and pinafore waistband (all views, worst in the home 3/4 at the sleeve seam and
   hip) (−1, low–medium). Fix: set the hem cone's top-ring edges to no-crease/occlusion-only, turn crease off on the
   outfit shells, and raise the Line Art geometry threshold and merge chains.
8. Character appeal: from the front the hair reads as a helmet-cap bob, and the ponytail and bobble are weak in the
   3/4 view (home front + 3/4) (−1, low–medium). Fix: add side tufts, a brighter bobble and a ponytail swing.
9. Character: s06 still has the grey proxy Coco (s06 keys, all frames, footpath). Coco was optional this loop and was
   not started (−1.5, medium). Fix: build a factory Coco (silhouette, face, collar, tail) and swap it in.
10. Animation (s06, next measurable step): hands on grips 0.12 cm, crank sync 0.0°, foot_to_pedal 0.0 cm, all
    unchanged. There is still no secondary motion: the ponytail is hidden or rigid, and the backpack keeps the same
    place on the torso in all 8 keys. Coco is still the stiff proxy with no planted-foot trot and no foot_slide_cm
    (−2 of the −18, medium). Fix: add a ponytail spring (damped, about 2 frames of lag) and a backpack bounce of
    0.5–1 cm on the pedal phase. Build Coco's trot with planted feet and log foot_slide_cm ≤ 1.
11. Look/Story: the contrast between Coco's fur and the footpath/wall is below 2 (s06, all frames, grey Coco on the
    cream wall) (−1–2, low). Planned for the P2 street pass (loop 13).
12. Character appeal: the dance and evening outfits, Luna and the supporting cast are still missing (~−4,
    medium–high). Hold the same neckline rule (≤ 0.045 m, smooth scoop) for both new outfits.
13. Animation, beyond s06: dance keys against the beat grid, foot_slide on the walking shots, and the other shots
    are still unrendered (remaining ~−16, high). Follow the phase plan.
14. Narration n070 is at max_dur. Trim a word if the temp TTS runs long.
Sound (−9): the temp track is silent (P5).
Code (−1): metrics.json code checks all pass (10/10). This Evaluator gives 9 because the contact sheet and state log
were stale (#1), which run_eval does not catch.

Resolved this loop:
- Side-view helmet: an orange rim lip now closes the gap under the brim. Acceptance 2 passed. Over loop 9's dark box
  (school side view, x 640–652, y 121–129, sky excluded) the mean went from 67,41,35 to 105,57,47 (R > 2×B). Dark
  pixels in that box fell from 55 to 24 of about 85, and the fill-only mean is 131,70,58. What is left is mostly the
  ink line along the rim's lower edge plus the small fringe wedge (#4). From 3/4 the dark band under the brim now
  reads as the orange rim.
- Blink lash line: it is now a smooth, slightly down-curved dark line with no stipple dots (expressions, blink panel,
  both eyes; darkest row steady at y=128 across the left eye, where loop 9 had broken dots). Acceptance 4 passed.
- Knee crescent: the visible tan crescent on the skirt front is gone in 1068/1098/1134 (residual sliver, see #2).

Watch (G3): s06 preview 293.9 s (up from 218.1 s), 8 samples, 42,864 tris; within budget, but rising.
Watch (G4): PUBLIC_CUT must be true before any public upload. Keep the helmet on in every bike frame of every new
bike shot. The rider rides on the road edge beside the footpath. Keep crossing behaviour safe when s05/s07 are built.
