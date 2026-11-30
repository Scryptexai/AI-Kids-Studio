#!/usr/bin/env python3
"""
prepare_obby_audio.py — VO tighten + word alignment + KIDS mix + captions for the Obby Sains pilot.

Runs the V9 pipeline (`tools/prepare_v9_audio.py`: tighten to <= 44.6 s, clause->island alignment, shot timings,
captions.py word-pop --max-width 0.63) but swaps the dark Knot Theory drone for a cheerful kids mix:
  - bouncy pentatonic pluck bed (C - Am - F - G, 112 BPM) + soft bass, ducked under the VO
  - hook "boing", countdown beeps on the spoken "tiga / dua / satu" (high beep on "satu"), sizzle on fail_ beats,
    chime on relief/closing, applause on applause_stage, click on the CTA, bubble-pop on other cuts, whoosh on whips
  - -14 LUFS integrated, true peak <= -1 dBTP, 48 kHz stereo (same loudness spec as Knot Theory)

Usage: .venv/bin/python tools/prepare_obby_audio.py [OB-P01]
"""

from __future__ import annotations

import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import src.obby_scripts as obs  # noqa: E402  (registers OB-P01 into the V9 tables)
import tools.prepare_v9_audio as pa  # noqa: E402

dsp = pa.dsp
_CAPT: dict = {}
_orig_words = pa.words_from_clause_spans


def _capture_words(*a, **k):
    w = _orig_words(*a, **k)
    _CAPT["words"] = w
    return w


def _pluck(f: float, dur: float, sr: int, decay: float = 7.0, amp: float = 1.0) -> np.ndarray:
    lt = np.arange(int(dur * sr)) / sr
    env = np.exp(-lt * decay) * np.minimum(1.0, lt / 0.004)
    return amp * env * (np.sin(dsp.TAU * f * lt) + 0.35 * np.sin(dsp.TAU * 2 * f * lt) + 0.12 * np.sin(dsp.TAU * 3 * f * lt))


def kids_mix(ep_id: str, vo_wav: pathlib.Path, shots: list[dict], out_wav: pathlib.Path) -> float:
    sr = dsp.SR
    vo_raw, _ = dsp.read_wav(str(vo_wav))
    vo_mono = vo_raw[0]
    n = len(vo_mono) + int(0.25 * sr)
    vo = np.zeros(n)
    vo[:len(vo_mono)] = vo_mono
    vo = dsp.peq(dsp.hp(vo, 85.0, order=2), 3200.0, 2.0, q=1.1)
    rng = np.random.default_rng(sum(map(ord, ep_id)))

    # ---- music bed -------------------------------------------------------------------------------------------
    bpm = 112.0
    beat = 60.0 / bpm
    chords = [(261.63, 329.63, 392.0), (220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66)]
    bass = [65.41, 55.0, 87.31, 98.0]
    pent = [523.25, 587.33, 659.25, 783.99, 880.0]
    bed = np.zeros((2, n))
    step = 0
    tpos = 0.0
    while tpos < n / sr:
        bar = int(tpos / (4 * beat)) % 4
        i0 = int(tpos * sr)
        ch = chords[bar]
        note = ch[step % 3] * (2.0 if step % 4 == 3 else 1.0)
        if step % 8 in (2, 6):
            note = pent[(step * 3 + bar) % 5]
        x = _pluck(note, 0.32, sr, decay=9.0, amp=0.32)
        pan = 0.25 if step % 2 else -0.25
        m = min(len(x), n - i0)
        bed[0, i0:i0 + m] += x[:m] * (1 - pan)
        bed[1, i0:i0 + m] += x[:m] * (1 + pan)
        if step % 2 == 0:
            b = _pluck(bass[bar], 0.4, sr, decay=6.0, amp=0.55)
            m = min(len(b), n - i0)
            bed[:, i0:i0 + m] += b[:m]
        if step % 4 == 2:     # light shaker on the off-beat
            sh = dsp.bp(rng.standard_normal(int(0.05 * sr)), 5000.0, 11000.0) * np.exp(-np.arange(int(0.05 * sr)) / sr * 70.0) * 0.08
            m = min(len(sh), n - i0)
            bed[:, i0:i0 + m] += sh[:m]
        step += 1
        tpos += beat / 2.0
    env_win = int(0.08 * sr)
    vo_abs = np.convolve(np.abs(vo), np.ones(env_win) / env_win, mode="same")
    duck = 1.0 / (1.0 + 8.0 * np.clip(vo_abs / 0.08, 0.0, 1.5))
    bed = np.stack([dsp.lp(bed[0], 6000.0), dsp.lp(bed[1], 6000.0)])
    bed *= 0.085 * (0.35 + 0.65 * duck)

    # ---- SFX -------------------------------------------------------------------------------------------------
    sfx = np.zeros((2, n))

    def put(sig: np.ndarray, t0: float, pan: float = 0.0) -> None:
        i0 = max(0, int(t0 * sr))
        m = min(len(sig), n - i0)
        if m > 0:
            sfx[0, i0:i0 + m] += sig[:m] * (1 - pan)
            sfx[1, i0:i0 + m] += sig[:m] * (1 + pan)

    def lt_(d: float) -> np.ndarray:
        return np.arange(int(d * sr)) / sr

    for idx, sh in enumerate(shots):
        t0 = float(sh["start_s"])
        rec = sh["recipe"]
        if idx == 0:
            lt = lt_(0.5)
            f = 260.0 + 700.0 * (1 - np.exp(-lt * 9.0)) + 25.0 * np.sin(dsp.TAU * 18.0 * lt)
            put(np.sin(dsp.TAU * np.cumsum(f) / sr) * np.exp(-lt * 5.0) * 0.16, 0.0)
        elif rec == "countdown_choice":
            pass                                     # beeps placed on the spoken numbers below
        elif rec.startswith("fail_"):
            lt = lt_(0.9)
            put(dsp.bp(rng.standard_normal(len(lt)), 2500.0, 9000.0) * np.exp(-lt * 3.2) * 0.10, t0)        # sizzle
            lt2 = lt_(0.25)
            put(np.sin(dsp.TAU * (180.0 * np.exp(-lt2 * 10.0) + 60.0) * lt2) * np.exp(-lt2 * 14.0) * 0.18, t0)  # bonk
        elif rec.startswith("relief") or sh.get("closing"):
            for k, f in enumerate((1046.5, 1318.5, 1568.0, 2093.0)):
                put(_pluck(f, 0.6, sr, decay=6.0, amp=0.07), t0 + 0.07 * k, pan=0.2 * (k - 1.5))
        elif rec == "applause_stage":
            d = 2.2
            ap = np.zeros(int(d * sr))
            for _ in range(140):
                c0 = int(rng.uniform(0.0, d - 0.03) * sr)
                cl = dsp.bp(rng.standard_normal(int(0.012 * sr)), 900.0, 6000.0) * rng.uniform(0.4, 1.0)
                ap[c0:c0 + len(cl)] += cl
            ap *= np.minimum(1.0, np.linspace(3.0, 0.0, len(ap))) * 0.10
            put(ap, t0, pan=-0.1)
            put(np.roll(ap, int(0.013 * sr)), t0, pan=0.1)
        elif rec == "cta_white_stage":
            lt = lt_(0.3)
            put(dsp.bp(rng.standard_normal(len(lt)), 1400.0, 5000.0) * np.exp(-lt * 48.0) * 0.18 + np.sin(dsp.TAU * 880.0 * lt) * np.exp(-lt * 12.0) * 0.08, t0)
        else:
            lt = lt_(0.12)
            put(np.sin(dsp.TAU * np.cumsum(400.0 + 1800.0 * lt / 0.12) / sr) * np.exp(-lt * 30.0) * 0.07, t0, pan=0.1 if idx % 2 else -0.1)  # bubble pop
        if sh.get("whip"):
            lt = lt_(0.3)
            sw = dsp.bp(rng.standard_normal(len(lt)), 600.0, 4000.0) * np.sin(np.pi * lt / 0.3) ** 2 * 0.09
            put(sw, max(0.0, t0 - 0.12))

    for w in _CAPT.get("words", []):
        k = w["w"].lower().strip(",.!?")
        if k in ("tiga", "dua", "satu"):
            f = 1760.0 if k == "satu" else 880.0
            lt = lt_(0.16 if k != "satu" else 0.3)
            put(np.sin(dsp.TAU * f * lt) * np.exp(-lt * (18.0 if k != "satu" else 8.0)) * 0.10, float(w["s"]))

    mix = np.stack([vo, vo]) + bed + sfx
    fade_n = int(0.12 * sr)
    mix[:, -fade_n:] *= np.linspace(1.0, 0.0, fade_n)
    mix = dsp.norm_to(mix, -14.0, mode="integrated")
    pk = dsp.dbg(-1.3)
    mix = np.tanh(mix / pk) * pk
    mix = dsp.norm_to(mix, -14.0, mode="integrated")
    lim = dsp.dbg(-1.05)
    mix = np.clip(mix, -lim, lim)
    dsp.write_wav(str(out_wav), mix, bits=16)
    print(f"  [{ep_id}] kids mix {n / sr:.2f}s | LUFS={dsp.integrated(mix):.2f} | TP={dsp.true_peak(mix):.2f}")
    return n / sr


COUNT_PAUSE_S = 0.40       # extra silence after "tiga" and after "dua" so kids get time to choose
_orig_tighten = pa.tighten_vo
_STATE: dict = {}


def _base_path(ep_id: str) -> pathlib.Path:
    return pa.TIMING_DIR / f"{ep_id}_words_base.json"


def _tighten_with_pauses(src: pathlib.Path, dst: pathlib.Path, target_max_s: float = pa.VO_CAP_S, breath_s: float = 0.12) -> float:
    """Tighten as V9, then open two pauses inside the countdown (positions from the no-pause base pass)."""
    import json
    base = json.loads(_base_path(_STATE["ep"]).read_text(encoding="utf-8"))
    d = _orig_tighten(src, dst, target_max_s=target_max_s - 2 * COUNT_PAUSE_S, breath_s=breath_s)
    f = d / float(base["vo_s"])
    cw = [w for w in base["words"] if w["w"].lower().strip(",.!?") in ("tiga", "dua", "satu")][:3]
    assert len(cw) == 3, "countdown words not found in base pass"
    gaps = [0.5 * (cw[0]["e"] + cw[1]["s"]) * f, 0.5 * (cw[1]["e"] + cw[2]["s"]) * f]
    raw, sr = dsp.read_wav(str(dst))
    x = raw[0]
    out, last = [], 0
    for g in gaps:
        c = int(g * sr)
        w = int(0.03 * sr)
        seg = np.abs(x[c - w:c + w])
        c = c - w + int(np.argmin(np.convolve(seg, np.ones(64) / 64, mode="same")))
        out += [x[last:c], np.zeros(int(COUNT_PAUSE_S * sr))]
        last = c
    out.append(x[last:])
    y = np.concatenate(out)
    dsp.write_wav(str(dst), y[None, :], bits=16)
    return len(y) / sr


def main(only=None) -> None:
    import json
    pa.words_from_clause_spans = _capture_words
    pa.build_v9_mix = kids_mix
    pa.V9_EPISODE_ORDER = list(obs.OBBY_ORDER)
    for ep in (only or obs.OBBY_ORDER):
        _STATE["ep"] = ep
        if not _base_path(ep).exists():          # pass 1: plain V9 tighten -> countdown word positions
            pa.tighten_vo = _orig_tighten
            pa.main([ep])
            vo_s = dsp.read_wav(str(pa.VO48_DIR / f"{ep}_vo.wav"))[0].shape[1] / dsp.SR
            _base_path(ep).write_text(json.dumps({"vo_s": vo_s, "words": _CAPT["words"]}, ensure_ascii=False, indent=1), encoding="utf-8")
        pa.tighten_vo = _tighten_with_pauses     # pass 2: with countdown pauses
        pa.main([ep])


if __name__ == "__main__":
    main(sys.argv[1:] or None)
