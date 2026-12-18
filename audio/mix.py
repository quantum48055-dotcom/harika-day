"""Mix (loop 33): normalise the music bed to cues.json target_lufs (-14): measure with ffmpeg ebur128,
apply one linear gain, capped so the true peak stays at or under cues.json true_peak_db. Narration (loop 35) and SFX (loop 36) join this mix later; the
whole mix is normalised once at the end, so the -14 target holds for the film.
Writes audio/out/music_bed.wav and adds a "mix" block (measured LUFS / true peak) to audio_build.json.
Usage: python3 audio/mix.py
Functions only."""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from audio import synth  # noqa: E402


def loudness(path):
    """Integrated LUFS and true peak (dBTP) via ffmpeg ebur128."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-map", "0:a:0", "-af",
                        "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    txt = r.stderr[r.stderr.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", txt)
    p = re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", txt)
    return (float(i.group(1)) if i else None), (float(p.group(1)) if p and p.group(1) != "-inf" else None)


def mix_bed():
    cfg = synth.load_cues()
    raw = os.path.join(synth.OUT_DIR, "music_bed_raw.wav")
    out = os.path.join(synth.OUT_DIR, "music_bed.wav")
    tgt, tp = float(cfg["target_lufs"]), float(cfg["true_peak_db"])
    # loudnorm's linear mode falls back to dynamic compression when the film's loudness range is wider than
    # its LRA cap (a quiet lullaby next to the finale is), so measure once and apply one plain gain instead.
    in_lufs, in_peak = loudness(raw)
    gain = tgt - in_lufs
    if in_peak is not None and in_peak + gain > tp:
        gain = tp - in_peak                       # never trade the true-peak ceiling for loudness
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", f"volume={gain:.3f}dB", "-ar",
                    str(cfg["sample_rate"]), "-c:a", "pcm_s16le", out], check=True)
    m = {"input_i": in_lufs, "input_tp": in_peak, "gain_db": round(gain, 2), "normalization_type": "linear gain"}
    lufs, peak = loudness(out)
    path = os.path.join(synth.LATEST, "audio_build.json")
    with open(path) as fh:
        build = json.load(fh)
    build["mix"] = {"file": "audio/out/music_bed.wav", "target_lufs": tgt, "true_peak_target_db": tp,
                    "input_lufs": m["input_i"], "input_true_peak_db": m["input_tp"], "gain_db": m["gain_db"], "lufs": lufs, "true_peak_db": peak,
                    "normalization": m.get("normalization_type")}
    with open(path, "w") as fh:
        json.dump(build, fh, indent=2)
        fh.write("\n")
    print("MIX", json.dumps(build["mix"]))
    return build["mix"]


if __name__ == "__main__":
    mix_bed()
