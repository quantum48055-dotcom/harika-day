# audio/
P5 (loops 33–39). Loop 33: cues.json (music cue recipes, tonic, beat grid, duck, loudness targets), synth.py (whole
300 s music bed, original numpy synthesis), mix.py (-14 LUFS by one linear gain, true peak <= -1.5 dBTP). Output in
audio/out/ (not committed). Loop 34: loudness.py (BS.1770 K-weighting + gating in
numpy; synth.py sets each cue's level as LUFS), swaras.py (sarali varisai 1–3 sung by a formant-synth child voice on
the grid in s21–s23, stem audio/out/swaras.wav). Next: tts_temp.py (35), sfx.py (36).
