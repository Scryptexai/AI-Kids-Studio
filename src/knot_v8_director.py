"""
Knot Theory V8 HOT-topic Shorts Director (`src/knot_v8_director.py`)

Same render core as V6/V7 (14 animated geometry sub-states per shot, continuous auto-framed camera,
captions colorkey + -14 LUFS mix in a single ffmpeg pass). V8 layer:
  - scenes come from `src.knot_v8_scenes` (`scene` name + `p_range` animation window per story shot)
  - FRAME 1 = the danger moment: NO "KNOT THEORY" channel banner and NO pointer callout on shot 1, only the
    <= 5-word `hook_banner` scroll-stopper (big, high-contrast, accent outline)
  - boundary beats raise the amber "BATAS AKURASI" badge (inherited from V6OverlayArtist)
  - A/B comment card from `cta_question`, pulsing WHITE SUBSCRIBE button on the loop line
"""

from __future__ import annotations

import json
import math
import pathlib
import subprocess
from typing import Dict, Optional

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import src.knot_v6_director as v6
from src.knot_v6_director import (
    EP_STYLE, FILL_Y, FOCUS_Y, FONT_BOLD, MIN_OBJECTS, MIN_SHOTS, ShotStateCache, V6OverlayArtist,
    _ease_io, _hex_rgba, _wrap, auto_frame, render_frame,
)
from src.knot_v8_scenes import build_v8_scene
from src.knot_v8_scripts import V8_EPISODES
from src.renderer3d import SceneRenderer

TIMING_DIR = "output/v8_timings"

for _ep, _spec in V8_EPISODES.items():
    EP_STYLE[_ep] = {"accent": _spec["accent"], "sub": _spec["sub"], "bg": _spec["bg"]}


class V8OverlayArtist(V6OverlayArtist):
    def __init__(self, ep_id: str, w: int = 1080, h: int = 1920):  # noqa: D401 - no super(): V6 reads V6_EPISODES
        self.ep = V8_EPISODES[ep_id]
        self.style = EP_STYLE[ep_id]
        self.acc = _hex_rgba(self.style["accent"])
        self.w, self.h = w, h
        self.f_cat = ImageFont.truetype(FONT_BOLD, 22)
        self.f_hook = ImageFont.truetype(FONT_BOLD, 38)
        self.f_call = ImageFont.truetype(FONT_BOLD, 29)
        self.f_ptr = ImageFont.truetype(FONT_BOLD, 24)
        self.f_q = ImageFont.truetype(FONT_BOLD, 28)
        self.f_opt = ImageFont.truetype(FONT_BOLD, 22)
        self.f_btn = ImageFont.truetype(FONT_BOLD, 32)
        self.f_big = ImageFont.truetype(FONT_BOLD, 64)
        self.q, self.opt_a, self.opt_b = v6.parse_ab_options(self.ep["cta_question"])

    def draw(self, rgb: np.ndarray, shot: dict, idx: int, n: int, u: float, t: float, proj) -> Image.Image:
        if idx != 0:
            return super().draw(rgb, shot, idx, n, u, t, proj)
        # Shot 1: danger already on screen; only the <= 5-word scroll-stopper, no channel banner / pointer.
        pil = Image.fromarray(rgb)
        dr = ImageDraw.Draw(pil, "RGBA")
        lines = _wrap(self.ep["hook_banner"], self.f_big, 740)
        pop = 1.0 if t > 0.12 else _ease_io(t / 0.12)
        hh = 44 + 78 * len(lines)
        y0 = 176
        x0, x1 = 64, 882
        shake = int(4 * math.sin(t * 40.0) * max(0.0, 1.0 - t / 0.6))
        dr.rounded_rectangle([x0 + shake, y0, x1 + shake, y0 + hh], radius=26, fill=(11, 18, 34, int(236 * pop)), outline=self.acc[:3] + (int(255 * pop),), width=6)
        for li, ln in enumerate(lines):
            tw = self.f_big.getlength(ln)
            tx = (x0 + x1) / 2 - tw / 2 + shake
            dr.text((tx + 3, y0 + 22 + li * 78 + 3), ln, font=self.f_big, fill=(0, 0, 0, int(160 * pop)))
            dr.text((tx, y0 + 22 + li * 78), ln, font=self.f_big, fill=(255, 255, 255, int(255 * pop)))
        return pil


class V8ShotStateCache(ShotStateCache):
    """Story shot -> V8 scene builder sampled inside the story shot's animation window."""

    def __init__(self, ep_id: str):
        super().__init__(ep_id)
        self.story = V8_EPISODES[ep_id]["shots"]

    def load(self, shot_idx: int) -> None:
        if shot_idx == self.idx:
            return
        self.idx = shot_idx
        st = self.story[shot_idx]
        p0, p1 = (float(x) for x in st["p_range"])
        n = v6.N_STATES
        raw = []
        for k in range(n + 1):
            p = p0 + (p1 - p0) * (k / float(n))
            mesh, eye, tgt, fov, reg = build_v8_scene(self.ep_id, st["scene"], p)
            self.episode_ids |= reg.ids
            raw.append((mesh, eye, tgt, fov, reg))
        mid_reg = raw[n // 2][4]
        fb = mid_reg.focus_bounds(list(st["objects"]))
        fy, fill_y = (0.34, 0.30) if st["recipe"] in ("ab_poll_stage", "comment_wave") else (FOCUS_Y, FILL_Y)
        self.states = [auto_frame(raw, k, fb, fy, fill_y) + (len(raw[k][4].ids),) for k in range(n + 1)]
        self.focus = fb
        self.mid_reg = mid_reg


def load_timing(root: pathlib.Path, ep_id: str) -> dict:
    timing = json.loads((root / TIMING_DIR / f"{ep_id}_timings.json").read_text(encoding="utf-8"))
    assert int(timing["shot_count"]) >= MIN_SHOTS, f"{ep_id}: only {timing['shot_count']} shots (< {MIN_SHOTS})"
    story = V8_EPISODES[ep_id]["shots"]
    assert [s["id"] for s in timing["shots"]] == [s["id"] for s in story], f"{ep_id}: timings out of sync with V8 script"
    assert [s["scene"] for s in timing["shots"]] == [s["scene"] for s in story], f"{ep_id}: scene list changed, re-run prepare_v8_audio"
    return timing


def render_v8_episode(ep_id: str, root: pathlib.Path, out_mp4: Optional[pathlib.Path] = None) -> dict:
    timing = load_timing(root, ep_id)
    shots = timing["shots"]
    fps = int(timing["fps"])
    total = int(timing["total_frames"])
    mix_wav = root / "assets/audio/v8_mix" / f"{ep_id}_mix.wav"
    cap_mp4 = root / "output/v8_captions" / ep_id / "captions_green.mp4"
    out_mp4 = out_mp4 or (root / "output" / f"{ep_id}_master.mp4")
    thumb = root / "upload/thumbs" / f"{ep_id}_thumbnail.jpg"
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    thumb.parent.mkdir(parents=True, exist_ok=True)

    renderer = SceneRenderer(out_w=1080, out_h=1920, ssaa=0.80, shadow_res=640)
    artist = V8OverlayArtist(ep_id)
    cache = V8ShotStateCache(ep_id)

    tmp = out_mp4.with_suffix(".tmp.mp4")
    ff = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(fps), "-i", "-",
        "-i", str(cap_mp4), "-i", str(mix_wav),
        "-filter_complex", "[1:v]colorkey=0x00FF00:0.24:0.0,format=rgba[cap];[0:v][cap]overlay=0:0:shortest=1[vout]",
        "-map", "[vout]", "-map", "2:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(fps),
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest", str(tmp),
    ]
    proc = subprocess.Popen(ff, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    hero = 1  # the payoff / disaster beat right after the hook
    thumb_f = int(round(0.5 * (shots[hero]["start_s"] + shots[hero]["end_s"]) * fps))
    per_shot_objs: Dict[str, int] = {}
    s_idx = 0
    for f in range(total):
        t = f / float(fps)
        while s_idx + 1 < len(shots) and f >= int(shots[s_idx]["frame_b"]):
            s_idx += 1
        img, raw, nobj = render_frame(renderer, artist, cache, ep_id, shots, s_idx, t)
        per_shot_objs[shots[s_idx]["id"]] = nobj
        if f == thumb_f:
            th = Image.fromarray(raw)
            td = ImageDraw.Draw(th, "RGBA")
            acc = _hex_rgba(EP_STYLE[ep_id]["accent"])
            f64 = ImageFont.truetype(FONT_BOLD, 64)
            lines = _wrap(V8_EPISODES[ep_id]["hook_banner"], f64, 900)
            td.rounded_rectangle([48, 96, 1032, 150 + 80 * len(lines)], radius=28, fill=(11, 18, 34, 236), outline=acc, width=6)
            for li, ln in enumerate(lines):
                td.text((540 - f64.getlength(ln) / 2, 120 + li * 80), ln, font=f64, fill=(255, 255, 255, 255))
            th.save(thumb, quality=92)
        proc.stdin.write(img.tobytes())
        if f % 150 == 0:
            print(f"  [{ep_id}] frame {f}/{total} shot {s_idx + 1}/{len(shots)}", flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg failed for {ep_id}")
    tmp.replace(out_mp4)

    n_unique = len(cache.episode_ids)
    assert n_unique >= MIN_OBJECTS, f"{ep_id}: only {n_unique} unique 3D objects (< {MIN_OBJECTS})"
    info = {
        "episode_id": ep_id, "story_version": "v8_hot_hooks", "master_mp4": str(out_mp4),
        "thumbnail_jpg": str(thumb), "duration_s": timing["duration_s"], "total_frames": total, "fps": fps,
        "shots": len(shots), "unique_objects": n_unique, "objects_per_shot": per_shot_objs,
    }
    qa_dir = root / "output/qa" / ep_id
    qa_dir.mkdir(parents=True, exist_ok=True)
    (qa_dir / "v8_render_info.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    return info


def render_storyboard(ep_id: str, root: pathlib.Path, out_jpg: pathlib.Path, cols: int = 6, tile_w: int = 270) -> pathlib.Path:
    """Mid-shot contact sheet (HUD on, captions off) for visual inspection."""
    timing = load_timing(root, ep_id)
    shots = timing["shots"]
    renderer = SceneRenderer(out_w=1080, out_h=1920, ssaa=0.5, shadow_res=384)
    artist = V8OverlayArtist(ep_id)
    cache = V8ShotStateCache(ep_id)
    tile_h = int(tile_w * 16 / 9)
    rows = math.ceil(len(shots) / cols)
    sheet = Image.new("RGB", (cols * tile_w, rows * (tile_h + 26)), (8, 12, 22))
    sd = ImageDraw.Draw(sheet)
    f_lbl = ImageFont.truetype(FONT_BOLD, 15)
    for i, s in enumerate(shots):
        t = 0.55 * float(s["start_s"]) + 0.45 * float(s["end_s"])
        img, _, nobj = render_frame(renderer, artist, cache, ep_id, shots, i, t)
        tile = img.resize((tile_w, tile_h), Image.LANCZOS)
        x, y = (i % cols) * tile_w, (i // cols) * (tile_h + 26)
        sheet.paste(tile, (x, y))
        sd.text((x + 6, y + tile_h + 4), f"{s['id']} {s['scene'][:14]} {nobj}o", font=f_lbl, fill=(226, 232, 240))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=88)
    return out_jpg


if __name__ == "__main__":
    import sys

    v6.N_STATES = 2
    root = pathlib.Path(__file__).resolve().parents[1]
    for ep in sys.argv[1:]:
        print(render_storyboard(ep, root, root / "output/qa" / ep / "v8_storyboard.jpg"))
