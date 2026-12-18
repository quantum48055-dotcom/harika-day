"""Swaras (loop 34): Harika sings sarali varisai on the Adi tala grid in the practice shots (s21-s23).

There is no TTS engine on the loop machines, so this is the spec's fallback: a formant-synth child voice made
in numpy (no samples). Each swara is one syllable (sa ri ga ma pa da ni) sung at its Mayamalavagowla pitch on
Sa = tonic x sa_octave_mult (146.83 Hz x 2 = 293.66 Hz). The voice is additive: harmonics of f0 shaped by a
source tilt and a vowel formant envelope ("a" or "i"), with consonant noise / nasal murmur before the vowel so the
vowel onset itself lands on the grid slot. A Telugu or real recorded voice can replace the stem later: the swara
events (time, frame, syllable, Hz, tala hand action) are written to audio_build.json for lip sync (loop 37).

Placement (cues.json "swaras"): the first part starts on the first Adi tala downbeat at or after its shot's
start; each next part follows straight on (one continuous practice across the cuts), speed = swaras per beat.
Functions only, fixed seeds."""
import numpy as np

from motion import beat_grid

SYLLABLE = {"s": "sa", "r": "ri", "g": "ga", "m": "ma", "p": "pa", "d": "da", "n": "ni"}
# child vowel formants (Hz) and bandwidths, about 1.2x an adult female
VOWEL = {"a": ([1000, 1500, 3200, 4300], [90, 110, 170, 250]),
         "i": ([400, 2800, 3600, 4500], [60, 120, 180, 250])}


def swara_degree(raga, ch):
    """'s'..'n' -> semitones above Sa; capital 'S' = upper Sa."""
    if ch == "S":
        return 12
    return raga["semitones"]["srgmpdn".index(ch)]


def events(cfg, shots):
    """Sung note events: dicts with t (vowel onset), dur, swara, syllable, hz, frame, beat, action, cue."""
    sw = cfg.get("swaras")
    if not sw:
        return []
    grid = cfg["grid"]
    bs = beat_grid.beat_s(grid)
    raga = cfg["ragas"][sw["raga"]]
    sa = float(cfg["tonic_hz"]) * float(sw.get("sa_octave_mult", 2.0))
    by_cue = {a[5:]: s for s in shots for a in s.get("audio", []) if a.startswith("sing:")}
    out, t_next = [], None
    for part in sw["parts"]:
        shot = by_cue.get(part["cue"])
        if shot is None:
            continue
        if t_next is None:
            downs = [b for b in beat_grid.beats(shot["start"], shot["start"] + shot["dur"], grid)
                     if b["beat_in_cycle"] == 1]
            if not downs:
                continue
            t_next = downs[0]["t"]
        step = bs / float(part.get("speed", sw.get("speed", 2)))
        for i, ch in enumerate(part["swaras"].split()):
            t = t_next + i * step
            b = beat_grid.beats(t - 1e-6, t + step - 1e-6, grid)
            hz = sa * 2 ** (swara_degree(raga, ch) / 12.0)
            out.append({"t": round(t, 6), "dur": round(step, 6), "swara": ch, "syllable": SYLLABLE[ch.lower()],
                        "hz": round(hz, 3), "frame": int(round(t * int(grid.get("fps", 24)))),
                        "on_beat": bool(b and abs(b[0]["t"] - t) < 1e-4), "action": b[0]["action"] if b else None,
                        "cue": part["cue"], "shot": shot["id"]})
        t_next = t_next + len(part["swaras"].split()) * step
    return out


def formant_gain(freqs, vowel):
    """Magnitude of a vowel's resonances at freqs (sum of 2-pole resonance curves)."""
    fs, bws = VOWEL[vowel]
    g = np.zeros_like(freqs, dtype=float)
    for k, (f, bw) in enumerate(zip(fs, bws)):
        g += (0.9 ** k) / np.sqrt(1 + ((freqs - f) / (bw / 2)) ** 2)
    return g


def voiced(f0_curve, sr, vowel_curve, amp):
    """Additive voiced sound: harmonics up to 7.5 kHz, -9 dB/oct source tilt, formant envelope blended between
    vowels by vowel_curve (0 = 'a', 1 = 'i'), amplitude envelope amp."""
    ph = 2 * np.pi * np.cumsum(f0_curve) / sr
    n_h = int(7500 / max(1.0, float(f0_curve.min())))
    sig = np.zeros(len(f0_curve))
    f_mid = float(np.median(f0_curve))
    for h in range(1, n_h + 1):
        fh = np.array([h * f_mid])
        g = (1 - vowel_curve) * formant_gain(fh, "a")[0] + vowel_curve * formant_gain(fh, "i")[0]
        sig += np.sin(h * ph) * g * h ** -1.5
    return sig * amp


def noise_band(n, sr, rng, lo, hi):
    from scipy.signal import butter, sosfilt
    sos = butter(4, [lo, min(hi, sr / 2 - 100)], "bandpass", fs=sr, output="sos")
    return sosfilt(sos, rng.normal(0, 1, n))


def sing_note(ev, prev_hz, sr, rng, accent):
    """One syllable. Returns (signal, offset_samples) where offset is how far the signal starts before the vowel
    onset (consonant lead)."""
    syl = ev["syllable"]
    cons, vowel = syl[0], syl[1]
    dur = float(ev["dur"])
    n = int(dur * sr)
    t = np.arange(n) / sr
    hz = float(ev["hz"])
    glide = prev_hz * (hz / prev_hz) ** np.minimum(1.0, t / 0.03) if prev_hz else np.full(n, hz)
    vib = 1 + 0.0035 * np.sin(2 * np.pi * 5.5 * t) * np.clip((t - 0.15) / 0.1, 0, 1)   # about +-6 cents
    f0 = glide * vib
    vc = np.full(n, 1.0 if vowel == "i" else 0.0)
    if cons == "r":                                       # tap: a darker, softer first 25 ms
        vc[: int(0.025 * sr)] = 0.6
    amp = np.minimum(1, t / (0.012 if cons in "gdp" else 0.025)) * np.clip((dur - 0.03 - t) / 0.07, 0, 1)
    amp *= (1.0 + 0.12 * accent) * (0.85 if cons == "r" else 1.0)
    sig = voiced(f0, sr, vc, amp)
    sig += 0.012 * noise_band(n, sr, rng, 1500, 6000) * amp           # a little breath
    lead = 0
    if cons == "s":
        lead = int(0.065 * sr)
        hiss = noise_band(lead, sr, rng, 4500, 9500) * np.hanning(2 * lead)[:lead] ** 0.5 * 0.05
        sig = np.concatenate([hiss, sig])
    elif cons in "mn":
        lead = int(0.03 * sr)
        tm = np.arange(lead) / sr
        hum = sum(np.sin(2 * np.pi * h * hz * tm) / h ** 2 for h in (1, 2, 3)) * 0.18
        hum *= np.minimum(1, tm / 0.01)
        sig = np.concatenate([hum, sig])
    elif cons in "gdp":                                   # closure, then a short burst right at the onset
        burst_band = {"g": (1500, 3000), "d": (3000, 6000), "p": (300, 1500)}[cons]
        b = int(0.008 * sr)
        sig[:b] += noise_band(b, sr, rng, *burst_band) * np.hanning(b) * 0.25
    return sig, lead


def sing_track(cfg, shots, n_total, sr):
    """Mono voice stem for the whole film (zeros outside the practice) and its events."""
    evs = events(cfg, shots)
    out = np.zeros(n_total)
    rng = np.random.default_rng([int(cfg["seed"]), 34])
    prev = None
    for k, ev in enumerate(evs):
        accent = 1.0 if ev["action"] == "clap" and ev["on_beat"] else 0.0
        sig, lead = sing_note(ev, prev, sr, rng, accent)
        a = int(round(ev["t"] * sr)) - lead
        m = min(len(sig), n_total - a)
        if m > 0:
            out[a:a + m] += sig[:m]
        nxt = evs[k + 1] if k + 1 < len(evs) else None
        prev = ev["hz"] if nxt and abs(nxt["t"] - ev["t"] - ev["dur"]) < 1e-4 else None
    return out, evs


def sing_windows(evs, pad=0.15):
    """Merged [start, end] spans where she sings (for ducking the drone under the voice)."""
    spans = []
    for ev in evs:
        a, b = ev["t"] - pad, ev["t"] + ev["dur"] + pad
        if spans and a <= spans[-1][1] + 0.3:
            spans[-1][1] = b
        else:
            spans.append([a, b])
    return spans
