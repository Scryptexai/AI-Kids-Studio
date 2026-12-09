"""
Knot Theory V12 — designed one-shot SFX for "jeda bernapas" pockets (`src/knot_sfx_v12.py`).

V11 review: "narator terus bicara tanpa henti". V11 VO was 88-91 % speech with no pause >= 0.3 s, and the
only SFX were 0.36 s ticks buried UNDER the voice. V12 opens 0.5-0.9 s pockets in the VO and fills them with
an SFX that is *about the picture* (truck air-brake, bass thump, ground crack, tsunami rush ...).

All sounds are synthesised here (numpy/scipy via the skill's dsp helpers) — original, no licensing risk.
`make(key, seed) -> mono float64 @ 48 kHz`. `SFX_KEYS` lists everything with a one-line description.
"""

from __future__ import annotations

import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/cartoon-3d-short/templates/audio"))
import dsp  # type: ignore  # noqa: E402

SR = dsp.SR
TAU = 2 * np.pi


def _t(dur: float) -> np.ndarray:
    return np.arange(int(dur * SR)) / SR


def _env(t: np.ndarray, att: float, dec: float) -> np.ndarray:
    a = np.clip(t / max(att, 1e-4), 0, 1)
    return a * np.exp(-np.maximum(t - att, 0) / dec)


def _noise(n: int, r: np.random.Generator) -> np.ndarray:
    return r.standard_normal(n)


def _sweep(t: np.ndarray, f0: float, f1: float, curve: float = 1.0) -> np.ndarray:
    u = (t / t[-1]) ** curve if len(t) > 1 else t
    f = f0 + (f1 - f0) * u
    return np.sin(TAU * np.cumsum(f) / SR)


def _norm(x: np.ndarray, peak: float = 0.5) -> np.ndarray:
    m = np.max(np.abs(x)) + 1e-9
    return x / m * peak


# ----------------------------------------------------------------------------- generic punctuation
def impact(r):          # deep hit for the hook / big reveal
    t = _t(0.9)
    body = np.sin(TAU * (48 + 70 * np.exp(-t * 9)) * t) * _env(t, 0.003, 0.28)
    crack = dsp.bp(_noise(len(t), r), 900, 5000) * _env(t, 0.001, 0.035)
    tail = dsp.lp(_noise(len(t), r), 400) * _env(t, 0.01, 0.35) * 0.35
    return _norm(body + 0.6 * crack + tail, 0.85)


def soft_boom(r):       # respectful low swell for deaths / disasters (no 'gimmick' crack)
    t = _t(1.1)
    x = np.sin(TAU * 42 * t) * _env(t, 0.12, 0.45) + 0.3 * np.sin(TAU * 63 * t) * _env(t, 0.15, 0.4)
    return _norm(dsp.lp(x, 200), 0.6)


def whoosh(r):
    t = _t(0.55)
    env = np.exp(-((t - 0.22) / 0.11) ** 2)
    x = dsp.bp(_noise(len(t), r), 300, 3500) * env
    return _norm(x, 0.45)


def riser(r):           # tension build into the twist
    t = _t(0.85)
    u = t / t[-1]
    x = dsp.bp(_noise(len(t), r), 600, 6000) * u ** 2 * 0.6 + _sweep(t, 180, 900, 2.0) * u ** 2.5 * 0.35
    x[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))
    return _norm(x, 0.55)


def ding(r):            # fact / number lands
    t = _t(0.9)
    x = sum(a * np.sin(TAU * f * t) * np.exp(-t * d) for f, a, d in ((1318.5, 1.0, 4.0), (1975.5, 0.5, 6.0), (2637, 0.25, 9.0)))
    return _norm(x, 0.42)


def pop(r):             # UI pop for poll cards
    t = _t(0.18)
    x = np.sin(TAU * (500 + 700 * np.exp(-t * 40)) * t) * _env(t, 0.001, 0.04)
    return _norm(x, 0.45)


def tick_tock(r):       # clock: safe-time / deadline
    out = np.zeros(int(0.8 * SR))
    for k in range(4):
        t = _t(0.05)
        f = 3200 if k % 2 == 0 else 2400
        c = np.sin(TAU * f * t) * np.exp(-t * 120) + dsp.bp(_noise(len(t), r), 2000, 6000) * np.exp(-t * 200) * 0.4
        i = int(k * 0.2 * SR)
        out[i:i + len(c)] += c
    return _norm(out, 0.45)


def stamp(r):           # document stamp / gavel
    t = _t(0.35)
    x = np.sin(TAU * 150 * t) * _env(t, 0.001, 0.05) + dsp.bp(_noise(len(t), r), 300, 2500) * _env(t, 0.001, 0.02)
    return _norm(x, 0.6)


# ----------------------------------------------------------------------------- road / ODOL
def air_brake(r):       # truck "pssshh"
    t = _t(0.9)
    env = _env(t, 0.01, 0.35) * (1 + 0.15 * np.sin(TAU * 23 * t))
    x = dsp.hp(_noise(len(t), r), 2500) * env
    return _norm(x, 0.45)


def truck_horn(r):      # two-tone air horn
    t = _t(0.75)
    env = np.clip(t / 0.03, 0, 1) * np.clip((0.75 - t) / 0.08, 0, 1)
    x = sum(np.sign(np.sin(TAU * f * t)) * 0.5 + np.sin(TAU * f * t) for f in (311.1, 370.0))
    return _norm(dsp.lp(x * env, 2500), 0.5)


def asphalt_crack(r):   # road surface cracking under load
    out = np.zeros(int(0.7 * SR))
    for k in range(7):
        t = _t(0.06)
        c = dsp.bp(_noise(len(t), r), 1500 + 400 * k, 7000) * np.exp(-t * 90)
        i = int((0.02 + 0.08 * k + 0.02 * r.random()) * SR)
        out[i:i + len(c)] += c * (1 - k * 0.08)
    t = _t(0.7)
    out += np.sin(TAU * 70 * t) * _env(t, 0.002, 0.15) * 0.5
    return _norm(out, 0.6)


def cash(r):            # coins + register 'ka-ching' (money/cost)
    out = np.zeros(int(0.9 * SR))
    for k in range(6):
        t = _t(0.25)
        f = 2600 + 900 * r.random()
        c = (np.sin(TAU * f * t) + 0.5 * np.sin(TAU * f * 2.76 * t)) * np.exp(-t * 25)
        i = int((0.03 * k + 0.01 * r.random()) * SR)
        out[i:i + len(c)] += c * 0.6
    t = _t(0.6)
    bell = (np.sin(TAU * 1760 * t) + 0.6 * np.sin(TAU * 2217 * t)) * np.exp(-t * 5)
    i = int(0.25 * SR)
    out[i:i + len(bell)] += bell[: len(out) - i]
    return _norm(out, 0.45)


def shutter(r):         # enforcement camera flash
    t = _t(0.3)
    x = dsp.bp(_noise(len(t), r), 2000, 8000) * (np.exp(-t * 80) + 0.6 * np.exp(-np.maximum(t - 0.07, 0) * 90) * (t > 0.07))
    x += np.sin(TAU * 4000 * t) * np.exp(-t * 15) * 0.15
    return _norm(x, 0.5)


# ----------------------------------------------------------------------------- sound horeg
def bass_drop(r):       # three sub thumps + rattle (genteng)
    out = np.zeros(int(0.95 * SR))
    for k in range(3):
        t = _t(0.3)
        thump = np.sin(TAU * (45 + 60 * np.exp(-t * 25)) * t) * _env(t, 0.002, 0.12)
        i = int(k * 0.27 * SR)
        out[i:i + len(thump)] += thump
    t = _t(0.95)
    rattle = dsp.bp(_noise(len(t), r), 1800, 5000) * (0.5 + 0.5 * np.sign(np.sin(TAU * 3.7 * t))) * 0.12
    return _norm(out + rattle, 0.85)


def tile_rattle(r):     # roof tiles chattering
    out = np.zeros(int(0.8 * SR))
    for k in range(26):
        t = _t(0.03)
        c = dsp.bp(_noise(len(t), r), 900, 4500) * np.exp(-t * 160)
        i = int(r.random() * (len(out) - len(c)))
        out[i:i + len(c)] += c * (0.6 + 0.4 * r.random())
    return _norm(out, 0.5)


def crowd(r):           # festival crowd murmur swell
    t = _t(0.9)
    x = np.zeros(len(t))
    for k in range(10):
        f0 = 140 + 120 * r.random()
        am = 0.5 + 0.5 * np.sin(TAU * (3 + 3 * r.random()) * t + r.random() * 6)
        x += dsp.bp(_noise(len(t), r), f0 * 2, f0 * 9) * am
    x *= np.sin(np.pi * t / t[-1]) ** 0.8
    return _norm(x, 0.4)


# ----------------------------------------------------------------------------- nuclear / disaster
def rumble(r):          # earthquake
    t = _t(1.0)
    x = dsp.lp(_noise(len(t), r), 90) * 4 * (0.6 + 0.4 * np.sin(TAU * 7 * t)) * np.sin(np.pi * t)
    x += dsp.bp(_noise(len(t), r), 200, 900) * 0.15 * np.sin(np.pi * t)
    return _norm(x, 0.8)


def water_rush(r):      # tsunami / flood
    t = _t(1.0)
    swell = np.clip(t / 0.35, 0, 1) ** 2 * np.exp(-np.maximum(t - 0.55, 0) * 3)
    x = dsp.lp(_noise(len(t), r), 1600) * swell + dsp.lp(_noise(len(t), r), 160) * swell * 1.5
    return _norm(x, 0.7)


def power_down(r):      # generator dies: falling hum + clunk
    t = _t(1.0)
    f = 120 * np.exp(-t * 2.2) + 20
    hum = np.sin(TAU * np.cumsum(f) / SR) * np.exp(-t * 1.8)
    hum += 0.4 * np.sign(np.sin(TAU * np.cumsum(f * 2) / SR)) * np.exp(-t * 2.5) * 0.3
    clunk = np.sin(TAU * 90 * t) * _env(t, 0.001, 0.05)
    return _norm(dsp.lp(hum, 1200) + clunk, 0.6)


def alarm(r):           # reactor/site alarm beeps
    out = np.zeros(int(0.9 * SR))
    for k in range(3):
        t = _t(0.18)
        b = np.sign(np.sin(TAU * 880 * t)) * 0.5 * np.clip((0.18 - t) / 0.02, 0, 1)
        i = int(k * 0.28 * SR)
        out[i:i + len(b)] += dsp.lp(b, 3000)
    return _norm(out, 0.4)


def geiger(r):          # radiation counter clicks
    out = np.zeros(int(0.8 * SR))
    times = np.cumsum(r.exponential(0.035, 40))
    for tt in times[times < 0.78]:
        i = int(tt * SR)
        c = dsp.bp(_noise(200, r), 2000, 9000) * np.exp(-np.arange(200) / 20)
        out[i:i + 200] += c[: len(out) - i]
    return _norm(out, 0.5)


def cool_water(r):      # calm flowing coolant (passive cooling = good news)
    t = _t(0.9)
    x = dsp.bp(_noise(len(t), r), 400, 2500) * (0.6 + 0.4 * np.sin(TAU * 1.5 * t)) * np.sin(np.pi * t / t[-1])
    return _norm(x, 0.35)


SFX_KEYS = {
    "impact": (impact, "hantaman berat (hook / reveal besar)"),
    "soft_boom": (soft_boom, "dentum rendah lembut (korban jiwa, bencana — hormat)"),
    "whoosh": (whoosh, "desir transisi"),
    "riser": (riser, "tegangan naik sebelum twist"),
    "ding": (ding, "angka / fakta mendarat"),
    "pop": (pop, "pop kartu polling"),
    "tick_tock": (tick_tock, "detak jam (batas waktu)"),
    "stamp": (stamp, "stempel / palu (dokumen, aturan)"),
    "air_brake": (air_brake, "rem angin truk"),
    "truck_horn": (truck_horn, "klakson truk"),
    "asphalt_crack": (asphalt_crack, "aspal retak"),
    "cash": (cash, "koin + mesin kasir (biaya)"),
    "shutter": (shutter, "jepret kamera tilang"),
    "bass_drop": (bass_drop, "dentum bass horeg"),
    "tile_rattle": (tile_rattle, "genteng bergetar"),
    "crowd": (crowd, "riuh warga"),
    "rumble": (rumble, "gempa"),
    "water_rush": (water_rush, "gelombang tsunami"),
    "power_down": (power_down, "generator mati"),
    "alarm": (alarm, "alarm"),
    "geiger": (geiger, "detektor radiasi"),
    "cool_water": (cool_water, "aliran pendingin tenang"),
}


# ----------------------------------------------------------------------------- V13 Sains & Survival (lidi)
def rumble_strip(r):    # tyres over the rumble strip: fast low brrrt that wakes the driver
    t = _t(0.75)
    car = np.sign(np.sin(TAU * 34 * t)) * 0.5 + np.sin(TAU * 68 * t) * 0.5
    x = dsp.lp(car + 0.3 * _noise(len(t), r), 900) * _env(t, 0.02, 0.5)
    return _norm(x, 0.6)


def heartbeat(r):       # two dull thumps (lub-dub)
    t = _t(0.55)
    out = np.zeros_like(t)
    for st, a in ((0.0, 1.0), (0.2, 0.7)):
        tt = np.clip(t - st, 0, None)
        out += a * np.sin(TAU * (42 + 30 * np.exp(-tt * 30)) * tt) * _env(tt, 0.004, 0.07) * (t >= st)
    return _norm(out, 0.75)


def crash(r):           # car crash: impact + glass + metal scrape
    t = _t(0.9)
    hit = np.sin(TAU * (55 + 90 * np.exp(-t * 12)) * t) * _env(t, 0.002, 0.2)
    glass = dsp.bp(_noise(len(t), r), 3000, 9000) * _env(t, 0.004, 0.18) * (0.6 + 0.4 * np.sin(TAU * 31 * t))
    metal = dsp.bp(_noise(len(t), r), 600, 2400) * _env(t, 0.01, 0.35) * 0.5
    return _norm(hit + 0.5 * glass + metal, 0.85)


def thud(r):            # body slams into the seat back
    t = _t(0.6)
    x = np.sin(TAU * (70 + 60 * np.exp(-t * 25)) * t) * _env(t, 0.002, 0.12)
    x += dsp.lp(_noise(len(t), r), 300) * _env(t, 0.002, 0.08) * 0.6
    return _norm(x, 0.8)


def click(r):           # seat-belt buckle: two sharp metallic clicks
    t = _t(0.45)
    out = np.zeros_like(t)
    for st in (0.0, 0.07):
        tt = np.clip(t - st, 0, None)
        out += dsp.bp(_noise(len(t), r), 2500, 8000) * _env(tt, 0.0005, 0.012) * (t >= st)
        out += np.sin(TAU * 3200 * tt) * _env(tt, 0.0005, 0.02) * (t >= st) * 0.5
    return _norm(out, 0.7)


def flame(r):           # fuel vapour ignites: whoomp + crackle
    t = _t(0.85)
    whoomp = dsp.lp(_noise(len(t), r), 500) * _env(t, 0.05, 0.3)
    crackle = dsp.bp(_noise(len(t), r), 1500, 6000) * (r.random(len(t)) > 0.995) * 3.0 * _env(t, 0.05, 0.5)
    return _norm(whoomp + crackle, 0.8)


def zap(r):             # static discharge: short buzzy snap
    t = _t(0.4)
    x = np.sign(np.sin(TAU * (900 - 600 * t / t[-1]) * t)) * _env(t, 0.001, 0.05)
    x += dsp.bp(_noise(len(t), r), 2000, 9000) * _env(t, 0.0005, 0.02)
    return _norm(x, 0.6)


SFX_KEYS.update({
    "rumble_strip": (rumble_strip, "ban melindas pita penggaduh (pengemudi tersentak)"),
    "heartbeat": (heartbeat, "detak jantung"),
    "crash": (crash, "tabrakan mobil"),
    "thud": (thud, "tubuh menghantam jok"),
    "click": (click, "klik gesper sabuk"),
    "flame": (flame, "uap bensin menyala"),
    "zap": (zap, "percikan listrik statis"),
})


def make(key: str, seed: int = 7) -> np.ndarray:
    fn, _ = SFX_KEYS[key]
    x = fn(np.random.default_rng(seed)).astype(np.float64)
    n = min(len(x), int(0.004 * SR))
    x[:n] *= np.linspace(0, 1, n)
    m = min(len(x), int(0.03 * SR))
    x[-m:] *= np.linspace(1, 0, m)
    return x
