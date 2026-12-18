"""Score synthesis (loop 33): the whole 300 s music bed from the music: cues in story/shots.json.

Everything is generated here in numpy from audio/cues.json (no samples, nothing copied):
  - tanpura: one free-running drone track for the whole film (Pa, Sa, Sa, low Sa plucks with a jawari-like
    harmonic swell), faded in and out per cue region by that cue's "tanpura" gain;
  - melody / counter: an original phrase per cue region, seeded from the film seed + the cue name, walking a
    Carnatic raga scale on the beat grid (motion/beat_grid.py), phrase endings resting on Sa or Pa;
  - perc: light percussion on the same grid (Adi tala click with clap / finger / wave accents, a soft
    mridangam-like pattern, a ride shaker).
Consecutive shots with the same cue are one region, so a theme never restarts at a cut. Music dips by
cues.json duck.db inside every narration window (words / fallback_wps, as the animatic places the lines),
so loop 35's voice has room. Writes audio/out/music_bed_raw.wav (16-bit stereo) and
state/previews/latest/audio_build.json. audio/mix.py then normalises to -14 LUFS.
Loop 34: each region's level is set by K-weighted gated loudness (audio/loudness.py, cues.json "lufs") instead of
RMS, with an optional level tilt ("ramp_db"); the limiter has more room and reports how long each region is
limited; audio/swaras.py adds the sung sarali varisai in s21-s23 (the music dips under it by duck.sing_db) and
writes its own stem audio/out/swaras.wav.
Usage: python3 audio/synth.py
Functions only, fixed seeds."""
import hashlib
import json
import os
import sys
import time
import wave
import zlib

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from audio import loudness, swaras  # noqa: E402
from motion import beat_grid  # noqa: E402
from story import story_io  # noqa: E402

OUT_DIR = os.path.join(ROOT, "audio", "out")
LATEST = os.path.join(ROOT, "state", "previews", "latest")


def load_cues():
    with open(os.path.join(ROOT, "audio", "cues.json"), encoding="utf-8") as fh:
        return json.load(fh)


def cue_rng(cfg, name, salt=0):
    return np.random.default_rng([int(cfg["seed"]), zlib.crc32(name.encode()), salt])


def music_cue(shot):
    return next((a[6:] for a in shot.get("audio", []) if a.startswith("music:")), None)


def regions(shots):
    """Consecutive shots with the same music cue -> one region {cue, start, end, shots}."""
    out = []
    for s in shots:
        cue = music_cue(s)
        if cue is None:
            continue
        if out and out[-1]["cue"] == cue and abs(out[-1]["end"] - s["start"]) < 1e-6:
            out[-1]["end"] = s["start"] + s["dur"]
            out[-1]["shots"].append(s["id"])
        else:
            out.append({"cue": cue, "start": float(s["start"]), "end": float(s["start"] + s["dur"]),
                        "shots": [s["id"]]})
    return out


def region_window(n_total, sr, reg, rec):
    """Sample span [lo, hi) a region writes to: its shots plus the tail and one second of ring."""
    lo = int(reg["start"] * sr)
    return lo, min(n_total, int((reg["end"] + float(rec.get("tail_s", 0.8)) + 1.0) * sr))


def env_region(n_total, sr, reg, rec):
    """Gain envelope for a region over its window: fade in, hold, optional fade out before the end, tail decay."""
    lo, hi = region_window(n_total, sr, reg, rec)
    n_total = hi - lo
    env = np.zeros(n_total)
    a, b = 0, int(reg["end"] * sr) - lo
    tail = int(max(0.05, float(rec.get("tail_s", 0.8))) * sr)
    fi = max(1, int(float(rec.get("fade_in_s", 0.3)) * sr))
    seg = np.ones(b - a)
    seg[:fi] = np.linspace(0, 1, fi) ** 2 if fi < len(seg) else seg[:fi]
    fo = int(float(rec.get("fade_out_s", 0.0)) * sr)
    if fo:
        seg[-fo:] *= np.linspace(1, 0, fo) ** 1.5
    env[a:b] = seg
    if not fo:
        t = np.arange(min(tail, n_total - b)) / sr
        env[b:b + len(t)] = np.exp(-t / (tail / sr / 4.0)) * (1 - t / (tail / sr))
    return env


# ------------------------------------------------------------------ instruments (mono, float)

def tanpura_pluck(f0, sr, rng, dur=6.5):
    t = np.arange(int(dur * sr)) / sr
    sig = np.zeros_like(t)
    det = 1.0 + rng.normal(0, 0.0004)
    for h in range(1, 25):
        swell_t = 0.25 + 0.09 * h + rng.uniform(0, 0.15)          # jawari: upper partials bloom later
        swell = 1.0 + 1.8 * np.exp(-((t - swell_t) / (0.35 + 0.03 * h)) ** 2)
        amp = (1.0 / h ** 0.85) * np.exp(-t / (5.0 / (1 + 0.06 * h)))
        ph = rng.uniform(0, 2 * np.pi)
        sig += amp * swell * (np.sin(2 * np.pi * f0 * det * h * t + ph)
                              + 0.5 * np.sin(2 * np.pi * (f0 * det * h + 0.18) * t + ph))
    att = np.minimum(1.0, t / 0.008)
    return sig * att / 6.0


def tanpura_track(cfg, n_total, sr):
    """Free-running drone for the whole film: Pa, Sa, Sa, low Sa, one pluck every 1.25 s."""
    sa = float(cfg["tonic_hz"])
    strings = [sa * 0.75, sa, sa, sa * 0.5]
    rng = cue_rng(cfg, "tanpura")
    bank = [[tanpura_pluck(f, sr, rng) for _ in range(2)] for f in strings]
    out = np.zeros((n_total, 2))
    pans = [0.35, 0.55, 0.6, 0.45]
    step = int(1.25 * sr)
    for k, a in enumerate(range(0, n_total, step)):
        s = k % 4
        w = bank[s][(k // 4) % 2] * (0.9 + 0.2 * rng.random())
        n = min(len(w), n_total - a)
        out[a:a + n, 0] += w[:n] * (1 - pans[s])
        out[a:a + n, 1] += w[:n] * pans[s]
    return out


def note_wave(inst, f0, dur, sr, rng):
    if inst == "flute":
        n = int((dur + 0.15) * sr)
        t = np.arange(n) / sr
        vib = 1 + 0.0012 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, np.maximum(0, (t - 0.18) / 0.25))
        ph = 2 * np.pi * np.cumsum(f0 * vib) / sr
        sig = np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.07 * np.sin(3 * ph)
        breath = np.convolve(rng.normal(0, 1, n), np.ones(24) / 24, mode="same") * 0.05
        env = np.minimum(1, t / 0.06) * np.clip((dur + 0.15 - t) / 0.15, 0, 1)
        return (sig + breath) * env * 0.5
    ring = 0.35 if inst == "pizz" else 1.1
    n = int((dur + ring) * sr)
    t = np.arange(n) / sr
    bend = 1 + 0.03 * np.exp(-t / 0.04) if inst == "veena" else 1.0   # small gamaka-like slide into the note
    ph = 2 * np.pi * np.cumsum(f0 * bend * np.ones(n)) / sr
    sig = np.zeros(n)
    for h in range(1, 11 if inst == "veena" else 7):
        tau = (1.4 if inst == "veena" else 0.22) / h ** 0.55
        sig += np.sin(h * ph) * np.exp(-t / tau) / h ** 1.15
    sig *= np.minimum(1, t / 0.003)
    sig *= np.clip((dur + ring - t) / 0.08, 0, 1)
    return sig * 0.45


def degree_hz(cfg, scale, idx, octave):
    n = len(scale)
    o, i = divmod(idx, n)
    return float(cfg["tonic_hz"]) * 2 ** (octave + o + scale[i] / 12.0)


def phrase(rng, n_slots, n_scale, density):
    """Random walk on scale degrees; returns slot -> degree (None = rest); the last slot rests on Sa or Pa."""
    idx, out = int(rng.integers(0, n_scale)), []
    for i in range(n_slots):
        if i > 0 and rng.random() > density:
            out.append(None)
            continue
        idx = int(np.clip(idx + rng.choice([-2, -1, -1, 1, 1, 2, 0]), -2, n_scale + 3))
        out.append(idx)
    pa = 3 if n_scale == 5 else 4
    out[-1] = int(rng.choice([0, n_scale, pa]))
    return out


def melody_events(cfg, name, reg, mel, salt):
    """Note events (t, dur, hz) on the beat grid for one region: phrases A A' B A' ... per 8-beat cycle."""
    sc = cfg["scales"][mel["scale"]]
    bs = beat_grid.beat_s(cfg["grid"]) / float(mel.get("bpm_scale", 1.0))
    slot = bs * float(mel["beats_per_note"])
    per_cycle = max(1, int(round(8 * beat_grid.beat_s(cfg["grid"]) / slot))) if slot < 8 * bs else 1
    rng = cue_rng(cfg, name, salt)
    first = beat_grid.beats(reg["start"], reg["end"], cfg["grid"])
    t0 = first[0]["t"] if first else reg["start"]
    if mel.get("fixed"):
        return [(t0 + i * slot, slot * (2.5 if i == len(mel["fixed"]) - 1 else 0.95),
                 float(cfg["tonic_hz"]) * 2 ** (mel.get("octave", 1) + st / 12.0))
                for i, st in enumerate(mel["fixed"])]
    a = phrase(rng, per_cycle, len(sc), float(mel["density"]))
    a2 = a[:-2] + phrase(rng, 2, len(sc), 1.0)
    b = phrase(rng, per_cycle, len(sc), float(mel["density"]))
    form = [a, a2, b, a2]
    ev, t, k = [], t0, 0
    while t < reg["end"] - slot * 0.5:
        ph = form[(k // per_cycle) % 4]
        d = ph[k % per_cycle]
        if d is not None:
            ev.append([t, slot * 0.95, degree_hz(cfg, sc, d, int(mel.get("octave", 1)))])
        t += slot
        k += 1
    if mel.get("cadence") and ev:
        ev[-1][2] = degree_hz(cfg, sc, len(sc), int(mel.get("octave", 1)))
        ev[-1][1] = max(ev[-1][1], reg["end"] - ev[-1][0])
    return [tuple(e) for e in ev]


def drum(kind, sr, rng, sa):
    t = np.arange(int(0.5 * sr)) / sr
    if kind == "clap":       # clave-like click with a short noise burst (hand clap accent)
        noise = rng.normal(0, 1, len(t)) * np.exp(-t / 0.012)
        noise = np.diff(noise, prepend=0)
        return 0.9 * np.sin(2 * np.pi * 2400 * t) * np.exp(-t / 0.02) + 0.5 * noise
    if kind == "finger":
        return 0.45 * np.sin(2 * np.pi * 3200 * t) * np.exp(-t / 0.012)
    if kind == "wave":       # the open-palm wave: a softer, lower wood tick so every beat is still heard
        noise = np.diff(rng.normal(0, 1, len(t)) * np.exp(-t / 0.01), prepend=0)
        return 0.25 * noise + 0.55 * np.sin(2 * np.pi * 2000 * t) * np.exp(-t / 0.016)
    if kind == "thom":       # low head: pitch falls a little
        f = 2 * sa * 0.5 * (1 + 0.25 * np.exp(-t / 0.05))
        return 0.9 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t / 0.18)
    if kind == "ta":         # right head tuned to Sa with harmonic overtones
        sig = sum(np.sin(2 * np.pi * 2 * sa * h * t) * np.exp(-t / (0.12 / h)) / h for h in (1, 2, 3, 4))
        return 0.5 * sig + 0.2 * rng.normal(0, 1, len(t)) * np.exp(-t / 0.004)
    if kind == "ki":
        return 0.3 * np.sin(2 * np.pi * 4 * sa * t) * np.exp(-t / 0.03)
    if kind == "shaker":
        noise = np.diff(rng.normal(0, 1, len(t)), n=2, prepend=[0, 0])
        return 0.18 * noise * np.minimum(1, t / 0.008) * np.exp(-t / 0.035)
    return np.zeros(len(t))


PATTERNS = {
    "soft_mridangam": [["thom"], ["ta"], [], ["ta", "+ki"], ["thom"], [], ["ta"], ["ki"]],
    "ride_shaker": [["thom", "shaker", "+shaker"], ["shaker", "+shaker"], ["shaker", "+shaker"],
                    ["shaker", "+shaker"], ["shaker", "+shaker"], ["shaker", "+shaker"],
                    ["ta", "shaker", "+shaker"], ["shaker", "+shaker"]],
}


def perc_events(cfg, reg, perc):
    """(t, kind, gain) on the grid. adi_tala_click: one click per beat, clap / finger / wave as the hand moves."""
    bs = beat_grid.beat_s(cfg["grid"])
    ev = []
    for b in beat_grid.beats(reg["start"], reg["end"], cfg["grid"]):
        if perc["pattern"] == "adi_tala_click":
            kind = {"clap": "clap", "wave": "wave"}.get(b["action"], "finger")
            ev.append((b["t"], kind, 1.0 if b["beat_in_cycle"] == 1 else 0.8))
            if b["beat_in_cycle"] == 1:
                ev.append((b["t"], "thom", float(cfg.get("tala_thom_gain", 0.6))))
        else:
            for kind in PATTERNS[perc["pattern"]][(b["beat_in_cycle"] - 1) % 8]:
                half = kind.startswith("+")
                ev.append((b["t"] + (bs / 2 if half else 0), kind.lstrip("+"), 0.7 if half else 1.0))
    return [e for e in ev if e[0] < reg["end"]]


def add_mono(buf, t, wav, sr, gain, pan, t0=0.0):
    a = int(round((t - t0) * sr))
    n = min(len(wav), len(buf) - a)
    if n <= 0 or a < 0:
        return
    buf[a:a + n, 0] += wav[:n] * gain * (1 - pan)
    buf[a:a + n, 1] += wav[:n] * gain * pan


def region_layer(cfg, reg, rec, n_total, sr):
    """Melody, counter-melody and percussion for one region (before the region envelope)."""
    lo, hi = region_window(n_total, sr, reg, rec)
    buf = np.zeros((hi - lo, 2))
    t0 = lo / sr
    rng = cue_rng(cfg, reg["cue"], 99)
    for salt, key, pan in ((1, "melody", 0.45), (2, "counter", 0.62)):
        mel = rec.get(key)
        if not mel:
            continue
        for t, d, hz in melody_events(cfg, reg["cue"], reg, mel, salt):
            add_mono(buf, t, note_wave(mel["inst"], hz, d, sr, rng), sr, float(mel["gain"]), pan, t0)
    clicks = []
    if rec.get("perc"):
        bank = {}
        for t, kind, g in perc_events(cfg, reg, rec["perc"]):
            if kind not in bank:
                bank[kind] = drum(kind, sr, rng, float(cfg["tonic_hz"]))
            add_mono(buf, t, bank[kind], sr, float(rec["perc"]["gain"]) * g, 0.5, t0)
            if rec["perc"]["pattern"] == "adi_tala_click" and kind != "thom":
                clicks.append(round(t, 4))
    return buf, clicks


def narration_windows(cfg):
    doc = story_io.load("narration.json")
    wps = float(doc.get("fallback_wps", 2.0))
    pad = float(cfg["duck"]["pad_s"])
    return [(float(ln["start"]) - pad,
             float(ln["start"]) + min(float(ln["max_dur"]), len(ln["text"].split()) / wps) + pad, ln["line_id"])
            for ln in doc["lines"]]


def duck_env(cfg, n_total, sr, windows=None, db=None):
    """Gain curve that dips by db (default duck.db) inside each (start, end, ...) window, with duck.ramp_s ramps."""
    env = np.ones(n_total)
    g = 10 ** (float(cfg["duck"]["db"] if db is None else db) / 20)
    ramp = int(float(cfg["duck"]["ramp_s"]) * sr)
    for a, b, *_ in (narration_windows(cfg) if windows is None else windows):
        ia, ib = max(0, int(a * sr)), min(n_total, int(b * sr))
        seg = np.full(ib - ia, g)
        env[ia:ib] = np.minimum(env[ia:ib], seg)
        for lo, hi, up in ((ia - ramp, ia, False), (ib, ib + ramp, True)):
            lo2, hi2 = max(0, lo), min(n_total, hi)
            if hi2 <= lo2:
                continue
            r = np.linspace(g, 1, hi - lo)[lo2 - lo:hi2 - lo] if up else np.linspace(1, g, hi - lo)[lo2 - lo:hi2 - lo]
            env[lo2:hi2] = np.minimum(env[lo2:hi2], r)
    return env


def limit(x, sr, over_db):
    """Look-ahead peak limiter: threshold = gated RMS of the music + over_db, so after loudness normalisation
    the true peak stays under the target and loudnorm can stay linear (no pumping). Gain reduction is a max
    over a 3 ms look-ahead + 60 ms hold window, then smoothed over 3 ms. Returns (signal, max gain reduction dB)."""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    mono = np.abs(x).max(axis=1)
    blk = int(0.4 * sr)
    n = len(mono) // blk
    rms = np.sqrt(np.mean((x[: n * blk] ** 2).reshape(n, blk, 2), axis=(1, 2)))
    gated = rms[rms > 10 ** (-50 / 20)]
    thr = float(np.sqrt(np.mean(gated ** 2))) * 10 ** (over_db / 20) if len(gated) else 1.0
    look = int(0.003 * sr)
    want = 1.0 - np.minimum(1.0, thr / np.maximum(mono, 1e-12))      # needed reduction per sample
    held = maximum_filter1d(want, size=2 * look + int(0.06 * sr), origin=-int(0.03 * sr))
    g = 1.0 - uniform_filter1d(maximum_filter1d(held, size=2 * look + 1), size=look)
    return x * g[:, None], round(float(20 * np.log10(max(g.min(), 1e-6))), 2), g


def write_wav(path, stereo, sr):
    pcm = (np.clip(stereo, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def synth_score():
    t_start = time.time()
    cfg = load_cues()
    sr = int(cfg["sample_rate"])
    shots = story_io.shots()
    total = sum(s["dur"] for s in shots)
    n_total = int(round(total * sr))
    regs = regions(shots)
    missing = sorted({r["cue"] for r in regs if r["cue"] not in cfg["cues"]})
    if missing:
        raise SystemExit(f"unmapped music cues: {missing}")
    drone = tanpura_track(cfg, n_total, sr)
    mix = np.zeros((n_total, 2))
    clicks, report = [], []
    for reg in regs:
        rec = cfg["cues"][reg["cue"]]
        lo, hi = region_window(n_total, sr, reg, rec)
        env = env_region(n_total, sr, reg, rec)
        layer, c = region_layer(cfg, reg, rec, n_total, sr)
        part = (drone[lo:hi] * float(rec.get("tanpura", 0.0)) + layer) * env[:, None]
        # level tilt over the region (e.g. the lullaby softens as she falls asleep), then balance: each cue sits
        # at its own perceived loudness (cues.json lufs, K-weighted + gated over the region's shots)
        nb = int(reg["end"] * sr) - lo
        if rec.get("ramp_db"):
            tilt = np.ones(hi - lo)
            tilt[:nb] = 10 ** (np.linspace(0, float(rec["ramp_db"]), nb) / 20)
            tilt[nb:] = tilt[nb - 1]
            part *= tilt[:, None]
        measured = loudness.lufs(part[:nb], sr)
        target = float(rec.get("lufs", cfg.get("lufs", -21.0)))
        part *= 10 ** ((target - measured) / 20)
        mix[lo:hi] += part
        clicks += c
        report.append({"cue": reg["cue"], "start": reg["start"], "end": reg["end"], "shots": reg["shots"],
                       "lufs": target, "gain_db": round(target - measured, 2), "ramp_db": rec.get("ramp_db", 0.0),
                       "layers": [k for k in ("tanpura", "melody", "counter", "perc") if rec.get(k)]})
    mix *= duck_env(cfg, n_total, sr)[:, None]
    voice, sung = swaras.sing_track(cfg, shots, n_total, sr)
    spans = swaras.sing_windows(sung)
    if sung:
        mix *= duck_env(cfg, n_total, sr, spans, float(cfg["duck"].get("sing_db", -6.0)))[:, None]
        a, b = int(spans[0][0] * sr), int(spans[-1][1] * sr)
        voice *= 10 ** ((float(cfg["swaras"]["lufs"]) - loudness.lufs(voice[a:b], sr)) / 20)
        mix += voice[:, None] * np.array([0.5, 0.5]) * np.sqrt(2)      # centre, same loudness in both channels
    mix, limit_gr_db, gr = limit(mix, sr, float(cfg.get("limit_over_rms_db", 10.0)))
    for r in report:                                    # how long each region is held down by > 3 dB
        a, b = int(r["start"] * sr), int(r["end"] * sr)
        r["limited_over_3db_pct"] = round(100 * float(np.mean(gr[a:b] < 10 ** (-3 / 20))), 1)
        r["limiter_max_gr_db"] = round(float(20 * np.log10(max(gr[a:b].min(), 1e-6))), 2)
    peak = float(np.max(np.abs(mix))) or 1.0
    scale = 0.5 / peak
    mix *= scale                                        # headroom; mix.py sets the loudness
    os.makedirs(OUT_DIR, exist_ok=True)
    raw = os.path.join(OUT_DIR, "music_bed_raw.wav")
    write_wav(raw, mix, sr)
    if sung:                                            # the voice alone, same scale as in the bed (for checks)
        write_wav(os.path.join(OUT_DIR, "swaras.wav"), np.repeat((voice * scale * np.sqrt(2) * 0.5)[:, None], 2, 1), sr)
    with open(raw, "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()
    build = {"file": "audio/out/music_bed_raw.wav", "duration_s": round(n_total / sr, 3), "sample_rate": sr,
             "channels": 2, "sha256": sha, "seed": cfg["seed"], "tonic_hz": cfg["tonic_hz"],
             "grid": cfg["grid"], "regions": report,
             "music_shots": sorted({s for r in report for s in r["shots"]}),
             "no_music_shots": [s["id"] for s in shots if music_cue(s) is None],
             "tala_clicks_s": clicks,
             "swaras": {"file": "audio/out/swaras.wav" if sung else None, "raga": cfg.get("swaras", {}).get("raga"),
                        "sa_hz": round(float(cfg["tonic_hz"]) * float(cfg.get("swaras", {}).get("sa_octave_mult", 2)), 3),
                        "notes": sung, "sing_windows": [[round(a, 3), round(b, 3)] for a, b in spans]},
             "duck_windows": [[round(a, 3), round(b, 3), lid] for a, b, lid in narration_windows(cfg)],
             "limiter_max_gr_db": limit_gr_db, "synth_s": round(time.time() - t_start, 1)}
    os.makedirs(LATEST, exist_ok=True)
    with open(os.path.join(LATEST, "audio_build.json"), "w") as fh:
        json.dump(build, fh, indent=2)
        fh.write("\n")
    print("SYNTH", json.dumps({k: build[k] for k in ("duration_s", "sha256", "synth_s")}),
          f"regions {len(report)}, clicks {len(clicks)}")
    return build


if __name__ == "__main__":
    synth_score()
