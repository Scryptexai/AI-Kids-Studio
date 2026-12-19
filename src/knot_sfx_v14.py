"""
V14 comedy SFX for the "Bima Anak Kos" story Shorts (`src/knot_sfx_v14.py`) + a light plucked music bed.

All synthesised with numpy (original, no licensing risk). `make(key, seed)` falls back to the V12 library
(`src/knot_sfx_v12.make`) for keys defined there (impact, cash, tick_tock, heartbeat, whoosh, pop ...).
"""
from __future__ import annotations

import numpy as np

from src.knot_sfx_v12 import make as make_v12

SR = 48000
TAU = 2 * np.pi


def _t(d):
    return np.arange(int(d * SR)) / SR


def _env(t, a, d):
    return np.minimum(1.0, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / max(d, 1e-4))


def _n(x, pk=0.5):
    m = np.max(np.abs(x)) + 1e-9
    return x / m * pk


def _lp(x, k=0.15):
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += k * (x[i] - acc)
        y[i] = acc
    return y


def growl(r):         # stomach "krucuk": low wobbling gurgle with bubbles
    t = _t(0.9)
    f = 70 + 25 * np.sin(TAU * 5.5 * t) + 30 * np.sin(TAU * 1.3 * t)
    ph = np.cumsum(f) / SR * TAU
    x = np.sin(ph) * (0.6 + 0.4 * np.sin(TAU * 9 * t)) * _env(t, 0.08, 0.5)
    for k in range(5):
        t0 = r.uniform(0.05, 0.7)
        i = int(t0 * SR)
        b = _t(0.06)
        x[i:i + len(b)] += 0.5 * np.sin(TAU * (300 + 500 * b / 0.06) * b) * _env(b, 0.002, 0.02)
    return _n(x)


def cricket(r):       # night crickets = awkward silence
    t = _t(1.1)
    car = np.sin(TAU * 4400 * t)
    chirp = (np.sin(TAU * 30 * t) > 0.2).astype(float) * ((t % 0.42) < 0.16)
    x = car * chirp * 0.6
    x += 0.4 * np.sin(TAU * 4700 * t) * (np.sin(TAU * 28 * t) > 0.3) * (((t + 0.2) % 0.5) < 0.12)
    return _n(x * _env(t, 0.05, 1.5), 0.35)


def sad_trombone(r):  # "wah wah wah waaah" (spoken-safe brass-ish synth)
    out = []
    for f0, d in ((294, 0.26), (277, 0.26), (262, 0.26), (247, 0.75)):
        t = _t(d)
        vib = 1 + (0.012 * np.sin(TAU * 6 * t) if d > 0.5 else 0)
        f = f0 * vib * (1 - 0.03 * t / d)
        ph = np.cumsum(f) / SR * TAU
        x = sum(np.sin(ph * h) / h ** 0.9 for h in range(1, 8))
        wah = 0.5 + 0.5 * np.sin(np.pi * np.minimum(1, t / d))
        out.append(x * wah * _env(t, 0.03, d * 0.9))
    return _n(np.concatenate(out), 0.5)


def vibrate(r):       # phone buzz on a hard floor
    t = _t(0.9)
    on = ((t % 0.45) < 0.32).astype(float)
    x = (np.sign(np.sin(TAU * 150 * t)) * 0.5 + np.sin(TAU * 300 * t) * 0.3) * on
    return _n(_lp(x, 0.3) * _env(t, 0.01, 2.0), 0.45)


def boing(r):         # cartoon spring (noodles puff up)
    t = _t(0.6)
    f = 180 + 240 * np.exp(-t * 6) * (1 + 0.5 * np.sin(TAU * 14 * t))
    ph = np.cumsum(f) / SR * TAU
    return _n(np.sin(ph) * _env(t, 0.005, 0.35), 0.5)


def wind(r):          # empty-street gust
    t = _t(1.0)
    x = _lp(r.standard_normal(len(t)), 0.05)
    sw = 0.4 + 0.6 * np.sin(np.pi * t / 1.0)
    return _n(x * sw, 0.4)


def bonk(r):          # mango hits head: wood block + ring
    t = _t(0.5)
    x = np.sin(TAU * 520 * t) * _env(t, 0.001, 0.05) + 0.6 * np.sin(TAU * 1180 * t) * _env(t, 0.001, 0.03)
    x += 0.25 * np.sin(TAU * 2300 * t) * _env(t, 0.01, 0.25) * (1 + np.sin(TAU * 7 * t)) / 2
    return _n(x, 0.55)


def tap(r):           # hand pats a shoulder: two soft thumps
    out = np.zeros(int(0.5 * SR))
    for t0 in (0.0, 0.16):
        t = _t(0.12)
        i = int(t0 * SR)
        out[i:i + len(t)] += (np.sin(TAU * 140 * t) + 0.4 * _lp(r.standard_normal(len(t)), 0.3)) * _env(t, 0.002, 0.03)
    return _n(out, 0.5)


def sparkle(r):       # "ting" fake-tired face
    t = _t(0.6)
    x = np.zeros_like(t)
    for k, f in enumerate((1760, 2350, 2640, 3520)):
        d = k * 0.05
        tt = np.maximum(0, t - d)
        x += np.sin(TAU * f * tt) * _env(tt, 0.002, 0.18) * (t >= d)
    return _n(x, 0.35)


def scratch(r):       # record scratch
    t = _t(0.45)
    sp = np.sin(TAU * 3.2 * t) * 1.0
    ph = np.cumsum(500 + 700 * sp) / SR * TAU
    x = _lp(r.standard_normal(len(t)), 0.25) * np.abs(np.sin(ph * 0.5)) + 0.3 * np.sin(ph)
    return _n(x * _env(t, 0.005, 0.3), 0.5)


def crunch(r):        # chips "krauk"
    t = _t(0.35)
    x = r.standard_normal(len(t)) * (r.uniform(0, 1, len(t)) > 0.75)
    x = x * _env(t, 0.003, 0.09) + 0.6 * r.standard_normal(len(t)) * _env(t, 0.002, 0.02)
    return _n(x, 0.5)


def knock(r):         # tok tok tok on a window
    out = np.zeros(int(0.9 * SR))
    for k in range(3):
        t = _t(0.12)
        i = int(k * 0.22 * SR)
        x = np.sin(TAU * 900 * t) * _env(t, 0.001, 0.02) + 0.6 * np.sin(TAU * 1700 * t) * _env(t, 0.001, 0.012)
        x += 0.5 * np.sin(TAU * 260 * t) * _env(t, 0.001, 0.04)
        out[i:i + len(t)] += x
    return _n(out, 0.55)


V14 = {"growl": growl, "cricket": cricket, "sad_trombone": sad_trombone, "vibrate": vibrate, "boing": boing,
       "wind": wind, "bonk": bonk, "tap": tap, "sparkle": sparkle, "scratch": scratch, "crunch": crunch, "knock": knock}


def make(key: str, seed: int = 0) -> np.ndarray:
    if key in V14:
        return V14[key](np.random.default_rng(seed)).astype(np.float64)
    return make_v12(key, seed)


def music_bed(dur: float, seed: int = 1, bpm: float = 104.0) -> np.ndarray:
    """Light playful bed: plucked marimba-ish I-vi-IV-V in C with a soft shaker. Stereo (2, n)."""
    n = int(dur * SR)
    out = np.zeros((2, n))
    beat = 60.0 / bpm
    chords = [(261.63, 329.63, 392.0), (220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66)]
    pattern = [0, 2, 1, 2, 0, 2, 1, 2]
    rng = np.random.default_rng(seed)

    def pluck(f, d=0.5):
        t = _t(d)
        return (np.sin(TAU * f * t) + 0.35 * np.sin(TAU * 4 * f * t) * np.exp(-t * 30)) * np.exp(-t * 7)

    step = beat / 2
    i = 0
    while i * step < dur:
        bar = int(i // 8) % 4
        ch = chords[bar]
        note = ch[pattern[i % 8]] * (2 if i % 8 in (3, 7) else 1)
        x = pluck(note) * (0.55 if i % 2 else 0.8)
        a = int(i * step * SR)
        m = min(len(x), n - a)
        pan = 0.2 * np.sin(i)
        out[0, a:a + m] += x[:m] * (1 - pan)
        out[1, a:a + m] += x[:m] * (1 + pan)
        if i % 8 == 0:               # bass on the bar
            b = pluck(ch[0] / 2, 1.2) * 0.9
            mb = min(len(b), n - a)
            out[:, a:a + mb] += b[:mb]
        sh = rng.standard_normal(int(0.05 * SR)) * np.exp(-np.arange(int(0.05 * SR)) / SR * 80) * 0.12
        ms = min(len(sh), n - a)
        out[:, a:a + ms] += sh[:ms]
        i += 1
    return out / (np.max(np.abs(out)) + 1e-9) * 0.5
