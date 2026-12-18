# Loop 34 — P5: music levels by loudness, then sung swaras (sarali varisai) on the beat grid in s21–s23

## Teacher
Read: STATE.json (loop 34, last_kept 81 @ d2720db, best 81, lock set), loops.csv (last rows: 77 REVERT, 78 KEEP,
81 KEEP), PENALTIES.md (after loop 33). No gate failed and the last two loops kept, so full scope. The phase item
(Part B: 34 swaras on the grid) and PENALTIES #1 (levels by RMS, −1.0, low effort) both sit in audio/; #4 (limiter
squashes the finale, −0.5, low) is a two-number change. The swaras must sit on top of the drone, so the level fix
comes first in the same objective. Dance cut snapping (#5) changes picture timing and stays for P7.

Objective: synth.py sets every cue region's level by K-weighted loudness (BS.1770, gated) instead of RMS, with
cues.json `lufs` per cue (lullaby quietest and fading out, bare drone well under the finale), the limiter gets
~4 dB more room, and new audio/swaras.py sings sarali varisai 1–3 (Mayamalavagowla) with a formant-synth child
voice (no TTS on this machine) on the Adi tala grid in s21–s23; the drone dips under the singing. Swara events
(time, frame, syllable, Hz, hand action) go to audio_build.json for lip sync (loop 37).

Acceptance checks
1. Per-shot loudness (ffmpeg ebur128 on the mixed bed): lullaby s32 ≤ s31 ≤ −20 LUFS; bare drone s20 ≤ −19 LUFS;
   finale s27 is the loudest music shot; the dawn s01 is quieter than the morning theme s03.
2. Limiter: finale_song limited by > 3 dB under 15 % of the time (was 47 %); reported per region in audio_build.json.
3. Swaras: 48 sung notes (3 varisai × 16) in s21–s23, every vowel onset within ±1 frame of its grid slot
   (measured on the animatic), and each note's median pitch within ±10 cents of its Mayamalavagowla pitch on
   Sa = 293.66 Hz (146.83 × 2), measured by eval.
4. Animatic −14 ±1 LUFS, true peak ≤ −1 dBTP; drone check still passes; music dips ≥ 4 dB under narration.
5. G1–G4 pass; swara voice is original synthesis (ASSETS.md); README + audio/README current; two runs identical.
Score ≥ last_kept − 5 (= 76); target > 81.

## Student
- audio/loudness.py: BS.1770 K-weighting (two biquads designed for any rate) + 400 ms gated loudness in numpy;
  matches ffmpeg ebur128 within 0.1 LU on the bed.
- audio/synth.py: each region is set to cues.json `lufs` by that loudness (was RMS `level_db`), optional `ramp_db`
  tilt (lullaby −16 dB over s31–s32, plus a 4 s fade); tala thom on beat 1 from `tala_thom_gain` (0.4); finale perc
  0.16; limiter room `limit_over_rms_db` 12.5 (was 10); audio_build.json reports per region the % of time limited
  by > 3 dB and the max gain reduction. The music dips `duck.sing_db` (−6) under the singing.
- audio/swaras.py: sarali varisai 1–3 in Mayamalavagowla, second speed, one Adi tala cycle per line, from the first
  downbeat in s21 (t 180.0) to t 200.0, 48 notes. Formant-synth child voice (no TTS here): harmonics of f0 shaped by
  "a"/"i" formants, hiss / nasal hum / burst before the vowel so the vowel onset is on the slot; Sa 293.66 Hz.
  Stem audio/out/swaras.wav; note events (t, frame, syllable, Hz, hand action) in audio_build.json for lip sync.
- eval/run_eval.py: per-shot LUFS balance check, finale limiting note, swara check (YIN pitch on the stem, vowel
  onsets on the animatic). Animatic rebuilt (picture unchanged). README, audio/README, ASSETS current.
- No Blender render (state/loop_render_s.json 0 s). Previews and audio excerpts in /mnt/project-files/harika-day/loop34/.

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1–G4 pass. Story 19, Character 19, Animation 17, Look 13, Sound 5.5 (+1.5), Code 9 -> **82.5**.
Acceptance: 1 pass (s32 −22.2 ≤ s31 −20.5; s20 −19.7; s27 −11.4 loudest; s01 −22.1 < s03 −15.4), 2 pass (finale
limited > 3 dB 11.6 % of the time, was 47 %), 3 pass (48 notes, pitch worst 1.9 cents, vowel onsets worst 0.60 f),
4 pass (−14.1 LUFS, −2.5 dBTP, dip median 7.3 dB; n310 weak), 5 pass.
Top penalties: end-card sting enters ~46 dB over the faded lullaby under n310 (−0.5); swara voice mechanical
(36 ms silence at every join, steady pitch, two vowels) (−0.75); voice as loud as the dance and a 10 LU step in and out,
lullaby starts louder than the finale end (−0.5). Swara notes labelled 16/16/16 by cue but fall 22/19/7 by shot.

## Decide
Gates pass, 82.5 >= 76, acceptance passes and 82.5 > last_kept 81 -> **KEEP**, new best.
Commit 08e68155f6739d2996abbcfdf94f44bf3a2d9330 (main). Next loop (35): temp narration + subtitles; cheap sound leftovers above.
