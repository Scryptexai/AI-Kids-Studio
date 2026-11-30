"""
Prepare V9 camera-grammar Shorts audio: tighten + tempo-safe VO (30-45 s), DP shot timings, -14.0 LUFS
48 kHz sound-designed mixes and `captions` skill word-pop clips (`--max-width 0.63`).

Clone of `tools/prepare_v7_audio.py` driven by `src.knot_v9_scripts.V9_EPISODES`; writes `v9_*` dirs.
V8 differences: tighter 0.12 s breaths, 44.6 s VO cap (atempo <= 1.16), short 0.25 s tail so the loop
line ("Karena suatu hari nanti,") flows straight back into the hook on replay.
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

import dsp  # type: ignore
from src.knot_v9_scripts import V9_EPISODE_ORDER, V9_EPISODES
from tools.prepare_v5_audio import (
    CAPTIONS_PY,
    align_clauses_to_islands,
    detect_speech_islands,
    split_beat_clauses,
    words_from_clause_spans,
    write_srt_from_captions,
)
from tools.prepare_v6_audio import build_v6_mix

VO_DIR = ROOT / "assets/audio/v9_vo"
VO48_DIR = ROOT / "assets/audio/v9_vo48"
MIX_DIR = ROOT / "assets/audio/v9_mix"
TIMING_DIR = ROOT / "output/v9_timings"
CAP_DIR = ROOT / "output/v9_captions"
VO_CAP_S = 44.6
MAX_TOTAL_S = 45.5

for d in (VO48_DIR, MIX_DIR, TIMING_DIR, CAP_DIR):
    d.mkdir(parents=True, exist_ok=True)


def tighten_vo(src: pathlib.Path, dst: pathlib.Path, target_max_s: float = VO_CAP_S, breath_s: float = 0.12) -> float:
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(src), "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(dst)], check=True)
    _, islands = detect_speech_islands(dst, noise_db=-38.0, min_sil=0.16)
    raw, sr = dsp.read_wav(str(dst))
    mono = raw[0]
    pieces = []
    gap = np.zeros(int(breath_s * sr), dtype=np.float64)
    for k, (s, e) in enumerate(islands):
        i0 = max(0, int((s - 0.025) * sr))
        i1 = min(len(mono), int((e + 0.025) * sr))
        seg = mono[i0:i1].copy()
        fn = min(240, len(seg) // 4)
        if fn > 8:
            seg[:fn] *= np.linspace(0.0, 1.0, fn)
            seg[-fn:] *= np.linspace(1.0, 0.0, fn)
        pieces.append(seg)
        if k < len(islands) - 1:
            pieces.append(gap)
    tight = np.concatenate(pieces) if pieces else mono
    dsp.write_wav(str(dst), tight[None, :], bits=16)
    d = len(tight) / sr
    if d > target_max_s:
        tempo = min(1.16, d / (target_max_s - 0.2))
        tmp = dst.with_suffix(".tempo.wav")
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(dst), "-af", f"atempo={tempo:.4f}", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(tmp)], check=True)
        tmp.replace(dst)
        raw, sr = dsp.read_wav(str(dst))
        d = raw.shape[1] / sr
    return d


def build_v9_mix(ep_id: str, vo_wav: pathlib.Path, shots: list[dict], out_wav: pathlib.Path) -> float:
    """V6 mix chain: hook impact on shot 1, thuds on failure beats, chime on reveal/relief beats, CTA click."""
    staged = []
    for sh in shots:
        rec = sh["recipe"]
        if rec.startswith(("reveal_twist", "relief", "climax", "solution")) or sh.get("closing"):
            rec = "chime_oh_jadi_sfx"          # SFX key only (the V6 chime); no spoken phrase involved
        staged.append({**sh, "recipe": rec})
    dur = build_v6_mix(ep_id, vo_wav, staged, out_wav)
    # trim the 0.45 s V6 tail to 0.25 s for a tighter loop
    raw, sr = dsp.read_wav(str(out_wav))
    cut = raw.shape[1] - int(0.20 * sr)
    mix = raw[:, :cut]
    fade_n = int(0.12 * sr)
    mix[:, -fade_n:] *= np.linspace(1.0, 0.0, fade_n)
    dsp.write_wav(str(out_wav), mix, bits=16)
    return mix.shape[1] / sr


def main(only: list[str] | None = None) -> None:
    eps = [e for e in V9_EPISODE_ORDER if not only or e in only]
    for ep_id in eps:
        spec = V9_EPISODES[ep_id]
        vo48 = VO48_DIR / f"{ep_id}_vo.wav"
        for breath in (0.12, 0.10, 0.08):
            d_vo = tighten_vo(VO_DIR / f"{ep_id}_vo.wav", vo48, breath_s=breath)
            if d_vo <= VO_CAP_S + 0.05:
                break
        print(f"  [{ep_id}] tightened VO = {d_vo:.2f}s (breath {breath:.2f}s)")
        vo_dur, islands = detect_speech_islands(vo48, noise_db=-38.0, min_sil=0.09)

        clauses: list[dict] = []
        for s_idx, sh in enumerate(spec["shots"]):
            clauses.extend(split_beat_clauses(s_idx, sh["text"]))
        spans = align_clauses_to_islands(clauses, islands)
        words = words_from_clause_spans(clauses, spans)

        raw_shots = []
        for s_idx, sh in enumerate(spec["shots"]):
            s_spans = [sp for cl, sp in zip(clauses, spans) if cl["beat_idx"] == s_idx]
            raw_shots.append({
                "index": s_idx, "id": sh["id"], "recipe": sh["recipe"], "badge": sh["Badge"], "text": sh["text"],
                "ptr": [list(sh["ptr"][0]), sh["ptr"][1]], "objects": sh["objects"], "scene": sh["scene"],
                "p_range": sh["p_range"], "boundary": sh["boundary"], "closing": sh["closing"],
                "speech_start_s": round(s_spans[0][0], 3), "speech_end_s": round(s_spans[-1][1], 3),
            })

        total_dur = round(vo_dur + 0.25, 3)
        assert total_dur <= MAX_TOTAL_S, f"{ep_id} exceeds V9 45 s target: {total_dur}s"
        for i, rs in enumerate(raw_shots):
            if i == 0:
                rs["start_s"] = 0.0
            else:
                cut = round(0.5 * (raw_shots[i - 1]["speech_end_s"] + rs["speech_start_s"]), 3)
                if cut - raw_shots[i - 1]["start_s"] < 0.80:
                    cut = round(raw_shots[i - 1]["start_s"] + 0.85, 3)
                raw_shots[i - 1]["end_s"] = cut
                rs["start_s"] = cut
        raw_shots[-1]["end_s"] = total_dur

        mix_wav = MIX_DIR / f"{ep_id}_mix.wav"
        actual_dur = build_v9_mix(ep_id, vo48, raw_shots, mix_wav)
        raw_shots[-1]["end_s"] = round(actual_dur, 3)
        total_frames = int(round(actual_dur * 30))

        qa_shots = []
        for i, rs in enumerate(raw_shots):
            fa = 0 if i == 0 else qa_shots[-1]["b"]
            fb = total_frames if i == len(raw_shots) - 1 else max(fa + 18, int(round(rs["end_s"] * 30)))
            rs["frame_a"], rs["frame_b"] = fa, fb
            qa_shots.append({"id": i + 1, "name": f"{rs['id']}_{rs['recipe']}", "a": fa, "b": fb, "note": rs["badge"]})

        (TIMING_DIR / f"{ep_id}_words.json").write_text(json.dumps(words, ensure_ascii=False, indent=2), encoding="utf-8")
        (TIMING_DIR / f"{ep_id}_shots.json").write_text(json.dumps({"shots": qa_shots}, ensure_ascii=False, indent=2), encoding="utf-8")
        (TIMING_DIR / f"{ep_id}_timings.json").write_text(json.dumps({
            "episode_id": ep_id, "duration_s": round(actual_dur, 3), "fps": 30, "total_frames": total_frames,
            "shot_count": len(raw_shots), "shots": raw_shots,
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        mix, _ = dsp.read_wav(str(mix_wav))
        print(f"  [{ep_id}] final={actual_dur:.2f}s | LUFS={dsp.integrated(mix):.2f} | TP={dsp.true_peak(mix):.2f}")

    for ep_id in eps:
        tp = json.loads((TIMING_DIR / f"{ep_id}_timings.json").read_text(encoding="utf-8"))
        cd = CAP_DIR / ep_id
        cd.mkdir(parents=True, exist_ok=True)
        pr = subprocess.run([sys.executable, str(CAPTIONS_PY), str(TIMING_DIR / f"{ep_id}_words.json"), str(cd),
                             "--w", "1080", "--h", "1920", "--fps", "30", "--max-width", "0.63", "--dur", f"{tp['duration_s']:.3f}"],
                            capture_output=True, text=True, check=True)
        warns = [ln for ln in pr.stdout.splitlines() if "WARNING" in ln]
        print(f"  [captions {ep_id}] shots={tp['shot_count']} | dur={tp['duration_s']}s | warnings={len(warns)}")
        assert not warns, f"Safe-zone caption warning on {ep_id}: {warns}"
        write_srt_from_captions(cd / "captions.json", ROOT / "output" / f"{ep_id.lower().replace('-', '_')}_shorts.srt")


if __name__ == "__main__":
    main(sys.argv[1:] or None)
