"""
V15 multi-voice audio prep for "Bima Anak Kos" long Shorts (`tools/prepare_v15_audio.py`).

Each character was recorded as ONE clip per voice (narration a/b + Bima dialogue = voice-02, Dodi = voice-03,
Sari = voice-04, Ibu = voice-05) so the delivery stays consistent. This tool:

  1. converts every clip to 48 kHz mono and finds its pauses,
  2. cuts each clip into the shot lines that belong to it (dynamic programming over the pauses: segment lengths
     must follow the text length, longer pauses are preferred as cut points),
  3. gently shortens over-long pauses INSIDE a line (keeps the storyteller's rhythm),
  4. assembles the conversation in story order: natural gap inside a narrator block, 0.34 s on a speaker change,
     0.8 s on a scene change, plus the SFX pocket a shot asks for,
  5. builds the mix (VO + two-part music bed: playful until the climax, warm after + SFX), -14 LUFS / -1.3 dBTP,
  6. word timings -> captions.py (--max-width 0.63) -> SRT.

    .venv/bin/python tools/prepare_v15_audio.py BK-01
"""
from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / ".claude/skills/cartoon-3d-short/templates/audio"))

import dsp  # type: ignore  # noqa: E402
from src.knot_sfx_v15 import make as make_sfx, music_bed  # noqa: E402
from src.knot_v15_story import EPISODES  # noqa: E402
from tools.prepare_v5_audio import CAPTIONS_PY, write_srt_from_captions  # noqa: E402

SR = dsp.SR
VO_DIR = ROOT / "assets/audio/v15_vo"
VO48 = ROOT / "assets/audio/v15_vo48"
MIX_DIR = ROOT / "assets/audio/v15_mix"
TIMING_DIR = ROOT / "output/v15_timings"
CAP_DIR = ROOT / "output/v15_captions"
for d in (VO48, MIX_DIR, TIMING_DIR, CAP_DIR):
    d.mkdir(parents=True, exist_ok=True)

HOP = 0.01
GAP_SPEAKER = 0.34
GAP_SCENE = 0.80
LEAD = 0.10           # picture cuts slightly before the line starts


def load(path: pathlib.Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def silences(x: np.ndarray, thr_db: float = -40.0, min_len: float = 0.14) -> tuple:
    """(speech_start, speech_end, [(s0, s1), ...] internal silences) in seconds."""
    h = int(HOP * SR)
    n = len(x) // h
    rms = np.sqrt(np.mean(x[: n * h].reshape(n, h) ** 2, axis=1) + 1e-12)
    ref = np.percentile(rms, 95)
    db = 20 * np.log10(rms / ref)
    sp = db > thr_db
    idx = np.where(sp)[0]
    a, b = idx[0], idx[-1] + 1
    out, i = [], a
    while i < b:
        if not sp[i]:
            j = i
            while j < b and not sp[j]:
                j += 1
            if (j - i) * HOP >= min_len:
                out.append((i * HOP, j * HOP))
            i = j
        else:
            i += 1
    return a * HOP, b * HOP, out


def weight(text: str) -> float:
    """Expected spoken length of a line in 'character units' (pauses at punctuation count too)."""
    t = text.replace('"', "")
    w = len(re.sub(r"[^\w]", "", t)) + 0.9 * t.count(" ")
    w += 7 * t.count("...") + 4 * len(re.findall(r"[.!?](?!\.)", t)) + 2.5 * t.count(",") + 2 * t.count(":")
    return w


def cut_clip(lines: list, s0: float, s1: float, sil: list) -> list:
    """Choose len(lines)-1 pauses as cut points. Returns [(a, b), ...] per line."""
    K = len(lines)
    if K == 1:
        return [(s0, s1)]
    W = [weight(t) for t in lines]
    tot = s1 - s0
    G = len(sil)
    exp = [tot * w / sum(W) for w in W]
    INF = 1e18
    # best[k][g] = cost when line k ends at pause g
    best = [[INF] * G for _ in range(K)]
    back = [[-1] * G for _ in range(K)]

    def seg_cost(k, a, b, gap_len):
        d = b - a
        e = exp[k]
        return ((d - e) ** 2) / (0.35 * e + 0.6) - 2.2 * min(gap_len, 1.2)

    for g in range(G):
        best[0][g] = seg_cost(0, s0, sil[g][0], sil[g][1] - sil[g][0])
    for k in range(1, K - 1):
        for g in range(k, G):
            gl = sil[g][1] - sil[g][0]
            for p in range(k - 1, g):
                if best[k - 1][p] >= INF:
                    continue
                v = best[k - 1][p] + seg_cost(k, sil[p][1], sil[g][0], gl)
                if v < best[k][g]:
                    best[k][g], back[k][g] = v, p
    fin, arg = INF, -1
    for p in range(K - 2, G):
        if best[K - 2][p] >= INF:
            continue
        v = best[K - 2][p] + seg_cost(K - 1, sil[p][1], s1, 0.0)
        if v < fin:
            fin, arg = v, p
    cuts = [arg]
    for k in range(K - 2, 0, -1):
        cuts.append(back[k][cuts[-1]])
    cuts = cuts[::-1]
    spans, a = [], s0
    for g in cuts:
        spans.append((a, sil[g][0]))
        a = sil[g][1]
    spans.append((a, s1))
    return spans


def tighten(x: np.ndarray, sil: list, a: float, b: float) -> tuple:
    """Return the line audio with over-long inner pauses shortened, plus its inner pause list (new times)."""
    pieces, inner, t, cur = [], [], a, 0.0
    for s, e in sil:
        if s <= a or e >= b:
            continue
        g = e - s
        g2 = min(g, 0.32 + 0.5 * max(0.0, g - 0.32), 0.75)
        pieces.append(x[int(t * SR): int(s * SR)])
        cur += s - t
        keep = int(g2 * SR)
        mid = int((s + g / 2) * SR)
        pieces.append(x[mid - keep // 2: mid - keep // 2 + keep] * 0.6)
        inner.append((cur, cur + g2))
        cur += g2
        t = e
    pieces.append(x[int(t * SR): int(b * SR)])
    y = np.concatenate(pieces)
    f = int(0.012 * SR)
    y[:f] *= np.linspace(0, 1, f)
    y[-f:] *= np.linspace(1, 0, f)
    return y, inner


def word_times(text: str, a: float, b: float, inner: list) -> list:
    """Spread the words of a line over its speech islands by character share."""
    words = [w for w in text.replace('"', "").split() if re.search(r"\w", w)]
    isl, t = [], a
    for s, e in inner:
        isl.append((t, a + s))
        t = a + e
    isl.append((t, b))
    isl = [i for i in isl if i[1] - i[0] > 0.04] or [(a, b)]
    lens = [len(re.sub(r"[^\w]", "", w)) + 1 for w in words]
    tot_t = sum(e - s for s, e in isl)
    # assign words to islands in order, by cumulative share
    out, wi, cum_t = [], 0, 0.0
    tot_c = sum(lens)
    for k, (s, e) in enumerate(isl):
        cum_t += e - s
        target = tot_c * cum_t / tot_t
        grp = []
        while wi < len(words) and (k == len(isl) - 1 or sum(lens[:wi]) + lens[wi] / 2 <= target):
            grp.append(wi)
            wi += 1
        if not grp:
            continue
        gc = sum(lens[i] for i in grp)
        tt = s
        for i in grp:
            d = (e - s) * lens[i] / gc
            out.append({"w": words[i], "s": round(tt, 3), "e": round(tt + d * 0.96, 3)})
            tt += d
    return out


def prepare(ep_id: str) -> dict:
    spec = EPISODES[ep_id]
    shots = spec["shots"]
    clips = {}
    for key in sorted({sh["clip"] for sh in shots}):
        x = load(VO_DIR / f"{ep_id}_{key}.mp3")
        s0, s1, sil = silences(x)
        lines = [sh["text"] for sh in shots if sh["clip"] == key]
        spans = cut_clip(lines, s0, s1, sil)
        clips[key] = dict(x=x, sil=sil, spans=spans, i=0)
        print(f"  clip {key:9s} {len(x) / SR:6.2f}s lines={len(lines):2d} pauses={len(sil):2d}")
        W = [weight(t) for t in lines]
        for t, (a, b), w in zip(lines, spans, W):
            r = (b - a) / ((s1 - s0) * w / sum(W))
            flag = "  <-- check" if r < 0.6 or r > 1.6 else ""
            print(f"      {a:6.2f}-{b:6.2f} ({b - a:4.2f}s, x{r:4.2f}) {t[:60]}{flag}")
    # ------------------------------------------------------------------ assemble
    out, words, events, tl = [], [], [], []
    t = 0.12
    prev = None
    for i, sh in enumerate(shots):
        c = clips[sh["clip"]]
        a, b = c["spans"][c["i"]]
        c["i"] += 1
        if prev is not None:
            if sh.get("scene"):
                gap = GAP_SCENE
            elif prev["clip"] == sh["clip"] and prev.get("_b") is not None:
                orig = a - prev["_b"]
                gap = min(max(orig, 0.22), 0.32 + 0.5 * max(0.0, orig - 0.32), 0.7)
            else:
                gap = GAP_SPEAKER
            if prev.get("sfx"):
                pk = prev["sfx"][1]
                events.append({"key": prev["sfx"][0], "t": round(t + 0.06, 3), "pocket_s": pk})
                gap += pk
            t += gap
        y, inner = tighten(c["x"], c["sil"], a, b)
        out.append((t, y))
        words += word_times(sh["text"], t, t + len(y) / SR, inner)
        tl.append({"index": i, "id": f"s{i + 1:02d}", "text": sh["text"], "clip": sh["clip"], "cam": sh["cam"],
                   "whip": sh.get("whip", False), "talker": sh["talker"], "scene": bool(sh.get("scene")),
                   "speech_start_s": round(t, 3), "speech_end_s": round(t + len(y) / SR, 3)})
        t += len(y) / SR
        prev = dict(sh, _b=b)
    if shots[-1].get("sfx"):
        events.append({"key": shots[-1]["sfx"][0], "t": round(t + 0.06, 3), "pocket_s": shots[-1]["sfx"][1]})
        t += shots[-1]["sfx"][1]
    tail = spec.get("tail_s", 2.6)
    total = t + tail
    vo = np.zeros(int(total * SR) + SR)
    for t0, y in out:
        i0 = int(t0 * SR)
        vo[i0: i0 + len(y)] += y
    vo = vo[: int(total * SR)]
    # picture cuts: just before each line; scene changes cut in the middle of the gap
    for k, sh in enumerate(tl):
        if k == 0:
            sh["start_s"] = 0.0
        else:
            p = tl[k - 1]
            gap = sh["speech_start_s"] - p["speech_end_s"]
            sh["start_s"] = round(sh["speech_start_s"] - (gap * 0.5 if sh["scene"] else min(LEAD, gap * 0.5)), 3)
            p["end_s"] = sh["start_s"]
    tl[-1]["end_s"] = round(total, 3)
    # ------------------------------------------------------------------ mix
    mix_wav = MIX_DIR / f"{ep_id}_mix.wav"
    warm_at = tl[spec["warm_from"]]["start_s"]
    build_mix(vo, tl, events, warm_at, mix_wav)
    dsp.write_wav(str(VO48 / f"{ep_id}_vo.wav"), vo[None, :], bits=16)
    frames = int(round(total * 30))
    (TIMING_DIR / f"{ep_id}_words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
    tim = {"episode_id": ep_id, "duration_s": round(total, 3), "fps": 30, "total_frames": frames, "shot_count": len(tl),
           "shots": tl, "sfx_pockets": events, "warm_from_s": warm_at}
    (TIMING_DIR / f"{ep_id}_timings.json").write_text(json.dumps(tim, ensure_ascii=False, indent=1), encoding="utf-8")
    mix, _ = dsp.read_wav(str(mix_wav))
    lens = [s["end_s"] - s["start_s"] for s in tl]
    print(f"  [{ep_id}] {total:.2f}s | shots={len(tl)} (median {np.median(lens):.2f}s, max {max(lens):.2f}s) | "
          f"pockets={len(events)} | LUFS={dsp.integrated(mix):.2f} TP={dsp.true_peak(mix):.2f}")
    cd = CAP_DIR / ep_id
    cd.mkdir(parents=True, exist_ok=True)
    pr = subprocess.run([sys.executable, str(CAPTIONS_PY), str(TIMING_DIR / f"{ep_id}_words.json"), str(cd), "--w", "1080", "--h", "1920",
                         "--fps", "30", "--max-width", "0.63", "--dur", f"{total:.3f}"], capture_output=True, text=True)
    if pr.returncode != 0:
        raise RuntimeError(pr.stdout[-2000:] + pr.stderr[-2000:])
    warns = [ln for ln in pr.stdout.splitlines() if "WARNING" in ln]
    assert not warns, f"caption safe-zone warning on {ep_id}: {warns}"
    write_srt_from_captions(cd / "captions.json", ROOT / "output" / f"{ep_id.lower().replace('-', '_')}_shorts.srt")
    return tim


def build_mix(vo: np.ndarray, shots: list, events: list, warm_at: float, out_wav: pathlib.Path) -> None:
    n = len(vo)
    v = dsp.peq(dsp.hp(vo.copy(), 80.0, order=2), 3000.0, 1.5, q=1.0)
    vpk = float(np.percentile(np.abs(v[np.abs(v) > 1e-4]), 99.5))
    dur = n / SR
    a = music_bed(warm_at + 1.0, seed=3, bpm=104.0)
    b = music_bed(dur - warm_at + 1.0, seed=7, bpm=82.0)
    bed = np.zeros((2, n))
    na = min(n, a.shape[1])
    fa = int(1.2 * SR)
    ia = int(warm_at * SR)
    ga = np.ones(na)
    ga[max(0, ia - fa): ia] = np.linspace(1, 0, ia - max(0, ia - fa))
    ga[ia:] = 0
    bed[:, :na] += a[:, :na] * ga
    ib = max(0, ia - int(0.3 * SR))
    nb = min(n - ib, b.shape[1])
    gb = np.ones(nb)
    gb[: fa] = np.linspace(0, 1, min(fa, nb))
    bed[:, ib: ib + nb] += b[:, :nb] * gb * 0.85
    win = int(0.10 * SR)
    env = np.convolve(np.abs(v), np.ones(win) / win, mode="same")
    duck = 1.0 / (1.0 + 10.0 * np.clip(env / 0.08, 0.0, 1.5))
    bed = bed * 0.15 * (0.25 + 0.75 * duck) * vpk / 0.3
    sfx = np.zeros((2, n))

    def put(x, t0, gain, pan=0.0):
        i = int(t0 * SR)
        if i >= n or i < 0:
            return
        m = min(len(x), n - i)
        sfx[0, i:i + m] += x[:m] * gain * (1 - pan)
        sfx[1, i:i + m] += x[:m] * gain * (1 + pan)

    for k, ev in enumerate(events):
        x = make_sfx(ev["key"], 11 + k)
        lim = int((ev["pocket_s"] + 0.4) * SR)
        if len(x) > lim:
            x = x.copy()[:lim]
            f = min(len(x), int(0.12 * SR))
            x[-f:] *= np.linspace(1, 0, f)
        act = x[np.abs(x) > 0.02 * np.max(np.abs(x))]
        rms = float(np.sqrt(np.mean(act ** 2))) if len(act) else 1e-3
        target = 0.15 * vpk * (0.55 if ev["key"] in ("cricket", "wind", "tick_tock", "sizzle") else 1.0)
        g = min(target / rms, 0.9 * vpk / (np.max(np.abs(x)) + 1e-9))
        put(x, ev["t"] - 0.02, g, pan=0.1 * ((k % 2) * 2 - 1))
    for sh in shots:
        if sh.get("whip") or sh.get("scene"):
            put(make_sfx("whoosh", 5), max(0.0, sh["start_s"] - 0.15), 0.22 * vpk / 0.45)
    mix = np.stack([v, v]) + bed + sfx
    f = int(1.5 * SR)
    mix[:, -f:] *= np.linspace(1.0, 0.0, f)
    mix = dsp.norm_to(mix, -14.0, mode="integrated")
    pk = dsp.dbg(-1.3)
    mix = np.tanh(mix / pk) * pk
    mix = dsp.norm_to(mix, -14.0, mode="integrated")
    mix = np.clip(mix, -pk, pk)
    dsp.write_wav(str(out_wav), mix, bits=16)


if __name__ == "__main__":
    for ep in sys.argv[1:] or list(EPISODES):
        prepare(ep)
