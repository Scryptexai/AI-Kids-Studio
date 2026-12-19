"""
V15 sets + props for the long "Bima Anak Kos" stories (`src/lidi/sets_v15.py`).

Same toon language as `src/lidi/sets.py` (flat colour, bold ink, cel shadow). Every object is drawn at its real
silhouette and registers an object id. BK-01 "Rendang Pertama Bima" needs: pasar (market), the rendang ingredients
(daging, kelapa, cabai, lengkuas, serai, daun jeruk), wajan with changing contents, blender, garam, cobek + ulekan,
parutan kelapa, sutil, lorong kos, kulkas, kotak rendang with a note, piring nasi rendang, tikar, rumah gadang,
smoke, wall clock with a set time, time card, cash, recipe note, telur ceplok, gorengan.
"""
from __future__ import annotations

import math
from typing import Optional

from src.lidi import sets as S
from src.lidi.core import INK, Pen, lerp
from src.lidi.toon import shade, tint

WHITE = (255, 255, 255)
OL = 5.0
RED = (214, 46, 40)
LEAF = (70, 150, 70)


def _reg(P: Pen, oid: Optional[str], box) -> None:
    if oid:
        P.reg(oid, box)


# ============================================================================================ food + ingredients
def telur_ceplok(P: Pen, x: float, y: float, s: float = 1.0, oid: str = "telur_ceplok") -> None:
    P.ellipse((x, y + 8 * s), 150 * s, 44 * s, fill=(0, 0, 0), alpha=0.18)
    P.ellipse((x, y), 150 * s, 46 * s, fill=WHITE, ink=INK, w=OL * s)
    P.ellipse((x, y - 4 * s), 120 * s, 32 * s, ink=(210, 214, 222), w=3 * s)
    pts = [(x + (80 + 14 * math.sin(a * 5)) * s * math.cos(a), y - 6 * s + (28 + 5 * math.sin(a * 4)) * s * math.sin(a))
           for a in [i * math.pi / 18 for i in range(37)]]
    P.poly(pts, fill=(255, 252, 240), ink=INK, w=3 * s)
    P.poly([(px, py) for px, py in pts[20:30]], ink=(200, 140, 60), w=5 * s)          # crispy brown edge
    P.ellipse((x + 10 * s, y - 10 * s), 30 * s, 18 * s, fill=(250, 170, 20), ink=INK, w=3 * s)
    P.ellipse((x + 2 * s, y - 16 * s), 9 * s, 5 * s, fill=(255, 230, 150))
    _reg(P, oid, (x - 150 * s, y - 50 * s, x + 150 * s, y + 50 * s))


def gorengan(P: Pen, x: float, y: float, s: float = 1.0, oid: str = "gorengan") -> None:
    """Clear plastic bag of fried snacks: bakwan, tempe mendoan, pisang goreng, two cabe rawit."""
    P.ellipse((x, y + 110 * s), 130 * s, 22 * s, fill=(0, 0, 0), alpha=0.18)
    bag = [(x - 120 * s, y - 60 * s), (x + 120 * s, y - 60 * s), (x + 135 * s, y + 100 * s), (x - 135 * s, y + 100 * s)]
    P.poly(bag, fill=(236, 240, 244), alpha=0.55)
    P.ellipse((x - 50 * s, y + 40 * s), 62 * s, 44 * s, rot=-10, fill=(214, 150, 60), ink=INK, w=3.5 * s)      # bakwan
    for k in range(5):
        P.line((x - 90 * s + k * 18 * s, y + 20 * s), (x - 70 * s + k * 18 * s, y + 66 * s), (120, 170, 70), 4 * s)
    P.rect(x + 10 * s, y - 10 * s, x + 110 * s, y + 70 * s, fill=(226, 180, 90), ink=INK, w=3.5 * s, r=10 * s)   # tempe
    for k in range(4):
        P.circle((x + 30 * s + k * 22 * s, y + 30 * s), 6 * s, fill=(246, 226, 170))
    P.ellipse((x + 20 * s, y + 80 * s), 80 * s, 26 * s, rot=8, fill=(232, 160, 50), ink=INK, w=3.5 * s)          # pisang
    for dx in (-20, 0):
        P.stroke([(x + (60 + dx) * s, y - 40 * s), (x + (75 + dx) * s, y - 70 * s), (x + (72 + dx) * s, y - 90 * s)], (220, 40, 30), 9 * s)
    P.poly(bag, ink=(150, 160, 176), w=4 * s)
    P.stroke([(x - 120 * s, y - 60 * s), (x - 150 * s, y - 130 * s), (x - 70 * s, y - 120 * s), (x - 40 * s, y - 60 * s)], (150, 160, 176), 6 * s)
    P.stroke([(x + 120 * s, y - 60 * s), (x + 150 * s, y - 130 * s), (x + 70 * s, y - 120 * s), (x + 40 * s, y - 60 * s)], (150, 160, 176), 6 * s)
    P.rect(x - 70 * s, y - 40 * s, x + 70 * s, y - 6 * s, fill=(250, 246, 230), ink=INK, w=2.5 * s, r=4 * s)
    P.text(x, y - 23 * s, "GORENGAN", 22 * s, (180, 60, 40))
    _reg(P, oid, (x - 150 * s, y - 130 * s, x + 150 * s, y + 110 * s))


def daging(P: Pen, x: float, y: float, s: float = 1.0, oid: str = "daging_sapi") -> None:
    """Raw beef on a banana leaf."""
    P.ellipse((x, y + 10 * s), 170 * s, 60 * s, fill=(70, 150, 70), ink=INK, w=OL * s)
    for k in range(-3, 4):
        P.line((x, y + 10 * s), (x + k * 45 * s, y + 10 * s - 55 * s * (1 - abs(k) / 4)), (52, 120, 52), 3 * s)
    pts = [(x - 120 * s, y - 10 * s), (x - 90 * s, y - 60 * s), (x + 10 * s, y - 75 * s), (x + 110 * s, y - 50 * s),
           (x + 130 * s, y), (x + 80 * s, y + 30 * s), (x - 60 * s, y + 34 * s)]
    P.poly(pts, fill=(196, 52, 60), ink=INK, w=OL * s)
    for a, b in (((-80, -30), (60, -50)), ((-90, 0), (90, -14)), ((-40, 20), (70, 14))):
        P.stroke([(x + a[0] * s, y + a[1] * s), (x + (a[0] + b[0]) / 2 * s, y + (a[1] + b[1]) / 2 * s - 8 * s), (x + b[0] * s, y + b[1] * s)],
                 (250, 226, 220), 6 * s)
    P.poly([(x + 60 * s, y - 60 * s), (x + 110 * s, y - 50 * s), (x + 125 * s, y - 6 * s), (x + 90 * s, y - 20 * s)], fill=(160, 36, 46))
    _reg(P, oid, (x - 170 * s, y - 80 * s, x + 170 * s, y + 70 * s))


def kelapa(P: Pen, x: float, y: float, s: float = 1.0, half: bool = True, oid: str = "kelapa") -> None:
    P.ellipse((x, y + 70 * s), 90 * s, 16 * s, fill=(0, 0, 0), alpha=0.2)
    if half:
        P.ellipse((x, y + 10 * s), 100 * s, 62 * s, fill=(120, 74, 40), ink=INK, w=OL * s)
        P.ellipse((x, y - 10 * s), 92 * s, 40 * s, fill=(250, 248, 238), ink=INK, w=OL * s)
        P.ellipse((x, y - 10 * s), 64 * s, 24 * s, fill=(236, 236, 226))
        for k in range(9):
            a = math.pi * (0.15 + 0.7 * k / 8)
            P.line((x + 98 * s * math.cos(a), y + 10 * s + 60 * s * math.sin(a)), (x + 104 * s * math.cos(a), y + 18 * s + 62 * s * math.sin(a)), (90, 54, 30), 4 * s)
    else:
        P.ellipse((x, y), 95 * s, 85 * s, fill=(120, 74, 40), ink=INK, w=OL * s)
        for k in range(3):
            P.circle((x - 20 * s + k * 20 * s, y - 40 * s), 7 * s, fill=(60, 36, 20))
    _reg(P, oid, (x - 100 * s, y - 85 * s, x + 100 * s, y + 85 * s))


def cabai(P: Pen, x: float, y: float, s: float = 1.0, n: int = 9, oid: str = "cabai_merah", rot: float = 0.0) -> None:
    for k in range(n):
        a = math.radians(rot + (k * 47) % 180 - 90)
        cx = x + ((k * 37) % 120 - 60) * s
        cy = y + ((k * 23) % 50 - 25) * s
        L = 70 * s
        p0 = (cx - L / 2 * math.cos(a), cy - L / 2 * math.sin(a))
        p1 = (cx + L / 2 * math.cos(a), cy + L / 2 * math.sin(a))
        mid = (cx + 10 * s * math.sin(a), cy - 10 * s * math.cos(a))
        P.stroke([p0, mid, p1], INK, 22 * s)
        P.stroke([p0, mid, p1], (220, 36, 30) if k % 3 else (200, 26, 26), 16 * s)
        P.stroke([(p0[0] + 4 * s, p0[1] - 3 * s), mid], (255, 120, 100), 4 * s)
        P.line(p0, (p0[0] - 18 * s * math.cos(a) + 6 * s, p0[1] - 18 * s * math.sin(a) - 6 * s), (60, 130, 50), 7 * s)
    _reg(P, oid, (x - 100 * s, y - 70 * s, x + 100 * s, y + 70 * s))


def lengkuas(P: Pen, x: float, y: float, s: float = 1.0, oid: str = "lengkuas") -> None:
    col = (236, 206, 170)
    for dx, dy, rx, ry, r in ((-50, 0, 60, 34, -10), (20, -14, 56, 30, 15), (70, 20, 40, 24, 40), (-80, 30, 36, 22, -40)):
        P.ellipse((x + dx * s, y + dy * s), rx * s, ry * s, rot=r, fill=col, ink=INK, w=4 * s)
        for k in range(3):
            P.arc((x + (dx - rx / 2 + k * rx / 2) * s, y + dy * s), ry * 0.9 * s, 70, 110, (200, 120, 110), 3 * s)
    for dx in (40, 90):
        P.ellipse((x + dx * s, y - 34 * s), 16 * s, 10 * s, fill=(226, 120, 140), ink=INK, w=3 * s)
    _reg(P, oid, (x - 120 * s, y - 50 * s, x + 110 * s, y + 55 * s))


def serai(P: Pen, x: float, y: float, s: float = 1.0, oid: str = "serai") -> None:
    for k in range(4):
        dx = (k - 1.5) * 18 * s
        P.stroke([(x + dx - 120 * s, y + 10 * s + k * 3 * s), (x + dx + 120 * s, y - 20 * s + k * 3 * s)], INK, 22 * s)
        P.stroke([(x + dx - 120 * s, y + 10 * s + k * 3 * s), (x + dx + 20 * s, y - 8 * s + k * 3 * s)], (240, 236, 200), 16 * s)
        P.stroke([(x + dx + 20 * s, y - 8 * s + k * 3 * s), (x + dx + 120 * s, y - 20 * s + k * 3 * s)], (150, 196, 90), 16 * s)
    P.rect(x - 14 * s, y - 30 * s, x + 6 * s, y + 20 * s, fill=(190, 140, 80), ink=INK, w=3 * s)
    _reg(P, oid, (x - 140 * s, y - 40 * s, x + 140 * s, y + 30 * s))


def daun_jeruk(P: Pen, x: float, y: float, s: float = 1.0, oid: str = "daun_jeruk") -> None:
    for k, (dx, dy, r) in enumerate(((-40, 0, -20), (30, -10, 25), (0, 30, 80))):
        cx, cy = x + dx * s, y + dy * s
        a = math.radians(r)
        for j, (rx, off) in enumerate(((30, 0), (24, 52))):        # the double "figure 8" kaffir lime leaf
            ox, oy = cx + off * s * math.cos(a), cy + off * s * math.sin(a)
            P.ellipse((ox, oy), rx * s, rx * 0.6 * s, rot=r, fill=(40, 110, 50) if k % 2 else (50, 126, 56), ink=INK, w=3.5 * s)
            P.line((ox - rx * s * math.cos(a), oy - rx * s * math.sin(a)), (ox + rx * s * math.cos(a), oy + rx * s * math.sin(a)), (120, 180, 110), 2.5 * s)
    _reg(P, oid, (x - 90 * s, y - 60 * s, x + 110 * s, y + 90 * s))


def tag(P: Pen, x: float, y: float, txt: str, k: float = 1.0, size: float = 40) -> None:
    """Small white price-tag label under an ingredient (reads at 360 px)."""
    if k <= 0:
        return
    w = size * 0.62 * len(txt) + 36
    P.rect(x - w / 2, y - size * 0.75, x + w / 2, y + size * 0.75, fill=WHITE, ink=INK, w=4, r=12, alpha=min(1, k * 2))
    P.text(x, y, txt, size, INK, alpha=min(1, k * 2))


def uang(P: Pen, x: float, y: float, s: float = 1.0, n: int = 2, rot: float = 0.0, oid: str = "uang") -> None:
    """Generic rupiah-style notes (no real banknote art): pink 100.000 / blue 50.000."""
    for k in range(n):
        col = (236, 120, 150) if k % 2 == 0 else (90, 150, 220)
        a = math.radians(rot + k * 9 - 6)
        cx, cy = x + k * 26 * s, y - k * 14 * s
        hw, hh = 140 * s, 64 * s
        pts = [(cx + px * math.cos(a) - py * math.sin(a), cy + px * math.sin(a) + py * math.cos(a)) for px, py in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]
        P.poly(pts, fill=col, ink=INK, w=4 * s)
        P.circle((cx - 70 * s * math.cos(a), cy - 70 * s * math.sin(a)), 34 * s, fill=tint(col, 0.4), ink=shade(col, 0.7), w=3 * s)
        P.text(cx + 40 * s * math.cos(a), cy + 40 * s * math.sin(a), "100.000" if k % 2 == 0 else "50.000", 30 * s, WHITE, stroke=3 * s)
    _reg(P, oid, (x - 150 * s, y - 100 * s, x + 150 * s + n * 26 * s, y + 80 * s))


def catatan(P: Pen, x: float, y: float, s: float = 1.0, rot: float = -6, items=("daging 1 kg", "kelapa", "cabai", "lengkuas", "serai", "daun jeruk"),
            done: int = 0, oid: str = "catatan_resep") -> None:
    a = math.radians(rot)

    def R(px, py):
        return (x + (px * math.cos(a) - py * math.sin(a)) * s, y + (px * math.sin(a) + py * math.cos(a)) * s)
    P.poly([R(-130, -190), R(130, -190), R(130, 190), R(-130, 190)], fill=(252, 250, 236), ink=INK, w=OL * s)
    P.poly([R(-130, -190), R(130, -190), R(130, -140), R(-130, -140)], fill=(250, 200, 70))
    P.text(*R(0, -165), "RENDANG", 30 * s, INK)
    for i, it in enumerate(items):
        px, py = R(-104, -110 + i * 48)
        P.text(px, py, "- " + it, 28 * s, (40, 60, 140), anchor="lm")
        if i < done:
            P.line(R(-110, -110 + i * 48), R(100, -110 + i * 48), RED, 4 * s)
    _reg(P, oid, (x - 140 * s, y - 200 * s, x + 140 * s, y + 200 * s))


# ============================================================================================ cookware
WAJAN_CONTENT = {
    "kosong": None, "bumbu": (232, 120, 50), "santan": (250, 244, 226), "pecah": (176, 172, 160), "merah": (210, 50, 36),
    "gosong": (70, 44, 34), "rendang": (110, 52, 30), "rendang_muda": (180, 84, 40),
}


def wajan(P: Pen, x: float, y: float, s: float = 1.0, content: str = "santan", t: float = 0.0, bubble: float = 1.0,
          chunks: bool = True, oid: str = "wajan") -> None:
    """Black wok sitting with its bottom at y. content: see WAJAN_CONTENT."""
    rim_y = y - 80 * s
    P.rect(x - 250 * s, rim_y - 14 * s, x - 175 * s, rim_y + 10 * s, fill=(120, 76, 40), ink=INK, w=4 * s, r=8 * s)   # handles
    P.rect(x + 175 * s, rim_y - 14 * s, x + 250 * s, rim_y + 10 * s, fill=(120, 76, 40), ink=INK, w=4 * s, r=8 * s)
    bowl = [(x - 190 * s + 380 * s * i / 20, rim_y + 80 * s * math.sin(math.pi * i / 20)) for i in range(21)]
    P.poly(bowl, fill=(44, 44, 50), ink=INK, w=OL * s)
    P.poly([(x - 150 * s + 300 * s * i / 14, rim_y + 22 * s + 44 * s * math.sin(math.pi * i / 14)) for i in range(15)] +
           [(x - 150 * s + 300 * s * i / 14, rim_y + 34 * s + 50 * s * math.sin(math.pi * i / 14)) for i in range(14, -1, -1)],
           fill=(78, 80, 90), alpha=0.8)                                               # cast-iron sheen band
    P.stroke([(x - 120 * s, rim_y + 40 * s), (x - 70 * s, rim_y + 62 * s)], (150, 154, 166), 5 * s)   # glint
    for hx in (-182, 182):                                                                 # handle rivets
        P.circle((x + hx * s, rim_y - 2 * s), 5 * s, fill=(190, 194, 204), ink=INK, w=2 * s)
    col = WAJAN_CONTENT.get(content)
    P.ellipse((x, rim_y), 190 * s, 34 * s, fill=(30, 30, 34), ink=INK, w=OL * s)
    if col:
        P.ellipse((x, rim_y + 4 * s), 170 * s, 26 * s, fill=col)
        if content in ("santan", "bumbu", "merah", "rendang_muda") and bubble > 0:
            for k in range(8):
                ph = (t * 1.3 + k * 0.29) % 1.0
                bx = x - 130 * s + (k * 37 % 260) * s
                P.circle((bx, rim_y + 4 * s + 8 * s * math.sin(k)), (4 + 8 * ph) * s, ink=shade(col, 0.8), w=2.5 * s, alpha=bubble * (1 - ph))
        if content == "santan":
            P.stroke([(x - 90 * s, rim_y), (x - 20 * s, rim_y + 10 * s), (x + 60 * s, rim_y - 2 * s)], (240, 150, 70), 6 * s)
        if content == "pecah":       # split: grey curds + yellow oil puddles
            for k in range(12):
                bx = x - 140 * s + (k * 53 % 280) * s
                P.ellipse((bx, rim_y + 4 * s + (k % 3 - 1) * 7 * s), (10 + k % 4 * 5) * s, 6 * s, fill=(236, 200, 60), alpha=0.85)
            for k in range(9):
                P.circle((x - 120 * s + k * 30 * s, rim_y + 2 * s + 6 * s * math.sin(k * 2)), 6 * s, fill=(130, 126, 116))
        if content in ("rendang", "rendang_muda", "merah", "gosong") and chunks:
            for k in range(9):
                bx = x - 120 * s + (k * 31 % 240) * s
                by = rim_y + (k % 3 - 1) * 8 * s
                cc = (90, 40, 24) if content != "gosong" else (30, 22, 20)
                P.poly([(bx - 16 * s, by), (bx - 6 * s, by - 14 * s), (bx + 14 * s, by - 10 * s), (bx + 16 * s, by + 6 * s), (bx - 4 * s, by + 10 * s)],
                       fill=cc if content != "merah" else (150, 40, 40), ink=INK, w=2.5 * s)
        if content == "merah":
            cabai(P, x + 10 * s, rim_y - 6 * s, 0.5 * s, n=7, oid=None)
    P.reg(oid, (x - 250 * s, rim_y - 40 * s, x + 250 * s, y)) if oid else None


def big_flame(P: Pen, x: float, y: float, k: float, t: float, s: float = 1.0) -> None:
    """Extra flame tongues under a wok; k ~ 0.2 (low simmer) .. 1.5 (way too high)."""
    if k <= 0:
        return
    for i in range(11):
        fx = x - 150 * s + 300 * s * i / 10
        hh = (40 + 120 * k + 30 * math.sin(t * 20 + i * 1.9)) * s * (1 - 0.5 * abs(i - 5) / 5)
        P.poly([(fx - 16 * s, y), (fx + 16 * s, y), (fx + 4 * s * math.sin(t * 9 + i), y - hh)], fill=(255, 140, 40) if k > 0.6 else (80, 140, 255), alpha=0.9)
        P.poly([(fx - 7 * s, y), (fx + 7 * s, y), (fx, y - hh * 0.55)], fill=(255, 230, 120) if k > 0.6 else (200, 230, 255))
    P.glow((x, y - 40 * s), 220 * s * (0.6 + k * 0.5), (255, 150, 60) if k > 0.6 else (90, 140, 255), 0.3)
    P.reg("api_kompor", (x - 160 * s, y - 200 * s * k, x + 160 * s, y))


def kompor_knob(P: Pen, x: float, y: float, s: float, angle: float, hand: bool = True) -> None:
    """Huge knob close-up (macro) turned to `angle` degrees, optional pinching fingers."""
    P.circle((x, y), 180 * s, fill=(60, 62, 70), ink=INK, w=8 * s)
    P.circle((x, y), 130 * s, fill=(36, 36, 42), ink=INK, w=6 * s)
    a = math.radians(angle - 90)
    P.rect(x - 34 * s, y - 120 * s, x + 34 * s, y + 120 * s, fill=(210, 214, 222), ink=INK, w=6 * s, r=20 * s) if False else None
    bar = [(x + 120 * s * math.cos(a) + 30 * s * math.cos(a + math.pi / 2) * sg, y + 120 * s * math.sin(a) + 30 * s * math.sin(a + math.pi / 2) * sg)
           for sg in (1, -1)]
    bar += [(x - 120 * s * math.cos(a) - 30 * s * math.cos(a + math.pi / 2), y - 120 * s * math.sin(a) - 30 * s * math.sin(a + math.pi / 2)),
            (x - 120 * s * math.cos(a) + 30 * s * math.cos(a + math.pi / 2), y - 120 * s * math.sin(a) + 30 * s * math.sin(a + math.pi / 2))]
    P.poly(bar, fill=(214, 218, 226), ink=INK, w=6 * s)
    P.line((x, y), (x + 110 * s * math.cos(a), y + 110 * s * math.sin(a)), RED, 10 * s)
    for lab, ang in (("MATI", -90), ("KECIL", 0), ("BESAR", 110)):
        aa = math.radians(ang - 90)
        P.text(x + 250 * s * math.cos(aa), y + 250 * s * math.sin(aa), lab, 40 * s, WHITE, stroke=5 * s)
    P.reg("kenop_kompor", (x - 260 * s, y - 260 * s, x + 260 * s, y + 260 * s))
    del hand


def blender(P: Pen, x: float, y: float, s: float = 1.0, t: float = 0.0, on: bool = True, fill=(232, 120, 50), level: float = 0.7,
            oid: str = "blender") -> None:
    """Kitchen blender standing with its base bottom at y."""
    P.rect(x - 110 * s, y - 120 * s, x + 110 * s, y, fill=(230, 232, 238), ink=INK, w=OL * s, r=20 * s)
    for k, c in enumerate(((80, 200, 120), (240, 200, 60), (230, 70, 60))):
        P.circle((x - 50 * s + k * 50 * s, y - 60 * s), 16 * s, fill=c, ink=INK, w=3 * s)
    jx0, jx1, jt = x - 90 * s, x + 90 * s, y - 470 * s
    jar = [(x - 70 * s, y - 120 * s), (x + 70 * s, y - 120 * s), (jx1, jt), (jx0, jt)]
    lvl = y - 120 * s - (350 * s) * level
    P.poly(jar, fill=(220, 236, 246), alpha=0.6)
    if level > 0:
        P.poly([(x - 70 * s, y - 120 * s), (x + 70 * s, y - 120 * s), (lerp(x + 70 * s, jx1, level), lvl), (lerp(x - 70 * s, jx0, level), lvl)], fill=fill)
        if on:
            for k in range(4):
                a = t * 18 + k * 1.6
                P.arc((x, lerp(y - 120 * s, lvl, 0.5)), (30 + k * 16) * s, math.degrees(a) % 360, math.degrees(a) % 360 + 90, shade(fill, 0.75), 6 * s)
    P.poly(jar, ink=INK, w=OL * s)
    P.stroke([(jx1 - 10 * s, jt + 60 * s), (x + 150 * s, jt + 90 * s), (x + 150 * s, y - 230 * s), (x + 75 * s, y - 180 * s)], INK, 14 * s)
    P.rect(jx0 - 10 * s, jt - 30 * s, jx1 + 10 * s, jt + 4 * s, fill=(60, 62, 70), ink=INK, w=OL * s, r=10 * s)
    P.line((x - 50 * s + 2 * s * math.sin(t * 50), jt + 120 * s), (x - 40 * s, jt + 80 * s), WHITE, 6 * s) if not on else None
    _reg(P, oid, (x - 120 * s, jt - 30 * s, x + 160 * s, y))


def garam(P: Pen, x: float, y: float, s: float = 1.0, rot: float = 0.0, pour: float = 0.0, t: float = 0.0, oid: str = "garam") -> None:
    """Salt shaker (bottom-centre at x,y before rotation); pour>0 = grains falling from the cap."""
    a = math.radians(rot)

    def R(px, py):
        return (x + (px * math.cos(a) - py * math.sin(a)) * s, y + (px * math.sin(a) + py * math.cos(a)) * s)
    P.poly([R(-50, 0), R(50, 0), R(56, -150), R(-56, -150)], fill=(244, 246, 250), ink=INK, w=OL * s)
    P.poly([R(-44, -40), R(44, -40), R(48, -110), R(-48, -110)], fill=(60, 110, 200))
    P.text(*R(0, -75), "GARAM", 22 * s, WHITE)
    P.poly([R(-58, -150), R(58, -150), R(46, -200), R(-46, -200)], fill=(200, 204, 212), ink=INK, w=OL * s)
    for k in range(5):
        P.circle(R(-30 + k * 15, -186), 3.5 * s, fill=INK)
    if pour > 0:
        cx, cy = R(0, -205)
        for k in range(26):
            ph = (t * 2.2 + k * 0.071) % 1.0
            P.circle((cx + (k * 17 % 60 - 30) * s + 10 * s * math.sin(k), cy + ph * 260 * s), 4 * s, fill=WHITE, ink=(150, 150, 160), w=1, alpha=pour)
    _reg(P, oid, (x - 70 * s, y - 210 * s, x + 70 * s, y + 10 * s))


def cobek(P: Pen, x: float, y: float, s: float = 1.0, t: float = 0.0, grind: float = 1.0, oid: str = "cobek_ulekan") -> None:
    """Stone mortar (cobek) with red bumbu and the ulekan pestle grinding."""
    P.ellipse((x, y + 20 * s), 200 * s, 30 * s, fill=(0, 0, 0), alpha=0.2)
    P.poly([(x - 200 * s, y - 50 * s), (x + 200 * s, y - 50 * s), (x + 150 * s, y + 20 * s), (x - 150 * s, y + 20 * s)], fill=(84, 82, 86), ink=INK, w=OL * s)
    P.ellipse((x, y - 50 * s), 200 * s, 40 * s, fill=(110, 108, 112), ink=INK, w=OL * s)
    P.ellipse((x, y - 46 * s), 150 * s, 26 * s, fill=(206, 70, 40))
    for k in range(10):
        P.circle((x - 110 * s + k * 24 * s, y - 46 * s + 8 * s * math.sin(k * 1.7)), 5 * s, fill=(240, 200, 80) if k % 3 else (250, 240, 220))
    a = t * 7 * grind
    px, py = x + 60 * s * math.cos(a), y - 46 * s + 10 * s * math.sin(a)
    P.stroke([(px, py), (px + 70 * s, py - 120 * s)], INK, 50 * s)
    P.stroke([(px, py), (px + 70 * s, py - 120 * s)], (128, 126, 130), 40 * s)
    _reg(P, oid, (x - 200 * s, y - 180 * s, x + 200 * s, y + 30 * s))


def parutan(P: Pen, x: float, y: float, s: float = 1.0, t: float = 0.0, k: float = 1.0, oid: str = "parutan_kelapa") -> None:
    """Flat metal grater leaning on a bowl, a coconut half moving up/down, white shreds piling."""
    P.ellipse((x, y), 170 * s, 40 * s, fill=(240, 240, 236), ink=INK, w=OL * s)
    P.ellipse((x, y - 10 * s), 120 * s, 24 * s, fill=WHITE)
    for i in range(14):
        P.line((x - 90 * s + i * 13 * s, y - 14 * s), (x - 84 * s + i * 13 * s, y - 2 * s), (220, 220, 210), 3 * s)
    g = [(x - 70 * s, y - 20 * s), (x + 70 * s, y - 20 * s), (x + 50 * s, y - 360 * s), (x - 50 * s, y - 360 * s)]
    P.poly(g, fill=(206, 210, 218), ink=INK, w=OL * s)
    for r in range(12):
        for c in range(5):
            P.circle((x - 40 * s + c * 20 * s + (r % 2) * 10 * s, y - 50 * s - r * 25 * s), 3.5 * s, fill=(110, 116, 126))
    P.rect(x - 60 * s, y - 400 * s, x + 60 * s, y - 356 * s, fill=(170, 110, 60), ink=INK, w=OL * s, r=12 * s)
    cy = y - 140 * s - 120 * s * (0.5 + 0.5 * math.sin(t * 8 * k))
    kelapa(P, x + 10 * s, cy, 0.8 * s, half=True, oid=None)
    _reg(P, oid, (x - 170 * s, y - 400 * s, x + 170 * s, y + 40 * s))


def sutil(P: Pen, a, b, s: float = 1.0, oid: Optional[str] = "sutil") -> None:
    """Wooden spatula from a (handle end) to b (blade)."""
    P.stroke([a, b], INK, 20 * s)
    P.stroke([a, b], (190, 140, 84), 13 * s)
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) + 1e-6
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    P.poly([(b[0] + nx * 24 * s, b[1] + ny * 24 * s), (b[0] + ux * 70 * s + nx * 28 * s, b[1] + uy * 70 * s + ny * 28 * s),
            (b[0] + ux * 70 * s - nx * 28 * s, b[1] + uy * 70 * s - ny * 28 * s), (b[0] - nx * 24 * s, b[1] - ny * 24 * s)],
           fill=(200, 150, 90), ink=INK, w=4 * s)
    if oid:
        P.reg(oid, (min(a[0], b[0]) - 40, min(a[1], b[1]) - 40, max(a[0], b[0]) + 80, max(a[1], b[1]) + 80))


# ============================================================================================ effects
def smoke(P: Pen, x: float, y: float, s: float, t: float, k: float = 1.0, col=(150, 150, 156), oid: Optional[str] = "asap") -> None:
    if k <= 0:
        return
    for i in range(9):
        ph = (t * 0.35 + i * 0.113) % 1.0
        cx = x + (i % 3 - 1) * 90 * s + 60 * s * math.sin(t * 0.9 + i)
        cy = y - ph * 620 * s
        r = (60 + 120 * ph) * s
        P.circle((cx, cy), r, fill=col, alpha=0.45 * k * (1 - ph) ** 0.7)
    if oid:
        P.reg(oid, (x - 260 * s, y - 700 * s, x + 260 * s, y))


def smudge(P: Pen, j: dict, s: float, col=(226, 110, 40)) -> None:
    """Bumbu smears on a character's face (from toon joints)."""
    hx, hy = j["head"]
    for dx, dy, rx, ry, r in ((-26, 22, 16, 8, -20), (30, 30, 14, 7, 15), (8, -38, 12, 6, 0)):
        P.ellipse((hx + dx * s, hy + dy * s), rx * s, ry * s, rot=r, fill=col, alpha=0.85)


def clock_face(P: Pen, x: float, y: float, r: float, hh: float, mm: float, shake: float = 0.0, t: float = 0.0, oid: str = "jam_dinding") -> None:
    x += shake * 10 * math.sin(t * 50)
    P.circle((x + 6, y + 8), r, fill=(0, 0, 0), alpha=0.2)
    P.circle((x, y), r, fill=WHITE, ink=INK, w=max(4, r * 0.07))
    P.circle((x, y), r * 0.9, ink=(220, 60, 50), w=max(3, r * 0.04))
    for k in range(12):
        a = math.radians(k * 30 - 90)
        P.line((x + r * 0.78 * math.cos(a), y + r * 0.78 * math.sin(a)), (x + r * 0.88 * math.cos(a), y + r * 0.88 * math.sin(a)), INK, max(3, r * 0.04))
    for lab, k in (("12", 0), ("3", 3), ("6", 6), ("9", 9)):
        a = math.radians(k * 30 - 90)
        P.text(x + r * 0.64 * math.cos(a), y + r * 0.64 * math.sin(a), lab, r * 0.2, INK)
    ah = math.radians((hh % 12 + mm / 60) * 30 - 90)
    am = math.radians(mm * 6 - 90)
    P.line((x, y), (x + r * 0.45 * math.cos(ah), y + r * 0.45 * math.sin(ah)), INK, r * 0.08)
    P.line((x, y), (x + r * 0.72 * math.cos(am), y + r * 0.72 * math.sin(am)), INK, r * 0.05)
    P.circle((x, y), r * 0.06, fill=(220, 60, 50))
    P.reg(oid, (x - r, y - r, x + r, y + r))


def time_card(P: Pen, txt: str, k: float, y: float = 560, col=(250, 214, 60)) -> None:
    if k <= 0:
        return
    w = 54 * 0.62 * len(txt) + 120
    yy = y - (1 - min(1, k)) * 200
    P.rect(540 - w / 2 + 10, yy - 70 + 12, 540 + w / 2 + 10, yy + 70 + 12, fill=(0, 0, 0), r=28, alpha=0.3)
    P.rect(540 - w / 2, yy - 70, 540 + w / 2, yy + 70, fill=col, ink=INK, w=7, r=28)
    P.text(540, yy, txt, 62, INK)
    P.reg("kartu_waktu", (540 - w / 2, yy - 70, 540 + w / 2, yy + 70))


def name_card(P: Pen, x: float, y: float, name: str, sub: str, col, k: float) -> None:
    if k <= 0:
        return
    w = max(46 * 0.62 * len(sub), 70 * 0.62 * len(name)) + 90
    xx = x - (1 - min(1, k)) * 600
    P.rect(xx - w / 2, y - 80, xx + w / 2, y + 80, fill=WHITE, ink=INK, w=6, r=24)
    P.rect(xx - w / 2, y - 80, xx - w / 2 + 26, y + 80, fill=col)
    P.text(xx + 13, y - 26, name, 70, col, stroke=0)
    P.text(xx + 13, y + 40, sub, 40, INK)
    P.reg("kartu_nama", (xx - w / 2, y - 80, xx + w / 2, y + 80))


# ============================================================================================ sets
def keranjang(P: Pen, x: float, y: float, w: float, h: float, col=(196, 150, 88)) -> None:
    """Woven bamboo basket (bakul) — top rim at y."""
    body = [(x - w / 2, y), (x + w / 2, y), (x + w * 0.4, y + h), (x - w * 0.4, y + h)]
    P.poly(body, fill=col, ink=INK, w=4)
    for k in range(1, 4):
        yy = y + h * k / 4
        ww = w / 2 - (w * 0.1) * k / 4
        P.line((x - ww + 4, yy), (x + ww - 4, yy), shade(col, 0.75), 3)
    for k in range(-3, 4):
        P.line((x + k * w / 8, y + 3), (x + k * w / 10, y + h - 3), shade(col, 0.8), 2.5)
    P.rect(x - w / 2 - 6, y - 8, x + w / 2 + 6, y + 8, fill=shade(col, 0.85), ink=INK, w=4, r=6)


def _produce(P: Pen, kind: str, x: float, y: float, w: float) -> None:
    """A heap of one produce kind sitting on a basket rim at y (heap centred at x, width w)."""
    rows = ((0, 5), (1, 4), (2, 2))
    if kind == "tomat":
        for r, n in rows:
            for i in range(n):
                cx = x - (n - 1) * w / 10 + i * w / 5
                cy = y - 14 - r * 24
                P.circle((cx, cy), 17, fill=(226, 54, 40), ink=INK, w=3)
                P.circle((cx - 6, cy - 6), 4, fill=(255, 160, 140))
                P.poly([(cx - 7, cy - 15), (cx, cy - 22), (cx + 7, cy - 15), (cx, cy - 12)], fill=(60, 140, 50))
    elif kind == "bawang":
        for r, n in rows:
            for i in range(n):
                cx = x - (n - 1) * w / 10 + i * w / 5
                cy = y - 12 - r * 22
                P.poly([(cx - 14, cy + 6), (cx - 12, cy - 8), (cx, cy - 22), (cx + 12, cy - 8), (cx + 14, cy + 6), (cx, cy + 12)],
                       fill=(170, 60, 96), ink=INK, w=3)
                P.line((cx, cy - 18), (cx, cy + 8), (210, 120, 150), 2)
    elif kind == "kol":
        for i, (dx, dy) in enumerate(((-w / 4, -26), (w / 4, -26), (0, -60))):
            cx, cy = x + dx, y + dy
            P.circle((cx, cy), 32, fill=(170, 214, 120), ink=INK, w=3.5)
            P.arc((cx - 10, cy), 24, 200, 330, (110, 170, 80), 3)
            P.arc((cx + 10, cy + 4), 22, 210, 340, (110, 170, 80), 3)
    elif kind == "wortel":
        for i in range(6):
            a = math.radians(-30 + i * 12)
            cx, cy = x - w / 3 + i * w / 8, y - 20 - (i % 2) * 10
            tip = (cx + 60 * math.cos(a), cy + 60 * math.sin(a))
            P.poly([(cx, cy - 10), (cx, cy + 10), tip], fill=(240, 130, 40), ink=INK, w=3)
            P.stroke([(cx, cy), (cx - 22, cy - 18)], (70, 150, 60), 6)
    elif kind == "telur":
        P.rect(x - w / 2, y - 26, x + w / 2, y, fill=(214, 196, 160), ink=INK, w=3)
        for r in range(2):
            for i in range(5):
                P.ellipse((x - w * 0.4 + i * w / 5, y - 30 - r * 24), 14, 18, fill=(236, 190, 140) if (i + r) % 2 else (246, 220, 186), ink=INK, w=3)
    elif kind == "jeruk":
        for r, n in rows:
            for i in range(n):
                cx = x - (n - 1) * w / 10 + i * w / 5
                cy = y - 14 - r * 24
                P.circle((cx, cy), 17, fill=(250, 160, 40), ink=INK, w=3)
                P.circle((cx + 2, cy - 15), 3, fill=(80, 140, 50))
    elif kind == "cabai":
        cabai(P, x, y - 30, 0.55, n=10, oid=None)


STALL_GOODS = (("tomat", "bawang", "kol", "wortel"), ("cabai", "telur", "jeruk", "bawang"), ("kol", "tomat", "telur", "jeruk"))


def pasar(P: Pen, t: float, floor: float = 1500.0) -> None:
    """Traditional market alley: striped tarp awnings, real produce in woven baskets, bulbs, hanging bananas, scale."""
    for i in range(12):
        P.rect(-600, -400 + i * 120, 1700, -280 + i * 120 + 2, fill=(int(lerp(150, 226, i / 11)), int(lerp(206, 240, i / 11)), int(lerp(240, 250, i / 11))))
    for k, (x0, col) in enumerate(((-120, (40, 110, 200)), (330, (236, 120, 40)), (760, (40, 150, 90)))):
        P.rect(x0, 420, x0 + 420, floor - 300, fill=(150, 104, 66), ink=INK, w=OL)            # stall back (plank wall)
        P.rect(x0 + 20, 470, x0 + 400, floor - 330, fill=(120, 80, 50))
        for j in range(1, 6):
            P.line((x0 + 20 + j * 63, 470), (x0 + 20 + j * 63, floor - 330), (104, 68, 42), 3)
        for sh in range(2):                                                                    # two tiers of baskets
            yy = 640 + sh * 300
            P.rect(x0 + 10, yy + 90, x0 + 410, yy + 108, fill=(96, 62, 40), ink=INK, w=3)
            for g in range(2):
                bx = x0 + 110 + g * 200
                kind = STALL_GOODS[k][sh * 2 + g]
                keranjang(P, bx, yy + 20, 170, 70)
                _produce(P, kind, bx, yy + 14, 150)
        for st in range(7):                                                                    # striped awning
            c = col if st % 2 == 0 else WHITE
            P.poly([(x0 - 30 + st * 68, 330), (x0 + 38 + st * 68, 330), (x0 + 38 + st * 68, 440), (x0 - 30 + st * 68, 440)], fill=c, ink=INK, w=3)
        for st in range(7):
            P.arc((x0 + 4 + st * 68, 440), 34, 0, 180, INK, 3)
            P.poly([(x0 - 30 + st * 68, 440)] + [(x0 + 4 + st * 68 + 34 * math.cos(math.radians(a)), 440 + 26 * math.sin(math.radians(a))) for a in range(180, -1, -20)][::-1] +
                   [(x0 + 38 + st * 68, 440)], fill=col if st % 2 == 0 else WHITE)
        bxl = x0 + 300                                                                          # swinging light bulb
        sw = 6 * math.sin(t * 2.2 + k)
        P.line((bxl, 470), (bxl + sw, 540), INK, 3)
        P.glow((bxl + sw, 560), 70, (255, 230, 150), 0.35)
        P.ellipse((bxl + sw, 562), 16, 20, fill=(255, 244, 190), ink=INK, w=3)
        P.rect(bxl + sw - 8, 536, bxl + sw + 8, 546, fill=(150, 150, 150), ink=INK, w=2)
        P.reg(f"lapak_{k + 1}", (x0 - 30, 330, x0 + 420, floor - 300))
    for bx in (150, 600):                                                                      # hanging banana bunch on a hook
        P.line((bx, 440), (bx, 500), INK, 4)
        P.rect(bx - 6, 500, bx + 6, 540, fill=(110, 150, 60), ink=INK, w=3)
        for row in range(2):
            for j in range(5):
                a = math.radians(-50 + j * 25)
                cx, cy = bx + 30 * math.cos(a) * (1 + row * 0.3), 560 + row * 40 + 26 * math.sin(a)
                P.poly([(cx - 9, cy - 20), (cx + 9, cy - 20), (cx + 14, cy + 30), (cx + 2, cy + 44), (cx - 8, cy + 30)],
                       fill=(250, 210, 60) if row else (240, 196, 50), ink=INK, w=3)
                P.circle((cx + 2, cy + 44), 3, fill=(80, 60, 30))
        P.reg("pisang_gantung", (bx - 70, 440, bx + 70, 680))
    P.rect(-600, floor - 300, 1700, 2200, fill=(150, 146, 140))                                 # wet concrete floor
    for k in range(8):
        P.ellipse((80 + k * 140, floor + 80 + (k % 3) * 60), 60, 10, fill=(176, 186, 196), alpha=0.6)
    P.rect(-40, floor - 330, 1120, floor - 290, fill=(126, 84, 52), ink=INK, w=OL)            # front plank counter
    for kx, kc in ((90, (220, 60, 50)), (980, (60, 120, 200))):                               # plastic crates on the floor
        P.rect(kx - 90, floor - 290, kx + 90, floor - 170, fill=kc, ink=INK, w=4, r=6)
        for j in range(4):
            P.rect(kx - 72 + j * 40, floor - 270, kx - 46 + j * 40, floor - 236, fill=shade(kc, 0.7), r=4)
    P.reg("krat_plastik", (0, floor - 290, 1080, floor - 170))
    P.reg("pasar_tradisional", (0, 330, 1080, floor))
    P.rect(380, 230, 700, 320, fill=(220, 50, 40), ink=INK, w=OL, r=14)
    P.text(540, 275, "PASAR PAGI", 46, WHITE, stroke=4)
    P.reg("papan_pasar", (380, 230, 700, 320))


def timbangan(P: Pen, x: float, y: float, s: float = 1.0, k: float = 0.6, oid: str = "timbangan") -> None:
    """Hanging market scale (dacin): round dial, hook and pan."""
    P.line((x, y - 120 * s), (x, y - 70 * s), INK, 5 * s)
    P.circle((x, y), 70 * s, fill=(230, 60, 50), ink=INK, w=OL * s)
    P.circle((x, y), 52 * s, fill=WHITE, ink=INK, w=3 * s)
    for i in range(9):
        a = math.radians(-210 + i * 30)
        P.line((x + 44 * s * math.cos(a), y + 44 * s * math.sin(a)), (x + 52 * s * math.cos(a), y + 52 * s * math.sin(a)), INK, 3 * s)
    a = math.radians(-210 + 240 * k)
    P.line((x, y), (x + 40 * s * math.cos(a), y + 40 * s * math.sin(a)), RED, 4 * s)
    for dx in (-60, 60):
        P.line((x, y + 70 * s), (x + dx * s, y + 150 * s), INK, 3 * s)
    P.ellipse((x, y + 155 * s), 80 * s, 18 * s, fill=(190, 194, 200), ink=INK, w=4 * s)
    _reg(P, oid, (x - 80 * s, y - 120 * s, x + 80 * s, y + 175 * s))


def tampah(P: Pen, x: float, y: float, s: float = 1.0) -> None:
    """Round woven bamboo tray the seller lays produce on."""
    P.ellipse((x, y + 8 * s), 175 * s, 62 * s, fill=(0, 0, 0), alpha=0.18)
    P.ellipse((x, y), 175 * s, 60 * s, fill=(210, 168, 104), ink=INK, w=OL * s)
    P.ellipse((x, y), 155 * s, 50 * s, fill=(222, 184, 120), ink=(170, 126, 70), w=3 * s)
    for k in range(-6, 7):
        P.line((x + k * 22 * s - 20 * s, y - 46 * s * math.sqrt(max(0, 1 - (k / 7) ** 2))),
               (x + k * 22 * s + 20 * s, y + 46 * s * math.sqrt(max(0, 1 - (k / 7) ** 2))), (190, 146, 86), 2 * s)


def lorong(P: Pen, t: float) -> None:
    """Kos corridor in perspective: numbered doors, sandals, ceiling lamp."""
    vp = (540, 860)
    P.rect(-600, -400, 1700, 2200, fill=(228, 206, 160))
    P.poly([(-600, 2200), (1700, 2200), (vp[0] + 90, vp[1] + 120), (vp[0] - 90, vp[1] + 120)], fill=(200, 192, 182))
    for k in range(9):
        P.line((vp[0] - 90 + k * 22, vp[1] + 120), (-600 + k * 290, 2200), (180, 172, 162), 3)
    P.poly([(-600, -400), (1700, -400), (vp[0] + 90, vp[1] - 160), (vp[0] - 90, vp[1] - 160)], fill=(244, 240, 230))
    P.poly([(-600, -400), (vp[0] - 90, vp[1] - 160), (vp[0] - 90, vp[1] + 120), (-600, 2200)], fill=(236, 214, 170))
    P.poly([(1700, -400), (vp[0] + 90, vp[1] - 160), (vp[0] + 90, vp[1] + 120), (1700, 2200)], fill=(222, 198, 152))
    P.rect(vp[0] - 90, vp[1] - 160, vp[0] + 90, vp[1] + 120, fill=(250, 240, 210), ink=INK, w=4)
    for side in (-1, 1):
        for d, (u0, u1) in enumerate(((0.05, 0.3), (0.42, 0.6), (0.68, 0.8))):
            def pt(u, v):
                ex = lerp(540 + side * 1100, vp[0] + side * 90, u)
                top = lerp(-400, vp[1] - 160, u)
                bot = lerp(2200, vp[1] + 120, u)
                return (ex, lerp(top, bot, v))
            q = [pt(u0, 0.42), pt(u1, 0.42), pt(u1, 0.9), pt(u0, 0.9)]
            P.poly(q, fill=(150, 96, 60), ink=INK, w=4)
            cx = (q[0][0] + q[1][0]) / 2
            cy = lerp(q[0][1], q[3][1], 0.2)
            P.text(cx, cy, str(d * 2 + (1 if side < 0 else 2)), 40 * (1 - u0 * 0.8), WHITE, stroke=3)
    P.circle((540, 120), 40, fill=(255, 246, 200), ink=INK, w=4)
    P.glow((540, 160), 600, (255, 236, 180), 0.25)
    P.reg("lorong_kos", (0, 0, 1080, 1920))
    del t


def kulkas(P: Pen, x: float, yb: float, s: float = 1.0, open_k: float = 1.0, inside=None, oid: str = "kulkas") -> None:
    """Single-door fridge; open_k 0..1 swings the door to the right showing shelves; inside(x0,y0,x1,y1) paints food."""
    w, h = 420 * s, 900 * s
    x0, x1, y0 = x - w / 2, x + w / 2, yb - h
    P.rect(x0 + 14, y0 + 14, x1 + 14, yb + 14, fill=(0, 0, 0), alpha=0.18, r=24 * s)
    P.rect(x0, y0, x1, yb, fill=(232, 238, 244), ink=INK, w=OL * s, r=24 * s)
    if open_k > 0:
        P.rect(x0 + 24 * s, y0 + 24 * s, x1 - 24 * s, yb - 24 * s, fill=(246, 250, 252), ink=(170, 180, 190), w=3 * s, r=12 * s)
        P.glow((x, y0 + 200 * s), 300 * s, (220, 240, 255), 0.4)
        for k in range(1, 4):
            yy = y0 + k * h / 4
            P.rect(x0 + 24 * s, yy - 6 * s, x1 - 24 * s, yy + 6 * s, fill=(200, 214, 226), ink=(160, 170, 180), w=2 * s)
        P.rect(x0 + 50 * s, y0 + 1 * h / 4 - 90 * s, x0 + 120 * s, y0 + h / 4 - 6 * s, fill=(240, 240, 230), ink=INK, w=3 * s, r=6 * s)   # milk
        P.circle((x1 - 80 * s, y0 + 3 * h / 4 - 40 * s), 34 * s, fill=(240, 130, 40), ink=INK, w=3 * s)                                   # orange
        if inside:
            inside(x0 + 24 * s, y0 + h / 4, x1 - 24 * s, y0 + h / 2)
        dw = w * (0.2 + 0.25 * open_k)
        P.poly([(x1, y0), (x1 + dw, y0 + 40 * s), (x1 + dw, yb - 40 * s), (x1, yb)], fill=(214, 222, 230), ink=INK, w=OL * s)
        for k in range(3):
            yy = y0 + (k + 1) * h / 4
            P.line((x1 + 10 * s, yy), (x1 + dw - 10 * s, yy + 10 * s), (170, 180, 190), 6 * s)
    else:
        P.rect(x1 - 50 * s, y0 + 120 * s, x1 - 30 * s, y0 + 380 * s, fill=(160, 168, 178), ink=INK, w=3 * s, r=8 * s)
    _reg(P, oid, (x0, y0, x1 + w * 0.45, yb))


def kotak_rendang(P: Pen, x: float, y: float, s: float = 1.0, note: bool = True, note_k: float = 1.0, oid: str = "kotak_rendang") -> None:
    """Clear food container full of rendang, with a yellow sticky note in Ibu's handwriting."""
    P.rect(x - 170 * s, y - 100 * s, x + 170 * s, y + 70 * s, fill=(110, 52, 30), r=18 * s)
    for k in range(12):
        bx = x - 140 * s + (k * 47 % 280) * s
        by = y - 60 * s + (k * 29 % 110) * s
        P.poly([(bx - 22 * s, by), (bx - 8 * s, by - 18 * s), (bx + 18 * s, by - 12 * s), (bx + 22 * s, by + 8 * s), (bx - 4 * s, by + 14 * s)],
               fill=(88, 38, 22), ink=INK, w=2.5 * s)
    P.rect(x - 176 * s, y - 106 * s, x + 176 * s, y + 76 * s, fill=(230, 244, 255), alpha=0.25, ink=INK, w=OL * s, r=22 * s)
    P.rect(x - 186 * s, y - 128 * s, x + 186 * s, y - 100 * s, fill=(90, 170, 230), ink=INK, w=OL * s, r=10 * s)
    if note and note_k > 0:
        a = math.radians(-5)
        nx, ny = x + 10 * s, y - 10 * s
        sz = 230 * s * min(1, note_k * 1.4)

        def R(px, py):
            return (nx + (px * math.cos(a) - py * math.sin(a)) * sz / 230, ny + (px * math.sin(a) + py * math.cos(a)) * sz / 230)
        P.poly([R(-115, -80), R(115, -80), R(115, 80), R(-115, 80)], fill=(255, 236, 110), ink=INK, w=4 * s)
        P.text(*R(0, -36), "Buat anak-anak", 25 * sz / 230, (40, 60, 150))
        P.text(*R(0, 6), "kos Ibu", 30 * sz / 230, (40, 60, 150))
        S.heart(P, *R(0, 50), 16 * sz / 230)
        P.reg("catatan_ibu", (nx - 120 * s, ny - 90 * s, nx + 120 * s, ny + 90 * s))
    _reg(P, oid, (x - 190 * s, y - 130 * s, x + 190 * s, y + 80 * s))


def piring_rendang(P: Pen, x: float, y: float, s: float = 1.0, eaten: float = 0.0, oid: str = "piring_nasi_rendang") -> None:
    P.ellipse((x, y + 10 * s), 190 * s, 56 * s, fill=(0, 0, 0), alpha=0.18)
    P.ellipse((x, y), 190 * s, 56 * s, fill=WHITE, ink=INK, w=OL * s)
    P.ellipse((x, y - 4 * s), 150 * s, 40 * s, ink=(200, 206, 214), w=3 * s)
    r = 1 - 0.5 * eaten
    P.ellipse((x - 50 * s, y - 24 * s), 80 * s * r, 44 * s * r, fill=(252, 252, 246), ink=INK, w=3.5 * s)
    for k in range(int(4 - 2 * eaten)):
        bx, by = x + (40 + k * 34) * s, y - 14 * s - (k % 2) * 16 * s
        P.poly([(bx - 26 * s, by), (bx - 10 * s, by - 22 * s), (bx + 22 * s, by - 16 * s), (bx + 26 * s, by + 8 * s), (bx - 4 * s, by + 16 * s)],
               fill=(100, 44, 26), ink=INK, w=3 * s)
    P.ellipse((x + 30 * s, y + 18 * s), 46 * s, 10 * s, fill=(150, 70, 30), alpha=0.8)
    _reg(P, oid, (x - 190 * s, y - 70 * s, x + 190 * s, y + 60 * s))


def tikar(P: Pen, x: float, y: float, w: float, h: float, oid: str = "tikar") -> None:
    pts = [(x - w / 2 + 80, y - h / 2), (x + w / 2 - 80, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]
    P.poly(pts, fill=(222, 184, 110), ink=INK, w=OL)
    for k in range(1, 12):
        u = k / 12
        P.line((lerp(pts[0][0], pts[1][0], u), pts[0][1]), (lerp(pts[3][0], pts[2][0], u), pts[3][1]), (190, 140, 70), 4)
    for k in range(1, 5):
        v = k / 5
        P.line((lerp(pts[0][0], pts[3][0], v), lerp(pts[0][1], pts[3][1], v)), (lerp(pts[1][0], pts[2][0], v), lerp(pts[1][1], pts[2][1], v)),
               (200, 60, 60) if k % 2 else (60, 120, 70), 6)
    _reg(P, oid, (x - w / 2, y - h / 2, x + w / 2, y + h / 2))


def rumah_gadang(P: Pen, x: float, y: float, s: float = 1.0, oid: str = "rumah_gadang") -> None:
    """Minangkabau house: stilts, carved red-brown walls, the signature upswept 'gonjong' horn roof."""
    P.rect(x - 220 * s, y - 20 * s, x + 220 * s, y + 70 * s, fill=(120, 80, 50), ink=INK, w=4 * s)
    for k in range(7):
        P.rect(x - 200 * s + k * 66 * s, y + 70 * s, x - 188 * s + k * 66 * s, y + 140 * s, fill=(100, 66, 40), ink=INK, w=3 * s)
    P.rect(x - 200 * s, y - 150 * s, x + 200 * s, y - 20 * s, fill=(170, 60, 40), ink=INK, w=4 * s)
    for k in range(9):
        P.circle((x - 180 * s + k * 45 * s, y - 85 * s), 14 * s, fill=(240, 190, 70), ink=INK, w=2.5 * s)
    for wx in (-110, 110):
        P.rect(x + (wx - 30) * s, y - 135 * s, x + (wx + 30) * s, y - 60 * s, fill=(60, 36, 26), ink=INK, w=3 * s)
    roof = [(x - 280 * s, y - 330 * s), (x - 200 * s, y - 200 * s), (x - 80 * s, y - 250 * s), (x, y - 360 * s), (x + 80 * s, y - 250 * s),
            (x + 200 * s, y - 200 * s), (x + 280 * s, y - 330 * s), (x + 220 * s, y - 150 * s), (x - 220 * s, y - 150 * s)]
    P.poly(roof, fill=(60, 50, 46), ink=INK, w=OL * s)
    for hx in (-280, 0, 280):
        P.line((x + hx * s, y - (360 if hx == 0 else 330) * s), (x + hx * s * 1.04, y - (400 if hx == 0 else 370) * s), INK, 8 * s)
    _reg(P, oid, (x - 290 * s, y - 400 * s, x + 290 * s, y + 140 * s))


def door_frame_open(P: Pen, x: float, yb: float, h: float = 760, w: float = 360, inside=(250, 236, 200)) -> None:
    """An open doorway (door swung inward) seen from inside: a bright rectangle someone can stand in."""
    x0, x1, y0 = x - w / 2, x + w / 2, yb - h
    P.rect(x0 - 26, y0 - 26, x1 + 26, yb, fill=(130, 86, 54), ink=INK, w=OL)
    P.rect(x0, y0, x1, yb, fill=inside)
    P.poly([(x0, y0), (x0 + 70, y0 + 40), (x0 + 70, yb - 10), (x0, yb)], fill=(150, 96, 60), ink=INK, w=OL)
    P.reg("pintu_terbuka", (x0 - 26, y0 - 26, x1 + 26, yb))


def rak_gantung(P: Pen, x0: float, x1: float, y: float, t: float = 0.0, oid: str = "gantungan_alat_dapur") -> None:
    """Wall rail with hooks: sutil, centong sayur, saringan, parutan kecil."""
    P.rect(x0, y - 8, x1, y + 8, fill=(190, 194, 204), ink=INK, w=4, r=6)
    n = 4
    for i in range(n):
        hx = lerp(x0 + 40, x1 - 40, i / (n - 1))
        sw = 3 * math.sin(t * 1.4 + i)
        P.arc((hx, y + 14), 8, 0, 180, INK, 3)
        top = (hx, y + 22)
        if i == 0:                                     # sutil (wooden turner)
            P.stroke([top, (hx + sw, y + 140)], (150, 100, 60), 12)
            P.rect(hx + sw - 26, y + 140, hx + sw + 26, y + 200, fill=(170, 116, 70), ink=INK, w=3, r=6)
        elif i == 1:                                   # centong sayur (ladle)
            P.stroke([top, (hx + sw, y + 150)], (200, 204, 212), 8)
            P.ellipse((hx + sw, y + 170), 30, 24, fill=(200, 204, 212), ink=INK, w=3)
        elif i == 2:                                   # saringan (strainer)
            P.stroke([top, (hx + sw, y + 110)], (200, 204, 212), 8)
            P.circle((hx + sw, y + 150), 42, fill=(226, 228, 234), ink=INK, w=3)
            for k in range(-2, 3):
                P.line((hx + sw + k * 14, y + 116), (hx + sw + k * 14, y + 184), (170, 174, 184), 2)
        else:                                          # kain lap (dish towel)
            P.poly([(hx - 30, y + 20), (hx + 30, y + 20), (hx + 34 + sw, y + 170), (hx - 26 + sw, y + 170)], fill=(230, 90, 80), ink=INK, w=3)
            for k in range(3):
                P.line((hx - 28, y + 60 + k * 40), (hx + 32 + sw, y + 60 + k * 40), WHITE, 4)
    _reg(P, oid, (x0, y - 10, x1, y + 210))


def rice_cooker(P: Pen, x: float, yb: float, s: float = 1.0, oid: str = "rice_cooker") -> None:
    P.ellipse((x, yb), 92 * s, 16 * s, fill=(0, 0, 0), alpha=0.2)
    P.rect(x - 85 * s, yb - 120 * s, x + 85 * s, yb, fill=(246, 244, 238), ink=INK, w=OL * s, r=26 * s)
    P.ellipse((x, yb - 120 * s), 85 * s, 30 * s, fill=(236, 232, 224), ink=INK, w=OL * s)
    P.rect(x - 30 * s, yb - 160 * s, x + 30 * s, yb - 140 * s, fill=(90, 90, 96), ink=INK, w=3 * s, r=8 * s)
    P.rect(x - 40 * s, yb - 80 * s, x + 40 * s, yb - 40 * s, fill=(70, 160, 210), ink=INK, w=3 * s, r=8 * s)
    P.circle((x + 22 * s, yb - 60 * s), 6 * s, fill=(255, 120, 60))
    for k in range(3):
        P.circle((x - 40 * s + k * 40 * s, yb - 100 * s), 6 * s, fill=(230, 90, 120))     # flower print
    _reg(P, oid, (x - 90 * s, yb - 160 * s, x + 90 * s, yb))


def sabun_cuci(P: Pen, x: float, yb: float, s: float = 1.0, oid: str = "sabun_cuci_piring") -> None:
    P.poly([(x - 26 * s, yb), (x + 26 * s, yb), (x + 22 * s, yb - 100 * s), (x - 22 * s, yb - 100 * s)], fill=(90, 190, 90), ink=INK, w=4 * s)
    P.rect(x - 10 * s, yb - 122 * s, x + 10 * s, yb - 100 * s, fill=(240, 200, 60), ink=INK, w=3 * s)
    P.rect(x - 18 * s, yb - 74 * s, x + 18 * s, yb - 36 * s, fill=WHITE, ink=INK, w=2 * s, r=4 * s)
    P.circle((x, yb - 55 * s), 8 * s, fill=(250, 210, 60))
    _reg(P, oid, (x - 26 * s, yb - 122 * s, x + 26 * s, yb))
