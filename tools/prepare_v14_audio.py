"""
V14 audio — natural storytelling VO (`tools/prepare_v14_audio.py`).

V13 feedback: "vo nya yg terlalu ai". V9-V13 squeezed every TTS pause to 0.08-0.12 s (machine-gun delivery). V14 keeps
the storyteller's own rhythm:
  1. raw voice-02 take (mp3 -> 48 kHz mono)
  2. SOFT pause compression only: g' = 0.10 + 0.45 (g - 0.10), capped at 0.32 s (keeps the breath between sentences);
     a gentle atempo (<= 1.08) only if the episode would run past 35.5 s
  3. clause/island alignment (V5 helpers) -> shot speech spans; comedy POCKETS (0.35-0.9 s) after punchline shots
     carry one SFX each (`src/knot_sfx_v14.py`)
  4. mix: VO (light EQ) + playful plucked bed ducked under the voice, swelling in pockets + pocket SFX + whoosh on whips;
     -14 LUFS integrated, -1.3 dBTP, 48 kHz stereo
  5. captions.py word-pop (--max-width 0.63) + SRT

    .venv/bin/python tools/prepare_v14_audio.py BK-E1 BK-E2 BK-E3
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / ".claude/skills/cartoon-3d-short/templates/audio"))

import dsp  # type: ignore  # noqa: E402
from src.knot_sfx_v14 import make as make_sfx, music_bed  # noqa: E402
from src.knot_v14_story import EPISODES  # noqa: E402
from tools.prepare_v5_audio import (CAPTIONS_PY, align_clauses_to_islands, detect_speech_islands,  # noqa: E402
                                    split_beat_clauses, words_from_clause_spans, write_srt_from_captions)
from tools.prepare_v12_audio import cut_shots, pace, speech_share  # noqa: E402

SR = dsp.SR
VO_DIR = ROOT / "assets/audio/v14_vo"
VO48 = ROOT / "assets/audio/v14_vo48"
MIX_DIR = ROOT / "assets/audio/v14_mix"
TIMING_DIR = ROOT / "output/v14_timings"
CAP_DIR = ROOT / "output/v14_captions"
MAX_TOTAL = 35.5
for d in (VO48, MIX_DIR, TIMING_DIR, CAP_DIR):
    d.mkdir(parents=True, exist_ok=True)


def soft_compress(src: pathlib.Path, dst: pathlib.Path, atempo: float = 1.0) -> float:
    tmp = dst.with_suffix(".tmp.wav")
    af = f"atempo={atempo:.4f}," if atempo > 1.001 else ""
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-af", af + "highpass=f=70", "-ar", str(SR), "-ac", "1", str(tmp)],
                   check=True)
    x, _ = dsp.read_wav(str(tmp))
    x = x[0]
    dur, islands = detect_speech_islands(tmp, noise_db=-40.0, min_sil=0.12)
    pieces, last_end = [], 0.0
    lead = 0.06
    for k, (s, e) in enumerate(islands):
        g = s - last_end if k else min(s, lead)
        gn = min(0.32, 0.10 + 0.45 * max(0.0, g - 0.10)) if k else lead
        gn = min(g, gn) if k else gn
        if k:
            # keep the tail/head of the gap (room tone + breath) rather than inserting digital silence
            a, b = int(last_end * SR), int(s * SR)
            seg = x[a:b]
            keep = int(gn * SR)
            if len(seg) > keep:
                h = keep // 2
                seg = np.concatenate([seg[:h], seg[len(seg) - (keep - h):]])
                f = min(64, h)
                if f > 1:
                    seg[h - f:h] *= np.linspace(1, 0.3, f)
                    seg[h:h + f] *= np.linspace(0.3, 1, f)
            pieces.append(seg)
        else:
            pieces.append(np.zeros(int(gn * SR)))
        pieces.append(x[int(s * SR):int(e * SR)])
        last_end = e
    pieces.append(np.zeros(int(0.05 * SR)))
    y = np.concatenate(pieces)
    tmp.unlink(missing_ok=True)
    dsp.write_wav(str(dst), y[None, :], bits=16)
    return len(y) / SR


def build_mix(vo: np.ndarray, shots: list, events: list, out_wav: pathlib.Path) -> float:
    tail = int(0.3 * SR)
    n = len(vo) + tail
    v = np.zeros(n)
    v[: len(vo)] = vo
    v = dsp.peq(dsp.hp(v, 80.0, order=2), 3000.0, 1.5, q=1.0)
    vpk = float(np.percentile(np.abs(v[np.abs(v) > 1e-4]), 99.5)) if np.any(np.abs(v) > 1e-4) else 0.3
    bed = music_bed(n / SR + 0.1)[:, :n]
    win = int(0.10 * SR)
    env = np.convolve(np.abs(v), np.ones(win) / win, mode="same")
    duck = 1.0 / (1.0 + 10.0 * np.clip(env / 0.08, 0.0, 1.5))
    bed = bed * 0.16 * (0.28 + 0.72 * duck) * vpk / 0.3
    sfx = np.zeros((2, n))

    def put(x, t0, gain, pan=0.0):
        i = int(t0 * SR)
        if i >= n:
            return
        m = min(len(x), n - i)
        sfx[0, i:i + m] += x[:m] * gain * (1 - pan)
        sfx[1, i:i + m] += x[:m] * gain * (1 + pan)

    put(make_sfx("pop", 3), 0.0, 0.35 * vpk / 0.5)
    for k, ev in enumerate(events):
        x = make_sfx(ev["key"], 11 + k)
        lim = int((ev["pocket_s"] + 0.35) * SR)
        if len(x) > lim:
            x = x.copy()[:lim]
            f = min(len(x), int(0.1 * SR))
            x[-f:] *= np.linspace(1, 0, f)
        act = x[np.abs(x) > 0.02 * np.max(np.abs(x))]
        rms = float(np.sqrt(np.mean(act ** 2))) if len(act) else 1e-3
        target = 0.16 * vpk * (0.6 if ev["key"] in ("cricket", "wind") else 1.0)
        g = min(target / rms, 1.0 * vpk / (np.max(np.abs(x)) + 1e-9))
        put(x, ev["t"] - 0.02, g, pan=0.1 * ((k % 2) * 2 - 1))
    for sh in shots:
        if sh.get("whip"):
            put(make_sfx("whoosh", 5), max(0.0, sh["start_s"] - 0.15), 0.28 * vpk / 0.45)
    mix = np.stack([v, v]) + bed + sfx
    f = int(0.2 * SR)
    mix[:, -f:] *= np.linspace(1.0, 0.0, f)
    mix = dsp.norm_to(mix, -14.0, mode="integrated")
    pk = dsp.dbg(-1.3)
    mix = np.tanh(mix / pk) * pk
    mix = dsp.norm_to(mix, -14.0, mode="integrated")
    mix = np.clip(mix, -pk, pk)
    dsp.write_wav(str(out_wav), mix, bits=16)
    return n / SR


def prepare(ep_id: str) -> dict:
    spec = EPISODES[ep_id]
    src = VO_DIR / f"{ep_id}_vo.mp3"
    vo48 = VO48 / f"{ep_id}_vo.wav"
    pockets = {f"s{i + 1:02d}": tuple(sh["sfx"]) for i, sh in enumerate(spec["shots"]) if sh.get("sfx")}
    pocket_total = sum(p[1] for p in pockets.values())
    atempo = 1.0
    for _ in range(3):
        d = soft_compress(src, vo48, atempo)
        total = d + pocket_total + 0.3
        if total <= MAX_TOTAL or atempo >= 1.08:
            break
        atempo = min(1.08, atempo * total / MAX_TOTAL)
    _, islands = detect_speech_islands(vo48, noise_db=-40.0, min_sil=0.1)
    clauses = []
    for i, sh in enumerate(spec["shots"]):
        clauses.extend(split_beat_clauses(i, sh["text"].replace('"', "")))
    spans = align_clauses_to_islands(clauses, islands)
    words = words_from_clause_spans(clauses, spans)
    shots = []
    for i, sh in enumerate(spec["shots"]):
        sp = [s for c, s in zip(clauses, spans) if c["beat_idx"] == i]
        shots.append({"index": i, "id": f"s{i + 1:02d}", "text": sh["text"], "cam": sh["cam"], "whip": sh.get("whip", False),
                      "talker": sh["talker"], "speech_start_s": round(sp[0][0], 3), "speech_end_s": round(sp[-1][1], 3)})
    raw, _ = dsp.read_wav(str(vo48))
    paced, shots, words, events = pace(raw[0], shots, words, pockets)
    total = len(paced) / SR + 0.3
    cut_shots(shots, total)
    for sh in shots:                                   # first shot starts with the face already there (cold open)
        sh["start_s"] = round(sh["start_s"], 3)
    mix_wav = MIX_DIR / f"{ep_id}_mix.wav"
    dur = build_mix(paced, shots, events, mix_wav)
    dsp.write_wav(str(vo48), paced[None, :], bits=16)
    shots[-1]["end_s"] = round(dur, 3)
    frames = int(round(dur * 30))
    share = speech_share(paced)
    (TIMING_DIR / f"{ep_id}_words.json").write_text(json.dumps(words, ensure_ascii=False, indent=2), encoding="utf-8")
    tim = {"episode_id": ep_id, "duration_s": round(dur, 3), "fps": 30, "total_frames": frames, "shot_count": len(shots),
           "shots": shots, "sfx_pockets": events, "speech_share": round(share, 3), "atempo": round(atempo, 4)}
    (TIMING_DIR / f"{ep_id}_timings.json").write_text(json.dumps(tim, ensure_ascii=False, indent=2), encoding="utf-8")
    mix, _ = dsp.read_wav(str(mix_wav))
    gaps = [shots[i + 1]["speech_start_s"] - shots[i]["speech_end_s"] for i in range(len(shots) - 1)]
    print(f"  [{ep_id}] {dur:.2f}s | atempo {atempo:.3f} | pockets={len(events)} | speech={share:.0%} | "
          f"median shot gap {np.median(gaps):.2f}s | LUFS={dsp.integrated(mix):.2f} TP={dsp.true_peak(mix):.2f}")
    cd = CAP_DIR / ep_id
    cd.mkdir(parents=True, exist_ok=True)
    pr = subprocess.run([sys.executable, str(CAPTIONS_PY), str(TIMING_DIR / f"{ep_id}_words.json"), str(cd), "--w", "1080", "--h", "1920",
                         "--fps", "30", "--max-width", "0.63", "--dur", f"{dur:.3f}"], capture_output=True, text=True, check=True)
    warns = [ln for ln in pr.stdout.splitlines() if "WARNING" in ln]
    assert not warns, f"caption safe-zone warning on {ep_id}: {warns}"
    write_srt_from_captions(cd / "captions.json", ROOT / "output" / f"{ep_id.lower().replace('-', '_')}_shorts.srt")
    return tim


if __name__ == "__main__":
    for ep in sys.argv[1:] or list(EPISODES):
        prepare(ep)
