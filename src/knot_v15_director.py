"""
Knot Theory V15 director — long complete "Bima Anak Kos" stories (`src/knot_v15_director.py`).

Reuses the V14 camera grammar. Overlays: series + episode title pill in the first 3.5 s, captions (captions.py
word-pop, --max-width 0.63) and the WHITE SUBSCRIBE button only over the final shot (after the story has ended).
No poll card, no loop line.

    .venv/bin/python -m src.knot_v15_director BK-01 --board [--at=0.3]   # storyboard from nominal timings
    .venv/bin/python -m src.knot_v15_director BK-01 --render             # needs tools/prepare_v15_audio.py output
"""
from __future__ import annotations

import json
import math
import pathlib
import subprocess
import sys
import wave
from typing import Callable, Optional

import numpy as np
from PIL import Image, ImageDraw

from src.knot_v14_director import _font, camera, draw_subscribe
from src.knot_v15_story import EPISODES, SERIES, Ctx
from src.lidi.core import H, W, Pen, Registry, cam_matrix, post

ROOT = pathlib.Path(__file__).resolve().parents[1]
TIMING_DIR = ROOT / "output/v15_timings"
CAP_DIR = ROOT / "output/v15_captions"
MIX_DIR = ROOT / "assets/audio/v15_mix"
VO48 = ROOT / "assets/audio/v15_vo48"


def draw_title(img: Image.Image, ep: dict, t: float) -> None:
    if t > 3.5:
        return
    a = min(1.0, t / 0.25) * min(1.0, (3.5 - t) / 0.4)
    d = ImageDraw.Draw(img, "RGBA")
    f1, f2 = _font(30), _font(50)
    t1, t2 = f"{SERIES}  ·  EP {ep['ep_no']}", ep["title"].upper()
    w = max(f1.getlength(t1), f2.getlength(t2)) + 70
    x0, y0 = 540 - w / 2, 250
    d.rounded_rectangle([x0, y0, x0 + w, y0 + 128], radius=30, fill=(16, 16, 20, int(220 * a)), outline=(245, 158, 11, int(255 * a)), width=4)
    d.text((540, y0 + 34), t1, font=f1, fill=(245, 180, 60, int(255 * a)), anchor="mm")
    d.text((540, y0 + 88), t2, font=f2, fill=(255, 255, 255, int(255 * a)), anchor="mm")


class StoryFrame:
    def __init__(self, ep_id: str, env: Optional[Callable[[float], float]] = None):
        self.ep = EPISODES[ep_id]
        self.shots = self.ep["shots"]
        self.env = env or (lambda t: 0.5 + 0.5 * math.sin(t * 22))
        self.ids: set = set()

    def raw(self, s_idx: int, t: float, start: float, end: float):
        sh = self.shots[s_idx]
        dur = max(0.05, end - start)
        lt = max(0.0, t - start)
        u = min(1.0, lt / dur)
        cam = camera(sh["cam"], u, t, lt, dur, sh["focus"], sh.get("whip", False))
        M = cam_matrix(cam["zoom"], cam["rot"], cam["anchor"], cam["dx"], cam["dy"])
        reg = Registry()
        P = Pen(np.full((H, W, 3), 230, np.uint8), M, reg)
        sh["fn"](P, Ctx(u=u, t=t, lt=lt, dur=dur, talker=sh["talker"], env=self.env))
        img = post(P.finish(), cam["blur"], vignette=True)
        self.ids |= set(reg.boxes)
        return img, reg

    def frame(self, s_idx: int, t: float, start: float, end: float, n: int, total: float) -> Image.Image:
        img, _ = self.raw(s_idx, t, start, end)
        im = Image.fromarray(img)
        draw_title(im, self.ep, t)
        if s_idx == n - 1:
            draw_subscribe(im, t - start - 0.6 * (end - start) + 0.0)
        return im


def nominal(ep_id: str) -> list:
    out, t = [], 0.0
    for sh in EPISODES[ep_id]["shots"]:
        d = 0.9 + 0.062 * len(sh["text"])
        out.append(dict(start_s=t, end_s=t + d))
        t += d
    return out


def board(ep_id: str, at: float = 0.7, cols: int = 8, tw: int = 240) -> pathlib.Path:
    sf = StoryFrame(ep_id)
    tim = nominal(ep_id)
    th = int(tw * H / W)
    n = len(tim)
    rows = (n + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 34)), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    for i, sh in enumerate(tim):
        t = sh["start_s"] + at * (sh["end_s"] - sh["start_s"])
        im = sf.frame(i, t, sh["start_s"], sh["end_s"], n, tim[-1]["end_s"]).resize((tw, th))
        x, y = (i % cols) * tw, (i // cols) * (th + 34)
        sheet.paste(im, (x, y))
        d.text((x + 4, y + th + 5), f"{i + 1:02d} {EPISODES[ep_id]['shots'][i]['text'][:24]}", fill=(230, 230, 230), font=_font(13))
    out = ROOT / "output/qa/v15" / f"{ep_id}_board_{int(at * 100)}.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=85)
    return out


def vo_envelope(ep_id: str) -> Callable[[float], float]:
    with wave.open(str(VO48 / f"{ep_id}_vo.wav")) as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0
        if w.getnchannels() > 1:
            x = x.reshape(-1, w.getnchannels()).mean(1)
    hop = sr // 30
    n = len(x) // hop
    rms = np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1))
    ref = np.percentile(rms[rms > 1e-4], 90) if np.any(rms > 1e-4) else 1.0
    env = np.clip((rms / ref - 0.12) * 1.4, 0, 1)

    def f(t: float) -> float:
        i = int(t * 30)
        if i < 0 or i >= len(env):
            return 0.0
        return float(env[i]) * (0.75 + 0.25 * math.sin(t * 37))
    return f


def render(ep_id: str) -> dict:
    tim = json.loads((TIMING_DIR / f"{ep_id}_timings.json").read_text(encoding="utf-8"))
    shots, fps, total = tim["shots"], 30, int(tim["total_frames"])
    mix = MIX_DIR / f"{ep_id}_mix.wav"
    cap = CAP_DIR / ep_id / "captions_green.mp4"
    out = ROOT / "output" / f"{ep_id}_master.mp4"
    thumb = ROOT / "upload/thumbs" / f"{ep_id}_thumbnail.jpg"
    thumb.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp.mp4")
    ff = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
          "-i", "-", "-i", str(cap), "-i", str(mix),
          "-filter_complex", "[1:v]colorkey=0x00FF00:0.24:0.0,format=rgba[cap];[0:v][cap]overlay=0:0:shortest=1[vout]",
          "-map", "[vout]", "-map", "2:a:0", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
          "-r", str(fps), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", "-shortest", str(tmp)]
    proc = subprocess.Popen(ff, stdin=subprocess.PIPE)
    sf = StoryFrame(ep_id, vo_envelope(ep_id))
    n = len(shots)
    th_idx = EPISODES[ep_id].get("thumb_shot", 22)
    thumb_t = shots[th_idx]["start_s"] + 0.6 * (shots[th_idx]["end_s"] - shots[th_idx]["start_s"])
    s_idx = 0
    for f in range(total):
        t = f / fps
        while s_idx + 1 < n and t >= shots[s_idx + 1]["start_s"]:
            s_idx += 1
        im = sf.frame(s_idx, t, shots[s_idx]["start_s"], shots[s_idx]["end_s"], n, tim["duration_s"])
        if abs(t - thumb_t) < 0.5 / fps:
            th, _ = sf.raw(th_idx, t, shots[th_idx]["start_s"], shots[th_idx]["end_s"])
            ti = Image.fromarray(th)
            d = ImageDraw.Draw(ti, "RGBA")
            hook = EPISODES[ep_id]["hook"]
            d.rounded_rectangle([40, 120, 1040, 260], radius=30, fill=(16, 16, 20, 235), outline=(245, 158, 11, 255), width=6)
            f64 = _font(72)
            d.text((540, 190), hook, font=f64 if f64.getlength(hook) < 960 else _font(56), fill=(255, 255, 255), anchor="mm")
            ti.save(thumb, quality=92)
        proc.stdin.write(np.asarray(im.convert("RGB")).tobytes())
        if f % 600 == 0:
            print(f"  [{ep_id}] frame {f}/{total} shot {s_idx + 1}/{n}", flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg failed")
    tmp.replace(out)
    info = dict(episode_id=ep_id, story_version="v15_bima_anak_kos_long", master_mp4=str(out), thumbnail_jpg=str(thumb),
                duration_s=tim["duration_s"], total_frames=total, fps=fps, shots=n, unique_objects=len(sf.ids),
                objects=sorted(sf.ids), camera_plan=[s["cam"] for s in EPISODES[ep_id]["shots"]])
    qa = ROOT / "output/qa" / ep_id
    qa.mkdir(parents=True, exist_ok=True)
    (qa / "v15_render_info.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    return info


if __name__ == "__main__":
    eps = [a for a in sys.argv[1:] if not a.startswith("--")]
    for ep in eps:
        if "--render" in sys.argv:
            r = render(ep)
            print({k: v for k, v in r.items() if k != "objects"})
        else:
            for at in [float(a.split("=")[1]) for a in sys.argv if a.startswith("--at=")] or [0.7]:
                print(board(ep, at))
