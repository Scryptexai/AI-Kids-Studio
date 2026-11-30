"""
Obby Sains pilot — director / kid HUD (`src/obby_director.py`)

Reuses the V9 render core (camera grammar, captions colorkey, -14 LUFS mux) and swaps only the overlay:
  - game-style HUD: white bubble header with a star counter + obby progress dots (Montserrat Black)
  - shot 1: big yellow "BESI ATAU KAYU?" banner + A/B choice chips (danger = lava already in the 3D frame)
  - countdown_choice: giant 3-2-1 synced to the spoken words "tiga / dua / satu" (kids: comments are off,
    so the choice happens on screen instead of in the comments)
  - applause_stage: star burst; cta_white_stage: pulsing WHITE subscribe button

CLI:
  python -m src.obby_director OB-P01 --storyboard [--at=0.5]   -> output/qa/OB-P01/obby_storyboard.jpg
  python -m src.obby_director OB-P01 --render                  -> output/OB-P01_master.mp4
"""

from __future__ import annotations

import json
import math
import pathlib
from typing import Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import src.obby_scripts  # noqa: F401  (must precede the V9 director import: registers OB-P01)
import src.knot_v9_director as v9d
from src.knot_v6_director import _ease_io, _wrap

ROOT = pathlib.Path(__file__).resolve().parents[1]
F_BLACK = str(ROOT / "assets/fonts/Montserrat_900Black.ttf")
F_XB = str(ROOT / "assets/fonts/Montserrat_800ExtraBold.ttf")
INK = (30, 27, 75, 255)            # deep indigo text
A_COL, B_COL = (56, 189, 248, 255), (251, 146, 60, 255)


def _star(dr: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill, outline=None, rot: float = 0.0) -> None:
    pts = []
    for k in range(10):
        rr = r if k % 2 == 0 else r * 0.45
        a = rot - math.pi / 2 + k * math.pi / 5
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    dr.polygon(pts, fill=fill, outline=outline)


class ObbyOverlayArtist(v9d.V9OverlayArtist):
    def __init__(self, ep_id: str, w: int = 1080, h: int = 1920):
        super().__init__(ep_id, w, h)
        self.f_hdr = ImageFont.truetype(F_BLACK, 34)
        self.f_banner = ImageFont.truetype(F_BLACK, 76)
        self.f_chip = ImageFont.truetype(F_BLACK, 46)
        self.f_num = ImageFont.truetype(F_BLACK, 230)
        self.f_lbl = ImageFont.truetype(F_XB, 26)
        self.f_cnt = ImageFont.truetype(F_BLACK, 28)
        self.f_btn2 = ImageFont.truetype(F_BLACK, 40)
        self.count_times = self._count_times(ep_id)

    @staticmethod
    def _count_times(ep_id: str) -> list:
        p = ROOT / v9d.TIMING_DIR / f"{ep_id}_words.json"
        if not p.exists():
            return []
        words = json.loads(p.read_text(encoding="utf-8"))
        out = []
        for w in words:
            k = w["w"].lower().strip(",.!?")
            if k in ("tiga", "dua", "satu") and len(out) < 3:
                out.append((k, float(w["s"])))
        return out

    # -- pieces -------------------------------------------------------------------------------------------------
    def _chips(self, dr, t: float, y: int = 1150) -> None:
        for k, (lbl, col, x0) in enumerate((("A  BESI", A_COL, 96), ("B  KAYU", B_COL, 500))):
            pulse = 6 if int(t * 2.5) % 2 == k else 0
            dr.rounded_rectangle([x0 - pulse, y - pulse, x0 + 350 + pulse, y + 104 + pulse], radius=30, fill=col[:3] + (245,), outline=(255, 255, 255, 255), width=6)
            tw = self.f_chip.getlength(lbl)
            dr.text((x0 + 175 - tw / 2, y + 24), lbl, font=self.f_chip, fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=INK)

    def _header(self, dr, shot: dict, idx: int, n: int, u: float) -> None:
        badge = shot.get("Badge") or shot.get("badge") or ""
        boundary = bool(shot.get("boundary"))
        out = (239, 68, 68, 255) if boundary else self.acc
        dr.rounded_rectangle([64, 164, 878, 252], radius=30, fill=(255, 255, 255, 240), outline=out, width=6)
        _star(dr, 112, 208, 28, fill=(250, 204, 21, 255), outline=(180, 120, 0, 255))
        dr.text((146, 192), f"x{idx}", font=self.f_cnt, fill=INK)
        txt = badge
        while self.f_hdr.getlength(txt) > 610 and len(txt) > 4:
            txt = txt[:-1]
        tw = self.f_hdr.getlength(txt)
        dr.text((545 - tw / 2, 186), txt, font=self.f_hdr, fill=(220, 38, 38, 255) if boundary else INK)
        # obby progress: one block per shot
        bw = 764 / n
        for k in range(n):
            x0 = 88 + k * bw
            done = k < idx or (k == idx and u > 0.5)
            col = self.acc if done else (255, 255, 255, 150)
            if k == idx:
                col = (34, 197, 94, 255)
            dr.rounded_rectangle([x0 + 2, 266, x0 + bw - 3, 280], radius=4, fill=col, outline=(30, 27, 75, 160), width=1)

    def _pointer(self, dr, shot: dict, u: float, t: float, proj) -> None:
        ptr = shot.get("ptr")
        if not ptr or not ptr[1] or proj is None:
            return
        label = ptr[1]
        px, py = max(90, min(860, proj[0])), max(330, min(1180, proj[1]))
        grow = _ease_io(min(1.0, u * 4.0))
        if grow < 0.02:
            return
        a = int(245 * grow)
        bw = int(self.f_lbl.getlength(label)) + 48
        bx = max(68, min(882 - bw, px - bw // 2))
        by = py - 130 if py > 480 else py + 74
        by = max(300, min(1150, by))
        dr.line([(px, py), (bx + bw // 2, by + 28)], fill=(255, 255, 255, a), width=6)
        dr.line([(px, py), (bx + bw // 2, by + 28)], fill=self.acc[:3] + (a,), width=3)
        r = int(9 + 6 * grow + 3 * math.sin(t * 7.0))
        dr.ellipse([px - r, py - r, px + r, py + r], fill=self.acc[:3] + (a,), outline=(255, 255, 255, a), width=4)
        dr.rounded_rectangle([bx, by, bx + bw, by + 56], radius=28, fill=(255, 255, 255, int(240 * grow)), outline=INK[:3] + (a,), width=3)
        dr.text((bx + 24, by + 12), label, font=self.f_lbl, fill=INK[:3] + (a,))

    def _countdown(self, dr, t: float, s0: float) -> None:
        cur = None
        for k, ts in self.count_times:
            if t >= ts - 0.05:
                cur = (k, ts)
        if cur is None:
            lbl, age = "?", t - s0
        else:
            lbl, age = {"tiga": "3", "dua": "2", "satu": "1"}[cur[0]], t - cur[1]
        pop = 0.75 + 0.25 * _ease_io(min(1.0, age / 0.18))
        cx, cy, r = 540, 840, int(170 * pop)
        dr.ellipse([cx - r - 10, cy - r - 10, cx + r + 10, cy + r + 10], fill=(255, 255, 255, 120))
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 245), outline=self.acc, width=12)
        f = self.f_num if lbl != "?" else ImageFont.truetype(F_BLACK, 200)
        tw = f.getlength(lbl)
        dr.text((cx - tw / 2, cy - 140), lbl, font=f, fill=(239, 68, 68, 255) if lbl == "1" else INK)
        self._chips(dr, t)

    def _starburst(self, dr, t: float) -> None:
        for k in range(9):
            a = k * 0.7 + t * 0.8
            rr = 280 + 40 * math.sin(t * 3 + k)
            _star(dr, 540 + rr * math.cos(a), 700 + 0.9 * rr * math.sin(a), 26 + 8 * math.sin(t * 6 + k),
                  fill=((250, 204, 21, 235), (244, 114, 182, 235), (56, 189, 248, 235))[k % 3], rot=t + k)

    def _cta(self, dr, t: float) -> None:
        pulse = int(12 * (0.5 + 0.5 * math.sin(t * 8.5)))
        bx0, by0, bx1, by1 = 120 - pulse // 2, 1090 - pulse // 3, 826 + pulse // 2, 1196 + pulse // 3
        dr.rounded_rectangle([bx0, by0, bx1, by1], radius=40, fill=(255, 255, 255, 255), outline=self.acc, width=8)
        lbl = "▶  TOMBOL PUTIH!"
        f = self.f_btn2
        try:
            f.getmask("▶")
        except Exception:  # pragma: no cover - font without the glyph
            lbl = "TOMBOL PUTIH!"
        tw = f.getlength(lbl)
        dr.text((473 - tw / 2, by0 + 30), lbl, font=f, fill=INK)
        ay = 1212 + int(8 * abs(math.sin(t * 7.0)))
        dr.polygon([(473, ay + 30), (447, ay), (499, ay)], fill=(255, 255, 255, 255))

    # -- main -----------------------------------------------------------------------------------------------------
    def draw(self, rgb: np.ndarray, shot: dict, idx: int, n: int, u: float, t: float, proj: Optional[Tuple[int, int]]) -> Image.Image:
        pil = Image.fromarray(rgb)
        dr = ImageDraw.Draw(pil, "RGBA")
        rec = shot.get("recipe", "")
        if idx == 0:
            lines = _wrap(self.ep["hook_banner"], self.f_banner, 700)
            pop = 1.0 if t > 0.14 else _ease_io(t / 0.14)
            wob = 0.04 * math.sin(t * 9.0)
            hh = 50 + 92 * len(lines)
            y0 = 170
            box = Image.new("RGBA", (840, hh + 20), (0, 0, 0, 0))
            bd = ImageDraw.Draw(box)
            bd.rounded_rectangle([6, 6, 834, hh + 6], radius=40, fill=(250, 204, 21, int(250 * pop)), outline=(255, 255, 255, int(255 * pop)), width=10)
            for li, ln in enumerate(lines):
                tw = self.f_banner.getlength(ln)
                bd.text((420 - tw / 2, 30 + li * 92), ln, font=self.f_banner, fill=INK[:3] + (int(255 * pop),), stroke_width=2, stroke_fill=(255, 255, 255, int(200 * pop)))
            box = box.rotate(math.degrees(wob), resample=Image.BICUBIC, expand=False)
            pil.alpha_composite(box, (52, y0)) if pil.mode == "RGBA" else pil.paste(box, (52, y0), box)
            dr = ImageDraw.Draw(pil, "RGBA")
            if t > 0.5:
                self._chips(dr, t)
            return pil
        self._header(dr, shot, idx, n, u)
        if rec == "countdown_choice":
            s0 = t - u * 1.0
            self._countdown(dr, t, s0)
            return pil
        if rec == "applause_stage":
            self._starburst(dr, t)
            return pil
        if rec == "cta_white_stage":
            self._cta(dr, t)
            return pil
        self._pointer(dr, shot, u, t, proj)
        return pil


v9d.ARTISTS["OB-P01"] = ObbyOverlayArtist


if __name__ == "__main__":
    import sys

    import src.knot_v6_director as v6

    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    at = 0.5
    for a in sys.argv[1:]:
        if a.startswith("--at="):
            at = float(a.split("=", 1)[1])
    for ep in args:
        if "--render" in sys.argv:
            info = v9d.render_v9_episode(ep, ROOT)
            print(json.dumps({k: info[k] for k in ("master_mp4", "duration_s", "shots", "unique_objects")}, indent=2))
        else:
            v6.N_STATES = 2
            out = ROOT / "output/qa" / ep / ("obby_storyboard.jpg" if at == 0.5 else f"obby_storyboard_{int(at * 100)}.jpg")
            print(v9d.render_storyboard(ep, ROOT, out, at=at))
