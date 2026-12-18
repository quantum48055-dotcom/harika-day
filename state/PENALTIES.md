# Penalties (ranked by points lost ÷ fix effort): after loop 34 (Evaluator score 82.5)

Score 82.5 = Story 19, Character 19, Animation 17, Look 13, Sound 5.5, Code 9 (auto score 40; gates G1–G4 pass; last kept 81).
Changes from loop 33 (81): Sound +1.5. The other categories did not move: the decoded video of animatic.mp4 is
bit-identical to loop 33's (video md5 ed128694… both), so only the soundtrack changed. 82.5 > 81, so the target is
met. The floor (≥ 76) is met.
Gains: region levels are now set by K-weighted gated loudness (new audio/loudness.py, BS.1770 in numpy; its shot
values match ffmpeg ebur128 to 0.1 LU, e.g. s26 −11.4 both), so the designed balance reads: the lullaby softens
(s31 −20.5, s32 −22.2 LUFS, was −22.3 / −16.3), the bare drone sits under the day (s20 −19.7, was s21 −13.1), the
dawn is soft (s01 −22.1 vs morning s03 −15.4) and the finale is the loudest music (s26/s27 −11.4). The limiter has
4.5 dB more room (limit_over_rms_db 12.5) and reports per region: finale_song is held > 3 dB 11.6 % of the time (was
46.7 %), max 5.8 dB, mean 1.1 dB. New audio/swaras.py sings sarali varisai 1–3 in Mayamalavagowla (48 notes,
t 180.0–200.0, 2 swaras per beat, one Adi tala cycle per line, starting on the s21 downbeat), with a numpy
formant-synth voice: in tune (worst 1.9 cents) and on the grid (worst 0.6 f in the animatic). The drone dips 6 dB
under the singing. Note events (t, frame, syllable, Hz, tala action, shot) are in audio_build.json for lip sync.
Losses / new: the voice is mechanical and chopped (item 4), the practice is nearly as loud as the finale and enters
with a 10 LU step (item 5), and the lullaby now fades to silence before the end-card sting pops in at −14 LUFS
momentary under the closing line (item 3). Narration voice (35), SFX (36) and lip sync (37) are still absent, as
planned.

G1: synth.py ran twice and mix.py once in this evaluation with no traceback (10.1–10.8 s each). The animatic was
rebuilt in a scratch copy of the repo (76 s, no traceback) and is bit-identical to the committed preview (audio md5
e103724c…, video md5 ed128694…). G2: 300.0 s, 33 shots; bed 300.000 s, animatic audio 300.01 s at 48 kHz stereo
AAC, lag 0 samples against music_bed.wav (cross-correlation over t 178–202). Every shot still carries its audio
cues; the sung part ends at t 200.15, before n230 (t 201.75), so no line collides with the singing. G3: no preview
render this loop (0.0 s); synth 9–10 s. G4: original synthesis only (numpy sines, noise, envelopes; no audio file
is read, no TTS voice); sarali varisai and the raga are traditional; ASSETS.md says so. Nothing harsh: the voice's
energy above 4 kHz is −21.5 dB, centroid 740 Hz; peaks −2.5 dBTP in the animatic. Picture G4 is unchanged from
loop 32.

Coordinates are (x, y) in the 576×324 hold pngs (state/previews/latest/holds/<id>.png) unless an animatic time
(t = s, 480×270) is given. The s05–s07 coordinates are in their 480×270 preview frames, as before. Sound items give
film times (t, s) and measurements on audio/out/music_bed.wav (LUFS = ffmpeg ebur128 integrated over the shot;
"momentary" = ungated K-weighted loudness of a 0.4 s window) or on the voice stem audio/out/swaras.wav.

Acceptance (loop 34):
1 pass. ffmpeg ebur128 per shot on the mixed bed: s32 −22.2 ≤ s31 −20.5 ≤ −20; s20 −19.7 ≤ −19 (0.7 LU margin);
  finale s27 −11.41 is the loudest music shot (s26 −11.42, s13 −12.7, s28 −12.8); s01 −22.1 < s03 −15.4. But the
  practice shots with the voice are s21 −12.7 and s22 −12.6, only 1.2 LU under the finale (item 5).
2 pass. Re-running synth with the limiter's gain captured: finale_song > 3 dB 11.6 % (max 5.8 dB, mean 1.1 dB, p95
  3.7 dB); finale_song_end 4.7 %; the practice 0 %. Reported per region in audio_build.json (limited_over_3db_pct,
  limiter_max_gr_db). Left over: the tala downbeat is still cut 9.6 dB within 10 ms on every cycle (item 6).
3 pass. 48 notes (3 × 16) in s21–s23, one continuous practice t 180.0–200.0: by time 22 fall in s21, 19 in s22 and
  7 in s23 (each line is 6.67 s, so line 2 starts at t 186.67 inside s21 and line 3 at t 193.33 inside s22), though
  audio_build.json labels them 16/16/16 by cue (item 13). Own pitch estimate (harmonic-sum peak
  of a zero-padded FFT over 25–85 % of each note on the stem): worst 1.9 cents, median 1.8 cents, no octave errors
  (Sa 293.66 Hz = 2 × the drone Sa). Own vowel onsets (400–3000 Hz envelope, 30 % rise from the dip before the slot)
  on the animatic audio: worst 0.60 f, mean +0.05 f; on the stem 0.60 f. Every slot is a whole multiple of 10 f.
4 pass (n310 weak). Animatic −14.1 LUFS, true peak −2.5 dBTP, LRA 11.9 (bed −14.0 / −1.9). Drone check passes (eval:
  Sa +34…+52 dB, Pa +28…+46 dB over the median). Music dips: median 7.3 dB over 27 measurable windows (eval 7.0 dB,
  18 windows). n290 measures 3.8 dB (confounded by the lullaby's 16 dB downward ramp) and n310 −0.5 dB: the sting
  plays under the closing line louder than the music either side of it (item 3).
5 pass. G1–G4 pass. ASSETS.md names the formant-synth voice and sarali varisai as traditional. README "Swaras (P5,
  loop 34)" section, the audio/ layout row and audio/README.md are current. Two runs: music_bed_raw.wav sha256
  f6a31944… and swaras.wav 800dedb5… both times; mix.py gives music_bed.wav cd0592e9… again. audio/loudness.py,
  audio/swaras.py, loop_34.md and the spectrogram png are untracked and must be committed with a keep.

1. [loop 33 #3] Look (new re-staging artifacts): −1.0, low.
   - Her feet push through the quilt as two brown ovals in s01 (x≈328–350, y≈155–167) and s32 (x≈343–370,
     y≈148–162).
   - s32 Coco is balanced on the footboard top, rear overhanging the edge (x≈380–455, y≈150–195). A magenta smudge
     sits under Luna on the quilt (x≈350–390, y≈168–192).
   - s04: Luna on the sill sits right on top of her head (tangent, x≈340–380, y≈5–40; same at t 26.1–34.8).
   - s31: her hair touches the top edge (x≈205–280, y≈0–8) and is cut in the animatic (t 285.8). Coco is a brown
     sliver on the bottom edge (x≈110–185, y≈305–324).
   - s02: the lamp is cut at the left edge (x≈0–50, y≈65–190).
   - The sketchbook is a featureless white box that reads as a tablet or tray (s04 x≈285–350, y≈138–175; s31
     x≈270–325, y≈130–165).
   Fix: lower the legs' quilt clearance (or raise `cover` thickness / hide feet under the quilt). Put Coco on the
   mattress, not the footboard. Shift Luna on the s04 sill 0.3 m left. Drop the s31 camera target 5 cm. Give the
   `hold` prop a cover colour plus a spine line, or open pages.
2. [loop 33 #2] Story (remaining key beats in holds, was #1): the arc now reads. Some beats are still missing (−1.0, low–medium).
   - Pets never curl. s01 Luna sits upright on the quilt (x≈295–335, y≈135–178). s32 both sit upright with their
     backs to the lens. Coco faces right, away from the bed (x≈395–530, y≈85–195).
   - s02: Coco is the back of a cropped head at the frame bottom (x≈150–290, y≈235–324), not nudging her cheek.
     Luna ("stays curled") is out of frame.
   - s04: no backpack, no pencils, no zip.
   - s03: standing beside the bed, not sitting up and stretching.
   - s21: mouth closed and palms together (x≈225–265, y≈170–225), so the singing and the clap/finger-count tala don't
     read.
   - s29: no floating drawings. s11: two blue circles on the page (x≈255–355, y≈160–210), no pencil.
   Fix: add `cat_curl` / `dog_curl` pet poses and stage them on the quilt/foot in s01/s02/s32 with the existing
   view `places`. Add Coco's chin on the mattress edge by her face in s02. Add a backpack prop to s04 `hold`.
   Use an `expr` with mouth "A" and one hand open for the s21 tala.
3. Sound (end-card sting pops in after a hole, under the closing line; was #8): −0.5, low. The lullaby's −16 dB ramp
   plus its 4 s fade take it to silence before the cut: momentary −36.5 at t 292.0, −44.6 at 293.0, −60.6 at 293.5,
   then 0.9 s of near-silence (t 293.1–294.0), and at t 294.0 the end_card_sting arpeggio starts at −14.4 momentary,
   ≈ 46 dB above the moment before and louder than anything in the bedtime stretch. Its loudest notes still play under
   n310 (t 294.75–298.25): the line sits at −19.9…−26 momentary against −60 before it. At bedtime the night should be
   the quietest stretch. Fix: start the sting after the line (t ≈ 298.3) or drop it to lufs ≈ −27 with a 0.5 s fade-in,
   and let the lullaby tail run to t ≈ 295 under s33 (end its fade_out at the line, not before the cut).
4. Sound (the swara voice is mechanical and chopped): −0.75, low–medium. In tune and on time, but:
   - every syllable ends in digital silence: the amplitude reaches 0 at dur − 0.03 s, so the stem has ≈ 36 ms (max
     45 ms) below −20 dB at every one of the 47 joins (true zeros, −160 dB). At 2.4 notes/s it reads "sa. ri. ga. ma."
     with a gate, not a sung line (sarali varisai at second speed is sung legato).
   - perfectly steady pitch (vibrato ±6 cents only after 0.15 s), no jitter or shimmer, two fixed vowels (a, i), and
     consonants as 8 ms noise bursts: a synth "ah/ee" more than a child's voice.
   - uneven syllables: per-note loudness spreads 3.8 LU (mean per syllable: da −16.6, ri −17.4, ni −18.0, sa −19.9 on
     the stem) because the narrow formants (90–110 Hz bandwidth at F1/F2) catch or miss single harmonics of a 294–587
     Hz f0.
   No clicks at any note join (no sample step above 1.5 × the note's 99th percentile). Fix: overlap each release into
   the next note's consonant (voicing continues through r/m/n, 15–20 ms closure only for g/d/p), widen the child
   formant bandwidths to ≈ 150–250 Hz, normalise each note to ±1 LU, add ≈ 0.5 % jitter, 3 % shimmer and a slow
   ±10 cent drift. Use the spec's TTS + PSOLA path when a TTS engine is present.
5. Sound (balance leftovers after the loudness change): −0.5, low.
   - the practice voice is as loud as the finale: in s21–s22 the voice alone is −12.8 LUFS and the dipped drone under
     it −24.1, so the singing sits 11 LU over the drone and 1.3 LU under the finale, louder than the dance (s15–s18
     −13.7…−15.5) and the morning (s03 −15.4). It enters as a 10 LU step (momentary −23.2 at t 179.5, −13.3 at
     t 180.0) and drops out the same way at t 200.0 (−21.4).
   - the lullaby enters louder than the finale it follows: momentary −16.5 at t 280.0 against −24…−33 over t 278–279.5
     (the ramp starts high so the gated region lands on −23).
   - s20 is only 0.7 LU under its −19 limit.
   Fix: swaras lufs −20 → −23 (≈ −15.5 in the film), sing_db −6 → −4, and start the lullaby ramp from −20 rather than
   letting the gating set it; re-check the voice against narration in loop 35.
6. Sound (tala downbeat still squashed; rest of old #4): −0.25, low. tala_thom_gain 0.6 → 0.4 only moved the beat-1
   clap + thom from 11.6 to 9.6 dB of gain reduction, applied within 10 ms on every cycle (35 such jumps > 2 dB in
   t 125–159). The finale is fine now (above). Fix: lower the clap on beat 1 to 0.8 and the thom to 0.25, or offset
   the thom 15 ms after the clap.
7. Sound/edit (dance cuts off the tala; was #5): −0.5, low–medium. Unchanged: the s16, s17, s18 and s19 cuts at t 133,
   142, 149 and 159 land 8, 8, 4 and 4 frames from the nearest beat (20 f per beat). The swaras start on the s21
   downbeat (t 180.0) but the s21 cut is at t 179.0, and the s21→s22 (t 189.0) and s22→s23 (t 197.0) cuts fall
   mid-line (lines start at t 180.0, 186.67, 193.33), so Luna's tail close (s22) gets the end of line 2 and Coco's
   shot (s23) only the last 7 notes. Fix: snap the dance
   (and s21–s23) shot boundaries to whole beats, keeping the 300 s total and the narration inside its shots.
8. [loop 33 #6] Character/Story (generic poses, was #3, part): s20/s21 now differ, but the fists-up aramandi still repeats in
   s16, s19, s25, s26, s27, s29 and s30 (s27 x≈265–430, y≈60–255). s17 "wobble" is the same arms-out pose as s16.
   Coco sits front-on as a statue in s20, s23, s26, s27 and s29, never bounding or howling. The s10 teacher's arms
   hang. s09 classmates face away. New: in the s02 top-down close her head reads as a bald brown egg with a thin hair
   band and no nose (x≈240–360, y≈85–200) (−1.0, low–medium). Fix: per-view `pose` overrides now exist, so use them
   for s17 (off-balance lean + `expr` laugh), s23 (Coco head up, `howl`), s27 (`bound`), s10 (point). Bring the s02
   camera lower and more side-on so the face plane shows.
9. [loop 33 #7] Look/Staging (hold crops, was #2, part): s21, s02 and s31 are fixed. Still open: s11 is cut to a head-and-shoulder
   sliver at the right (x≈380–576, y≈0–324). In s19 a black disc of a head fills the lower-left (x≈0–185,
   y≈195–324). The `hold_move` window is still not clamped to a subject box (−0.5, low). Fix: re-aim the s11/s19 views
   with the same view overrides. Write a subject bbox to holds_build.json and clamp the crop to it.
10. Sound (holes at two cuts; was #10): −0.25, low. Unchanged: at s24→s25 the drone fades out before the finale intro
    (momentary −40 at t 214.0, −54.4 at t 214.5, −43.7 at t 215.0; < −45 for t 214.3–215.3). At s30→s31 t 279.5–280.0
    is −47.7. Fix: let tanpura_drone_fade overlap the finale intro by ≈ 1 s, and cross-fade finale_song_end into the
    lullaby.
11. Sound (bright top on shaker and clicks; was #9): −0.25, low. The share above 6 kHz is still −20.0 dB in ride_theme
    (t 43–53) and −21.4 dB in the tala (t 125–159), against −34.6 dB in the practice and −35.7 dB in the finale. Fix:
    low-pass the `shaker` and `clap` noise at ≈ 7–8 kHz.
12. [loop 33 #11] Story/Look (s01 crane and s29 orbit as crops, was #4): s01 is still a slow 1.10× zoom into the bedroom
    (t 0.1→7.8). No rooftops, no crane (−0.5, low). Fix: render start and end cameras for crane/orbit shots and
    dissolve, or move them to full renders.
13. [loop 33 #12] Code: `holds_check` fails on a missing build report, and per-shot staging and moves are in data. Still open:
    - `hold_move` keeps the inline substring table as the fallback.
    - The EDL doesn't record each hold's move or window.
    - holds.py SETS duplicates run_eval KNOWN_SETS.
    - build_s is not counted in G3, and G1's note quotes only the last run's seconds.
    - All 25 holds were re-rendered when 7 changed (`--shots` exists).
    - README documents loop 31 holds but not loop 32's view `places`/`lie`/`seat_z`/`hold`/lamp-off keys.
    - render/holds.py is still untracked, so it must be committed with a keep.
    - The held prop is a bare `geo.box`.
    - Old leftovers: face_to_camera not in gates_pass, elbow-bend report, silhouette_parts 9 vs 10, s05 literals,
      shots.json s05 "front gate", wrist IK misses, s07 stop_gap echo and ungated checks.
    - Sound code (loop 33): the percussion PATTERNS table is hard-coded in audio/synth.py, not in cues.json.
      edit/animatic.py silently falls back to a silent track when audio/out/music_bed.wav is missing. eval's tala
      check detects clicks at the build's own click times (self-referential).
    - New (loop 34): swaras.events() writes each note's `shot` from its cue, not from its time, so 15 of the 48
      notes carry the wrong shot (line 2's first 6 play in s21, line 3's first 9 in s22); loop 37 lip sync must not
      trust that field. `sing:finale_vocal` (s26) maps to nothing and eval doesn't list unmapped `sing:` cues (it does
      for `music:`). s21_swaras_spectrogram.png has no generator in the repo, and its 20–250 Hz blocks don't match the
      bed (the 40–250 Hz band follows the tanpura plucks, not the notes), so it misleads. The voice is added before the
      limiter but swaras.wav is written unlimited (0 % limited now, so harmless). eval's yin_f0 is an O(n·lag) Python
      loop. audio/loudness.py, audio/swaras.py and loop_34.md are untracked.
    Total −1, low. Fix: list unmapped `sing:` cues in eval, make the spectrogram from a script (or drop it), document
    the view staging keys in README, write move/window into the EDL, count build_s, render only the changed shots.
14. Sound (dead air until SFX; was #13): −0.25, medium (loop 36). Unchanged: t 54.2–88.1 is below −45 LUFS momentary
    (s08–s10 digital silence, 30 s), and s02 (t 10.1–18.1) and s05 (t 36.0–43.1). Fix in loop 36: a quiet street or
    room-tone bed under s07–s10, or a very low drone carry-over.
15. Story/Sound (the finale song has no singing): −0.25, medium. s26's action is "She sings the finale melody" and its
    cues include `sing:finale_vocal`, but nothing sings there; the s21 hold also shows a closed mouth while the voice
    sings (lip sync is loop 37). Fix: reuse swaras.py for a short sung phrase on the finale melody (aakaaram on "a"),
    or drop the cue from shots.json.
16. [loop 33 #14] Story/Look (s05 parent, old #5): looms. ≈183 px vs Harika ≈122 px, a dark faceless figure (x≈110–175, y≈45–235).
    Stick wave arm. The hand hits the lintel (f918–990) (−1.0, low). Fix as before (state/patches/loop30_rejected.diff).
17. [loop 33 #15] Story/Character (s05 wave face, old #6): near-profile, no smile during n070 (f924–978) (−0.75, low–medium).
18. [loop 33 #16] Character/Story (s05 buckle, old #7): the crossed forearms read as a chin-rest, and there is no strap
    (f858–882, x≈280–320, y≈118–140) (−0.5, low).
19. [loop 33 #17] Look (s33 end card, old #8): navy header on a navy band (t 296, x≈0–480, y≈0–30) (−0.25, low). Fix: light text,
     or render the s31 sketch as the s33 hold.
20. [loop 33 #18] Animation/Character (s05 Coco, old #10): front-on statue, the tail tip reads as a horn (x≈225–232, y≈165–178)
     (−0.5, low).
21. [loop 33 #19] Story/Staging (s07 gate, old #11): the gate doesn't read as open, and Coco doesn't go back in (−1.0,
     low–medium).
22. [loop 33 #20] Look (s05 set, old #12): blank wall ≈45%, ghost shadow blob, no sky (−0.5, low).
23. [loop 33 #21] Character/Animation (s07 straddle, old #13): horizontal leg under the hem (−0.75).
24. [loop 33 #22] Animation (s07 Coco stop and tail, old #14): dead stop f1338→1340, pop-in wag (−0.75).
25. [loop 33 #23] Animation (s05 secondary, old #15): stiff arm, front-on feet, rigid ponytail and parent arm (−0.5).
26. [loop 33 #24] Staging/Look (s07 camera, old #16): face turned away for the goodbye, white box under the arm (−0.5).
27. [loop 33 #25] Old sheet items still on screen (old #17), each low–medium (−13.5 total):
     - the garden cast is small (s25/s30 Harika ≈30 px tall)
     - blocky cube hands on every cast member (s21 fingers x≈220–270, y≈165–230; s31 x≈205–250, y≈150–175)
     - nobody seated in the s13 classroom
     - the flat red mat disc beside her (s20 x≈260–335, y≈260–295; s21 x≈115–190, y≈300–324)
     - soft ghost smudges on the music-room wall (s20 x≈300–330, y≈150–205; s21 x≈105–140, y≈115–175; s23
       x≈510–550, y≈90–180)
     - classmate face clones
     - teacher with no pallu
     - the "!" pictogram sign in s08
     - zebra dashes and bollards
28. [loop 33 #26] Animation (s05/s06/s07, old #18): rigid ponytail, no backpack in s05 (−1.5, medium).
29. [loop 33 #27] Look (bedroom etc., old #19): thin roofscape and Line Art clutter (s27 white panel x≈315–380, y≈170–210). The
     s32 lamp rings are gone now that the lamp is off. The s31 lamp-ring item is no longer visible in the new framing
     (−2.25).
30. [loop 33 #28] Character (Luna, old #20): sliver eye, stick tail (−1.5, low).
31. [loop 33 #29] Look/Animation (s06, old #21): skirt seam notch, skittery trot (−1.0).
32. [loop 33 #30] Small carry-overs, each −0.25: Coco tag/ear ring, tights outline, strap stub, fringe wedge, hem tabs, pale spokes,
     U viseme dot, brow panels, Luna's pink blobs, hand tangent to the s05 tyre, riderless upright s08 bike, the s08
     sign pole tangent to the helmet. New: closed lids drawn as orange arcs at night (s32 x≈222–240, y≈107–115)
     instead of a dark lash line.

Not ranked: front hair cap bob (−1). The holds are layout, not animation: 25 of 33 shots are still frames with a crop
move, 5 are cards, and only s05–s07 move (Animation stays 17). No real lip sync. Sound still pending by plan: no
narration voice (loop 35; lines are timed silence + subtitles), no SFX (loop 36), no lip sync (loop 37): ≈ −3.

Resolved this loop (versus loop 33):
- Old #1 "balance set by RMS, not loudness" (−1.0): levels are LUFS per region (loudness.py); the lullaby softens
  (s32 −22.2 < s31 −20.5), the drone sits under the finale (s20 −19.7 vs s27 −11.4), the dawn is soft (s01 −22.1).
- Old #4 "limiter squashes the finale" (−0.5), the finale part: finale_song > 3 dB 46.7 % → 11.6 %, max 8.8 → 5.8 dB.
  The tala downbeat part stays as item 6.
- Not ranked "no swaras (loop 34)": 48 sung notes in tune (≤ 1.9 cents) and on the grid (≤ 0.6 f).

Watch (G4): the parent stays a faceless silhouette. Keep it gentle, not looming. Helmet on near the bike. Coco stays
on the footpath or garden side. PUBLIC_CUT must be true before any public upload, and the s09 "Monte Video" board
(x≈190–335, y≈112–145) must be swapped and tested on that hold too. Bedroom holds: keep the sleeping-child frames
soft and calm. Watch (Animation): don't count crop moves as animation. Watch (Look, Part D): warm and soft. Keep each
set's time of day. The new s31/s32 blue night and lit/unlit lamp are right. Don't brighten the night. Watch (Sound):
keep it original synthesis (no samples, no copied melody; raga scales only), keep the loudest shot near −12 LUFS
and nothing sudden for a child; the night must be the quietest stretch; re-check −14 ±1 LUFS and true peak when the
narration voice joins in loop 35, and keep the sung practice under the narration level.
