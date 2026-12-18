"""Loudness (loop 34): ITU-R BS.1770 K-weighting and gated loudness in numpy, so synth.py can set each cue
region's level as perceived loudness (LUFS) instead of plain RMS (which the tanpura's bass dominates).
Matches ffmpeg ebur128 within ~0.2 LU on the bed. Functions only."""
import numpy as np
from scipy.signal import lfilter


def k_filter_coeffs(sr):
    """Two biquads (high shelf +4 dB at 1.5 kHz, high-pass 38 Hz), designed for any sample rate."""
    a_g, w0 = 10 ** (4.0 / 40), 2 * np.pi * 1500.0 / sr
    al = np.sin(w0) / (2 / np.sqrt(2))
    cw, sa = np.cos(w0), np.sqrt(a_g)
    b1 = [a_g * ((a_g + 1) + (a_g - 1) * cw + 2 * sa * al), -2 * a_g * ((a_g - 1) + (a_g + 1) * cw),
          a_g * ((a_g + 1) + (a_g - 1) * cw - 2 * sa * al)]
    a1 = [(a_g + 1) - (a_g - 1) * cw + 2 * sa * al, 2 * ((a_g - 1) - (a_g + 1) * cw),
          (a_g + 1) - (a_g - 1) * cw - 2 * sa * al]
    w0 = 2 * np.pi * 38.0 / sr
    al, cw = np.sin(w0) / (2 * 0.5), np.cos(w0)
    b2 = [(1 + cw) / 2, -(1 + cw), (1 + cw) / 2]
    a2 = [1 + al, -2 * cw, 1 - al]
    return (np.array(b1) / a1[0], np.array(a1) / a1[0]), (np.array(b2) / a2[0], np.array(a2) / a2[0])


def k_weight(x, sr):
    (b1, a1), (b2, a2) = k_filter_coeffs(sr)
    x = np.atleast_2d(np.asarray(x, dtype=float).T).T if np.ndim(x) == 1 else np.asarray(x, dtype=float)
    return lfilter(b2, a2, lfilter(b1, a1, x, axis=0), axis=0)


def lufs(x, sr, gated=True):
    """Integrated loudness of x (n,) or (n, ch). Gated per BS.1770 (400 ms blocks, 75 % overlap, -70 LUFS
    absolute and -10 LU relative gates); regions shorter than one block fall back to ungated."""
    z = k_weight(x, sr)
    if z.ndim == 1:
        z = z[:, None]
    blk, hop = int(0.4 * sr), int(0.1 * sr)
    if not gated or len(z) < blk:
        ms = float(np.mean(np.sum(z ** 2, axis=1)))
        return -0.691 + 10 * np.log10(ms + 1e-20)
    p = np.sum(z ** 2, axis=1)
    c = np.concatenate([[0.0], np.cumsum(p)])
    starts = np.arange(0, len(p) - blk + 1, hop)
    ms = (c[starts + blk] - c[starts]) / blk
    lk = -0.691 + 10 * np.log10(ms + 1e-20)
    ms = ms[lk > -70]
    if not len(ms):
        return -70.0
    rel = -0.691 + 10 * np.log10(np.mean(ms)) - 10
    keep = ms[-0.691 + 10 * np.log10(ms) > rel]
    return float(-0.691 + 10 * np.log10(np.mean(keep)))
