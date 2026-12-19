"""
V14 furnished sets + recognisable everyday-Indonesia props (`src/lidi/sets.py`).

Toon style that matches `src/lidi/toon.py`: flat colours, bold ink outline, one-sided cel shadow, warm motivated light.
Every prop registers an object id (density QA) and is drawn at its true silhouette — no cubes/triangles standing in
for things (creator rule V11: "bentuk ... perlu di perjelas lagi bukan hanya bentuk kubus segitiga").

Sets (each fills the whole 1080x1920 stage; floor line FLOOR):
  kos_room(P, t, night=False, ...)   rented room: tiled floor, painted wall, window+curtain, calendar, clock, poster,
                                     kasur lantai, kipas angin, hanger + laundry, dispenser galon, rak
  kitchen_corner(P, t, ...)          kompor + tabung melon 3 kg + panci, rak piring, wastafel
  gang(P, t, ...)                    alley: houses with green gates, mango trees, tiang listrik + tangled wires, got
Props: calendar, mi_pack, kompor, gas_melon, panci, steam, bowl_noodle, phone_big, notif_card, geprek_box, wallet,
       kipas, keripik, rantang, motor_ojol, helmet, nasi_bungkus, mango_tree, gate, house, tiang_listrik, cat,
       sound_lines, onomatopoeia, sweat_drops, heart, thought_bubble, door, window, kasur, pillow, poster, clock_wall
"""
from __future__ import annotations

import math
from typing import Optional, Sequence, Tuple

import numpy as np

from src.lidi.core import INK, Pen, lerp
from src.lidi.toon import shade, tint

Col = Tuple[int, int, int]
WHITE = (255, 255, 255)
FLOOR = 1520.0
OL = 5.0

# palette — warm, readable at 360 px
WALL_KOS = (236, 214, 170)
WALL_KOS_D = (214, 188, 142)
TILE = (214, 206, 196)
TILE_L = (232, 226, 218)
WOOD = (166, 110, 68)
WOOD_D = (126, 80, 48)
RED = (226, 64, 52)
GREEN_GATE = (64, 168, 104)
LEAF = (70, 150, 70)
LEAF_D = (46, 112, 52)
SKY_DAY = ((132, 196, 240), (220, 238, 250))
SKY_NIGHT = ((24, 30, 64), (64, 66, 110))
OJOL_GREEN = (0, 170, 80)


def _reg(P: Pen, oid: Optional[str], box) -> None:
    if oid:
        P.reg(oid, box)


def _shadow(P: Pen, x: float, y: float, rx: float, ry: float = 0.0, a: float = 0.22) -> None:
    P.ellipse((x, y), rx, ry or rx * 0.18, fill=(0, 0, 0), alpha=a)


# ============================================================================================== SETS
def floor_tiles(P: Pen, y0: float, y1: float = 2100, col=TILE, col2=TILE_L, vp=(540, 900), n: int = 9) -> None:
    P.rect(-600, y0, 1700, y1, fill=col)
    # perspective grout lines toward a vanishing point
    for i in range(-n, n + 1):
        xb = 540 + i * 210
        xt = lerp(vp[0], xb, (y0 - vp[1]) / (y1 - vp[1])) if y1 != vp[1] else xb
        P.line((xt, y0), (xb, y1), shade(col, 0.86), 3)
    yy, k = y0, 26.0
    while yy < y1:
        P.line((-600, yy), (1700, yy), shade(col, 0.86), 3)
        yy += k
        k *= 1.45
    P.rect(-600, y0, 1700, y0 + 14, fill=shade(col, 0.8))          # skirting shadow
    P.poly([(-600, y0 + 14), (1700, y0 + 14), (1700, y0 + 70), (-600, y0 + 70)], fill=col2, alpha=0.25)


def wall(P: Pen, y1: float, col=WALL_KOS, stripe: bool = True, stains: bool = True) -> None:
    P.rect(-600, -400, 1700, y1, fill=col)
    if stripe:   # lower half painted darker (very common in kos)
        P.rect(-600, y1 - 260, 1700, y1, fill=shade(col, 0.9))
        P.line((-600, y1 - 260), (1700, y1 - 260), shade(col, 0.75), 5)
    if stains:   # damp patches = lived-in
        P.ellipse((180, 340), 70, 40, fill=shade(col, 0.94), alpha=0.6)
        P.ellipse((900, 560), 50, 70, fill=shade(col, 0.95), alpha=0.5)
    P.rect(-600, y1 - 26, 1700, y1, fill=WOOD_D)                     # plinth


def window(P: Pen, x: float, y: float, w: float = 300, h: float = 360, t: float = 0.0, night: bool = False,
           curtain: Col = (210, 80, 80), open_k: float = 0.55, oid: str = "jendela", outside=None) -> tuple:
    x0, y0, x1, y1 = x - w / 2, y - h / 2, x + w / 2, y + h / 2
    sky = SKY_NIGHT if night else SKY_DAY
    P.rect(x0 - 18, y0 - 18, x1 + 18, y1 + 18, fill=WOOD, ink=INK, w=OL)
    for k in range(6):
        yy = lerp(y0, y1, k / 6)
        P.rect(x0, yy, x1, lerp(y0, y1, (k + 1) / 6) + 1, fill=tuple(int(lerp(a, b, k / 5)) for a, b in zip(*sky)))
    if outside:
        outside(P, (x0, y0, x1, y1))
    elif not night:
        # roofs of the neighbours + a cloud
        P.poly([(x0, y1 - 70), (x0 + 90, y1 - 130), (x0 + 180, y1 - 70)], fill=(190, 90, 60))
        P.rect(x0 + 160, y1 - 110, x1, y1, fill=(230, 220, 200))
        cx = x0 + ((t * 12) % (w + 120)) - 60
        for dx, r in ((0, 26), (28, 32), (60, 24)):
            P.circle((cx + dx, y0 + 70), r, fill=WHITE)
    else:
        P.circle((x1 - 70, y0 + 80), 30, fill=(250, 240, 200))
        P.glow((x1 - 70, y0 + 80), 120, (200, 200, 255), 0.25)
    P.rect(x0, y0, x1, y1, ink=INK, w=OL)
    P.line((x, y0), (x, y1), WOOD, 12)
    P.line((x0, y), (x1, y), WOOD, 10)
    P.line((x, y0), (x, y1), INK, 2.5)
    # glass shine
    P.poly([(x0 + 20, y0 + 20), (x0 + 60, y0 + 20), (x0 + 20, y0 + 90)], fill=WHITE, alpha=0.35)
    # curtains on a rod, gently swaying
    P.line((x0 - 50, y0 - 34), (x1 + 50, y0 - 34), WOOD_D, 10)
    sw = 6 * math.sin(t * 1.3)
    cw = w * 0.5 * (1 - open_k) + 34
    for side in (-1, 1):
        ax = x0 - 40 if side < 0 else x1 + 40
        bx = ax - side * cw
        pts = [(ax, y0 - 34)]
        for i in range(9):
            pts.append((lerp(ax, bx, i / 8), y0 - 34 + (10 if i % 2 else 0)))
        pts += [(bx + sw, y1 + 40), (ax, y1 + 40)]
        P.poly(pts, fill=curtain, ink=INK, w=OL)
        for i in range(1, 4):
            fx = lerp(ax, bx, i / 4)
            P.line((fx, y0 - 20), (fx + sw * i / 4, y1 + 30), shade(curtain, 0.78), 4)
    _reg(P, oid, (x0 - 60, y0 - 40, x1 + 60, y1 + 40))
    return (x0, y0, x1, y1)


def calendar(P: Pen, x: float, y: float, s: float = 1.0, day: int = 28, month: str = "NOVEMBER", flip: float = 0.0,
             circled: bool = True, oid: str = "kalender") -> None:
    w, h = 190 * s, 240 * s
    P.circle((x, y - h / 2 - 16 * s), 7 * s, fill=INK)                 # nail
    P.line((x, y - h / 2 - 16 * s), (x - 40 * s, y - h / 2 + 4 * s), INK, 3 * s)
    P.line((x, y - h / 2 - 16 * s), (x + 40 * s, y - h / 2 + 4 * s), INK, 3 * s)
    P.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, fill=WHITE, ink=INK, w=OL * s, r=6 * s)
    P.rect(x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 52 * s, fill=RED, ink=INK, w=OL * s, r=6 * s)
    P.text(x, y - h / 2 + 27 * s, month, 26 * s, WHITE)
    P.text(x, y + 20 * s, str(day), 110 * s, (30, 30, 36))
    for k in range(-2, 3):          # spiral rings
        P.circle((x + k * 34 * s, y - h / 2), 7 * s, fill=(200, 200, 205), ink=INK, w=2.5 * s)
    if circled:
        P.ellipse((x, y + 24 * s), 72 * s, 62 * s, ink=RED, w=7 * s)
    if flip > 0:                      # page being torn off: lifts from the bottom and curls up
        k = min(1.0, flip)
        yb = lerp(y + h / 2, y - h / 2 + 52 * s, k)
        P.poly([(x - w / 2, y - h / 2 + 52 * s), (x + w / 2, y - h / 2 + 52 * s), (x + w / 2 + 30 * s * k, yb),
                (x - w / 2 - 20 * s * k, yb + 20 * s * k)], fill=(246, 246, 240), ink=INK, w=OL * s)
    _reg(P, oid, (x - w / 2, y - h / 2 - 20 * s, x + w / 2, y + h / 2))


def clock_wall(P: Pen, x: float, y: float, r: float = 56, t: float = 0.0, oid: str = "jam_dinding") -> None:
    P.circle((x, y), r + 8, fill=(60, 70, 90), ink=INK, w=OL)
    P.circle((x, y), r, fill=WHITE)
    for k in range(12):
        a = math.radians(k * 30)
        P.line((x + 0.82 * r * math.sin(a), y - 0.82 * r * math.cos(a)), (x + 0.94 * r * math.sin(a), y - 0.94 * r * math.cos(a)), INK, 4)
    am, ah = math.radians(t * 30), math.radians(200 + t * 2.5)
    P.line((x, y), (x + 0.75 * r * math.sin(am), y - 0.75 * r * math.cos(am)), INK, 5)
    P.line((x, y), (x + 0.5 * r * math.sin(ah), y - 0.5 * r * math.cos(ah)), INK, 7)
    P.circle((x, y), 6, fill=RED)
    _reg(P, oid, (x - r - 8, y - r - 8, x + r + 8, y + r + 8))


def poster(P: Pen, x: float, y: float, w: float = 200, h: float = 270, kind: str = "band", oid: str = "poster") -> None:
    P.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, fill=(40, 44, 70), ink=INK, w=OL)
    if kind == "band":
        P.circle((x, y - 20), 60, fill=(250, 200, 60))
        for i in range(3):
            P.rect(x - 60 + i * 44, y + 30, x - 30 + i * 44, y + 100, fill=(20, 20, 26))
            P.circle((x - 45 + i * 44, y + 18), 16, fill=(20, 20, 26))
        P.text(x, y - h / 2 + 30, "ROCK", 34, (250, 250, 250))
    else:   # football
        P.circle((x, y), 64, fill=WHITE, ink=INK, w=4)
        P.poly([(x + 22 * math.cos(math.radians(a)), y + 22 * math.sin(math.radians(a))) for a in range(-90, 270, 72)], fill=INK)
        P.text(x, y - h / 2 + 30, "GOAL!", 34, (250, 220, 80))
    for cx, cy in ((x - w / 2 + 10, y - h / 2 + 10), (x + w / 2 - 10, y - h / 2 + 10)):
        P.rect(cx - 16, cy - 8, cx + 16, cy + 8, fill=(240, 236, 200), alpha=0.85)     # tape
    _reg(P, oid, (x - w / 2, y - h / 2, x + w / 2, y + h / 2))


def kasur(P: Pen, x: float, y: float, w: float = 560, s: float = 1.0, col=(90, 130, 200), oid: str = "kasur") -> None:
    """Floor mattress (kasur lantai) with a sprei pattern; y = top surface line."""
    h = 70 * s
    P.rect(x - w / 2, y, x + w / 2, y + h, fill=shade(col, 0.8), ink=INK, w=OL * s, r=20 * s)
    P.rect(x - w / 2, y - 20 * s, x + w / 2, y + 20 * s, fill=col, ink=INK, w=OL * s, r=20 * s)
    for i in range(int(w / 70)):
        cx = x - w / 2 + 40 + i * 70
        P.circle((cx, y), 10 * s, fill=tint(col, 0.5))
    _reg(P, oid, (x - w / 2, y - 20 * s, x + w / 2, y + h))


def pillow(P: Pen, x: float, y: float, s: float = 1.0, col=(245, 240, 230), oid: str = "bantal") -> None:
    pts = []
    for i in range(24):
        a = math.radians(i * 15)
        r = 1 + 0.08 * math.cos(4 * a)
        pts.append((x + 110 * s * r * math.cos(a), y + 42 * s * r * math.sin(a)))
    P.poly(pts, fill=col, ink=INK, w=OL * s)
    P.arc((x - 20 * s, y + 6 * s), 50 * s, 200, 330, shade(col, 0.85), 4 * s)
    _reg(P, oid, (x - 115 * s, y - 46 * s, x + 115 * s, y + 46 * s))


def kipas(P: Pen, x: float, yb: float, s: float = 1.0, t: float = 0.0, on: bool = True, oid: str = "kipas_angin") -> None:
    """Standing fan: round base, pole, cage with spinning blades (blur when on)."""
    P.ellipse((x, yb), 70 * s, 18 * s, fill=(70, 120, 190), ink=INK, w=OL * s)
    P.rect(x - 7 * s, yb - 330 * s, x + 7 * s, yb - 10 * s, fill=(220, 224, 230), ink=INK, w=OL * 0.8 * s)
    hy = yb - 400 * s
    P.rect(x - 22 * s, hy + 50 * s, x + 22 * s, hy + 90 * s, fill=(70, 120, 190), ink=INK, w=OL * s, r=10 * s)
    P.circle((x, hy), 92 * s, fill=(230, 236, 245), ink=INK, w=OL * s, alpha=1.0)
    spin = t * 25 if on else 0.3
    for k in range(3):
        a = spin + k * 2.094
        pts = [(x, hy)]
        for j in range(9):
            aa = a - 0.35 + 0.7 * j / 8
            pts.append((x + 78 * s * math.cos(aa), hy + 78 * s * math.sin(aa)))
        P.poly(pts, fill=(110, 170, 230), alpha=0.55 if on else 1.0)
    for r in (40, 66, 90):
        P.circle((x, hy), r * s, ink=(140, 150, 165), w=2.5 * s)
    for k in range(8):
        a = k * math.pi / 4
        P.line((x, hy), (x + 90 * s * math.cos(a), hy + 90 * s * math.sin(a)), (150, 160, 175), 2 * s)
    P.circle((x, hy), 16 * s, fill=(70, 120, 190), ink=INK, w=OL * 0.8 * s)
    if on:
        for k in range(3):
            yy = hy - 30 * s + k * 34 * s
            ph = (t * 2 + k * 0.3) % 1.0
            P.arc((x - 140 * s - 60 * s * ph, yy), 30 * s, 120, 240, (255, 255, 255), 4 * s, alpha=1 - ph)
    _reg(P, oid, (x - 95 * s, hy - 95 * s, x + 95 * s, yb + 18 * s))


def laundry_line(P: Pen, x0: float, x1: float, y: float, t: float = 0.0, oid: str = "jemuran_baju") -> None:
    P.stroke([(x0, y), ((x0 + x1) / 2, y + 30), (x1, y)], (90, 90, 100), 4)
    items = [((60, 140, 200), "tee"), ((240, 240, 240), "sock"), ((220, 90, 60), "towel"), ((80, 80, 90), "tee")]
    for i, (c, k) in enumerate(items):
        u = (i + 0.6) / (len(items) + 0.2)
        cx = lerp(x0, x1, u)
        cy = y + 30 * (1 - (2 * u - 1) ** 2)
        sw = 4 * math.sin(t * 1.5 + i)
        if k == "tee":
            pts = [(cx - 50, cy), (cx + 50, cy), (cx + 70, cy + 30), (cx + 46, cy + 42), (cx + 40 + sw, cy + 130),
                   (cx - 40 + sw, cy + 130), (cx - 46, cy + 42), (cx - 70, cy + 30)]
        elif k == "towel":
            pts = [(cx - 40, cy), (cx + 40, cy), (cx + 40 + sw, cy + 150), (cx - 40 + sw, cy + 150)]
        else:
            pts = [(cx - 12, cy), (cx + 12, cy), (cx + 12 + sw, cy + 60), (cx + 34 + sw, cy + 70), (cx + 30 + sw, cy + 86),
                   (cx - 12 + sw, cy + 80)]
        P.poly(pts, fill=c, ink=INK, w=4)
        P.rect(cx - 6, cy - 12, cx + 6, cy + 6, fill=(250, 200, 50), ink=INK, w=2)           # peg
    _reg(P, oid, (x0, y - 15, x1, y + 180))


def dispenser(P: Pen, x: float, yb: float, s: float = 1.0, oid: str = "dispenser_galon") -> None:
    P.rect(x - 70 * s, yb - 300 * s, x + 70 * s, yb, fill=(236, 238, 242), ink=INK, w=OL * s, r=10 * s)
    P.rect(x - 40 * s, yb - 200 * s, x + 40 * s, yb - 130 * s, fill=(60, 64, 76), ink=INK, w=3 * s, r=6 * s)
    P.rect(x - 30 * s, yb - 220 * s, x - 10 * s, yb - 200 * s, fill=(60, 140, 230), ink=INK, w=2.5 * s)
    P.rect(x + 10 * s, yb - 220 * s, x + 30 * s, yb - 200 * s, fill=RED, ink=INK, w=2.5 * s)
    # galon (blue water bottle) upside down
    g = [(x - 66 * s, yb - 310 * s), (x + 66 * s, yb - 310 * s), (x + 70 * s, yb - 450 * s), (x + 40 * s, yb - 500 * s),
         (x - 40 * s, yb - 500 * s), (x - 70 * s, yb - 450 * s)]
    P.poly(g, fill=(150, 205, 245), ink=INK, w=OL * s, alpha=1.0)
    for k in (0.35, 0.65):
        yy = lerp(yb - 310 * s, yb - 500 * s, k)
        P.line((x - 66 * s, yy), (x + 66 * s, yy), (110, 170, 220), 4 * s)
    P.poly([(x - 50 * s, yb - 460 * s), (x - 34 * s, yb - 470 * s), (x - 40 * s, yb - 340 * s), (x - 52 * s, yb - 340 * s)],
           fill=WHITE, alpha=0.5)
    _reg(P, oid, (x - 72 * s, yb - 500 * s, x + 72 * s, yb))


def shelf(P: Pen, x: float, y: float, w: float = 300, items: Sequence[str] = ("books", "jar", "plant"), oid: str = "rak") -> None:
    P.rect(x - w / 2, y, x + w / 2, y + 16, fill=WOOD, ink=INK, w=OL)
    for dx in (-w / 2 + 30, w / 2 - 30):
        P.poly([(x + dx - 8, y + 16), (x + dx + 8, y + 16), (x + dx, y + 50)], fill=WOOD_D, ink=INK, w=3)
    cx = x - w / 2 + 30
    for it in items:
        if it == "books":
            for i, c in enumerate(((200, 70, 60), (60, 120, 200), (240, 190, 60), (80, 160, 90))):
                hh = 80 + (i % 2) * 16
                P.rect(cx + i * 22, y - hh, cx + i * 22 + 20, y, fill=c, ink=INK, w=3)
            cx += 110
        elif it == "jar":
            P.rect(cx, y - 70, cx + 50, y, fill=(250, 230, 160), ink=INK, w=3, r=8)
            P.rect(cx - 2, y - 82, cx + 52, y - 66, fill=RED, ink=INK, w=3, r=4)
            cx += 70
        elif it == "plant":
            P.poly([(cx, y - 50), (cx + 50, y - 50), (cx + 42, y), (cx + 8, y)], fill=(200, 110, 70), ink=INK, w=3)
            for a in (-40, -10, 20, 50):
                r = math.radians(a - 90)
                P.ellipse((cx + 25 + 40 * math.cos(r), y - 60 + 40 * math.sin(r)), 26, 11, rot=a, fill=LEAF, ink=INK, w=3)
            cx += 70
    _reg(P, oid, (x - w / 2, y - 110, x + w / 2, y + 50))


def door(P: Pen, x: float, yb: float, h: float = 620, w: float = 300, open_k: float = 0.0, col=(150, 96, 60),
         oid: str = "pintu", inside=(30, 30, 40)) -> None:
    x0, x1, y0 = x - w / 2, x + w / 2, yb - h
    P.rect(x0 - 20, y0 - 20, x1 + 20, yb, fill=shade(col, 0.7), ink=INK, w=OL)
    P.rect(x0, y0, x1, yb, fill=inside)
    ww = w * (1 - 0.8 * open_k)
    P.rect(x0, y0, x0 + ww, yb, fill=col, ink=INK, w=OL)
    for (a, b) in ((0.12, 0.45), (0.55, 0.9)):
        P.rect(x0 + ww * 0.15, lerp(y0, yb, a), x0 + ww * 0.85, lerp(y0, yb, b), ink=shade(col, 0.7), w=4)
    P.circle((x0 + ww * 0.85, yb - h * 0.48), 11, fill=(240, 200, 80), ink=INK, w=3)
    _reg(P, oid, (x0 - 20, y0 - 20, x1 + 20, yb))


def kos_room(P: Pen, t: float, night: bool = False, floor: float = FLOOR, win_x: float = 760, cal: Optional[dict] = None,
             fan: bool = True, fan_x: float = 140, laundry: bool = True, lamp: bool = True, dispenser_on: bool = True) -> None:
    wall(P, floor)
    window(P, win_x, floor - 820, t=t, night=night)
    if cal is not None:
        calendar(P, cal.get("x", 260), cal.get("y", floor - 860), cal.get("s", 1.0), cal.get("day", 28),
                 cal.get("month", "NOVEMBER"), cal.get("flip", 0.0))
    else:
        poster(P, 260, floor - 840)
    clock_wall(P, 470, floor - 1070, t=t)
    shelf(P, 760, floor - 470, 320)
    if laundry:
        laundry_line(P, -40, 420, floor - 1250, t)
    floor_tiles(P, floor)
    if dispenser_on:
        dispenser(P, 980, floor + 40, 0.9)
    if fan:
        kipas(P, fan_x, floor + 60, 0.9, t)
    if lamp:   # ceiling bulb light pool
        P.glow((540, floor - 1300), 900, (255, 230, 170), 0.18 if not night else 0.3)
    if night:
        P.rect(-600, -400, 1700, 2200, fill=(20, 24, 60), alpha=0.28)


# --------------------------------------------------------------------------------------------- kitchen
def kompor(P: Pen, x: float, y: float, s: float = 1.0, on: bool = True, t: float = 0.0, oid: str = "kompor_gas") -> None:
    """Portable single-burner gas stove (top at y)."""
    P.rect(x - 150 * s, y, x + 150 * s, y + 80 * s, fill=(60, 62, 70), ink=INK, w=OL * s, r=10 * s)
    P.rect(x - 150 * s, y - 14 * s, x + 150 * s, y + 6 * s, fill=(200, 204, 212), ink=INK, w=OL * s, r=6 * s)
    P.circle((x + 105 * s, y + 42 * s), 18 * s, fill=(30, 30, 36), ink=INK, w=3 * s)
    P.line((x + 105 * s, y + 42 * s), (x + 105 * s, y + 28 * s), (230, 230, 230), 4 * s)
    if on:
        for k in range(9):
            a = k / 8
            fx = x - 70 * s + 140 * s * a
            hh = (26 + 10 * math.sin(t * 22 + k * 1.7)) * s
            P.poly([(fx - 9 * s, y - 14 * s), (fx + 9 * s, y - 14 * s), (fx + 2 * s, y - 14 * s - hh)], fill=(80, 140, 255), alpha=0.9)
            P.poly([(fx - 4 * s, y - 14 * s), (fx + 4 * s, y - 14 * s), (fx + 1 * s, y - 14 * s - hh * 0.55)], fill=(200, 230, 255))
        P.glow((x, y - 20 * s), 140 * s, (90, 140, 255), 0.2)
    _reg(P, oid, (x - 150 * s, y - 20 * s, x + 150 * s, y + 80 * s))


def gas_melon(P: Pen, x: float, yb: float, s: float = 1.0, oid: str = "tabung_gas_melon") -> None:
    """3 kg LPG cylinder — the green 'melon'."""
    g = (110, 190, 70)
    P.ellipse((x, yb - 95 * s), 70 * s, 92 * s, fill=g, ink=INK, w=OL * s)
    P.rect(x - 58 * s, yb - 20 * s, x + 58 * s, yb, fill=shade(g, 0.8), ink=INK, w=OL * s, r=4 * s)
    P.rect(x - 26 * s, yb - 210 * s, x + 26 * s, yb - 176 * s, fill=shade(g, 0.8), ink=INK, w=OL * s, r=6 * s)
    P.arc((x, yb - 210 * s), 30 * s, 180, 360, INK, 7 * s)
    P.ellipse((x - 30 * s, yb - 120 * s), 14 * s, 36 * s, fill=tint(g, 0.4), alpha=0.6)
    P.text(x, yb - 90 * s, "3 kg", 30 * s, WHITE, stroke=3 * s)
    _reg(P, oid, (x - 70 * s, yb - 215 * s, x + 70 * s, yb))


def panci(P: Pen, x: float, y: float, s: float = 1.0, t: float = 0.0, steam_k: float = 1.0, noodles: bool = True,
          oid: str = "panci") -> None:
    """Small aluminium pot sitting on y (bottom)."""
    col = (196, 200, 210)
    P.rect(x - 110 * s, y - 120 * s, x + 110 * s, y, fill=col, ink=INK, w=OL * s, r=14 * s)
    P.rect(x - 110 * s, y - 120 * s, x - 40 * s, y, fill=shade(col, 0.85))
    P.rect(x - 110 * s, y - 120 * s, x + 110 * s, y, ink=INK, w=OL * s, r=14 * s)
    P.ellipse((x, y - 120 * s), 112 * s, 24 * s, fill=(170, 120, 60) if noodles else (140, 180, 210), ink=INK, w=OL * s)
    if noodles:
        for k in range(7):
            P.arc((x - 70 * s + k * 22 * s, y - 122 * s), 14 * s, 180, 360, (250, 220, 120), 5 * s)
    P.rect(x - 146 * s, y - 100 * s, x - 108 * s, y - 84 * s, fill=(40, 40, 46), ink=INK, w=3 * s, r=4 * s)
    P.rect(x + 108 * s, y - 100 * s, x + 146 * s, y - 84 * s, fill=(40, 40, 46), ink=INK, w=3 * s, r=4 * s)
    if steam_k > 0:
        steam(P, x, y - 140 * s, s, t, steam_k)
    _reg(P, oid, (x - 145 * s, y - 145 * s, x + 145 * s, y))


def steam(P: Pen, x: float, y: float, s: float, t: float, k: float = 1.0, oid: Optional[str] = "uap_panas") -> None:
    for i in range(3):
        ph = (t * 0.7 + i * 0.33) % 1.0
        pts = []
        for j in range(10):
            v = j / 9
            pts.append((x + (i - 1) * 40 * s + 16 * s * math.sin(v * 6 + t * 3 + i), y - v * 150 * s - ph * 60 * s))
        P.stroke(pts, WHITE, 10 * s, alpha=0.55 * k * (1 - ph))
    if oid:
        P.reg(oid, (x - 80 * s, y - 210 * s, x + 80 * s, y))


def mi_pack(P: Pen, x: float, y: float, s: float = 1.0, rot: float = 0.0, oid: str = "bungkus_mi", glow: float = 0.0) -> None:
    """Instant-noodle pack (generic 'MI GORENG' — no real brand)."""
    if glow > 0:
        P.glow((x, y), 260 * s, (255, 230, 140), 0.5 * glow)
        for k in range(10):
            a = math.radians(k * 36 + rot * 2)
            P.line((x + 120 * s * math.cos(a), y + 120 * s * math.sin(a)), (x + 190 * s * math.cos(a), y + 190 * s * math.sin(a)),
                   (255, 226, 120), 8 * s, alpha=glow)
    c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def R(px, py):
        return (x + (px * c - py * sn) * s, y + (px * sn + py * c) * s)
    body = [R(-110, -70), R(-80, -76), R(-50, -70), R(0, -76), R(50, -70), R(80, -76), R(110, -70),
            R(114, 70), R(80, 76), R(40, 70), R(0, 76), R(-40, 70), R(-80, 76), R(-114, 70)]
    P.poly(body, fill=(250, 214, 40), ink=INK, w=OL * s)
    P.poly([R(-110, -40), R(110, -40), R(112, -10), R(-112, -10)], fill=RED)
    P.poly([R(-60, 0), R(60, 0), R(66, 56), R(-66, 56)], fill=(140, 82, 40))
    for k in range(5):     # noodles in the photo
        P.arc(R(-40 + k * 20, 32), 12 * s, 180, 360, (250, 220, 120), 4 * s)
    P.ellipse(R(30, 20), 14 * s, 10 * s, fill=(250, 250, 240))          # egg in the photo
    P.ellipse(R(30, 20), 6 * s, 5 * s, fill=(250, 180, 30))
    P.text(*R(0, -25), "MI GORENG", 28 * s, WHITE, stroke=3 * s)
    P.poly(body, ink=INK, w=OL * s)
    _reg(P, oid, (x - 120 * s, y - 85 * s, x + 120 * s, y + 85 * s))


def bowl_noodle(P: Pen, x: float, y: float, s: float = 1.0, t: float = 0.0, bloat: float = 0.0, steam_k: float = 1.0,
                oid: str = "mangkok_mi") -> None:
    """Bowl of noodles; bloat 0..1 = 'mi kembang' rising over the rim."""
    rim = (x, y)
    P.poly([(x - 140 * s, y), (x + 140 * s, y), (x + 100 * s, y + 90 * s), (x - 100 * s, y + 90 * s)], fill=WHITE, ink=INK, w=OL * s)
    P.rect(x - 60 * s, y + 88 * s, x + 60 * s, y + 104 * s, fill=(230, 230, 230), ink=INK, w=3 * s, r=4 * s)
    for k in range(-2, 3):
        P.arc((x + k * 52 * s, y + 40 * s), 10 * s, 0, 360, (60, 120, 220), 3 * s)      # blue rim pattern
    hump = (16 + 120 * bloat) * s
    pts = [(x - 136 * s, y)]
    for i in range(17):
        a = i / 16
        pts.append((x - 136 * s + 272 * s * a, y - hump * math.sin(math.pi * a) - 6 * s * math.sin(a * 30 + t * 2)))
    pts.append((x + 136 * s, y))
    noodle = (240, 206, 110) if bloat < 0.5 else (236, 212, 150)
    P.poly(pts, fill=noodle, ink=INK, w=OL * s)
    for k in range(9):
        a = (k + 0.5) / 9
        cx = x - 120 * s + 240 * s * a
        cy = y - hump * math.sin(math.pi * a) * 0.6
        P.arc((cx, cy), 16 * s, 190, 350, shade(noodle, 0.85), 4 * s)
    if bloat < 0.5:   # fried egg + greens on fresh noodles
        P.ellipse((x + 30 * s, y - hump * 0.8), 40 * s, 22 * s, fill=WHITE, ink=INK, w=3 * s)
        P.circle((x + 34 * s, y - hump * 0.8 - 2 * s), 13 * s, fill=(250, 170, 20))
        P.ellipse((x - 50 * s, y - hump * 0.7), 22 * s, 9 * s, rot=-20, fill=LEAF, ink=INK, w=2.5 * s)
    if bloat > 0.6:   # spilling strands
        for side in (-1, 1):
            P.stroke([(x + side * 120 * s, y - 10 * s), (x + side * 150 * s, y + 30 * s), (x + side * 146 * s, y + 70 * s)], noodle, 12 * s)
    if steam_k > 0:
        steam(P, x, y - hump - 10 * s, s * 0.9, t, steam_k, oid=None)
    _reg(P, oid, (x - 150 * s, y - hump - 20 * s, x + 150 * s, y + 104 * s))
    del rim


def kitchen_corner(P: Pen, t: float, floor: float = FLOOR, stove_on: bool = True, pot: bool = True, steam_k: float = 1.0) -> None:
    wall(P, floor, col=(226, 220, 200), stripe=False)
    # tiled backsplash
    for i in range(10):
        for j in range(6):
            P.rect(-60 + i * 130, floor - 1000 + j * 90, -60 + i * 130 + 126, floor - 1000 + j * 90 + 86, fill=(236, 240, 244),
                   ink=(200, 206, 214), w=3)
    shelf(P, 300, floor - 1080, 380, ("jar", "jar", "plant"))
    # plate rack (rak piring)
    P.rect(700, floor - 1060, 980, floor - 860, ink=(150, 156, 166), w=6)
    for k in range(5):
        P.ellipse((730 + k * 55, floor - 950), 22, 70, fill=WHITE, ink=INK, w=3)
    P.reg("rak_piring", (700, floor - 1060, 980, floor - 860))
    # counter
    P.rect(-600, floor - 460, 1700, floor - 420, fill=(120, 124, 134), ink=INK, w=OL)
    P.rect(-600, floor - 420, 1700, floor, fill=WOOD, ink=INK, w=OL)
    for k in range(5):
        P.rect(-40 + k * 240, floor - 390, 180 + k * 240, floor - 30, ink=WOOD_D, w=5, r=8)
        P.circle((150 + k * 240, floor - 210), 9, fill=(220, 200, 120), ink=INK, w=2)
    P.reg("meja_dapur", (-100, floor - 460, 1180, floor))
    kompor(P, 540, floor - 474, 1.0, stove_on, t)
    if pot:
        panci(P, 540, floor - 490, 1.0, t, steam_k)
    floor_tiles(P, floor)
    gas_melon(P, 880, floor + 120, 0.9)
    P.stroke([(880, floor - 70), (800, floor - 200), (640, floor - 400)], (40, 40, 46), 8)        # hose up to the stove
    P.glow((540, floor - 1200), 800, (255, 230, 170), 0.16)


# --------------------------------------------------------------------------------------------- phone & UI
def phone_big(P: Pen, x: float, y: float, s: float = 1.0, rot: float = 0.0, screen: str = "home", t: float = 0.0,
              ring: float = 0.0, text: str = "", oid: str = "hp", sub: str = "") -> None:
    """Smartphone (portrait) with drawable screens: home | call | notif | video | app | map."""
    if ring > 0:
        rot += 6 * math.sin(t * 60) * ring
    c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def R(px, py):
        return (x + (px * c - py * sn) * s, y + (px * sn + py * c) * s)

    def Rect(x0, y0, x1, y1):
        return [R(x0, y0), R(x1, y0), R(x1, y1), R(x0, y1)]
    P.poly(Rect(-95, -190, 95, 190), fill=(30, 32, 40), ink=INK, w=OL * s)
    scr = {"home": (70, 130, 220), "call": (36, 160, 100), "notif": (40, 44, 60), "video": (60, 60, 70),
           "app": (245, 245, 245), "map": (232, 236, 226)}[screen]
    P.poly(Rect(-82, -168, 82, 168), fill=scr)
    P.poly(Rect(-22, -182, 22, -174), fill=(60, 62, 70))
    if screen == "home":
        for i in range(3):
            for j in range(4):
                cc = [(240, 90, 80), (250, 200, 60), (90, 200, 120), (120, 160, 250)][(i + j) % 4]
                P.poly(Rect(-62 + i * 46, -130 + j * 52, -30 + i * 46, -98 + j * 52), fill=cc)
    elif screen == "call":
        P.circle(R(0, -70), 42 * s, fill=(250, 250, 250))
        P.circle(R(0, -82), 16 * s, fill=(36, 160, 100))
        P.ellipse(R(0, -48), 26 * s, 14 * s, fill=(36, 160, 100))
        P.text(*R(0, 4), text or "Driver", 26 * s, WHITE)
        P.text(*R(0, 34), sub or "memanggil...", 18 * s, (220, 250, 230))
        P.circle(R(-40, 120), 22 * s, fill=RED)
        P.circle(R(40, 120), 22 * s, fill=(60, 220, 120))
        P.ellipse(R(40, 120), 10 * s, 6 * s, rot=rot - 30, fill=WHITE)
        P.ellipse(R(-40, 120), 10 * s, 6 * s, rot=rot + 30, fill=WHITE)
    elif screen == "notif":
        P.poly(Rect(-74, -60, 74, 40), fill=(250, 250, 250))
        P.poly(Rect(-66, -50, -36, -20), fill=(30, 110, 200))
        P.text(*R(18, -36), "M-BANKING", 15 * s, (30, 30, 40))
        P.text(*R(0, -6), text or "GAJI MASUK", 22 * s, (20, 140, 60))
        P.text(*R(0, 22), sub or "Rp 4.500.000", 20 * s, (30, 30, 40))
    elif screen == "app":
        P.poly(Rect(-82, -168, 82, -120), fill=OJOL_GREEN)
        P.text(*R(0, -144), "PESAN-ANTAR", 18 * s, WHITE)
        P.poly(Rect(-70, -100, 70, -10), fill=(250, 220, 200))
        P.circle(R(0, -56), 30 * s, fill=(240, 160, 60), ink=INK, w=2 * s)
        P.text(*R(0, 16), text or "Nasi Padang", 20 * s, (30, 30, 40))
        P.poly(Rect(-60, 110, 60, 146), fill=OJOL_GREEN)
        P.text(*R(0, 128), sub or "PESAN", 18 * s, WHITE)
    elif screen == "map":
        for k in range(5):
            P.line(R(-82, -140 + k * 70), R(82, -110 + k * 60), (255, 255, 255), 9 * s)
        P.line(R(-30, -168), R(10, 168), (255, 255, 255), 12 * s)
        P.circle(R(-6 + 18 * math.sin(t * 2), -10), 12 * s, fill=OJOL_GREEN, ink=INK, w=2 * s)
        P.poly([R(30, 40), R(48, 40), R(39, 66)], fill=RED)
        P.circle(R(39, 36), 12 * s, fill=RED, ink=INK, w=2 * s)
    elif screen == "video":
        pass  # caller paints the call face into the screen (video_call)
    P.poly(Rect(-95, -190, 95, 190), ink=INK, w=OL * s)
    P.poly([R(-80, -160), R(-50, -160), R(-80, -100)], fill=WHITE, alpha=0.18)
    if ring > 0:
        for k in range(3):
            P.arc(R(0, 0), (210 + k * 30) * s, -60 + rot, 60 + rot, INK, 6 * s, alpha=ring * (1 - k * 0.25))
            P.arc(R(0, 0), (210 + k * 30) * s, 120 + rot, 240 + rot, INK, 6 * s, alpha=ring * (1 - k * 0.25))
    _reg(P, oid, (x - 100 * s, y - 195 * s, x + 100 * s, y + 195 * s))


def notif_card(P: Pen, x: float, y: float, title: str, body: str, s: float = 1.0, k: float = 1.0, col=(30, 110, 200),
               oid: str = "notifikasi") -> None:
    """Big pop-up notification card (slides/pops in with k 0..1)."""
    if k <= 0:
        return
    sc = s * (0.6 + 0.4 * min(1.0, k * 1.3))
    w, h = 420 * sc, 150 * sc
    P.rect(x - w, y - h / 2 + 8 * sc, x + w, y + h / 2 + 8 * sc, fill=(0, 0, 0), r=30 * sc, alpha=0.25 * k)
    P.rect(x - w, y - h / 2, x + w, y + h / 2, fill=WHITE, ink=INK, w=OL * sc, r=30 * sc, alpha=min(1.0, k * 2))
    P.rect(x - w + 24 * sc, y - 46 * sc, x - w + 116 * sc, y + 46 * sc, fill=col, r=20 * sc)
    P.text(x - w + 70 * sc, y, "Rp", 38 * sc, WHITE)
    P.text(x + 50 * sc, y - 28 * sc, title, 40 * sc, (20, 140, 60))
    P.text(x + 50 * sc, y + 28 * sc, body, 36 * sc, (30, 30, 40))
    _reg(P, oid, (x - w, y - h / 2, x + w, y + h / 2))


def geprek_box(P: Pen, x: float, y: float, s: float = 1.0, open_k: float = 1.0, oid: str = "ayam_geprek") -> None:
    """Styrofoam box with rice + smashed fried chicken + sambal."""
    P.poly([(x - 150 * s, y - 70 * s), (x + 150 * s, y - 70 * s), (x + 130 * s, y + 30 * s), (x - 130 * s, y + 30 * s)],
           fill=(250, 250, 246), ink=INK, w=OL * s)
    if open_k > 0:
        P.poly([(x - 150 * s, y - 70 * s), (x + 150 * s, y - 70 * s), (x + 160 * s, y - 210 * s * open_k), (x - 140 * s, y - 210 * s * open_k)],
               fill=(244, 244, 240), ink=INK, w=OL * s)
        P.ellipse((x - 60 * s, y - 80 * s), 70 * s, 34 * s, fill=WHITE, ink=INK, w=3 * s)          # rice
        for i in range(6):
            P.ellipse((x - 90 * s + i * 12 * s, y - 92 * s + (i % 2) * 10 * s), 6 * s, 4 * s, fill=(236, 236, 230))
        chk = [(x + 10 * s, y - 70 * s), (x + 40 * s, y - 130 * s), (x + 110 * s, y - 120 * s), (x + 140 * s, y - 80 * s),
               (x + 90 * s, y - 64 * s)]
        P.poly(chk, fill=(210, 140, 50), ink=INK, w=OL * s)
        for k in range(5):
            P.circle((x + 50 * s + k * 18 * s, y - 100 * s + (k % 2) * 12 * s), 7 * s, fill=(236, 176, 80))
        P.poly([(x + 30 * s, y - 120 * s), (x + 120 * s, y - 112 * s), (x + 100 * s, y - 92 * s), (x + 40 * s, y - 96 * s)],
               fill=(220, 40, 30), ink=INK, w=3 * s)                                         # sambal on top
        for k in range(4):
            P.circle((x + 50 * s + k * 18 * s, y - 108 * s), 4 * s, fill=(250, 120, 60))
    P.poly([(x - 150 * s, y - 70 * s), (x + 150 * s, y - 70 * s), (x + 130 * s, y + 30 * s), (x - 130 * s, y + 30 * s)],
           fill=(250, 250, 246), ink=INK, w=OL * s)
    _reg(P, oid, (x - 160 * s, y - 210 * s, x + 160 * s, y + 30 * s))


def wallet(P: Pen, x: float, y: float, s: float = 1.0, empty: bool = True, t: float = 0.0, oid: str = "dompet") -> None:
    P.rect(x - 120 * s, y - 70 * s, x + 120 * s, y + 70 * s, fill=(120, 72, 40), ink=INK, w=OL * s, r=16 * s)
    P.rect(x - 120 * s, y - 70 * s, x + 120 * s, y - 20 * s, fill=(150, 92, 52), ink=INK, w=OL * s, r=16 * s)
    if empty:      # a moth flies out
        mx, my = x + 40 * s * math.sin(t * 2), y - 130 * s - 20 * s * math.sin(t * 3)
        for side in (-1, 1):
            P.ellipse((mx + side * 18 * s, my), 20 * s, 12 * s * (0.6 + 0.4 * abs(math.sin(t * 18))), rot=side * 20,
                      fill=(200, 196, 180), ink=INK, w=2.5 * s)
        P.ellipse((mx, my), 6 * s, 14 * s, fill=(90, 80, 70))
    _reg(P, oid, (x - 120 * s, y - 150 * s, x + 120 * s, y + 70 * s))


def keripik(P: Pen, x: float, y: float, s: float = 1.0, rot: float = 0.0, oid: str = "keripik") -> None:
    c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def R(px, py):
        return (x + (px * c - py * sn) * s, y + (px * sn + py * c) * s)
    body = [R(-80, -110), R(-40, -118), R(0, -110), R(40, -118), R(80, -110), R(90, 110), R(-90, 110)]
    P.poly(body, fill=(230, 60, 60), ink=INK, w=OL * s)
    P.circle(R(0, 10), 50 * s, fill=(250, 200, 60), ink=INK, w=3 * s)
    P.text(*R(0, -70), "KRIPIK", 26 * s, WHITE, stroke=3 * s)
    P.text(*R(0, 12), "PEDAS", 22 * s, (180, 40, 30))
    for dx, dy in ((-30, -126), (10, -134), (40, -122)):
        P.ellipse(R(dx, dy), 22 * s, 13 * s, rot=rot + dx, fill=(246, 196, 90), ink=INK, w=3 * s)
    _reg(P, oid, (x - 95 * s, y - 140 * s, x + 95 * s, y + 115 * s))


def rantang(P: Pen, x: float, yb: float, s: float = 1.0, oid: str = "rantang_rendang") -> None:
    """Stacked enamel food carrier (rantang) — 3 tiers + handle."""
    col = (70, 150, 120)
    for k in range(3):
        y1 = yb - k * 70 * s
        P.rect(x - 80 * s, y1 - 66 * s, x + 80 * s, y1, fill=col, ink=INK, w=OL * s, r=10 * s)
        for i in range(4):
            P.circle((x - 48 * s + i * 32 * s, y1 - 33 * s), 9 * s, fill=(250, 240, 220))
    P.line((x - 92 * s, yb - 10 * s), (x - 92 * s, yb - 250 * s), (200, 200, 210), 8 * s)
    P.line((x + 92 * s, yb - 10 * s), (x + 92 * s, yb - 250 * s), (200, 200, 210), 8 * s)
    P.arc((x, yb - 250 * s), 92 * s, 180, 360, (200, 200, 210), 8 * s)
    _reg(P, oid, (x - 100 * s, yb - 345 * s, x + 100 * s, yb))


def nasi_bungkus(P: Pen, x: float, y: float, s: float = 1.0, oid: str = "nasi_padang") -> None:
    """Paper-wrapped nasi padang with rubber band, in a plastic bag."""
    P.poly([(x - 110 * s, y + 60 * s), (x - 90 * s, y - 50 * s), (x - 30 * s, y - 80 * s), (x + 60 * s, y - 70 * s),
            (x + 110 * s, y - 30 * s), (x + 100 * s, y + 60 * s)], fill=(214, 186, 140), ink=INK, w=OL * s)
    P.line((x - 100 * s, y - 10 * s), (x + 106 * s, y - 4 * s), RED, 6 * s)
    P.poly([(x - 30 * s, y - 80 * s), (x + 20 * s, y - 120 * s), (x + 60 * s, y - 70 * s)], fill=(204, 176, 130), ink=INK, w=3 * s)
    _reg(P, oid, (x - 115 * s, y - 125 * s, x + 115 * s, y + 65 * s))


def plastic_bag(P: Pen, x: float, y: float, s: float = 1.0, t: float = 0.0, oid: str = "kantong_plastik") -> None:
    sw = 6 * math.sin(t * 3) * s
    P.poly([(x - 90 * s, y - 60 * s), (x + 90 * s, y - 60 * s), (x + 110 * s + sw, y + 110 * s), (x - 110 * s + sw, y + 110 * s)],
           fill=(240, 240, 240), ink=INK, w=OL * s, alpha=0.95)
    for side in (-1, 1):
        P.arc((x + side * 50 * s, y - 60 * s), 34 * s, 180, 360, INK, 5 * s)
    nasi_bungkus(P, x + sw, y + 40 * s, 0.6 * s)
    _reg(P, oid, (x - 115 * s, y - 100 * s, x + 115 * s, y + 115 * s))


# --------------------------------------------------------------------------------------------- street / gang
def house(P: Pen, x: float, yb: float, w: float = 420, wall_c=(240, 230, 200), roof=(186, 84, 56), num: str = "",
          oid: Optional[str] = "rumah", door_c=(130, 86, 56)) -> None:
    h = 320
    P.rect(x - w / 2, yb - h, x + w / 2, yb, fill=wall_c, ink=INK, w=OL)
    P.rect(x - w / 2, yb - h, x - w / 2 + 50, yb, fill=shade(wall_c, 0.9))
    P.poly([(x - w / 2 - 40, yb - h), (x + w / 2 + 40, yb - h), (x + w / 2 - 20, yb - h - 140), (x - w / 2 + 20, yb - h - 140)],
           fill=roof, ink=INK, w=OL)
    for k in range(1, 5):
        yy = yb - h - 28 * k
        P.line((x - w / 2 - 40 + 12 * k, yy), (x + w / 2 + 40 - 12 * k, yy), shade(roof, 0.8), 3)
    P.rect(x - 50, yb - 210, x + 50, yb, fill=door_c, ink=INK, w=OL)
    P.circle((x + 32, yb - 100), 6, fill=(240, 200, 80))
    for side in (-1, 1):
        wx = x + side * (w / 2 - 80)
        P.rect(wx - 46, yb - 230, wx + 46, yb - 130, fill=(150, 200, 235), ink=INK, w=OL)
        P.line((wx, yb - 230), (wx, yb - 130), INK, 3)
    if num:
        P.rect(x - 26, yb - 260, x + 26, yb - 226, fill=(30, 80, 160), ink=INK, w=3, r=4)
        P.text(x, yb - 243, num, 22, WHITE)
    _reg(P, oid, (x - w / 2 - 40, yb - h - 140, x + w / 2 + 40, yb))


def gate(P: Pen, x: float, yb: float, w: float = 360, h: float = 200, col=GREEN_GATE, open_k: float = 0.0,
         oid: Optional[str] = "pagar_hijau") -> None:
    P.rect(x - w / 2 - 30, yb - h - 30, x - w / 2, yb, fill=(220, 214, 200), ink=INK, w=OL)       # pillars
    P.rect(x + w / 2, yb - h - 30, x + w / 2 + 30, yb, fill=(220, 214, 200), ink=INK, w=OL)
    ww = w * (1 - 0.7 * open_k)
    P.rect(x - w / 2, yb - h, x - w / 2 + ww, yb - h + 14, fill=col, ink=INK, w=3)
    P.rect(x - w / 2, yb - 24, x - w / 2 + ww, yb - 10, fill=col, ink=INK, w=3)
    n = max(2, int(ww / 30))
    for i in range(n + 1):
        bx = x - w / 2 + ww * i / n
        P.line((bx, yb - h - 16), (bx, yb - 10), col, 10)
        P.poly([(bx - 8, yb - h - 14), (bx + 8, yb - h - 14), (bx, yb - h - 34)], fill=col, ink=INK, w=2)
    _reg(P, oid, (x - w / 2 - 30, yb - h - 34, x + w / 2 + 30, yb))


def mango_tree(P: Pen, x: float, yb: float, s: float = 1.0, t: float = 0.0, fruit: bool = True, oid: Optional[str] = "pohon_mangga") -> None:
    P.poly([(x - 26 * s, yb), (x + 26 * s, yb), (x + 18 * s, yb - 260 * s), (x + 60 * s, yb - 360 * s), (x + 40 * s, yb - 370 * s),
            (x, yb - 300 * s), (x - 50 * s, yb - 380 * s), (x - 66 * s, yb - 366 * s), (x - 18 * s, yb - 260 * s)],
           fill=(120, 80, 50), ink=INK, w=OL * s)
    sw = 6 * math.sin(t * 1.1) * s
    blobs = [(-120, -420, 120), (0, -500, 140), (120, -420, 120), (-60, -360, 110), (70, -350, 110), (0, -400, 130)]
    for dx, dy, r in blobs:
        P.circle((x + dx * s + sw, yb + dy * s), r * s, fill=LEAF_D, ink=INK, w=OL * s)
    for dx, dy, r in blobs:
        P.circle((x + dx * s + sw - 14 * s, yb + dy * s - 14 * s), r * s * 0.8, fill=LEAF)
    if fruit:
        for dx, dy in ((-80, -330), (60, -300), (130, -380), (-20, -440), (-140, -400)):
            P.ellipse((x + dx * s + sw, yb + dy * s), 16 * s, 22 * s, rot=20, fill=(240, 190, 50), ink=INK, w=3 * s)
            P.ellipse((x + dx * s + sw - 4 * s, yb + dy * s - 8 * s), 8 * s, 9 * s, rot=20, fill=(140, 190, 60))
    _reg(P, oid, (x - 260 * s, yb - 640 * s, x + 260 * s, yb))


def tiang_listrik(P: Pen, x: float, yb: float, h: float = 1100, oid: Optional[str] = "tiang_listrik") -> None:
    P.rect(x - 14, yb - h, x + 14, yb, fill=(150, 150, 156), ink=INK, w=OL)
    P.rect(x - 90, yb - h + 60, x + 90, yb - h + 80, fill=(120, 120, 126), ink=INK, w=3)
    P.rect(x - 30, yb - h + 160, x + 30, yb - h + 240, fill=(90, 90, 96), ink=INK, w=3, r=6)     # trafo box
    _reg(P, oid, (x - 90, yb - h, x + 90, yb))
    return (x, yb - h + 70)


def wires(P: Pen, a: Tuple[float, float], b: Tuple[float, float], n: int = 4, oid: Optional[str] = "kabel_semrawut") -> None:
    for k in range(n):
        sag = 60 + 30 * k
        pts = [(lerp(a[0], b[0], u), lerp(a[1], b[1], u) + k * 8 + sag * math.sin(math.pi * u)) for u in np.linspace(0, 1, 18)]
        P.stroke(pts, (30, 30, 36), 3)
    _reg(P, oid, (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]) + 160))


def gang(P: Pen, t: float, floor: float = FLOOR, scroll: float = 0.0, night: bool = False, cat_k: float = 0.5) -> None:
    """Housing alley: row of near-identical houses with GREEN gates and mango trees (the E2 joke)."""
    sky = SKY_NIGHT if night else SKY_DAY
    for k in range(8):
        P.rect(-600, -400 + k * 300, 1700, -100 + k * 300 + 2, fill=tuple(int(lerp(a, b, k / 7)) for a, b in zip(*sky)))
    for dx, r in ((0, 40), (40, 52), (90, 38)):
        P.circle((200 + dx - (t * 8) % 300, 300), r, fill=WHITE)
    base = -scroll % 600
    for i in range(-2, 4):
        hx = i * 600 + base - 60
        house(P, hx, floor - 160, 420, wall_c=[(240, 230, 200), (236, 226, 210), (244, 232, 196)][i % 3],
              roof=[(186, 84, 56), (176, 76, 50), (196, 96, 60)][i % 3], num=str(10 + i), oid="rumah" if i == 0 else None)
        mango_tree(P, hx + 290, floor - 120, 0.8, t, oid="pohon_mangga" if i == 0 else None)
        gate(P, hx, floor - 120, oid="pagar_hijau" if i == 0 else None)
    p1 = tiang_listrik(P, 980 - (scroll * 1.0) % 1200, floor - 100)
    wires(P, (-200, 160), p1)
    wires(P, p1, (1400, 220), oid=None)
    # road + gutter
    P.rect(-600, floor - 120, 1700, floor - 90, fill=(160, 156, 150), ink=INK, w=3)
    P.rect(-600, floor - 90, 1700, 2200, fill=(110, 110, 118))
    P.rect(-600, floor - 90, 1700, floor - 60, fill=(70, 74, 80))
    for i in range(-2, 8):
        xx = i * 260 - (scroll * 1.0) % 260
        P.rect(xx, floor + 170, xx + 130, floor + 186, fill=(230, 230, 230), alpha=0.6)
    P.reg("jalan_gang", (-100, floor - 120, 1180, 1920))
    if cat_k > 0:
        cat(P, 860, floor - 120, 0.8, t)


def cat(P: Pen, x: float, yb: float, s: float = 1.0, t: float = 0.0, col=(240, 160, 70), oid: str = "kucing") -> None:
    tail = [(x - 60 * s, yb - 40 * s), (x - 100 * s, yb - 70 * s + 10 * s * math.sin(t * 3)), (x - 110 * s, yb - 120 * s + 14 * s * math.sin(t * 3))]
    P.stroke(tail, INK, 18 * s)
    P.stroke(tail, col, 10 * s)
    P.ellipse((x, yb - 40 * s), 66 * s, 38 * s, fill=col, ink=INK, w=OL * s)
    for dx in (-40, -20, 24, 44):
        P.rect(x + dx * s - 7 * s, yb - 20 * s, x + dx * s + 7 * s, yb, fill=col, ink=INK, w=3 * s, r=5 * s)
    hx, hy = x + 64 * s, yb - 80 * s
    for side in (-1, 1):
        P.poly([(hx + side * 30 * s, hy - 16 * s), (hx + side * 10 * s, hy - 30 * s), (hx + side * 34 * s, hy - 52 * s)], fill=col, ink=INK, w=3 * s)
    P.circle((hx, hy), 36 * s, fill=col, ink=INK, w=OL * s)
    blink = (t % 3.0) < 0.12
    for side in (-1, 1):
        if blink:
            P.line((hx + side * 13 * s - 6 * s, hy - 4 * s), (hx + side * 13 * s + 6 * s, hy - 4 * s), INK, 3 * s)
        else:
            P.ellipse((hx + side * 13 * s, hy - 4 * s), 5 * s, 8 * s, fill=INK)
    P.poly([(hx - 5 * s, hy + 8 * s), (hx + 5 * s, hy + 8 * s), (hx, hy + 13 * s)], fill=(230, 100, 110))
    for side in (-1, 1):
        for k in (-1, 1):
            P.line((hx + side * 14 * s, hy + 12 * s), (hx + side * 44 * s, hy + 8 * s + k * 7 * s), INK, 2 * s)
    for k in range(3):
        P.line((x - 20 * s + k * 18 * s, yb - 76 * s), (x - 26 * s + k * 18 * s, yb - 56 * s), shade(col, 0.75), 5 * s)
    _reg(P, oid, (x - 115 * s, yb - 130 * s, x + 105 * s, yb))


def motor_ojol(P: Pen, x: float, yb: float, s: float = 1.0, facing: int = 1, t: float = 0.0, moving: float = 0.0,
               oid: str = "motor") -> dict:
    """Scooter (matic) side view. Returns seat/handle anchor points for a rider."""
    f = facing

    def X(dx):
        return x + f * dx * s
    wr = 52 * s
    for wx in (-150, 150):
        P.circle((X(wx), yb - wr), wr, fill=(30, 30, 34), ink=INK, w=OL * s)
        P.circle((X(wx), yb - wr), wr * 0.5, fill=(170, 170, 176))
        a = t * 14 * moving
        for k in range(3):
            aa = a + k * 2.094
            P.line((X(wx), yb - wr), (X(wx) + wr * 0.5 * math.cos(aa), yb - wr + wr * 0.5 * math.sin(aa)), (80, 80, 86), 3 * s)
    body = (230, 230, 236)
    P.poly([(X(-210), yb - 120 * s), (X(-170), yb - 170 * s), (X(-30), yb - 180 * s), (X(40), yb - 120 * s), (X(110), yb - 120 * s),
            (X(150), yb - 240 * s), (X(180), yb - 250 * s), (X(200), yb - 120 * s), (X(150), yb - 90 * s), (X(-180), yb - 80 * s)],
           fill=body, ink=INK, w=OL * s)
    P.poly([(X(-170), yb - 170 * s), (X(-30), yb - 180 * s), (X(-20), yb - 200 * s), (X(-180), yb - 196 * s)], fill=(40, 40, 46), ink=INK, w=OL * s)
    P.poly([(X(-30), yb - 120 * s), (X(110), yb - 120 * s), (X(100), yb - 100 * s), (X(-20), yb - 100 * s)], fill=(60, 60, 66))
    P.line((X(165), yb - 250 * s), (X(150), yb - 330 * s), (60, 60, 66), 12 * s)
    P.line((X(130), yb - 336 * s), (X(190), yb - 330 * s), INK, 12 * s)
    P.ellipse((X(196), yb - 200 * s), 16 * s, 24 * s, fill=(255, 240, 160), ink=INK, w=3 * s)
    P.ellipse((X(-212), yb - 140 * s), 10 * s, 16 * s, fill=RED, ink=INK, w=3 * s)
    P.rect(X(-120) - 40 * s, yb - 110 * s, X(-120) + 40 * s, yb - 80 * s, fill=(250, 250, 250), ink=INK, w=3 * s)
    P.text(X(-120), yb - 95 * s, "B 4 KOS", 16 * s, INK)
    if moving > 0:
        for k in range(4):
            yy = yb - 60 * s - k * 40 * s
            P.line((X(-260 - 40 * k), yy), (X(-360 - 40 * k), yy), (255, 255, 255), 6 * s, alpha=0.6 * moving)
    _reg(P, oid, (x - 260 * s, yb - 340 * s, x + 260 * s, yb))
    return dict(seat=(X(-90), yb - 200 * s), bar=(X(160), yb - 334 * s), foot=(X(20), yb - 100 * s))


def ojol_gear(P: Pen, joints: dict, s: float = 1.0, facing: int = 1, oid: str = "jaket_helm_ojol") -> None:
    """Green ojol helmet over the head (called after toon())."""
    hc = joints["head"]
    R = 66 * s
    P.poly([(hc[0] + R * math.cos(math.radians(a)), hc[1] - 6 * s + R * math.sin(math.radians(a))) for a in range(170, 371, 10)],
           fill=OJOL_GREEN, ink=INK, w=OL * s)
    P.rect(hc[0] - R, hc[1] - 10 * s, hc[0] + R, hc[1] + 4 * s, fill=shade(OJOL_GREEN, 0.75), ink=INK, w=3 * s)
    P.poly([(hc[0] + facing * R * 0.2, hc[1] - 8 * s), (hc[0] + facing * R * 1.15, hc[1] - 8 * s), (hc[0] + facing * R * 1.05, hc[1] - 30 * s),
            (hc[0] + facing * R * 0.4, hc[1] - 36 * s)], fill=(60, 64, 76), ink=INK, w=3 * s, alpha=0.85)
    P.arc((hc[0] - facing * 20 * s, hc[1] - 40 * s), 30 * s, 200, 280, WHITE, 5 * s)
    _reg(P, oid, (hc[0] - R, hc[1] - R, hc[0] + R, hc[1] + 10 * s))


# --------------------------------------------------------------------------------------------- comic FX
def sound_lines(P: Pen, x: float, y: float, r: float, t: float, col=INK, n: int = 3, oid: Optional[str] = None) -> None:
    for side in (-1, 1):
        for k in range(n):
            P.arc((x, y), r + k * 26, (-35 if side > 0 else 145), (35 if side > 0 else 215), col, 6, alpha=0.5 + 0.5 * math.sin(t * 20 + k))
    if oid:
        P.reg(oid, (x - r - 80, y - r, x + r + 80, y + r))


def onomatopoeia(P: Pen, x: float, y: float, word: str, size: float = 110, k: float = 1.0, col=(255, 220, 60), rot: float = 0.0,
                 t: float = 0.0, oid: Optional[str] = None) -> None:
    """Comic sound word that pops (overshoot) — TOK TOK, KRUCUK, DRRT..."""
    if k <= 0:
        return
    pop = min(1.0, k * 3)
    sc = (1.25 - 0.25 * pop) if pop >= 1 else pop * 1.25
    jitter = 3 * math.sin(t * 40)
    P.text(x + jitter, y, word, size * sc, col, stroke=size * 0.09 * sc, stroke_col=INK, alpha=min(1.0, k * 4))
    if oid:
        P.reg(oid, (x - size * len(word) * 0.32, y - size * 0.6, x + size * len(word) * 0.32, y + size * 0.6))
    del rot


def heart(P: Pen, x: float, y: float, r: float, col=RED) -> None:
    pts = [(x + r * 16 * math.sin(a) ** 3 / 16, y - r * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16)
           for a in np.linspace(0, 2 * math.pi, 40)]
    P.poly(pts, fill=col, ink=INK, w=3)


def thought_bubble(P: Pen, x: float, y: float, w: float, h: float, tail: Tuple[float, float], k: float = 1.0) -> None:
    if k <= 0:
        return
    for i in range(3):
        u = (i + 1) / 4
        P.circle((lerp(tail[0], x, u), lerp(tail[1], y + h / 2, u)), 10 + 8 * i, fill=WHITE, ink=INK, w=4, alpha=min(1.0, k * 2))
    pts = []
    for i in range(36):
        a = math.radians(i * 10)
        r = 1 + 0.07 * math.sin(a * 7)
        pts.append((x + w / 2 * r * math.cos(a), y + h / 2 * r * math.sin(a)))
    P.poly(pts, fill=WHITE, ink=INK, w=5, alpha=min(1.0, k * 2))


def speed_lines(P: Pen, cx: float, cy: float, t: float, r0: float = 420, n: int = 28, alpha: float = 0.5, col=WHITE) -> None:
    rng = np.random.default_rng(int(t * 12))
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.05, 0.05)
        r1 = r0 + rng.uniform(0, 120)
        P.poly([(cx + r1 * math.cos(a - 0.012), cy + r1 * math.sin(a - 0.012)), (cx + 1400 * math.cos(a - 0.03), cy + 1400 * math.sin(a - 0.03)),
                (cx + 1400 * math.cos(a + 0.03), cy + 1400 * math.sin(a + 0.03)), (cx + r1 * math.cos(a + 0.012), cy + r1 * math.sin(a + 0.012))],
               fill=col, alpha=alpha)


def tumbleweed(P: Pen, x: float, yb: float, s: float, t: float, oid: str = "plastik_terbang") -> None:
    """A plastic bag drifting across (the 'hening' gag)."""
    rot = t * 120
    pts = []
    for i in range(14):
        a = math.radians(i * 360 / 14 + rot)
        r = (40 + 12 * math.sin(i * 2.3 + t * 4)) * s
        pts.append((x + r * math.cos(a), yb - 50 * s - abs(30 * math.sin(t * 5)) * s + r * math.sin(a)))
    P.poly(pts, fill=(250, 250, 250), ink=INK, w=4 * s, alpha=0.9)
    P.arc((x, yb - 50 * s), 20 * s, rot, rot + 180, (180, 180, 186), 4 * s)
    _reg(P, oid, (x - 55 * s, yb - 130 * s, x + 55 * s, yb))


def hand_rps(P: Pen, x: float, y: float, s: float, kind: str, skin: Col, facing: int = 1, shake: float = 0.0, t: float = 0.0,
             oid: Optional[str] = None) -> None:
    """Close-up hand for suit: batu (fist) | gunting (scissors) | kertas (paper). Wrist comes from the side."""
    f = facing
    y += 22 * s * math.sin(t * 18) * shake
    sl = (60, 60, 70)
    P.poly([(x - f * 260 * s, y - 50 * s), (x - f * 70 * s, y - 46 * s), (x - f * 70 * s, y + 46 * s), (x - f * 260 * s, y + 50 * s)],
           fill=skin, ink=INK, w=OL * s)
    P.poly([(x - f * 400 * s, y - 70 * s), (x - f * 230 * s, y - 66 * s), (x - f * 230 * s, y + 66 * s), (x - f * 400 * s, y + 70 * s)],
           fill=sl, ink=INK, w=OL * s)
    P.ellipse((x, y), 92 * s, 80 * s, fill=skin, ink=INK, w=OL * s)
    if kind == "batu":
        for k in range(4):
            P.ellipse((x + f * 70 * s, y - 54 * s + k * 36 * s), 32 * s, 20 * s, fill=skin, ink=INK, w=OL * 0.8 * s)
        P.ellipse((x + f * 10 * s, y - 72 * s), 50 * s, 20 * s, rot=-f * 10, fill=skin, ink=INK, w=OL * 0.8 * s)
    elif kind == "gunting":
        for ang in (-14, 14):
            a = math.radians(ang)
            tip = (x + f * 230 * s * math.cos(a), y + 230 * s * math.sin(a) - 20 * s)
            P.stroke([(x + f * 50 * s, y - 20 * s + ang * s), tip], INK, 52 * s)
            P.stroke([(x + f * 50 * s, y - 20 * s + ang * s), tip], skin, 40 * s)
        for k in range(2):
            P.ellipse((x + f * 70 * s, y + 24 * s + k * 34 * s), 30 * s, 19 * s, fill=skin, ink=INK, w=OL * 0.8 * s)
    else:   # kertas
        for k, ang in enumerate((-30, -12, 4, 20)):
            a = math.radians(ang)
            tip = (x + f * 220 * s * math.cos(a), y + 220 * s * math.sin(a))
            P.stroke([(x + f * 40 * s, y + ang * 1.2 * s), tip], INK, 46 * s)
            P.stroke([(x + f * 40 * s, y + ang * 1.2 * s), tip], skin, 34 * s)
        P.stroke([(x, y + 50 * s), (x + f * 80 * s, y + 140 * s)], INK, 48 * s)
        P.stroke([(x, y + 50 * s), (x + f * 80 * s, y + 140 * s)], skin, 36 * s)
    if oid:
        P.reg(oid, (x - 260 * s, y - 120 * s, x + 260 * s, y + 120 * s))


def window_frame_outside(P: Pen, x: float, y: float, w: float, h: float, oid: str = "jendela_luar") -> tuple:
    """Window seen from inside at night/day, used as the frame for 'Ibu at the window'."""
    x0, y0, x1, y1 = x - w / 2, y - h / 2, x + w / 2, y + h / 2
    P.rect(x0 - 22, y0 - 22, x1 + 22, y1 + 22, fill=WOOD, ink=INK, w=OL)
    P.rect(x0, y0, x1, y1, fill=(150, 196, 230))
    _reg(P, oid, (x0 - 22, y0 - 22, x1 + 22, y1 + 22))
    return (x0, y0, x1, y1)
