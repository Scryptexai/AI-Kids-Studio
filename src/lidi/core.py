"""
Lidi Sinematik 2D core (`src/lidi/core.py`) — vector pen with a camera affine, cinematic set, post FX.

Style B chosen by the creator (12-04): white round-head stick figure, ink outline, one costume colour, dark desaturated
set, one motivated light, floating dust. Everything is drawn as anti-aliased vector shapes straight into the 1080x1920
frame THROUGH the camera matrix, so push-ins / macro zooms stay crisp (no raster upscaling).

World space = the composed 1080x1920 stage (camera identity = the layout as designed). Text is queued and drawn with
PIL at the end of the frame (`Pen.finish`).
"""
from __future__ import annotations

import math
from functools import lru_cache
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
MUL, SHIFT = 16, 4
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

INK = (16, 16, 20)
HEAD = (242, 242, 238)
HERO = (245, 158, 11)          # the recurring hero ("kamu") ALWAYS wears this orange shirt
OTHER = (96, 165, 250)         # secondary characters
OTHER2 = (167, 139, 250)
GREY = (120, 124, 136)
WHITE = (250, 250, 250)
RED = (239, 68, 68)
GREEN = (34, 197, 94)
YELLOW = (250, 204, 21)
CYAN = (103, 232, 249)

Pt = Tuple[float, float]


def ease(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def ease_out(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 1 - (1 - u) ** 3


def seg(u: float, a: float, b: float) -> float:
    """0..1 progress of u inside [a, b]."""
    return max(0.0, min(1.0, (u - a) / max(1e-6, b - a)))


def lerp(a, b, k):
    return a + (b - a) * k


def mix(c1, c2, k):
    return tuple(int(round(lerp(a, b, k))) for a, b in zip(c1, c2))


@lru_cache(maxsize=64)
def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD, max(8, size))


def circle_pts(c: Pt, r: float, n: int = 0, a0: float = 0.0, a1: float = 360.0) -> np.ndarray:
    n = n or max(16, min(96, int(r * 0.6)))
    a = np.radians(np.linspace(a0, a1, n, endpoint=(a1 - a0) < 360))
    return np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1)


def ellipse_pts(c: Pt, rx: float, ry: float, rot: float = 0.0, a0: float = 0.0, a1: float = 360.0, n: int = 0) -> np.ndarray:
    n = n or max(20, min(96, int(max(rx, ry) * 0.6)))
    a = np.radians(np.linspace(a0, a1, n, endpoint=(a1 - a0) < 360))
    x, y = rx * np.cos(a), ry * np.sin(a)
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return np.stack([c[0] + x * cr - y * sr, c[1] + x * sr + y * cr], 1)


def rrect_pts(x0: float, y0: float, x1: float, y1: float, r: float = 0.0) -> np.ndarray:
    if r <= 0:
        return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)
    r = min(r, abs(x1 - x0) / 2, abs(y1 - y0) / 2)
    out = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        a = np.radians(np.linspace(a0, a0 + 90, 7))
        out.extend(zip(cx + r * np.cos(a), cy + r * np.sin(a)))
    return np.array(out, float)


class Registry:
    """Objects drawn in a frame: id -> world bbox (density QA + framing)."""

    def __init__(self):
        self.boxes: Dict[str, Tuple[float, float, float, float]] = {}

    def add(self, oid: str, box) -> None:
        x0, y0, x1, y1 = box
        if oid in self.boxes:
            a = self.boxes[oid]
            box = (min(a[0], x0), min(a[1], y0), max(a[2], x1), max(a[3], y1))
        self.boxes[oid] = tuple(float(v) for v in box)


def _bbox(pts: np.ndarray):
    return float(pts[:, 0].min()), float(pts[:, 1].min()), float(pts[:, 0].max()), float(pts[:, 1].max())


class Pen:
    def __init__(self, img: Optional[np.ndarray], M: np.ndarray, reg: Optional[Registry] = None):
        self.img = img
        self.M = np.asarray(M, float)
        self.z = math.sqrt(abs(np.linalg.det(self.M[:, :2])))
        self.reg_ = reg or Registry()
        self.texts: List[tuple] = []

    # ---------- transforms ----------
    def T(self, pts) -> np.ndarray:
        a = np.asarray(pts, float).reshape(-1, 2)
        return a @ self.M[:, :2].T + self.M[:, 2]

    def w(self, w: float) -> int:
        return max(1, int(round(w * self.z)))

    def reg(self, oid: str, box) -> None:
        self.reg_.add(oid, box)

    def reg_pts(self, oid: str, pts) -> None:
        self.reg_.add(oid, _bbox(np.asarray(pts, float).reshape(-1, 2)))

    # ---------- low level ----------
    def _target(self, spts: np.ndarray, pad: float, alpha: float):
        """(target array, integer offset) — an ROI copy when alpha < 1, else the frame itself."""
        if alpha >= 0.999:
            return self.img, (0, 0), None
        x0 = int(max(0, math.floor(spts[:, 0].min() - pad)))
        y0 = int(max(0, math.floor(spts[:, 1].min() - pad)))
        x1 = int(min(W, math.ceil(spts[:, 0].max() + pad)))
        y1 = int(min(H, math.ceil(spts[:, 1].max() + pad)))
        if x1 <= x0 or y1 <= y0:
            return None, (0, 0), None
        roi = self.img[y0:y1, x0:x1]
        return roi.copy(), (x0, y0), roi

    @staticmethod
    def _commit(tmp, roi, alpha):
        if roi is not None and tmp is not None:
            cv2.addWeighted(tmp, alpha, roi, 1 - alpha, 0, dst=roi)

    def poly(self, pts, fill=None, ink=None, w: float = 0.0, alpha: float = 1.0) -> None:
        if self.img is None:
            return
        s = self.T(pts)
        tw = self.w(w) if (ink is not None and w > 0) else 0
        tgt, (ox, oy), roi = self._target(s, tw + 2, alpha)
        if tgt is None:
            return
        si = np.round((s - (ox, oy)) * MUL).astype(np.int32)
        if fill is not None:
            cv2.fillPoly(tgt, [si], fill, cv2.LINE_AA, SHIFT)
        if tw:
            cv2.polylines(tgt, [si], True, ink, tw, cv2.LINE_AA, SHIFT)
        self._commit(tgt, roi, alpha)

    def poly_in(self, pts, clip, fill, alpha: float = 1.0) -> None:
        """Fill `pts` only where it overlaps the polygon `clip` (cel shading / patterns inside a body part)."""
        if self.img is None or alpha <= 0:
            return
        s, c = self.T(pts), self.T(clip)
        x0 = int(max(0, math.floor(max(s[:, 0].min(), c[:, 0].min())) - 1))
        y0 = int(max(0, math.floor(max(s[:, 1].min(), c[:, 1].min())) - 1))
        x1 = int(min(W, math.ceil(min(s[:, 0].max(), c[:, 0].max())) + 1))
        y1 = int(min(H, math.ceil(min(s[:, 1].max(), c[:, 1].max())) + 1))
        if x1 <= x0 or y1 <= y0:
            return
        m1 = np.zeros((y1 - y0, x1 - x0), np.uint8)
        m2 = np.zeros_like(m1)
        cv2.fillPoly(m1, [np.round((s - (x0, y0)) * MUL).astype(np.int32)], 255, cv2.LINE_AA, SHIFT)
        cv2.fillPoly(m2, [np.round((c - (x0, y0)) * MUL).astype(np.int32)], 255, cv2.LINE_AA, SHIFT)
        m = (m1.astype(np.float32) * m2.astype(np.float32) * (alpha / 65025.0))[..., None]
        roi = self.img[y0:y1, x0:x1]
        roi[:] = (roi.astype(np.float32) * (1 - m) + np.array(fill[:3], np.float32) * m).astype(np.uint8)

    def stroke(self, pts, col, w: float, closed: bool = False, alpha: float = 1.0, caps: bool = True) -> None:
        if self.img is None:
            return
        s = self.T(pts)
        tw = self.w(w)
        tgt, (ox, oy), roi = self._target(s, tw + 2, alpha)
        if tgt is None:
            return
        si = np.round((s - (ox, oy)) * MUL).astype(np.int32)
        cv2.polylines(tgt, [si], closed, col, tw, cv2.LINE_AA, SHIFT)
        if caps and tw >= 3:
            for p in si:
                cv2.circle(tgt, (int(p[0]), int(p[1])), int(tw * MUL / 2), col, -1, cv2.LINE_AA, SHIFT)
        self._commit(tgt, roi, alpha)

    def line(self, a: Pt, b: Pt, col, w: float, alpha: float = 1.0) -> None:
        self.stroke([a, b], col, w, alpha=alpha)

    def circle(self, c: Pt, r: float, fill=None, ink=None, w: float = 0.0, alpha: float = 1.0) -> None:
        self.poly(circle_pts(c, r, n=max(20, min(120, int(r * self.z * 0.5)))), fill, ink, w, alpha)

    def ellipse(self, c: Pt, rx: float, ry: float, rot: float = 0.0, fill=None, ink=None, w: float = 0.0, alpha: float = 1.0) -> None:
        self.poly(ellipse_pts(c, rx, ry, rot), fill, ink, w, alpha)

    def arc(self, c: Pt, r: float, a0: float, a1: float, col, w: float, alpha: float = 1.0) -> None:
        self.stroke(ellipse_pts(c, r, r, 0, a0, a1, n=max(12, int(abs(a1 - a0) / 6))), col, w, alpha=alpha)

    def rect(self, x0, y0, x1, y1, fill=None, ink=None, w: float = 0.0, r: float = 0.0, alpha: float = 1.0) -> None:
        self.poly(rrect_pts(x0, y0, x1, y1, r), fill, ink, w, alpha)

    def dot(self, c: Pt, r: float, col) -> None:
        self.circle(c, r, fill=col)

    def glow(self, c: Pt, r: float, col, strength: float = 0.6) -> None:
        if self.img is None or strength <= 0:
            return
        (sx, sy), = self.T([c])
        rr = max(4, int(r * self.z))
        x0, y0, x1, y1 = int(sx - rr), int(sy - rr), int(sx + rr), int(sy + rr)
        cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if cx1 <= cx0 or cy1 <= cy0:
            return
        spr = cv2.resize(_sprite(), (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0]
        roi = self.img[cy0:cy1, cx0:cx1].astype(np.float32)
        roi += spr[..., None] * (np.array(col, np.float32) * strength)
        self.img[cy0:cy1, cx0:cx1] = np.clip(roi, 0, 255).astype(np.uint8)

    def text(self, x: float, y: float, s: str, size: float, col=WHITE, anchor: str = "mm", stroke: float = 0.0,
             stroke_col=INK, alpha: float = 1.0) -> None:
        (sx, sy), = self.T([(x, y)])
        fs = int(round(size * self.z))
        self.texts.append((sx, sy, s, fs, col, anchor, int(round(stroke * self.z)), stroke_col, alpha))

    def text_box(self, x: float, y: float, s: str, size: float) -> Tuple[float, float, float, float]:
        f = font(int(size))
        bw = f.getlength(s)
        return x - bw / 2, y - size * 0.6, x + bw / 2, y + size * 0.6

    def flush_texts(self) -> None:
        """Burn the queued labels into the image NOW (so later foreground drawing can cover them)."""
        if not self.texts or self.img is None:
            return
        pending, self.texts = self.texts, []
        img = self.img
        self.texts = pending
        self.finish()
        if self.img is not img:
            img[...] = self.img
            self.img = img
        self.texts = []

    def finish(self) -> np.ndarray:
        if not self.texts or self.img is None:
            return self.img
        pil = Image.fromarray(self.img)
        dr = ImageDraw.Draw(pil, "RGBA")
        for sx, sy, s, fs, col, anchor, sw, scol, a in self.texts:
            if fs < 6 or sx < -2000 or sx > W + 2000:
                continue
            dr.text((sx, sy), s, font=font(fs), fill=tuple(col[:3]) + (int(255 * a),), anchor=anchor,
                    stroke_width=sw, stroke_fill=tuple(scol[:3]) + (int(255 * a),))
        self.img = np.asarray(pil).copy()
        return self.img


@lru_cache(maxsize=1)
def _sprite() -> np.ndarray:
    n = 129
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    d = np.sqrt(x * x + y * y)
    return np.clip(np.exp(-4.0 * d * d) - 0.02, 0, 1).astype(np.float32)


# ----------------------------------------------------------------------------- set / background
@lru_cache(maxsize=16)
def gradient(top: Tuple[int, int, int], bot: Tuple[int, int, int]) -> np.ndarray:
    k = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    g = np.array(top, np.float32) * (1 - k) + np.array(bot, np.float32) * k
    return np.ascontiguousarray(np.broadcast_to(g, (H, W, 3)).astype(np.uint8))


@lru_cache(maxsize=1)
def vignette_mask() -> np.ndarray:
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = (x - W / 2) / (W * 0.62), (y - H * 0.45) / (H * 0.62)
    m = 1.0 - 0.55 * np.clip(dx * dx + dy * dy, 0, 1.2) ** 1.4
    return np.clip(m, 0.35, 1.0)[..., None].astype(np.float32)


def dust(img: np.ndarray, t: float, n: int = 70, seed: int = 3, col=(255, 236, 200)) -> None:
    rng = np.random.default_rng(seed)
    xs, ys = rng.uniform(0, W, n), rng.uniform(0, H * 0.8, n)
    sp, ph, rs = rng.uniform(6, 22, n), rng.uniform(0, 6.28, n), rng.uniform(1.2, 3.2, n)
    for i in range(n):
        x = (xs[i] + 14 * math.sin(t * 0.4 + ph[i])) % W
        y = (ys[i] - sp[i] * t) % (H * 0.8)
        a = 0.25 + 0.35 * (0.5 + 0.5 * math.sin(t * 1.3 + ph[i]))
        c = tuple(int(v * a) for v in col)
        cv2.circle(img, (int(x * MUL), int(y * MUL)), int(rs[i] * MUL), c, -1, cv2.LINE_AA, SHIFT)


def light_cone(P: Pen, apex: Pt, half_w: float, floor_y: float, col=(255, 214, 150), alpha: float = 0.10) -> None:
    ax, ay = apex
    for k, a in ((1.0, alpha), (0.65, alpha * 0.9), (0.35, alpha * 0.8)):
        P.poly([(ax - 10, ay), (ax + 10, ay), (ax + half_w * k, floor_y), (ax - half_w * k, floor_y)], fill=col, alpha=a)
    P.ellipse((ax, floor_y), half_w * 0.9, 34, fill=col, alpha=alpha * 1.2)


def post(img: np.ndarray, blur_px: int = 0, vignette: bool = True) -> np.ndarray:
    if blur_px > 1:
        img = cv2.blur(img, (blur_px, 1))
    if vignette:
        img = (img.astype(np.float32) * vignette_mask()).astype(np.uint8)
    return img


def cam_matrix(zoom: float, rot_deg: float, anchor: Pt, dx: float = 0.0, dy: float = 0.0) -> np.ndarray:
    """World -> screen: rotate/zoom about `anchor` (which stays put), then translate by (dx, dy)."""
    c, s = math.cos(math.radians(rot_deg)) * zoom, math.sin(math.radians(rot_deg)) * zoom
    ax, ay = anchor
    return np.array([[c, -s, ax - c * ax + s * ay + dx], [s, c, ay - s * ax - c * ay + dy]], float)


def project(M: np.ndarray, p: Pt) -> Tuple[float, float]:
    return float(M[0, 0] * p[0] + M[0, 1] * p[1] + M[0, 2]), float(M[1, 0] * p[0] + M[1, 1] * p[1] + M[1, 2])


def poly_iter(points: Iterable[Pt]) -> np.ndarray:
    return np.asarray(list(points), float)


def Pts(*xy: float) -> List[Pt]:
    return [(xy[i], xy[i + 1]) for i in range(0, len(xy), 2)]


def offset(pts: Sequence[Pt], x: float, y: float, s: float = 1.0, fx: int = 1) -> np.ndarray:
    a = np.asarray(pts, float)
    return np.stack([x + fx * s * a[:, 0], y + s * a[:, 1]], 1)
