"""
V15 SFX + music for the long "Bima Anak Kos" stories (`src/knot_sfx_v15.py`). numpy-synthesised (original, no
licence risk). New keys: sizzle (wok), blender, creak (door), cough, gulp, warm_ting. Everything else falls back to
`src/knot_sfx_v14.make` (-> v12). `music_bed(dur, seed, bpm)`: bpm >= 90 = the playful V14 pluck bed; bpm < 90 = a
warm, slower Fmaj7-Em7-Dm7-Cmaj7 bed (soft pad + sparse pluck) for the emotional resolution.
"""
from __future__ import annotations

import numpy as np

from src.knot_sfx_v14 import _env, _lp, _n, _t, make as make_v14, music_bed as playful_bed

SR = 48000
TAU = 2 * np.pi


def sizzle(r):          # oil / santan bubbling in a wok
    t = _t(1.4)
    x = r.standard_normal(len(t))
    x = x - _lp(x, 0.35)
    crack = np.zeros(len(t))
    for _ in range(60):
        i = r.integers(0, len(t) - 400)
        crack[i:i + 400] += r.standard_normal(400) * np.exp(-np.arange(400) / 60) * r.uniform(0.5, 1.5)
    y = (0.5 * x + crack) * np.minimum(1, t / 0.08) * np.minimum(1, (t[-1] - t) / 0.3)
    return _n(y, 0.45)


def blender(r):         # motor whirr ramping up
    t = _t(1.3)
    f = 90 + 140 * np.minimum(1, t / 0.4)
    ph = TAU * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * 0.4 + 0.3 * np.sin(2 * ph) + 0.2 * r.standard_normal(len(t))
    x = _lp(x, 0.25) * np.minimum(1, t / 0.05) * np.minimum(1, (t[-1] - t) / 0.2)
    return _n(x, 0.45)


def creak(r):           # old wooden door
    t = _t(0.9)
    f = 420 + 260 * np.sin(TAU * 1.3 * t) + 40 * r.standard_normal(len(t)).cumsum() / SR * 40
    ph = TAU * np.cumsum(f) / SR
    x = (np.sin(ph) + 0.5 * np.sin(2.01 * ph)) * (0.6 + 0.4 * np.sin(TAU * 31 * t) ** 2)
    return _n(x * np.minimum(1, t / 0.06) * np.minimum(1, (t[-1] - t) / 0.2), 0.4)


def cough(r):           # two "uhuk" bursts
    out = np.zeros(int(0.9 * SR))
    for k, d in enumerate((0.0, 0.36)):
        t = _t(0.22)
        x = r.standard_normal(len(t))
        x = _lp(x, 0.2) * _env(t, 0.004, 0.06)
        x += 0.4 * np.sin(TAU * 180 * t) * _env(t, 0.004, 0.05)
        i = int(d * SR)
        out[i:i + len(t)] += x * (1.0 if k == 0 else 0.8)
    return _n(out, 0.5)


def gulp(r):            # nervous swallow
    t = _t(0.35)
    f = 300 - 180 * t / t[-1]
    x = np.sin(TAU * np.cumsum(f) / SR) * _env(t, 0.01, 0.08)
    return _n(x, 0.45)


def warm_ting(r):       # soft bell for the heart-warming note
    t = _t(1.6)
    x = sum(a * np.sin(TAU * f * t) * np.exp(-t * d) for f, a, d in ((1046.5, 1.0, 2.5), (1568.0, 0.5, 3.5), (2093.0, 0.25, 5.0)))
    return _n(x * np.minimum(1, t / 0.005), 0.4)


def thunder(r):         # distant crack + long low roll
    t = _t(2.4)
    x = r.standard_normal(len(t))
    roll = _lp(_lp(x, 0.02), 0.03) * np.exp(-t * 1.2) * (1 + 0.6 * np.sin(TAU * 3.1 * t) ** 2)
    crack = (x - _lp(x, 0.3)) * np.exp(-t * 18)
    return _n(roll * 3.0 + 0.5 * crack, 0.6)


def rain(r):            # 1.8 s burst of heavy rain on asphalt
    t = _t(1.8)
    x = r.standard_normal(len(t))
    hiss = (x - _lp(x, 0.15)) * 0.5
    drops = np.zeros(len(t))
    for _ in range(260):
        i = r.integers(0, len(t) - 300)
        drops[i:i + 300] += r.standard_normal(300) * np.exp(-np.arange(300) / 40) * r.uniform(0.2, 1.0)
    return _n((hiss + drops) * np.minimum(1, t / 0.25) * np.minimum(1, (t[-1] - t) / 0.4), 0.4)


def splash(r):          # tyre through a puddle
    t = _t(0.7)
    x = r.standard_normal(len(t))
    x = (x - _lp(x, 0.08)) * _env(t, 0.01, 0.22)
    return _n(x, 0.5)


def scooter(r):         # matic scooter pulling away
    t = _t(1.5)
    f = 55 + 60 * np.minimum(1, t / 0.8)
    ph = TAU * np.cumsum(f) / SR
    x = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sign(np.sin(3 * ph)) + 0.15 * r.standard_normal(len(t))
    x = _lp(x, 0.2) * np.minimum(1, t / 0.1) * np.minimum(1, (t[-1] - t) / 0.4)
    return _n(x, 0.4)


V15 = {"thunder": thunder, "rain": rain, "splash": splash, "scooter": scooter, "sizzle": sizzle, "blender": blender, "creak": creak, "cough": cough, "gulp": gulp, "warm_ting": warm_ting}


def make(key: str, seed: int = 0) -> np.ndarray:
    if key in V15:
        return V15[key](np.random.default_rng(seed)).astype(np.float64)
    return make_v14(key, seed)


def warm_bed(dur: float, seed: int = 7, bpm: float = 82.0) -> np.ndarray:
    n = int(dur * SR)
    out = np.zeros((2, n))
    beat = 60.0 / bpm
    chords = [(174.61, 220.0, 261.63, 329.63), (164.81, 196.0, 246.94, 293.66),
              (146.83, 174.61, 220.0, 261.63), (130.81, 164.81, 196.0, 246.94)]
    rng = np.random.default_rng(seed)
    bar = 4 * beat
    k = 0
    while k * bar < dur:
        ch = chords[k % 4]
        t = _t(bar + 1.0)
        pad = sum(np.sin(TAU * f * t + rng.uniform(0, 6)) + 0.3 * np.sin(TAU * 2 * f * t) for f in ch)
        pad *= np.minimum(1, t / 0.8) * np.minimum(1, np.maximum(0, (bar + 1.0 - t)) / 1.0) * 0.18
        a = int(k * bar * SR)
        m = min(len(t), n - a)
        out[0, a:a + m] += pad[:m]
        out[1, a:a + m] += pad[:m] * 0.95
        for j, note in enumerate((ch[0] * 2, ch[2] * 2, ch[1] * 2, ch[3] * 2)):
            tt = _t(1.2)
            p = (np.sin(TAU * note * tt) + 0.2 * np.sin(TAU * 3 * note * tt) * np.exp(-tt * 20)) * np.exp(-tt * 3.5) * 0.5
            b = a + int(j * beat * SR)
            mm = min(len(p), n - b)
            if mm > 0:
                pan = 0.25 * (1 if j % 2 else -1)
                out[0, b:b + mm] += p[:mm] * (1 - pan)
                out[1, b:b + mm] += p[:mm] * (1 + pan)
        k += 1
    return out / (np.max(np.abs(out)) + 1e-9) * 0.5


def music_bed(dur: float, seed: int = 1, bpm: float = 104.0) -> np.ndarray:
    return playful_bed(dur, seed, bpm) if bpm >= 90 else warm_bed(dur, seed, bpm)
