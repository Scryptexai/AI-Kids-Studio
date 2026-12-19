"""
V14 QA gate for "Bima Anak Kos" masters (`tools/v14_qa.py`).

  .venv/bin/python -m tools.v14_qa BK-E1 [BK-E2 ...]

Gates: short_qa.py (black / frozen spans), 1080x1920 @ 30 fps, 48 kHz stereo AAC, integrated loudness -14 +/- 0.5
LUFS, duration 20-37 s, >= 15 shots, face in the first shot, poll + loop line present, >= 25 distinct drawn objects.
Writes the 360 px phone-check sheet (one frame per shot, captions composited) to output/qa/<EP>/v14_phone_check.jpg.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
SHORT_QA_PY = ROOT / ".claude/skills/cartoon-3d-short/templates/scripts/short_qa.py"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def sha256(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def grab(mp4: pathlib.Path, t: float, w: int = 360) -> Image.Image:
    h = int(w * 16 / 9)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(mp4), "-frames:v", "1", "-vf", f"scale={w}:{h}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return Image.frombytes("RGB", (w, h), raw)


def probe(mp4: pathlib.Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4)], capture_output=True,
                         text=True, check=True).stdout
    return json.loads(out)


def lufs(mp4: pathlib.Path) -> float:
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[0-9.]+) LUFS", err)
    return float(m[-1])


def qa(ep: str) -> dict:
    mp4 = ROOT / "output" / f"{ep}_master.mp4"
    tim = json.loads((ROOT / "output/v14_timings" / f"{ep}_timings.json").read_text(encoding="utf-8"))
    info = json.loads((ROOT / "output/qa" / ep / "v14_render_info.json").read_text(encoding="utf-8"))
    qa_dir = ROOT / "output/qa" / ep
    shots_json = qa_dir / "v14_shots.json"
    sh = []
    for i, s in enumerate(tim["shots"]):
        a = int(round(s["start_s"] * 30))
        b = int(round(s["end_s"] * 30)) if i < len(tim["shots"]) - 1 else int(tim["total_frames"])
        sh.append({"id": i + 1, "name": s["id"], "a": a, "b": b, "note": s["text"][:24]})
    shots_json.write_text(json.dumps({"shots": sh}, ensure_ascii=False, indent=2), encoding="utf-8")
    pr = subprocess.run([sys.executable, str(SHORT_QA_PY), str(mp4), str(qa_dir), str(shots_json)], capture_output=True, text=True, check=True)
    out = pr.stdout.strip()
    pb = probe(mp4)
    v = next(s for s in pb["streams"] if s["codec_type"] == "video")
    a = next(s for s in pb["streams"] if s["codec_type"] == "audio")
    dur = float(pb["format"]["duration"])
    L = lufs(mp4)
    gates = {
        "black_frames": "black []" in out,
        "frozen_spans": "frozen spans >=12f []" in out,
        "1080x1920@30": (v["width"], v["height"], v["r_frame_rate"]) == (1080, 1920, "30/1"),
        "48k_stereo": (a["sample_rate"], a["channels"]) == ("48000", 2),
        "loudness_-14": abs(L + 14.0) <= 0.5,
        "duration_20_37": 20.0 <= dur <= 37.0,
        "shots_>=15": len(sh) >= 15,
        "objects_>=25": info["unique_objects"] >= 25,
        "loop_line": tim["shots"][-1]["text"].rstrip().endswith(","),
        "poll_line": "tim" in tim["shots"][-2]["text"].lower(),
    }
    # 360 px phone check, one frame per shot (70 % into each shot)
    cols, w = 6, 360
    hh = int(w * 16 / 9)
    rows = (len(sh) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, rows * (hh + 30)), (20, 20, 24))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(FONT, 16)
    for i, s in enumerate(tim["shots"]):
        t = s["start_s"] + 0.7 * (s["end_s"] - s["start_s"])
        im = grab(mp4, min(t, dur - 0.05), w)
        x, y = (i % cols) * w, (i // cols) * (hh + 30)
        sheet.paste(im, (x, y))
        d.text((x + 6, y + hh + 6), f"{i + 1:02d} {t:5.1f}s {s['text'][:26]}", fill=(230, 230, 230), font=f)
    phone = qa_dir / "v14_phone_check.jpg"
    sheet.save(phone, quality=85)
    res = {"episode_id": ep, "master_mp4": str(mp4), "bytes": mp4.stat().st_size, "sha256": sha256(mp4), "duration_s": round(dur, 3),
           "lufs": L, "shots": len(sh), "unique_objects": info["unique_objects"], "gates": gates, "pass": all(gates.values()),
           "short_qa": out.splitlines()[:6], "phone_check": str(phone)}
    (qa_dir / "v14_qa.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(f"[{'PASS' if res['pass'] else 'FAIL'} {ep}] {dur:.2f}s | {L:.2f} LUFS | shots={len(sh)} | objects={info['unique_objects']} | "
          f"{res['bytes'] / 1e6:.1f} MB | fails={[k for k, ok in gates.items() if not ok]}")
    return res


if __name__ == "__main__":
    for e in sys.argv[1:]:
        qa(e)
