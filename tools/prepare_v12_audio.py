"""
V12 audio — "jeda bernapas": paced VO + SFX pockets (`tools/prepare_v12_audio.py`).

V11 problem (measured): VO 88-91 % speech, 0 pauses >= 0.3 s, max gap 0.22 s; the only SFX were 0.36 s ticks
under the voice -> "narator terus bicara tanpa henti". V12 pipeline:

  1. tighten raw TTS (same as V9: trims dead air) and align words/shots (V9 helpers)
  2. PACE: sentence breaths >= 0.22 s inside a shot, shot gaps >= 0.24 s, and a POCKET (0.3-0.9 s of no
     voice) after every shot that declares `sfx=(key, seconds)`; the SFX in the pocket is about the picture
  3. re-time words / shot cuts with the inserted silence (captions + visuals stay in sync)
  4. mix: VO + ducked bed that swells inside pockets + pocket SFX + whoosh on whip cuts; -14 LUFS, -1.3 dBTP
  5. captions (`captions.py --max-width 0.63`) from the re-timed words

Script contract (V12 `_S(...)`): optional `sfx=("bass_drop", 0.75)` on a shot = pocket AFTER its line.
Budget gate: 5-8 pockets, total pocket time 3.5-6 s, final duration <= 45.5 s, speech share <= 82 %.

Usage:
  .venv/bin/python tools/prepare_v12_audio.py KT-X1 [KT-X2 ...]             (episodes registered in V9_EPISODES)
  .venv/bin/python tools/prepare_v12_audio.py --demo KT-K2 "t01=bass_drop:0.75,t08=soft_boom:0.8"
      -> re-paces an already-prepared V11 episode into output/qa/v12_demo/ (no duration gate, no overwrite)
"""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys
from typing import Dict, List, Tuple

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / ".claude/skills/cartoon-3d-short/templates/audio"))

import dsp  # type: ignore  # noqa: E402
from src.knot_sfx_v12 import make as make_sfx  # noqa: E402
from tools.prepare_v5_audio import CAPTIONS_PY, write_srt_from_captions  # noqa: E402

SR = dsp.SR
SENT_BREATH = 0.22
SHOT_GAP = 0.24
MAX_TOTAL_S = 45.5
MAX_SPEECH_SHARE = 0.82
TRIM_DB = {"geiger": 6.0, "tick_tock": 3.0, "tile_rattle": 3.0, "power_down": -3.0, "shutter": 2.0}

Pocket = Tuple[str, float]


# ----------------------------------------------------------------------------- pacing
def pace(vo: np.ndarray, shots: List[dict], words: List[dict], pockets: Dict[str, Pocket]):
    """Insert silence into a tightened mono VO. Returns (vo_paced, shots_retimed, words_retimed, sfx_events)."""
    inserts: List[Tuple[float, float]] = []                       # (cut time in old VO, seconds inserted)
    # sentence breaths inside a shot (word ends with . ? ! and the next word belongs to the same shot)
    shot_of_word = []
    for w in words:
        k = max(i for i, sh in enumerate(shots) if w["s"] >= sh["speech_start_s"] - 0.05) if shots else 0
        shot_of_word.append(k)
    for j in range(len(words) - 1):
        if words[j]["w"].rstrip().endswith((".", "?", "!", ":")) and shot_of_word[j] == shot_of_word[j + 1]:
            g = words[j + 1]["s"] - words[j]["e"]
            if g < SENT_BREATH:
                inserts.append((words[j]["e"] + min(0.02, g * 0.5), SENT_BREATH - g))
    events = []
    for i in range(1, len(shots)):
        prev, cur = shots[i - 1], shots[i]
        g = cur["speech_start_s"] - prev["speech_end_s"]
        pk = pockets.get(prev["id"])
        extra = max(0.0, SHOT_GAP - g) + (pk[1] if pk else 0.0)
        if extra > 0:
            inserts.append((prev["speech_end_s"] + min(0.02, max(g, 0) * 0.5), extra))
        if pk:
            events.append({"after_shot": prev["id"], "key": pk[0], "pocket_s": pk[1], "old_t": prev["speech_end_s"]})
    inserts.sort()

    def shift(t: float) -> float:
        return t + sum(ex for ct, ex in inserts if ct <= t + 1e-9)

    pieces, last = [], 0
    for ct, ex in inserts:
        i = int(round(ct * SR))
        pieces += [vo[last:i], np.zeros(int(round(ex * SR)))]
        last = i
    pieces.append(vo[last:])
    out = np.concatenate(pieces)

    new_words = [{**w, "s": round(shift(w["s"]), 3), "e": round(shift(w["e"]), 3)} for w in words]
    new_shots = []
    for sh in shots:
        new_shots.append({**sh, "speech_start_s": round(shift(sh["speech_start_s"]), 3),
                          "speech_end_s": round(shift(sh["speech_end_s"]), 3), "sfx": list(pockets.get(sh["id"], ())) or None})
    for ev in events:
        ev["t"] = round(shift(ev["old_t"]) + 0.04, 3)             # right after the line's last word
    return out, new_shots, new_words, events


def cut_shots(shots: List[dict], total: float) -> None:
    """Visual cut 0.10 s before each line starts, so a pocket stays on the shot whose line it punctuates."""
    for i, sh in enumerate(shots):
        if i == 0:
            sh["start_s"] = 0.0
            continue
        cut = round(max(sh["speech_start_s"] - 0.10, shots[i - 1]["start_s"] + 0.85), 3)
        shots[i - 1]["end_s"] = cut
        sh["start_s"] = cut
    shots[-1]["end_s"] = round(total, 3)


# ----------------------------------------------------------------------------- mix
def build_mix(ep_id: str, vo: np.ndarray, shots: List[dict], events: List[dict], out_wav: pathlib.Path,
              whips: Tuple[str, ...] = ()) -> float:
    tail = int(0.25 * SR)
    n = len(vo) + tail
    v = np.zeros(n)
    v[: len(vo)] = vo
    v = dsp.peq(dsp.hp(v, 85.0, order=2), 3200.0, 2.0, q=1.1)
    vpk = float(np.percentile(np.abs(v[np.abs(v) > 1e-4]), 99.5)) if np.any(np.abs(v) > 1e-4) else 0.3

    t = np.arange(n) / SR
    r = np.random.default_rng(sum(map(ord, ep_id)) + 1200)
    bed = np.zeros((2, n))
    for k, f0 in enumerate((110.0, 164.81, 220.0, 261.63, 329.63)):
        lfo = 0.55 + 0.45 * np.sin(2 * np.pi * (0.12 + 0.03 * k) * t + k * 0.8)
        tone = np.sin(2 * np.pi * f0 * t) * lfo * (0.26 / (1 + 0.35 * k))
        bed[0] += tone * (0.9 if k % 2 else 1.1)
        bed[1] += tone * (1.1 if k % 2 else 0.9)
    bed = np.stack([dsp.lp(bed[0], 950.0), dsp.lp(bed[1], 950.0)])
    win = int(0.08 * SR)
    env = np.convolve(np.abs(v), np.ones(win) / win, mode="same")
    duck = 1.0 / (1.0 + 9.5 * np.clip(env / 0.08, 0.0, 1.5))
    bed *= 0.085 * (0.30 + 0.70 * duck) * vpk / 0.3                 # bed swells when the voice rests

    sfx = np.zeros((2, n))

    def put(x: np.ndarray, t0: float, gain: float, pan: float = 0.0):
        i = int(t0 * SR)
        if i >= n:
            return
        m = min(len(x), n - i)
        sfx[0, i:i + m] += x[:m] * gain * (1 - pan)
        sfx[1, i:i + m] += x[:m] * gain * (1 + pan)

    put(make_sfx("impact", 3), 0.0, 0.55 * vpk / 0.5)                # hook hit under the first word
    for k, ev in enumerate(events):
        x = make_sfx(ev["key"], 11 + k)
        # pocket SFX are the star of the pocket: peak ~0.8 x voice peak, faded to fit pocket + 0.25 s overlap
        lim = int((ev["pocket_s"] + 0.25) * SR)
        if len(x) > lim:
            x = x.copy()[:lim]
            f = min(len(x), int(0.12 * SR))
            x[-f:] *= np.linspace(1, 0, f)
        # loudness-match by RMS of the audible part (peak-normalising made alarms blare and geiger vanish)
        act = x[np.abs(x) > 0.02 * np.max(np.abs(x))]
        rms = float(np.sqrt(np.mean(act ** 2))) if len(act) else 1e-3
        target = (0.13 if ev["key"] in ("soft_boom",) else 0.17) * vpk
        target *= dsp.dbg(TRIM_DB.get(ev["key"], 0.0))             # sparse clicks read quieter than their RMS
        g = min(target / rms, 1.1 * vpk / (np.max(np.abs(x)) + 1e-9))
        put(x, ev["t"], g, pan=0.08 * ((k % 2) * 2 - 1))
    for sh in shots:
        if sh["id"] in whips:
            put(make_sfx("whoosh", 5), max(0.0, sh["start_s"] - 0.18), 0.30 * vpk / 0.45)

    mix = np.stack([v, v]) + bed + sfx
    f = int(0.15 * SR)
    mix[:, -f:] *= np.linspace(1.0, 0.0, f)
    mix = dsp.norm_to(mix, -14.0, mode="integrated")
    pk = dsp.dbg(-1.3)
    mix = np.tanh(mix / pk) * pk
    mix = dsp.norm_to(mix, -14.0, mode="integrated")
    mix = np.clip(mix, -pk, pk)
    dsp.write_wav(str(out_wav), mix, bits=16)
    return n / SR


def speech_share(vo: np.ndarray, thr_db: float = -38.0) -> float:
    win = int(0.02 * SR)
    e = np.sqrt(np.convolve(vo ** 2, np.ones(win) / win, mode="same") + 1e-12)
    return float(np.mean(20 * np.log10(e) > thr_db))


# ----------------------------------------------------------------------------- entry points
def parse_pockets(spec: str) -> Dict[str, Pocket]:
    out = {}
    for part in filter(None, spec.split(",")):
        sid, rest = part.split("=")
        key, dur = rest.split(":")
        out[sid.strip()] = (key.strip(), float(dur))
    return out


def demo(ep_id: str, pocket_spec: str) -> None:
    """Re-pace an episode that already went through the V9/V11 audio stage (vo48 + timings exist)."""
    out_dir = ROOT / "output/qa/v12_demo"
    out_dir.mkdir(parents=True, exist_ok=True)
    tim = json.loads((ROOT / f"output/v9_timings/{ep_id}_timings.json").read_text(encoding="utf-8"))
    words = json.loads((ROOT / f"output/v9_timings/{ep_id}_words.json").read_text(encoding="utf-8"))
    raw, sr = dsp.read_wav(str(ROOT / f"assets/audio/v9_vo48/{ep_id}_vo.wav"))
    assert sr == SR
    vo = raw[0]
    pockets = parse_pockets(pocket_spec)
    before_share = speech_share(vo)
    paced, shots, new_words, events = pace(vo, tim["shots"], words, pockets)
    total = len(paced) / SR + 0.25
    cut_shots(shots, total)
    dur = build_mix(ep_id, paced, shots, events, out_dir / f"{ep_id}_v12_paced_mix.wav")
    gaps = [b["s"] - a["e"] for a, b in zip(new_words, new_words[1:])]
    rep = {
        "episode": ep_id, "before_s": round(len(vo) / SR, 2), "after_s": round(dur, 2),
        "speech_share_before": round(before_share, 3), "speech_share_after": round(speech_share(paced), 3),
        "pauses_ge_0_3s": int(sum(g >= 0.3 for g in gaps)), "pockets": events,
        "pocket_total_s": round(sum(e["pocket_s"] for e in events), 2),
        "note": "DEMO on V11 narration: production V12 scripts must be ~20% shorter (~150 chars) so the paced cut fits 45 s",
    }
    (out_dir / f"{ep_id}_v12_demo.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in rep.items() if k != "pockets"}, ensure_ascii=False))


def main(eps: List[str]) -> None:
    """Production path for V12 episodes (shots carry `sfx`). Runs the V9 tighten/align stage first."""
    from tools import prepare_v9_audio as v9
    from src.knot_v9_scripts import V9_EPISODES

    v9.MAX_TOTAL_S = 999.0                                     # V9 stage only aligns; the V12 gate is below
    v9.main(eps)
    for ep_id in eps:
        spec = V9_EPISODES[ep_id]
        pockets = {sh["id"]: tuple(sh["sfx"]) for sh in spec["shots"] if sh.get("sfx")}
        whips = tuple(sh["id"] for sh in spec["shots"] if sh.get("whip"))
        tim = json.loads((v9.TIMING_DIR / f"{ep_id}_timings.json").read_text(encoding="utf-8"))
        words = json.loads((v9.TIMING_DIR / f"{ep_id}_words.json").read_text(encoding="utf-8"))
        raw, _ = dsp.read_wav(str(v9.VO48_DIR / f"{ep_id}_vo.wav"))
        paced, shots, new_words, events = pace(raw[0], tim["shots"], words, pockets)
        total = len(paced) / SR + 0.25
        cut_shots(shots, total)
        assert 5 <= len(events) <= 8, f"{ep_id}: {len(events)} SFX pockets (need 5-8)"
        pt = sum(e["pocket_s"] for e in events)
        assert 3.5 <= pt <= 6.0, f"{ep_id}: pocket total {pt:.2f}s (need 3.5-6.0)"
        assert total <= MAX_TOTAL_S, f"{ep_id}: {total:.2f}s > {MAX_TOTAL_S}s — trim narration, keep the pockets"
        share = speech_share(paced)
        assert share <= MAX_SPEECH_SHARE, f"{ep_id}: speech share {share:.2f} > {MAX_SPEECH_SHARE}"
        mix_wav = v9.MIX_DIR / f"{ep_id}_mix.wav"
        dur = build_mix(ep_id, paced, shots, events, mix_wav, whips)
        dsp.write_wav(str(v9.VO48_DIR / f"{ep_id}_vo.wav"), paced[None, :], bits=16)
        frames = int(round(dur * 30))
        shots[-1]["end_s"] = round(dur, 3)
        qa = []
        for i, sh in enumerate(shots):
            fa = 0 if i == 0 else qa[-1]["b"]
            fb = frames if i == len(shots) - 1 else max(fa + 18, int(round(sh["end_s"] * 30)))
            sh["frame_a"], sh["frame_b"] = fa, fb
            qa.append({"id": i + 1, "name": f"{sh['id']}_{sh['recipe']}", "a": fa, "b": fb, "note": sh["badge"]})
        (v9.TIMING_DIR / f"{ep_id}_words.json").write_text(json.dumps(new_words, ensure_ascii=False, indent=2), encoding="utf-8")
        (v9.TIMING_DIR / f"{ep_id}_shots.json").write_text(json.dumps({"shots": qa}, ensure_ascii=False, indent=2), encoding="utf-8")
        (v9.TIMING_DIR / f"{ep_id}_timings.json").write_text(json.dumps({
            "episode_id": ep_id, "duration_s": round(dur, 3), "fps": 30, "total_frames": frames,
            "shot_count": len(shots), "shots": shots, "sfx_pockets": events, "speech_share": round(share, 3),
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        mix, _ = dsp.read_wav(str(mix_wav))
        print(f"  [{ep_id}] V12 paced: {dur:.2f}s | pockets={len(events)} ({pt:.1f}s) | speech={share:.0%} | "
              f"LUFS={dsp.integrated(mix):.2f} TP={dsp.true_peak(mix):.2f}")
        cd = v9.CAP_DIR / ep_id
        cd.mkdir(parents=True, exist_ok=True)
        pr = subprocess.run([sys.executable, str(CAPTIONS_PY), str(v9.TIMING_DIR / f"{ep_id}_words.json"), str(cd),
                             "--w", "1080", "--h", "1920", "--fps", "30", "--max-width", "0.63", "--dur", f"{dur:.3f}"],
                            capture_output=True, text=True, check=True)
        assert not [ln for ln in pr.stdout.splitlines() if "WARNING" in ln], f"caption safe-zone warning on {ep_id}"
        write_srt_from_captions(cd / "captions.json", ROOT / "output" / f"{ep_id.lower().replace('-', '_')}_shorts.srt")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--demo":
        demo(args[1], args[2])
    else:
        main(args)
