"""One beat grid for the whole film (loop 33). Dance poses, tala hands, swaras and the score all read it.
Tempo and tala live in audio/cues.json ("grid"). 72 bpm at 24 fps is exactly 20 frames per beat, so every beat
lands on a whole frame. Adi tala = 8 beats: laghu (clap + 3 finger counts) + drutam (clap, wave) x 2.
Functions only."""
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADI_ACTIONS = ["clap", "finger1", "finger2", "finger3", "clap", "wave", "clap", "wave"]


def grid_config():
    with open(os.path.join(ROOT, "audio", "cues.json"), encoding="utf-8") as fh:
        return json.load(fh)["grid"]


def beat_s(cfg=None):
    cfg = cfg or grid_config()
    return 60.0 / float(cfg["bpm"])


def beats(t0, t1, cfg=None):
    """Beats with t0 <= t < t1 on the global grid (beat 0 at origin_s): dicts with t, frame, index, beat_in_cycle
    (1..8) and the Adi tala hand action."""
    cfg = cfg or grid_config()
    b, o, fps = beat_s(cfg), float(cfg.get("origin_s", 0.0)), int(cfg.get("fps", 24))
    n = cfg.get("beats_per_cycle", 8)
    out = []
    for k in range(int(math.ceil((t0 - o) / b - 1e-9)), int(math.ceil((t1 - o) / b - 1e-9))):
        t = o + k * b
        out.append({"t": round(t, 6), "frame": int(round(t * fps)), "index": k, "beat_in_cycle": k % n + 1,
                    "action": ADI_ACTIONS[k % n]})
    return out


def offset_frames(t, cfg=None):
    """Signed distance in frames from time t to the nearest grid beat."""
    cfg = cfg or grid_config()
    b, o, fps = beat_s(cfg), float(cfg.get("origin_s", 0.0)), int(cfg.get("fps", 24))
    k = round((t - o) / b)
    return (t - (o + k * b)) * fps
