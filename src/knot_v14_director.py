"""
Knot Theory V14 director — "Bima Anak Kos" story Shorts (`src/knot_v14_director.py`).

No documentary HUD (no step badges / pointer callouts — that explainer chrome read as templated). The picture is the
story; on top only: a small series pill in the first seconds, captions (captions.py word-pop, --max-width 0.63), and
the animated WHITE SUBSCRIBE button during the poll + loop line.

    .venv/bin/python -m src.knot_v14_director BK-E1 --board      # storyboard from nominal timings
    .venv/bin/python -m src.knot_v14_director BK-E1 --render     # needs tools/prepare_v14_audio.py output
"""
from __future__ import annotations

import json
import math
import pathlib
import subprocess
import sys
from typing import Callable, Optional

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from src.knot_v14_story import EPISODES, SERIES, Ctx
from src.lidi.core import FONT_BOLD, H, W, Pen, Registry, cam_matrix, ease, post

ROOT = pathlib.Path(__file__).resolve().parents[1]
TIMING_DIR = ROOT / "output/v14_timings"
CAP_DIR = ROOT / "output/v14_captions"
MIX_DIR = ROOT / "assets/audio/v14_mix"
WHIP_S = 0.2


def camera(move: str, u: float, t: float, lt: float, dur: float, focus, whip: bool) -> dict:
    e = ease(u)
    z, rot, dx, dy = 1.0, 0.0, 0.0, 0.0
    if move == "push":
        z = 1.0 + 0.12 * e
    elif move == "crash":
        k = 1 - (1 - min(1.0, lt / 0.22)) ** 3
        z = 1.0 + 0.22 * k + 0.05 * e
        sh = max(0.0, 1.0 - lt / 0.4)
        dx, dy = 12 * sh * math.sin(t * 61), 9 * sh * math.cos(t * 53)
    elif move == "pull":
        z = 1.25 - 0.25 * ease(min(1.0, u * 1.4))
    elif move == "track":
        dx, z = 70 - 140 * e, 1.06
    elif move == "dutch":
        z, rot = 1.07 + 0.05 * e, 5.0 * e
    elif move == "shake":
        z = 1.04
        dx, dy = 8 * math.sin(t * 47), 6 * math.cos(t * 39)
    elif move == "macro":
        z = 1.3 + 0.1 * e
    elif move == "tilt":
        dy, z = 140 - 200 * e, 1.08
    elif move == "stage":
        z = 1.0 + 0.015 * math.sin(t * 0.8)
    dx += 4.0 * math.sin(t * 0.9) + 2.0 * math.sin(t * 2.3)      # hand-held life
    dy += 3.0 * math.cos(t * 0.7)
    blur = 0
    if whip and lt < WHIP_S:
        k = 1 - lt / WHIP_S
        dx += 460 * k * k
        blur = int(60 * k)
    return dict(zoom=z, rot=rot, anchor=focus, dx=dx, dy=dy, blur=blur)


# ---------------------------------------------------------------------------------------------- overlays
def _font(sz: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD, sz)


def draw_series_pill(img: Image.Image, ep: dict, t: float) -> None:
    if t > 3.2:
        return
    a = min(1.0, t / 0.25) * min(1.0, (3.2 - t) / 0.4)
    d = ImageDraw.Draw(img, "RGBA")
    txt = f"{SERIES}  ·  EP {ep['ep_no']}"
    f = _font(34)
    w = f.getlength(txt) + 56
    x0, y0 = 540 - w / 2, 268
    d.rounded_rectangle([x0, y0, x0 + w, y0 + 62], radius=31, fill=(16, 16, 20, int(215 * a)), outline=(245, 158, 11, int(255 * a)), width=4)
    d.text((540, y0 + 31), txt, font=f, fill=(255, 255, 255, int(255 * a)), anchor="mm")


def draw_subscribe(img: Image.Image, lt: float) -> None:
    """Animated WHITE SUBSCRIBE button + tapping hand (channel standard)."""
    k = min(1.0, lt / 0.3)
    if k <= 0:
        return
    d = ImageDraw.Draw(img, "RGBA")
    pulse = 1.0 + 0.05 * math.sin(lt * 9)
    w, h = 420 * pulse * (0.6 + 0.4 * k), 104 * pulse * (0.6 + 0.4 * k)
    cx, cy = 540, 1555
    d.rounded_rectangle([cx - w / 2 + 6, cy - h / 2 + 8, cx + w / 2 + 6, cy + h / 2 + 8], radius=int(h / 2), fill=(0, 0, 0, int(90 * k)))
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=int(h / 2), fill=(255, 255, 255, int(255 * k)),
                        outline=(16, 16, 20, int(255 * k)), width=5)
    px = cx - w / 2 + 62
    d.rounded_rectangle([px - 34, cy - 24, px + 34, cy + 24], radius=12, fill=(230, 30, 30, int(255 * k)))
    d.polygon([(px - 10, cy - 13), (px - 10, cy + 13), (px + 14, cy)], fill=(255, 255, 255, int(255 * k)))
    d.text((cx + 30, cy), "SUBSCRIBE", font=_font(int(46 * pulse)), fill=(16, 16, 20, int(255 * k)), anchor="mm")
    tap = abs(math.sin(lt * 4.5))
    hx, hy = cx + w / 2 - 50, cy + 30 + 26 * tap
    d.ellipse([hx - 30, hy - 10, hx + 30, hy + 60], fill=(230, 180, 140, int(255 * k)), outline=(16, 16, 20, int(255 * k)), width=4)
    d.rounded_rectangle([hx - 12, hy - 60, hx + 12, hy + 10], radius=12, fill=(230, 180, 140, int(255 * k)), outline=(16, 16, 20, int(255 * k)), width=4)


# ---------------------------------------------------------------------------------------------- frame
class StoryFrame:
    def __init__(self, ep_id: str, env: Optional[Callable[[float], float]] = None):
        self.ep_id = ep_id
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

    def frame(self, s_idx: int, t: float, start: float, end: float, n: int) -> Image.Image:
        img, _ = self.raw(s_idx, t, start, end)
        im = Image.fromarray(img)
        draw_series_pill(im, self.ep, t)
        if s_idx >= n - 2:
            draw_subscribe(im, t - start if s_idx == n - 2 else 1.0 + t - start)
        return im


def nominal(ep_id: str) -> list:
    out, t = [], 0.0
    for sh in EPISODES[ep_id]["shots"]:
        d = 0.7 + 0.065 * len(sh["text"])
        out.append(dict(start_s=t, end_s=t + d))
        t += d
    return out


def board(ep_id: str, at: float = 0.7, cols: int = 5, tw: int = 300) -> pathlib.Path:
    sf = StoryFrame(ep_id)
    tim = nominal(ep_id)
    th = int(tw * H / W)
    n = len(tim)
    rows = (n + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 40)), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    for i, sh in enumerate(tim):
        t = sh["start_s"] + at * (sh["end_s"] - sh["start_s"])
        im = sf.frame(i, t, sh["start_s"], sh["end_s"], n).resize((tw, th))
        x, y = (i % cols) * tw, (i // cols) * (th + 40)
        sheet.paste(im, (x, y))
        d.text((x + 6, y + th + 6), f"{i + 1:02d} {EPISODES[ep_id]['shots'][i]['text'][:30]}", fill=(230, 230, 230), font=_font(15))
    out = ROOT / "output/qa/v14" / f"{ep_id}_board_{int(at * 100)}.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=88)
    return out


# ---------------------------------------------------------------------------------------------- render
def vo_envelope(ep_id: str) -> Callable[[float], float]:
    """Mouth-open curve from the paced VO (lip-flap on quoted lines)."""
    import wave
    wav = ROOT / "assets/audio/v14_vo48" / f"{ep_id}_vo.wav"
    with wave.open(str(wav)) as w:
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
          "-map", "[vout]", "-map", "2:a:0", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
          "-r", str(fps), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", "-shortest", str(tmp)]
    proc = subprocess.Popen(ff, stdin=subprocess.PIPE)
    sf = StoryFrame(ep_id, vo_envelope(ep_id))
    n = len(shots)
    thumb_t = shots[0]["start_s"] + 0.75 * (shots[0]["end_s"] - shots[0]["start_s"])
    s_idx = 0
    for f in range(total):
        t = f / fps
        while s_idx + 1 < n and t >= shots[s_idx + 1]["start_s"]:
            s_idx += 1
        im = sf.frame(s_idx, t, shots[s_idx]["start_s"], shots[s_idx]["end_s"], n)
        if abs(t - thumb_t) < 0.5 / fps:
            th, _ = sf.raw(0, t, shots[0]["start_s"], shots[0]["end_s"])
            ti = Image.fromarray(th)
            d = ImageDraw.Draw(ti, "RGBA")
            f64 = _font(72)
            hook = EPISODES[ep_id]["hook"]
            d.rounded_rectangle([40, 120, 1040, 260], radius=30, fill=(16, 16, 20, 235), outline=(245, 158, 11, 255), width=6)
            d.text((540, 190), hook, font=f64 if f64.getlength(hook) < 960 else _font(56), fill=(255, 255, 255), anchor="mm")
            ti.save(thumb, quality=92)
        proc.stdin.write(np.asarray(im.convert("RGB")).tobytes())
        if f % 300 == 0:
            print(f"  [{ep_id}] frame {f}/{total} shot {s_idx + 1}/{n}", flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg failed")
    tmp.replace(out)
    info = dict(episode_id=ep_id, story_version="v14_bima_anak_kos", master_mp4=str(out), thumbnail_jpg=str(thumb),
                duration_s=tim["duration_s"], total_frames=total, fps=fps, shots=n, unique_objects=len(sf.ids),
                objects=sorted(sf.ids), camera_plan=[s["cam"] for s in EPISODES[ep_id]["shots"]])
    qa = ROOT / "output/qa" / ep_id
    qa.mkdir(parents=True, exist_ok=True)
    (qa / "v14_render_info.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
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
