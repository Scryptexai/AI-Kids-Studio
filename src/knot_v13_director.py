"""
Knot Theory V13 director — Lidi Sinematik 2D (`src/knot_v13_director.py`).

Reuses the V9/V12 pipeline end to end (timings, paced VO + SFX pockets, captions, -14 LUFS mix, V9 HUD: hook banner,
step badge, pointer callout, A/B poll card, white SUBSCRIBE button) and swaps only the picture: every frame is drawn by
`src/knot_v13_scenes.py` through a 2D camera that maps the V9 camera-grammar names to 2D moves.

    .venv/bin/python -m src.knot_v13_director KT-N1 [...] --board      # storyboard (works before audio exists)
    .venv/bin/python -m src.knot_v13_director KT-N1 [...] --qa         # density QA (needs timings)
    .venv/bin/python -m src.knot_v13_director KT-N1 [...] --render     # master mp4 + thumbnail
"""
from __future__ import annotations

import importlib
import json
import math
import pathlib
import subprocess
import sys
from typing import Dict, Optional

import numpy as np
from PIL import Image, ImageDraw, ImageFont

importlib.import_module("src.knot_v13_scripts")      # registers KT-N1..N3 before the V9 director builds EP_STYLE
import src.knot_v9_director as v9d                    # noqa: E402
from src.knot_v13_scenes import PALETTE, SCENES       # noqa: E402
from src.knot_v6_director import FONT_BOLD, _hex_rgba, _wrap   # noqa: E402
from src.knot_v9_scripts import V9_EPISODES          # noqa: E402
from src.lidi.core import H, W, Pen, Registry, cam_matrix, dust, ease, gradient, post, project   # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
WHIP_S = 0.22
CENTER = (540.0, 820.0)


def cam2d(move: str, u: float, t: float, dur: float, whip: bool, ptr) -> dict:
    """2D reading of the V9 camera grammar: zoom/rotation about an anchor + pan, all eased over the shot."""
    e = ease(u)
    z, rot, dx, dy, anchor = 1.0, 0.0, 0.0, 0.0, CENTER
    if move == "push_in":
        z, anchor = 1.0 + 0.11 * e, ptr
    elif move == "pull_reveal":
        z, anchor = 1.32 - 0.32 * ease(min(1.0, u * 1.3)), ptr
    elif move == "crash_zoom":
        k = 1 - (1 - min(1.0, u / 0.18)) ** 3
        z, anchor = 1.0 + 0.28 * k + 0.04 * e, ptr
        sh = max(0.0, 1.0 - u / 0.35)
        dx, dy = 10 * sh * math.sin(t * 60), 8 * sh * math.cos(t * 50)
    elif move == "hero_low":
        z, dy, anchor = 1.12 - 0.05 * e, 90 * (1 - e), (540.0, 1150.0)
    elif move == "top_down":
        z, rot = 1.04 + 0.06 * e, -4.0 + 3.0 * e
    elif move == "crane_up":
        dy = -80 + 150 * e
    elif move == "crane_down":
        dy = 90 - 160 * e
    elif move == "track":
        dx = 90 - 180 * e
        z = 1.03
    elif move == "dutch":
        z, rot = 1.06 + 0.06 * e, 6.0 + 1.5 * e
    elif move == "orbit":
        dx, rot, z = 60 - 120 * e, -2.0 + 4.0 * e, 1.05
    elif move == "macro":
        z, anchor = 1.55 + 0.1 * e, ptr
        dx, dy = 6 * math.sin(t * 1.3), 4 * math.cos(t * 1.1)
    elif move == "pov":
        z = 1.1
        dx, dy, rot = 7 * math.sin(t * 2.3) + 3 * math.sin(t * 5.1), 6 * math.cos(t * 1.9), 0.6 * math.sin(t * 1.7)
    elif move == "stage":
        z = 1.0 + 0.01 * math.sin(t * 0.8)
    # slow life on every shot (also keeps the frozen-frame gate happy)
    dx += 3.0 * math.sin(t * 0.9)
    dy += 2.0 * math.cos(t * 0.7)
    blur = 0
    if whip:
        tw = u * dur
        if tw < WHIP_S:
            k = 1 - tw / WHIP_S
            dx += 420 * k * k
            blur = int(70 * k)
    return dict(zoom=z, rot=rot, anchor=anchor, dx=dx, dy=dy, blur=blur)


class LidiFrame:
    def __init__(self, ep_id: str):
        self.ep = ep_id
        self.story = V9_EPISODES[ep_id]["shots"]
        self.bg = PALETTE[ep_id]
        self.artist = v9d.ARTISTS.get(ep_id, v9d.V9OverlayArtist)(ep_id)
        self.ids: set = set()

    def raw(self, s_idx: int, u: float, t: float, dur: float, hud: bool = True, p_override: Optional[float] = None):
        st = self.story[s_idx]
        sc = SCENES[self.ep][st["scene"]]
        p0, p1 = st["p_range"]
        p = p0 + (p1 - p0) * u if p_override is None else p_override
        cam = cam2d(st["cam"], u, t, dur, bool(st.get("whip")), sc["ptr"])
        M = cam_matrix(cam["zoom"], cam["rot"], cam["anchor"], cam["dx"], cam["dy"])
        reg = Registry()
        P = Pen(gradient(*self.bg).copy(), M, reg)
        sc["fn"](P, p, t)
        img = P.finish()
        dust(img, t)
        img = post(img, cam["blur"], vignette=True)
        self.ids |= set(reg.boxes)
        return img, M, reg

    def frame(self, shot: dict, s_idx: int, n: int, t: float) -> tuple:
        dur = max(0.05, float(shot["end_s"]) - float(shot["start_s"]))
        u = max(0.0, min(1.0, (t - float(shot["start_s"])) / dur))
        img, M, reg = self.raw(s_idx, u, t, dur)
        st = self.story[s_idx]
        proj = project(M, SCENES[self.ep][st["scene"]]["ptr"]) if st["ptr"][1] else None
        proj = (int(proj[0]), int(proj[1])) if proj else None
        out = self.artist.draw(img, st, s_idx, n, u, t, proj)
        return out, img, reg, M


def load_timing(ep_id: str) -> dict:
    return v9d.load_timing(ROOT, ep_id)


def nominal_shots(ep_id: str) -> list:
    shots, t = [], 0.0
    for st in V9_EPISODES[ep_id]["shots"]:
        d = 1.2 + 0.055 * len(st["text"])
        shots.append({"id": st["id"], "start_s": t, "end_s": t + d})
        t += d
    return shots


def render_board(ep_id: str, at: float = 0.5, out: Optional[pathlib.Path] = None, cols: int = 5, tile_w: int = 270) -> pathlib.Path:
    try:
        shots = load_timing(ep_id)["shots"]
    except Exception:
        shots = nominal_shots(ep_id)
    lf = LidiFrame(ep_id)
    tile_h = int(tile_w * 16 / 9)
    rows = math.ceil(len(shots) / cols)
    sheet = Image.new("RGB", (cols * tile_w, rows * (tile_h + 26)), (8, 12, 22))
    sd = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(FONT_BOLD, 15)
    for i, s in enumerate(shots):
        t = (1 - at) * s["start_s"] + at * s["end_s"]
        img, _, _, _ = lf.frame(s, i, len(shots), t)
        x, y = (i % cols) * tile_w, (i // cols) * (tile_h + 26)
        sheet.paste(img.resize((tile_w, tile_h), Image.LANCZOS), (x, y))
        st = lf.story[i]
        sd.text((x + 6, y + tile_h + 4), f"{st['id']} {st['cam']} {st['scene'][:14]}", font=f, fill=(226, 232, 240))
    out = out or ROOT / "output/qa" / ep_id / f"v13_storyboard_{int(at * 100)}.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=88)
    return out


SAFE = (0, 250, W, 1700)


def qa_density(ep_id: str, samples=(0.4, 0.65, 0.9)) -> dict:
    """Every narrated (hero) object must be drawn with its bbox centre on screen once it has popped in (u >= 0.4:
    objects appear as they are said, so the first 40 % of a shot may still be building)."""
    shots = load_timing(ep_id)["shots"]
    lf = LidiFrame(ep_id)
    per, fails = [], []
    for i, s in enumerate(shots):
        st = lf.story[i]
        hero = list(SCENES[ep_id][st["scene"]]["hero"])
        dur = s["end_s"] - s["start_s"]
        if st["p_range"][1] < 1.0:          # split scene: objects that only pop in during a LATER split are not ours
            here = set(lf.raw(i, 1.0, s["end_s"], dur)[2].boxes)
            hero = [o for o in hero if o in here]
        ok_n, tot = 0, 0
        cov = []
        for a in samples:
            _, M, reg = lf.raw(i, a, s["start_s"] + a * dur, dur)
            area = 0.0
            for oid in hero:
                tot += 1
                b = reg.boxes.get(oid)
                if b is None:
                    fails.append(f"{st['id']}:{oid} not drawn @u={a}")
                    continue
                cx, cy = project(M, ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2))
                if SAFE[0] <= cx <= SAFE[2] and SAFE[1] <= cy <= SAFE[3]:
                    ok_n += 1
                else:
                    fails.append(f"{st['id']}:{oid} off-screen ({cx:.0f},{cy:.0f}) @u={a}")
            for b in reg.boxes.values():
                x0, y0 = project(M, (b[0], b[1]))
                x1, y1 = project(M, (b[2], b[3]))
                area += max(0, min(W, x1) - max(0, x0)) * max(0, min(1300, y1) - max(250, y0))
            cov.append(min(1.0, area / (W * 1050)))
        per.append({"shot": st["id"], "onscreen_ratio": ok_n / max(1, tot), "coverage": float(np.mean(cov))})
    res = {
        "episode_id": ep_id, "shots": len(shots), "unique_objects": len(lf.ids),
        "min_onscreen_ratio": min(p["onscreen_ratio"] for p in per), "mean_coverage": float(np.mean([p["coverage"] for p in per])),
        "fails": fails[:20], "per_shot": per,
    }
    res["pass"] = res["shots"] >= 20 and res["unique_objects"] >= 50 and res["min_onscreen_ratio"] >= 1.0
    return res


def render_episode(ep_id: str) -> dict:
    timing = load_timing(ep_id)
    shots, fps, total = timing["shots"], int(timing["fps"]), int(timing["total_frames"])
    mix_wav = ROOT / "assets/audio/v9_mix" / f"{ep_id}_mix.wav"
    cap_mp4 = ROOT / "output/v9_captions" / ep_id / "captions_green.mp4"
    out_mp4 = ROOT / "output" / f"{ep_id}_master.mp4"
    thumb = ROOT / "upload/thumbs" / f"{ep_id}_thumbnail.jpg"
    thumb.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_mp4.with_suffix(".tmp.mp4")
    ff = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
        "-i", str(cap_mp4), "-i", str(mix_wav),
        "-filter_complex", "[1:v]colorkey=0x00FF00:0.24:0.0,format=rgba[cap];[0:v][cap]overlay=0:0:shortest=1[vout]",
        "-map", "[vout]", "-map", "2:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(fps),
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", "-shortest", str(tmp),
    ]
    proc = subprocess.Popen(ff, stdin=subprocess.PIPE)
    lf = LidiFrame(ep_id)
    thumb_f = int(round(0.6 * (shots[0]["start_s"] + shots[0]["end_s"]) * fps))
    s_idx = 0
    for f in range(total):
        t = f / fps
        while s_idx + 1 < len(shots) and f >= int(shots[s_idx]["frame_b"]):
            s_idx += 1
        img, raw, _, _ = lf.frame(shots[s_idx], s_idx, len(shots), t)
        if f == thumb_f:
            th = Image.fromarray(raw)
            td = ImageDraw.Draw(th, "RGBA")
            acc = _hex_rgba(V9_EPISODES[ep_id]["accent"])
            f64 = ImageFont.truetype(FONT_BOLD, 64)
            lines = _wrap(V9_EPISODES[ep_id]["hook_banner"], f64, 900)
            td.rounded_rectangle([48, 96, 1032, 150 + 80 * len(lines)], radius=28, fill=(11, 18, 34, 236), outline=acc, width=6)
            for li, ln in enumerate(lines):
                td.text((540 - f64.getlength(ln) / 2, 120 + li * 80), ln, font=f64, fill=(255, 255, 255, 255))
            th.save(thumb, quality=92)
        proc.stdin.write(np.asarray(img.convert("RGB")).tobytes())
        if f % 300 == 0:
            print(f"  [{ep_id}] frame {f}/{total} shot {s_idx + 1}/{len(shots)}", flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg failed for {ep_id}")
    tmp.replace(out_mp4)
    info = {"episode_id": ep_id, "story_version": "v13_lidi_sains_survival", "master_mp4": str(out_mp4),
            "thumbnail_jpg": str(thumb), "duration_s": timing["duration_s"], "total_frames": total, "fps": fps,
            "shots": len(shots), "unique_objects": len(lf.ids), "camera_plan": [s["cam"] for s in lf.story]}
    qa_dir = ROOT / "output/qa" / ep_id
    qa_dir.mkdir(parents=True, exist_ok=True)
    (qa_dir / "v13_render_info.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    return info


if __name__ == "__main__":
    eps = [a for a in sys.argv[1:] if not a.startswith("--")]
    for ep in eps:
        if "--render" in sys.argv:
            print(render_episode(ep))
        elif "--qa" in sys.argv:
            r = qa_density(ep)
            print(f"[{'PASS' if r['pass'] else 'FAIL'} density {ep}] shots={r['shots']} unique={r['unique_objects']} "
                  f"min_onscreen={r['min_onscreen_ratio']:.2f} coverage={r['mean_coverage']:.2f} fails={r['fails']}")
        else:
            for at in [float(a.split("=")[1]) for a in sys.argv if a.startswith("--at=")] or [0.5]:
                print(render_board(ep, at))
    _: Dict = {}
