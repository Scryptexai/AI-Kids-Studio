"""
Knot Theory V9 Director (`src/knot_v9_director.py`) — V8 story/overlay layer + cinematic Camera Grammar

Render core is unchanged (V6 animated geometry sub-states, captions colorkey, -14 LUFS mix in one ffmpeg pass).
New in V9 (see `src/knot_camera_grammar.py`):
  - every story shot is framed by its own camera move (`cam`): low angle, top-down, macro, orbit, crane,
    crash zoom, dutch, track, over-the-shoulder, POV ... instead of the single V8 "3/4 medium" framing
  - whip-pan entries (`whip=True`) with motion smear, dutch roll with fov compensation, cinematic vignette
  - HUD pointer projection follows the rolled / cropped frame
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
from src.knot_camera_grammar import MOVES, apply_move, frame_v9, ots_camera, post_fx, roll_fov, rotate_point
from src.knot_v6_director import (
    ELEV_MAX, ELEV_MIN, EP_STYLE, FILL_X, FILL_Y, FOCUS_Y, FONT_BOLD, MIN_OBJECTS, MIN_SHOTS, ShotStateCache, _drift,
    _hex_rgba, _wrap,
)
from src.knot_v8_director import V8OverlayArtist
from src.knot_v9_scenes import SCENE_META, build_v9_scene
from src.knot_v9_scripts import V9_EPISODES
from src.renderer3d import SceneRenderer

TIMING_DIR = "output/v9_timings"

for _ep, _spec in V9_EPISODES.items():
    EP_STYLE[_ep] = {"accent": _spec["accent"], "sub": _spec["sub"], "bg": _spec["bg"]}


class V9OverlayArtist(V8OverlayArtist):
    def __init__(self, ep_id: str, w: int = 1080, h: int = 1920):  # noqa: D401 - mirrors V8 init on V9 episodes
        self.ep = V9_EPISODES[ep_id]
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


# Optional per-episode overlay class (e.g. the Obby kids pilot registers its own HUD in src/obby_director.py).
ARTISTS: Dict[str, type] = {}


class V9ShotStateCache(ShotStateCache):
    """Story shot -> V9 scene builder, framed by the shot's camera-grammar move."""

    def __init__(self, ep_id: str):
        super().__init__(ep_id)
        self.story = V9_EPISODES[ep_id]["shots"]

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
            mesh, eye, tgt, fov, reg = build_v9_scene(self.ep_id, st["scene"], p)
            self.episode_ids |= reg.ids
            raw.append((mesh, eye, tgt, fov, reg))
        mid_reg = raw[n // 2][4]
        meta = SCENE_META[self.ep_id][st["scene"]]
        fb = mid_reg.focus_bounds(list(meta.get("frame") or st["objects"]))   # V12: optional framing subset
        if fb is not None and meta.get("frame_shrink"):                        # V12: crop wide sets (x/z only)
            c_ = 0.5 * (np.asarray(fb[0]) + np.asarray(fb[1]))
            k_ = np.array([meta["frame_shrink"], 1.0, meta["frame_shrink"]])
            fb = (c_ + (np.asarray(fb[0]) - c_) * k_, c_ + (np.asarray(fb[1]) - c_) * k_)
        move = st["cam"]
        stage = st["recipe"] in ("ab_poll_stage", "comment_wave", "cta_white_stage") or move == "stage"
        fy, fill_y = (0.34, 0.30) if st["recipe"] in ("ab_poll_stage", "comment_wave") else (FOCUS_Y, FILL_Y)
        if stage:
            self.states = [v6.auto_frame(raw, k, fb, fy, fill_y) + (len(raw[k][4].ids),) for k in range(n + 1)]
        elif SCENE_META[self.ep_id][st["scene"]].get("lock_cam"):
            fov_m = float(MOVES[move].get("fov", 46.0)) if move == "pov" else None
            self.states = [(raw[k][0], raw[k][1], raw[k][2], fov_m or float(raw[k][3]), len(raw[k][4].ids)) for k in range(n + 1)]
        elif move == "ots":
            ab = mid_reg.object_bounds(st["cam_anchor"])
            assert ab is not None, f"{self.ep_id}/{st['id']}: ots anchor '{st['cam_anchor']}' not in scene"
            hc = 0.5 * (np.asarray(fb[0]) + np.asarray(fb[1]))
            eye, tgt, fov = ots_camera(ab, hc, 46.0)
            self.states = [(raw[k][0], eye, tgt, fov, len(raw[k][4].ids)) for k in range(n + 1)]
        else:
            self.states = [frame_v9(raw, k, fb, move, fy, FILL_X, fill_y, ELEV_MIN, ELEV_MAX) + (len(raw[k][4].ids),) for k in range(n + 1)]
        self.focus = fb
        self.mid_reg = mid_reg
        self.move = "stage" if stage else move
        self.whip = bool(st.get("whip")) and not stage


def camera_at(cache: V9ShotStateCache, s: dict, t: float):
    """Final camera for time t inside timing shot s: (mesh, eye, tgt, fov_render, roll, crop, blur, nobj, u)."""
    dur = max(0.05, float(s["end_s"]) - float(s["start_s"]))
    u = max(0.0, min(1.0, (t - float(s["start_s"])) / dur))
    mesh, eye, tgt, fov, nobj = cache.at(u)
    eye = _drift(eye, tgt, t, u)
    eye, tgt, fov, roll, blur = apply_move(cache.move, eye, tgt, fov, u, t, dur, cache.whip)
    fov_r, crop = roll_fov(fov, roll)
    return mesh, eye, tgt, fov_r, roll, crop, blur, nobj, u


def render_frame_v9(renderer: SceneRenderer, artist: V9OverlayArtist, cache: V9ShotStateCache, ep_id: str, shots: list, s_idx: int, t: float):
    s = shots[s_idx]
    cache.load(s_idx)
    mesh, eye, tgt, fov_r, roll, crop, blur, nobj, u = camera_at(cache, s, t)
    bg_top, bg_bot = EP_STYLE[ep_id]["bg"]
    rgb = renderer.render(mesh, cam_pos=eye, cam_target=tgt, fov_x_deg=fov_r, bg_top=bg_top, bg_bot=bg_bot)
    rgb = post_fx(rgb, roll, crop, blur, vignette=cache.move != "stage")
    proj = renderer.project_point(tuple(s["ptr"][0]), eye, tgt, fov_r) if s.get("ptr") else None
    proj = rotate_point(proj, roll, crop)
    return artist.draw(rgb, s, s_idx, len(shots), u, t, proj), rgb, nobj


def load_timing(root: pathlib.Path, ep_id: str) -> dict:
    timing = json.loads((root / TIMING_DIR / f"{ep_id}_timings.json").read_text(encoding="utf-8"))
    assert int(timing["shot_count"]) >= MIN_SHOTS, f"{ep_id}: only {timing['shot_count']} shots (< {MIN_SHOTS})"
    story = V9_EPISODES[ep_id]["shots"]
    assert [s["id"] for s in timing["shots"]] == [s["id"] for s in story], f"{ep_id}: timings out of sync with V9 script"
    assert [s["scene"] for s in timing["shots"]] == [s["scene"] for s in story], f"{ep_id}: scene list changed, re-run prepare_v9_audio"
    return timing


def render_v9_episode(ep_id: str, root: pathlib.Path, out_mp4: Optional[pathlib.Path] = None) -> dict:
    timing = load_timing(root, ep_id)
    shots = timing["shots"]
    fps = int(timing["fps"])
    total = int(timing["total_frames"])
    mix_wav = root / "assets/audio/v9_mix" / f"{ep_id}_mix.wav"
    cap_mp4 = root / "output/v9_captions" / ep_id / "captions_green.mp4"
    out_mp4 = out_mp4 or (root / "output" / f"{ep_id}_master.mp4")
    thumb = root / "upload/thumbs" / f"{ep_id}_thumbnail.jpg"
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    thumb.parent.mkdir(parents=True, exist_ok=True)

    renderer = SceneRenderer(out_w=1080, out_h=1920, ssaa=0.80, shadow_res=640)
    artist = ARTISTS.get(ep_id, V9OverlayArtist)(ep_id)
    cache = V9ShotStateCache(ep_id)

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

    thumb_f = int(round(0.6 * (shots[0]["start_s"] + shots[0]["end_s"]) * fps))  # the danger frame itself
    per_shot_objs: Dict[str, int] = {}
    s_idx = 0
    for f in range(total):
        t = f / float(fps)
        while s_idx + 1 < len(shots) and f >= int(shots[s_idx]["frame_b"]):
            s_idx += 1
        img, raw, nobj = render_frame_v9(renderer, artist, cache, ep_id, shots, s_idx, t)
        per_shot_objs[shots[s_idx]["id"]] = nobj
        if f == thumb_f:
            th = Image.fromarray(raw)
            td = ImageDraw.Draw(th, "RGBA")
            acc = _hex_rgba(EP_STYLE[ep_id]["accent"])
            f64 = ImageFont.truetype(FONT_BOLD, 64)
            lines = _wrap(V9_EPISODES[ep_id]["hook_banner"], f64, 900)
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
        "episode_id": ep_id, "story_version": "v9_camera_grammar", "master_mp4": str(out_mp4),
        "thumbnail_jpg": str(thumb), "duration_s": timing["duration_s"], "total_frames": total, "fps": fps,
        "shots": len(shots), "unique_objects": n_unique, "objects_per_shot": per_shot_objs,
        "camera_plan": [s["cam"] for s in V9_EPISODES[ep_id]["shots"]],
    }
    qa_dir = root / "output/qa" / ep_id
    qa_dir.mkdir(parents=True, exist_ok=True)
    (qa_dir / "v9_render_info.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    return info


def render_storyboard(ep_id: str, root: pathlib.Path, out_jpg: pathlib.Path, cols: int = 6, tile_w: int = 270,
                      at: float = 0.5, shots_only: Optional[list] = None) -> pathlib.Path:
    """Contact sheet (HUD on, captions off) at fraction `at` of each shot, labelled with the camera move."""
    timing = load_timing(root, ep_id)
    shots = timing["shots"]
    renderer = SceneRenderer(out_w=1080, out_h=1920, ssaa=0.5, shadow_res=384)
    artist = ARTISTS.get(ep_id, V9OverlayArtist)(ep_id)
    cache = V9ShotStateCache(ep_id)
    idxs = [i for i in range(len(shots)) if not shots_only or shots[i]["id"] in shots_only]
    tile_h = int(tile_w * 16 / 9)
    rows = math.ceil(len(idxs) / cols)
    sheet = Image.new("RGB", (cols * tile_w, rows * (tile_h + 26)), (8, 12, 22))
    sd = ImageDraw.Draw(sheet)
    f_lbl = ImageFont.truetype(FONT_BOLD, 15)
    for j, i in enumerate(idxs):
        s = shots[i]
        t = (1.0 - at) * float(s["start_s"]) + at * float(s["end_s"])
        img, _, nobj = render_frame_v9(renderer, artist, cache, ep_id, shots, i, t)
        tile = img.resize((tile_w, tile_h), Image.LANCZOS)
        x, y = (j % cols) * tile_w, (j // cols) * (tile_h + 26)
        sheet.paste(tile, (x, y))
        sd.text((x + 6, y + tile_h + 4), f"{s['id']} {cache.move}{'+W' if cache.whip else ''} {s['scene'][:10]} {nobj}o", font=f_lbl, fill=(226, 232, 240))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=88)
    return out_jpg


if __name__ == "__main__":
    import sys

    v6.N_STATES = 2
    root = pathlib.Path(__file__).resolve().parents[1]
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    at = 0.5
    for a in sys.argv[1:]:
        if a.startswith("--at="):
            at = float(a.split("=", 1)[1])
    only = None
    for a in sys.argv[1:]:
        if a.startswith("--shots="):
            only = a.split("=", 1)[1].split(",")
    for ep in args:
        suffix = "" if at == 0.5 and not only else f"_{int(at * 100)}" + ("_sel" if only else "")
        print(render_storyboard(ep, root, root / "output/qa" / ep / f"v9_storyboard{suffix}.jpg", at=at, shots_only=only))
