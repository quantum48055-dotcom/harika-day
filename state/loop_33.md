# Loop 33 — P5 (first sound loop): original synth score bed + tanpura drone on one beat grid

## Teacher
Read: STATE.json (loop 33, last_kept 78 @ 46fc29e, best 78, lock null), loops.csv (last rows: 77 REVERT, 77 REVERT,
78 KEEP), PENALTIES.md (after loop 32). No gate failed; the last loop kept, so full scope. Sound is 1/10 and the
animatic is silent (−9 in PENALTIES "not ranked"), the biggest single gap left. Loop 32's hint and the plan the user
approved at the loop 25 check-in both put the score + tanpura here; swaras are loop 34, narration loop 35.

Objective: audio/synth.py renders the whole 300 s music bed from the `music:` cues in shots.json (original, seeded,
Python only): tanpura drone, light percussion, short original raga-based themes per cue, on one beat grid from
motion/beat_grid.py (Adi tala, 8 beats). audio/mix.py normalises it to −14 LUFS and the animatic carries it instead
of silence. Music dips under every narration line window so loop 35's voice has room.

Acceptance checks
1. Every `music:` cue in shots.json maps to a recipe in audio/cues.json (none unmapped); synth.py renders 300.0 s
   (±0.05) stereo 48 kHz, and two runs give byte-identical output (fixed seed).
2. The tanpura shots (s01, s20–s23, s31, s32) show the drone in the spectrum: strongest low peaks at Sa and Pa of
   the chosen tonic (±2 %), measured by eval.
3. The dance tala clicks (s15–s18) land on motion/beat_grid.py beats within ±1 frame at 24 fps (beat_offset_f).
4. animatic.mp4 audio: integrated loudness −14 ±1 LUFS, true peak ≤ −1 dBTP; music is ≥ 4 dB quieter inside
   narration windows than outside (measured).
5. G1–G4 pass; ASSETS.md says the score is original Python synthesis (no samples); README current.
Score ≥ last_kept − 5 (= 73); target > 78.

## Student
- motion/beat_grid.py: one grid for the film from audio/cues.json (72 bpm = 20 frames per beat at 24 fps, Adi tala
  8 beats, hand action per beat; `beats`, `offset_frames`).
- audio/cues.json: tonic D (Sa 146.83 Hz), grid, duck, loudness targets, 4 raga scales, a recipe for each of the 14
  `music:` cues (tanpura gain, melody / counter, percussion, fades, tail, level_db).
- audio/synth.py: free-running tanpura (Pa, Sa, Sa, low Sa, jawari-like swell) faded per cue region; seeded phrases
  (A A' B A' per 8-beat cycle, ends on Sa or Pa) for veena / flute / pizz; Adi tala click, soft mridangam, ride
  shaker on the grid; same-cue shots merge into one region; per-region level balance; look-ahead limiter; music
  dips 8 dB in narration windows. 300.0 s, 48 kHz stereo, 7.4 s, byte-identical across runs.
- audio/mix.py: ebur128 measure + one linear gain to −14 LUFS (loudnorm's linear mode fell back to dynamic
  compression on this loudness range, so it is not used), true peak capped at −1.5 dBTP.
- edit/animatic.py carries the bed (AAC 96k) when audio/out/music_bed.wav exists; eval/run_eval.py `score_sound`
  (LUFS / true peak, Sa/Pa over median in tanpura shots, tala clicks vs grid, duck depth).
- No Blender render this loop (state/loop_render_s.json 0 s). Previews in /mnt/project-files/harika-day/loop33/.

## Evaluator (fresh separate subagent, artifacts + rubric only)
G1–G4 pass. Story 19, Character 19, Animation 17, Look 13, Sound 4 (+3), Code 9 -> **81**.
Acceptance: 1 pass (14 cues, byte-identical runs), 2 pass (peaks 146.5 / 109.9 Hz, within 0.2 %), 3 pass (41/41 beats,
worst 0.27 f; self-referential), 4 pass (−14.1 LUFS, −3.4 dBTP, mean dip 6.0 dB, 22/23 windows ≥ 4 dB), 5 pass.
Top penalties: region levels by RMS not LUFS (lullaby rises s31 −22.3 → s32 −16.3 LUFS; bare drone s21 −13.1 LUFS)
(−1.0); limiter squashes the finale (>3 dB on 47 % of t 224–268) (−0.5); dance cuts 4–8 frames off the tala (−0.5).

## Decide
Gates pass, 81 >= 73, acceptance passes and 81 > last_kept 78 -> **KEEP**, new best. Commit d2720db27315c6e0cb4c798e2ff7dbce404a3dbe (main).
Next loop (34): levels by LUFS (drone ~−20 LUFS, dipped under sing: windows; lullaby quietest), limiter +4 dB room,
then swaras (sarali varisai) on the grid, onsets within ±1 frame, pitch within ±10 cents of Sa.
