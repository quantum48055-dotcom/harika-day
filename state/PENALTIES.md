# Penalties (ranked by points lost ÷ fix effort): after loop 33 (Evaluator score 81)

Score 81 = Story 19, Character 19, Animation 17, Look 13, Sound 4, Code 9 (auto score 38.5; gates G1–G4 pass; last kept 78).
Changes from loop 32 (78): Sound +3. The other categories did not move: the decoded video of animatic.mp4 is
bit-identical to loop 32's (video md5 ed128694… both), so only the soundtrack changed. No music cue fights a picture
beat badly enough to cost Story points; the lullaby swell in s32 (item 1) is scored under Sound. 81 > 78, so the
target is met. The floor (≥ 73) is met.
Gains: the animatic has a soundtrack. audio/synth.py renders the whole 300 s bed from the 14 `music:` cues (all
mapped in audio/cues.json) in pure numpy from seed 20261212: a free-running tanpura on D (Sa 146.83 Hz, low Pa, low
Sa), seeded raga phrases (mohanam, kalyani, neelambari) on one beat grid (motion/beat_grid.py, 72 bpm = 20 f per
beat, Adi tala hand actions), Adi tala clicks (clap / finger / wave) on the dance, a soft mridangam on the finale, a
half-tempo neelambari flute at night. audio/mix.py brings it to −14.0 LUFS with one linear gain (no loudnorm
pumping). Music dips under every narration window (mean 6.0 dB). Two synth runs give byte-identical output
(sha256 3c955331…), and mix.py reproduces music_bed.wav byte for byte (3fe3c459…). No clipping (0 samples ≥ 0.999 FS),
no DC (2.9e-5), no clicks at any region join, L/R correlation 0.94.
Losses / new: region levels are set by plain RMS, so the lullaby rises as she falls asleep and the bare practice
drone is as loud as the finale (item 1). The limiter squashes the finale (item 4). The dance cuts sit 4–8 frames off
the tala (item 5). Narration, swaras and SFX are still absent, as planned (loops 34–36).

G1: synth.py ran twice and mix.py once in this evaluation with no traceback (7.4–9.1 s each). Holds and s05–s07
previews are unchanged (no picture files in git diff; video stream md5 identical). G2: 300.0 s, 33 shots; the bed is
300.000 s and the animatic audio 300.01 s at 48 kHz stereo AAC 96k, lag 0 samples against music_bed.wav (cross-
correlation over t 125–140). Every shot still carries its audio cues. G3: no preview render this loop (0.0 s);
synth 7.6 s. G4: the score is original synthesis (numpy sines, noise and envelopes only, no audio file is read),
ASSETS.md says so; the raga scales and Adi tala are traditional. Peaks −3.4 dBTP in the animatic, nothing harsh or
startling for a child (loudest shot s27 −12.1 LUFS). Picture G4 is unchanged from loop 32.

Coordinates are (x, y) in the 576×324 hold pngs (state/previews/latest/holds/<id>.png) unless an animatic time
(t = s, 480×270) is given. The s05–s07 coordinates are in their 480×270 preview frames, as before. Sound items give
film times (t, s) and measurements on audio/out/music_bed.wav (LUFS = ffmpeg ebur128 integrated over the shot; dB
RMS on the mono sum).

Acceptance (loop 33):
1 pass. 14 `music:` cues, 0 unmapped. Bed 300.000 s, 48 kHz, 2 ch, 16-bit. Two runs: sha256 3c955331…ded58 both
  times, byte-identical.
2 pass. Strongest low peaks (Welch, 50–500 Hz) in s01, s20–s23, s31, s32 are 146.5 Hz (Sa, −0.2%), 109.9 Hz (low Pa,
  −0.2%) and 73.2 Hz (low Sa); upper Pa 219.7 Hz is 4th in s20–s23. eval: Sa +47.8…+51.8 dB and Pa +40.6…+46.1 dB
  over the median in all 8 shots.
3 pass. 54 clicks (41 in s15–s18, 13 in s19), max 0.0008 f from the grid in the bed; eval on the animatic 41/41,
  worst 0.27 f. The check is self-referential (clicks are made from the same grid). The picture is not on the grid:
  the s16–s19 cuts are 4–8 f off a beat (item 5). The 37 "off-grid onsets" eval lists are tanpura plucks and their
  jawari swells (free-running at 1.25 s, which is correct for a drone).
4 pass. animatic −14.1 LUFS (bed −14.0), true peak −3.4 dBTP (bed −2.9), LRA 8.6 LU. Music dips 6.0 dB on average
  (eval, 18 windows); per window 22 of 23 measured windows dip ≥ 4 dB (3.7 to 11.1); n310 at the end card dips only
  3.7 dB (item 8).
5 pass. G1–G4 pass. ASSETS.md: "the score is synthesized in Python … no samples and no existing melody". README
  "Music bed (P5, loop 33)" section, layout rows, and audio/README.md are current. The new files are untracked, so
  they must be committed with a keep.

1. Sound (balance set by RMS, not loudness): −1.0, low. synth.py sets each region to cues.json level_db by plain RMS,
   which the bass of the tanpura dominates, so the designed balance is inverted where it matters. Measured with
   ffmpeg ebur128 on audio/out/music_bed.wav:
   - the bedtime lullaby gets louder as she falls asleep: s31 (t 280–286) −22.3 LUFS, s32 (t 286–294) −16.3 LUFS.
     Between lines s32 sits at −15.8 dB RMS, the same as daytime cues (morning −13.0, dance −13.7 to −15.4). The
     design gap lullaby −31 vs finale −24 (7 dB) comes out as ≈ 3–4 dB.
   - the bare practice drone is one of the loudest beds: s21 (t 179–189) −13.1 LUFS, louder than the morning theme
     (s03 −14.8) and the dawn (s01 −19.1), and close to the finale (s27 −12.1). Loop 34's swaras must sit on top of it.
   Fix: measure region level with a K-weighted loudness (ffmpeg ebur128 on the region, or a K filter in numpy) and
   set level_db as LUFS; give lullaby_tanpura ≈ −22 LUFS with a fade toward s32's end, tanpura_drone ≈ −20 LUFS
   (lower again under `sing:` windows in loop 34).
2. [loop 32 #1] Story (remaining key beats in holds, was #1): the arc now reads. Some beats are still missing (−1.0, low–medium).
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
3. [loop 32 #2] Look (new re-staging artifacts): −1.0, low.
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
4. Sound (limiter squashes the finale and the tala downbeat): −0.5, low. limiter_max_gr_db −11.64. Re-running synth with
   the limiter's gain captured: finale_song (t 224–268) is limited by > 3 dB 46.7% of the time (max 8.8 dB),
   finale_song_end 24.0% (max 6.5 dB); adi_tala_click beat 1 (clap + thom together) hits 11.6 dB. Every region peaks
   at exactly −4.5 dBFS in the bed, the limiter ceiling. A 3 ms attack at up to 9–12 dB on the finale risks pumping
   and a flattened clap. There is headroom: the bed's true peak is −2.9 dBTP against a −1.5 target. Fix: lower the
   thom on beat 1 and the finale's perc/counter gains, raise limit_over_rms_db to ≈ 14, and report time-over-3 dB
   per region in audio_build.json.
5. Sound/edit (dance cuts off the tala): −0.5, low–medium. The clicks are exact (54 clicks, max 0.0008 f from the grid in
   the bed; eval 41/41, worst 0.27 f in the animatic), but the picture isn't on the grid: the s16, s17, s18 and s19
   cuts at t 133, 142, 149 and 159 land 8, 8, 4 and 4 frames from the nearest beat (20 f per beat; only s15 at
   t 125 is on a beat). The dance holds don't change on beats. Fix: snap the dance shot boundaries to whole beats
   (e.g. 133.33, 141.67, 149.17, 159.17, keeping the 300 s total and the narration inside its shots), or move key-pose
   changes onto beats once the dance animates.
6. [loop 32 #3] Character/Story (generic poses, was #3, part): s20/s21 now differ, but the fists-up aramandi still repeats in
   s16, s19, s25, s26, s27, s29 and s30 (s27 x≈265–430, y≈60–255). s17 "wobble" is the same arms-out pose as s16.
   Coco sits front-on as a statue in s20, s23, s26, s27 and s29, never bounding or howling. The s10 teacher's arms
   hang. s09 classmates face away. New: in the s02 top-down close her head reads as a bald brown egg with a thin hair
   band and no nose (x≈240–360, y≈85–200) (−1.0, low–medium). Fix: per-view `pose` overrides now exist, so use them
   for s17 (off-balance lean + `expr` laugh), s23 (Coco head up, `howl`), s27 (`bound`), s10 (point). Bring the s02
   camera lower and more side-on so the face plane shows.
7. [loop 32 #4] Look/Staging (hold crops, was #2, part): s21, s02 and s31 are fixed. Still open: s11 is cut to a head-and-shoulder
   sliver at the right (x≈380–576, y≈0–324). In s19 a black disc of a head fills the lower-left (x≈0–185,
   y≈195–324). The `hold_move` window is still not clamped to a subject box (−0.5, low). Fix: re-aim the s11/s19 views
   with the same view overrides. Write a subject bbox to holds_build.json and clamp the crop to it.
8. Sound (end-card sting under the closing line): −0.25, low. n310 (t 294.75–298.25) dips only 3.7 dB, the only one of
   the 23 measured windows under 4 dB (the others are 4.3–11.1). The fixed 5-note arpeggio starts at t 294 and its
   loudest notes play under the line. n210 (4.3 dB) and n260 (4.9 dB) are the next shallowest. Fix: start the sting
   after the line (t ≈ 298.3), or end it before t 294.75.
9. Sound (bright top on shaker and clicks): −0.25, low. The share above 6 kHz is −20.3 dB in ride_theme (t 43–53) and
   −22.2 dB in the tala (t 125–159), against −45 to −48 dB in the gentle cues. Over the whole bed the 8–24 kHz band
   (−28.7 dB) sits above 4–8 kHz (−32.5 dB): hiss from the second-difference noise in `shaker` and `clap`. 2272
   sample steps > 0.3 FS fall between t 43 and t 167. For a warm kid bed, low-pass that noise at ≈ 7–8 kHz.
10. Sound (holes at two cuts): −0.25, low. At the s24→s25 cut the drone fades to zero before the finale intro fades in:
    t 214.5–215.3 measures −50 to −54 dB, ≈ 1 s of near-silence right after s24's giggles. At s30→s31, t 279.5 dips to
    −46 dB. No clicks at any region join (max step within ±5 ms of each join ≤ the local 99th percentile). Fix: let
    tanpura_drone_fade overlap the finale intro by ≈ 1 s, or shorten its fade_out.
11. [loop 32 #5] Story/Look (s01 crane and s29 orbit as crops, was #4): s01 is still a slow 1.10× zoom into the bedroom
    (t 0.1→7.8). No rooftops, no crane (−0.5, low). Fix: render start and end cameras for crane/orbit shots and
    dissolve, or move them to full renders.
12. [loop 32 #6] Code (was #9, part fixed): `holds_check` now fails on a missing build report, and per-shot staging and moves are
    in data. Still open:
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
    - New (loop 33, sound code): the percussion PATTERNS table is hard-coded in audio/synth.py, not in cues.json.
      edit/animatic.py silently falls back to a silent track when audio/out/music_bed.wav is missing (audio/out is
      not committed), so a fresh clone that skips synth.py gets a silent animatic with no warning. eval's tala check
      detects clicks at the build's own click times (self-referential), and its drone check measures "dB over
      median", not the acceptance wording "strongest low peaks". audio/cues.json, synth.py, mix.py, beat_grid.py
      and loop_33.md are untracked and must be committed with a keep.
    Total −1, low. Fix: document the view staging keys in README, write move/window into the EDL, count build_s,
    render only the changed shots.
13. Sound (dead air until SFX): −0.25, medium (loop 36). t 53.6–88 is digital silence: s08–s10 are 100% below −60 dB
    (30 s), s07 77%, s05 80%, s02 64%. This follows the shot list, where those shots have sfx: cues only, but the film
    drops out for 30 s at the school arrival. Fix in loop 36: a quiet street or room-tone bed under s07–s10, or a
    very low drone carry-over.
14. [loop 32 #7] Story/Look (s05 parent, old #5): looms. ≈183 px vs Harika ≈122 px, a dark faceless figure (x≈110–175, y≈45–235).
    Stick wave arm. The hand hits the lintel (f918–990) (−1.0, low). Fix as before (state/patches/loop30_rejected.diff).
15. [loop 32 #8] Story/Character (s05 wave face, old #6): near-profile, no smile during n070 (f924–978) (−0.75, low–medium).
16. [loop 32 #9] Character/Story (s05 buckle, old #7): the crossed forearms read as a chin-rest, and there is no strap
    (f858–882, x≈280–320, y≈118–140) (−0.5, low).
17. [loop 32 #10] Look (s33 end card, old #8): navy header on a navy band (t 296, x≈0–480, y≈0–30) (−0.25, low). Fix: light text,
     or render the s31 sketch as the s33 hold.
18. [loop 32 #11] Animation/Character (s05 Coco, old #10): front-on statue, the tail tip reads as a horn (x≈225–232, y≈165–178)
     (−0.5, low).
19. [loop 32 #12] Story/Staging (s07 gate, old #11): the gate doesn't read as open, and Coco doesn't go back in (−1.0,
     low–medium).
20. [loop 32 #13] Look (s05 set, old #12): blank wall ≈45%, ghost shadow blob, no sky (−0.5, low).
21. [loop 32 #14] Character/Animation (s07 straddle, old #13): horizontal leg under the hem (−0.75).
22. [loop 32 #15] Animation (s07 Coco stop and tail, old #14): dead stop f1338→1340, pop-in wag (−0.75).
23. [loop 32 #16] Animation (s05 secondary, old #15): stiff arm, front-on feet, rigid ponytail and parent arm (−0.5).
24. [loop 32 #17] Staging/Look (s07 camera, old #16): face turned away for the goodbye, white box under the arm (−0.5).
25. [loop 32 #18] Old sheet items still on screen (old #17), each low–medium (−13.5 total):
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
26. [loop 32 #19] Animation (s05/s06/s07, old #18): rigid ponytail, no backpack in s05 (−1.5, medium).
27. [loop 32 #20] Look (bedroom etc., old #19): thin roofscape and Line Art clutter (s27 white panel x≈315–380, y≈170–210). The
     s32 lamp rings are gone now that the lamp is off. The s31 lamp-ring item is no longer visible in the new framing
     (−2.25).
28. [loop 32 #21] Character (Luna, old #20): sliver eye, stick tail (−1.5, low).
29. [loop 32 #22] Look/Animation (s06, old #21): skirt seam notch, skittery trot (−1.0).
30. [loop 32 #23] Small carry-overs, each −0.25: Coco tag/ear ring, tights outline, strap stub, fringe wedge, hem tabs, pale spokes,
     U viseme dot, brow panels, Luna's pink blobs, hand tangent to the s05 tyre, riderless upright s08 bike, the s08
     sign pole tangent to the helmet. New: closed lids drawn as orange arcs at night (s32 x≈222–240, y≈107–115)
     instead of a dark lash line.

Not ranked: front hair cap bob (−1). The holds are layout, not animation: 25 of 33 shots are still frames with a crop
move, 5 are cards, and only s05–s07 move (Animation stays 17). No real lip sync. Sound still pending by plan: no
narration voice (loop 35; lines are timed silence + subtitles), no swaras (loop 34), no SFX (loop 36), no lip sync
(loop 37): ≈ −3.

Resolved this loop (versus loop 32):
- Not ranked "Sound is silent, P5 (−9)": the animatic carries an original music bed at −14.1 LUFS with a tanpura
  drone in the practice and bedtime shots, Adi tala clicks on the dance, ducking under narration, and a
  deterministic build. Sound 1 → 4.
- Not ranked "No beat-grid evidence" (part): motion/beat_grid.py is the one grid (20 f per beat), and the tala
  clicks sit on it within 0.27 f in the animatic. Picture keys don't use it yet (item 5).

Watch (G4): the parent stays a faceless silhouette. Keep it gentle, not looming. Helmet on near the bike. Coco stays
on the footpath or garden side. PUBLIC_CUT must be true before any public upload, and the s09 "Monte Video" board
(x≈190–335, y≈112–145) must be swapped and tested on that hold too. Bedroom holds: keep the sleeping-child frames
soft and calm. Watch (Animation): don't count crop moves as animation. Watch (Look, Part D): warm and soft. Keep each
set's time of day. The new s31/s32 blue night and lit/unlit lamp are right. Don't brighten the night. Watch (Sound):
keep it original synthesis (no samples, no copied melody; raga scales only), keep the loudest shot near −12 LUFS
and nothing sudden for a child; the night must be the quietest stretch; re-check −14 ±1 LUFS and true peak once
voice and swaras join the mix.
