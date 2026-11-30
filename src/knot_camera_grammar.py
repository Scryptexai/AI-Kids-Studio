"""
Knot Theory V9 — Camera Grammar (`src/knot_camera_grammar.py`)

V8 framed every shot with the same "3/4 medium" camera: builder direction, elevation clamped to 9-40 deg,
hero group auto-fitted to the same band. Every shot therefore *felt* like the same angle.

V9 gives each story shot an explicit cinematic camera move (`cam=` in the script) on top of the V6 auto-framer:

  hero_low     low angle looking UP at the subject (elev -4 deg), subject looms, slight push      -> danger / power
  top_down     near-overhead (74 deg) with a slow rotation                                       -> layout, spread, maps
  macro        telephoto close-up (fov 30), tighter fill, slow creep                             -> tiny detail
  push_in      steady dolly-in 118% -> 86%                                                       -> tension
  pull_reveal  start tight on a detail, pull back + rise to reveal the whole thing               -> scale / context
  orbit        60 deg arc around the subject                                                     -> 3D object showcase
  crane_up     elevation sweep 6 -> 48 deg                                                       -> reveal from ground level
  crane_down   elevation sweep 58 -> 12 deg                                                      -> arrive into the scene
  crash_zoom   fast fov punch (x0.68 in the first 18% of the shot) + decaying shake              -> impact / shock
  dutch        7 deg rolled horizon + slow push                                                  -> unease / panic
  track        lateral truck across the subject                                                  -> process / sequence
  ots          over-the-shoulder of the protagonist (`cam_anchor` object) looking at the subject -> "you are there"
  pov          eye-height, wide lens (fov 64) with hand-held bob                                 -> first-person stakes
  stage        locked stage framing (A/B poll and white-button CTA only)

`whip=True` on a shot adds a 0.22 s whip-pan entry (55 deg yaw snap + horizontal motion blur).
Post FX: dutch roll is rendered with a wider fov and rotated/cropped back, so framing is preserved exactly.
A subtle cinematic vignette is applied on every non-stage shot.

`validate_cam_plan` enforces the grammar per episode: no move repeated on consecutive shots, >= 8 distinct
moves, a high-impact hook move, >= 4 extreme-elevation shots, >= 3 whip-pan entries.
"""

from __future__ import annotations

import math
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image

Vec = Tuple[float, float, float]

MOVES: Dict[str, dict] = {
    "hero_low":    dict(elev=-4.0, fill=1.0, fov=52.0, dist=(1.04, 0.90), focus_y=0.47),
    "top_down":    dict(elev=74.0, fill=0.95, fov=44.0, yaw_sweep=(-12.0, 12.0)),
    "macro":       dict(fill=1.22, fov=30.0, dist=(1.0, 0.88)),
    "push_in":     dict(dist=(1.18, 0.86)),
    "pull_reveal": dict(dist=(0.62, 1.10), elev_sweep=(14.0, 30.0)),
    "orbit":       dict(fill=0.92, yaw_sweep=(-30.0, 30.0)),
    "crane_up":    dict(fill=0.92, elev_sweep=(6.0, 48.0)),
    "crane_down":  dict(fill=0.92, elev_sweep=(58.0, 12.0)),
    "crash_zoom":  dict(fill=0.80, fov_punch=0.68, shake=0.035),
    "dutch":       dict(roll=7.0, yaw_off=12.0, dist=(1.06, 0.94)),
    "track":       dict(fill=0.92, yaw_off=-15.0, truck=(-0.20, 0.20)),
    "ots":         dict(fov=46.0, handheld=0.010),
    "pov":         dict(elev=4.0, fov=64.0, dist=(1.0, 0.90), handheld=0.014, focus_y=0.45),
    "stage":       dict(),
}
IMPACT_HOOK = {"hero_low", "crash_zoom", "dutch", "push_in", "pov"}
EXTREME = {"hero_low", "top_down", "crane_up", "crane_down", "pov"}
WHIP_S = 0.22
WHIP_DEG = 55.0


def _ease(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def _lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def sph(eye: Sequence[float], tgt: Sequence[float]) -> Tuple[float, float, float]:
    v = np.asarray(eye, dtype=np.float64) - np.asarray(tgt, dtype=np.float64)
    horiz = math.hypot(v[0], v[2])
    yaw = math.atan2(v[2], v[0]) if horiz > 1e-5 else math.pi * 0.5
    elev = math.atan2(v[1], max(1e-5, horiz))
    return float(np.linalg.norm(v)), yaw, elev


def from_sph(tgt: Sequence[float], dist: float, yaw: float, elev: float) -> Vec:
    return (float(tgt[0] + dist * math.cos(elev) * math.cos(yaw)),
            float(tgt[1] + dist * math.sin(elev)),
            float(tgt[2] + dist * math.cos(elev) * math.sin(yaw)))


def _axes(dir_v: np.ndarray):
    fwd = -dir_v
    right = np.cross(fwd, np.array([0.0, 1.0, 0.0]))
    right /= max(1e-6, float(np.linalg.norm(right)))
    up = np.cross(right, fwd)
    return fwd, right, up


def base_elevation(mv: dict, builder_elev: float, elev_min: float, elev_max: float) -> float:
    """Elevation (rad) used for the static fit of a state."""
    if "elev" in mv:
        return math.radians(mv["elev"])
    if "elev_sweep" in mv:
        return math.radians(0.5 * (mv["elev_sweep"][0] + mv["elev_sweep"][1]))
    return min(elev_max, max(elev_min, builder_elev))


def frame_v9(raw: List[tuple], k: int, fb, move: str, focus_y: float, fill_x: float, fill_y: float,
             elev_min: float, elev_max: float) -> Tuple:
    """
    V6 auto-framer with the camera-grammar overrides (elevation, yaw offset, fill, lens).
    Keeps the builder's per-state animation (push/orbit) and solves distance from the 8 projected corners
    of the hero bounding box at the move's base direction, then places the group at `focus_y`.
    """
    mv = MOVES[move]
    mesh, eye, tgt, fov, _ = raw[k]
    fov = float(mv.get("fov", max(40.0, float(fov))))
    if fb is None:
        return mesh, eye, tgt, fov
    focus_y = float(mv.get("focus_y", focus_y))
    fx, fy = fill_x * mv.get("fill", 1.0), fill_y * mv.get("fill", 1.0)
    lo, hi = np.asarray(fb[0], dtype=np.float64), np.asarray(fb[1], dtype=np.float64)
    c = 0.5 * (lo + hi)
    tan_x = math.tan(math.radians(fov * 0.5))
    tan_y = tan_x * 16.0 / 9.0

    def direction(e, t):
        d, yaw, elev = sph(e, t)
        yaw += math.radians(mv.get("yaw_off", 0.0))
        el = base_elevation(mv, elev, elev_min, elev_max)
        return np.array([math.cos(el) * math.cos(yaw), math.sin(el), math.cos(el) * math.sin(yaw)]), d

    mid = raw[len(raw) // 2]
    dir_m, d_mid = direction(mid[1], mid[2])
    fwd, right, up = _axes(dir_m)
    d_fit = 0.5
    for cx in (lo[0], hi[0]):
        for cy_ in (lo[1], hi[1]):
            for cz in (lo[2], hi[2]):
                q = np.array([cx, cy_, cz]) - c
                zf = float(np.dot(q, fwd))
                d_fit = max(d_fit, abs(float(np.dot(q, right))) / (fx * tan_x) - zf, abs(float(np.dot(q, up))) / (fy * tan_y) - zf)
    scale = max(0.55, d_fit / max(0.3, d_mid))
    dir_v, d_k = direction(eye, tgt)
    dist = max(0.3, d_k) * scale
    t_new = np.asarray(tgt, dtype=np.float64) + 0.9 * (c - np.asarray(mid[2], dtype=np.float64))
    _, _, up_k = _axes(dir_v)
    t_new = t_new - up_k * ((0.5 - focus_y) * 2.0 * tan_y * dist)
    e_new = t_new + dir_v * dist
    return mesh, tuple(e_new), tuple(t_new), fov


def ots_camera(anchor_bounds, hero_c: Sequence[float], fov: float) -> Tuple[Vec, Vec, float]:
    """Over-the-shoulder: behind & above the anchor's shoulder line, looking at the hero centre."""
    lo, hi = np.asarray(anchor_bounds[0], dtype=np.float64), np.asarray(anchor_bounds[1], dtype=np.float64)
    head = np.array([0.5 * (lo[0] + hi[0]), hi[1] - 0.12 * (hi[1] - lo[1]), 0.5 * (lo[2] + hi[2])])
    hc = np.asarray(hero_c, dtype=np.float64)
    back = head - hc
    back[1] = 0.0
    n = float(np.linalg.norm(back))
    back = back / n if n > 1e-4 else np.array([0.0, 0.0, 1.0])
    side = np.cross(np.array([0.0, 1.0, 0.0]), back)
    size = max(0.6, float(np.linalg.norm(hi - lo)))
    eye = head + back * (0.55 * size) + side * (0.28 * size) + np.array([0.0, 0.18 * size, 0.0])
    tgt = hc + np.array([0.0, -0.05 * size, 0.0])
    return tuple(eye), tuple(tgt), fov


def apply_move(move: str, eye: Vec, tgt: Vec, fov: float, u: float, t: float, dur: float, whip: bool) -> Tuple[Vec, Vec, float, float, float]:
    """Time-varying part of the move. Returns (eye, tgt, fov, roll_deg, blur_strength)."""
    mv = MOVES[move]
    d, yaw, elev = sph(eye, tgt)
    eu = _ease(u)
    if "yaw_sweep" in mv:
        yaw += math.radians(_lerp(mv["yaw_sweep"][0], mv["yaw_sweep"][1], eu))
    if "elev_sweep" in mv:
        elev = math.radians(_lerp(mv["elev_sweep"][0], mv["elev_sweep"][1], eu))
    if "dist" in mv:
        d *= _lerp(mv["dist"][0], mv["dist"][1], eu)
    blur = 0.0
    ts = u * dur
    if whip and ts < WHIP_S:
        w = 1.0 - _ease(ts / WHIP_S)
        yaw += math.radians(WHIP_DEG) * w
        blur = w
    tgt_a = np.asarray(tgt, dtype=np.float64)
    if "fov_punch" in mv:
        fov = fov * _lerp(1.0, mv["fov_punch"], _ease(min(1.0, u / 0.18)))
    shake = mv.get("shake", 0.0) * max(0.0, 1.0 - u / 0.55) + mv.get("handheld", 0.0)
    if shake > 0.0:
        tgt_a = tgt_a + d * shake * np.array([math.sin(t * 23.0) + 0.5 * math.sin(t * 41.0), 0.7 * math.sin(t * 29.0 + 1.3), 0.6 * math.cos(t * 19.0)])
    e = np.asarray(from_sph(tgt_a, d, yaw, elev))
    if "truck" in mv:
        fwd, right, _ = _axes((e - tgt_a) / max(1e-6, float(np.linalg.norm(e - tgt_a))))
        off = right * (_lerp(mv["truck"][0], mv["truck"][1], eu) * d)
        e, tgt_a = e + off, tgt_a + off
    if e[1] < 0.3:  # never dive under the ground plane (and keep the near-plane hole out of frame)
        e[1] = 0.3
    return tuple(e), tuple(tgt_a), float(fov), float(mv.get("roll", 0.0)), blur


def roll_fov(fov: float, roll_deg: float, w: int = 1080, h: int = 1920) -> Tuple[float, float]:
    """Wider render fov + crop scale so that a rotated frame keeps the same framing without black corners."""
    if abs(roll_deg) < 1e-3:
        return fov, 1.0
    th = math.radians(abs(roll_deg))
    s = math.cos(th) + (h / float(w)) * math.sin(th)
    return math.degrees(2.0 * math.atan(s * math.tan(math.radians(fov * 0.5)))), s


_VIG: Dict[Tuple[int, int], np.ndarray] = {}


def _vignette(w: int, h: int, strength: float = 0.20) -> np.ndarray:
    key = (w, h)
    if key not in _VIG:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 * 0.9 + ((yy - h * 0.45) / (h / 2)) ** 2)
        _VIG[key] = (1.0 - strength * np.clip(r - 0.55, 0.0, 1.0) ** 1.4)[..., None].astype(np.float32)
    return _VIG[key]


def post_fx(rgb: np.ndarray, roll_deg: float, crop_s: float, blur: float, vignette: bool) -> np.ndarray:
    """Dutch roll (rotate + crop back), whip-pan motion smear, cinematic vignette."""
    h, w = rgb.shape[:2]
    out = rgb
    if abs(roll_deg) > 1e-3:
        im = Image.fromarray(out).rotate(roll_deg, resample=Image.BICUBIC)
        cw, ch = int(round(w / crop_s)), int(round(h / crop_s))
        x0, y0 = (w - cw) // 2, (h - ch) // 2
        out = np.asarray(im.crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.BICUBIC))
    if blur > 0.02:
        n = 2 + int(6 * blur)
        step = max(1, int(14 * blur))
        acc = out.astype(np.float32)
        for k in range(1, n):
            acc += np.roll(out, -k * step, axis=1).astype(np.float32)
        out = (acc / n).astype(np.uint8)
    if vignette:
        out = np.clip(out.astype(np.float32) * _vignette(w, h), 0, 255).astype(np.uint8)
    return np.ascontiguousarray(out)


def rotate_point(pt: Optional[Tuple[float, float]], roll_deg: float, crop_s: float, w: int = 1080, h: int = 1920):
    if pt is None or abs(roll_deg) < 1e-3:
        return pt
    th = math.radians(roll_deg)
    cx, cy_ = w / 2.0, h / 2.0
    dx, dy = pt[0] - cx, pt[1] - cy_
    # PIL rotates counter-clockwise for positive angles (image y points down)
    rx = dx * math.cos(th) + dy * math.sin(th)
    ry = -dx * math.sin(th) + dy * math.cos(th)
    return (cx + rx * crop_s, cy_ + ry * crop_s)


def validate_cam_plan(ep_id: str, shots: List[dict]) -> dict:
    cams = [s.get("cam", "auto") for s in shots]
    unknown = [c for c in cams if c not in MOVES]
    assert not unknown, f"{ep_id}: unknown camera moves {unknown}"
    story = [c for c in cams if c != "stage"]
    for a, b in zip(story, story[1:]):
        assert a != b, f"{ep_id}: camera move '{a}' repeated on consecutive shots"
    distinct = set(story)
    assert len(distinct) >= 8, f"{ep_id}: only {len(distinct)} distinct camera moves (< 8)"
    assert cams[0] in IMPACT_HOOK, f"{ep_id}: hook shot needs a high-impact move, got '{cams[0]}'"
    n_ext = sum(c in EXTREME for c in story)
    assert n_ext >= 4, f"{ep_id}: only {n_ext} extreme-elevation shots (< 4)"
    n_whip = sum(bool(s.get("whip")) for s in shots)
    assert n_whip >= 3, f"{ep_id}: only {n_whip} whip-pan entries (< 3)"
    for s in shots:
        if s.get("cam") == "ots":
            assert s.get("cam_anchor"), f"{ep_id}/{s.get('id')}: ots shot needs cam_anchor"
    return {"distinct_moves": len(distinct), "extreme_shots": n_ext, "whips": n_whip, "plan": cams}
