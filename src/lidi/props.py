"""
Prop library for Lidi Sinematik (`src/lidi/props.py`). Every prop: ink outline + flat desaturated fill + one detail
that makes it recognisable at phone size (V12 lesson: no bare primitives). Each prop registers its id/bbox.
"""
from __future__ import annotations

import math
from typing import Optional

import numpy as np

from src.lidi.core import (
    CYAN, GREEN, GREY, INK, RED, WHITE, YELLOW, Pen, Pts, circle_pts, ease, mix, offset, rrect_pts,
)

ASPHALT = (46, 48, 56)
LANE = (232, 232, 220)
GRASS = (28, 44, 38)
GLASS = (150, 186, 205)
STEEL = (170, 176, 188)
DARK = (34, 36, 44)


def ground(P: Pen, y: float, col=GRASS, oid: Optional[str] = None, x0=-600, x1=1700) -> None:
    P.rect(x0, y, x1, y + 1400, fill=col)
    P.line((x0, y), (x1, y), INK, 6)
    if oid:
        P.reg(oid, (0, y, 1080, y + 60))


def road(P: Pen, y: float, h: float = 150, t: float = 0.0, speed: float = 0.0, oid: str = "jalan_tol", x0=-600, x1=1700) -> None:
    P.rect(x0, y, x1, y + h, fill=ASPHALT)
    P.line((x0, y), (x1, y), (200, 200, 190), 5)
    P.line((x0, y + h), (x1, y + h), (200, 200, 190), 5)
    off = (t * speed) % 140
    xs = np.arange(x0 - 140, x1 + 140, 140) - off
    for x in xs:
        P.rect(x, y + h / 2 - 5, x + 70, y + h / 2 + 5, fill=LANE)
    P.reg(oid, (0, y, 1080, y + h))


def guard_rail(P: Pen, y: float, t: float = 0.0, speed: float = 0.0, oid: str = "pagar_pembatas", x0=-600, x1=1700) -> None:
    off = (t * speed) % 120
    for x in np.arange(x0, x1 + 120, 120) - off:
        P.rect(x - 5, y, x + 5, y + 46, fill=STEEL, ink=INK, w=3)
    P.rect(x0, y + 4, x1, y + 22, fill=(196, 200, 210), ink=INK, w=4)
    P.reg(oid, (0, y, 1080, y + 46))


def street_lamp(P: Pen, x: float, y_ground: float, h: float = 520, oid: Optional[str] = "lampu_jalan", glow: float = 0.5, facing=1) -> tuple:
    top = (x, y_ground - h)
    P.stroke([(x, y_ground), top, (x + facing * 70, y_ground - h + 10)], (70, 72, 82), 12)
    head = (x + facing * 78, y_ground - h + 18)
    P.ellipse(head, 26, 10, fill=(255, 236, 190), ink=INK, w=4)
    P.glow(head, 120, (255, 214, 150), glow)
    if oid:
        P.reg(oid, (x - 20, y_ground - h, x + facing * 100, y_ground))
    return head


def moon(P: Pen, x: float, y: float, r: float = 46, oid: str = "bulan") -> None:
    P.glow((x, y), r * 3.2, (200, 210, 255), 0.35)
    P.circle((x, y), r, fill=(236, 236, 220), ink=INK, w=4)
    P.circle((x + r * 0.4, y - r * 0.2), r * 0.85, fill=(24, 30, 56))
    P.reg(oid, (x - r, y - r, x + r, y + r))


def stars(P: Pen, t: float, n: int = 26, seed: int = 5, y1: float = 700, oid: str = "bintang") -> None:
    rng = np.random.default_rng(seed)
    for i in range(n):
        x, y = rng.uniform(20, 1060), rng.uniform(260, y1)
        a = 0.5 + 0.5 * math.sin(t * 2 + i)
        P.dot((x, y), 2.5 + 1.5 * a, mix((80, 90, 120), (240, 240, 255), a))
    P.reg(oid, (20, 260, 1060, y1))


def hills(P: Pen, y: float, col=(20, 26, 44), seed: int = 2, oid: Optional[str] = None) -> None:
    xs = np.linspace(-300, 1400, 18)
    rng = np.random.default_rng(seed)
    pts = [(-300, y + 300)] + [(x, y - rng.uniform(30, 160)) for x in xs] + [(1400, y + 300)]
    P.poly(pts, fill=col)
    if oid:
        P.reg(oid, (0, y - 160, 1080, y))


def car(P: Pen, x: float, yg: float, s: float = 1.0, col=(220, 60, 60), facing: int = 1, t: float = 0.0, spin: float = 0.0,
        oid: Optional[str] = "mobil", lights: bool = True, window_tint=GLASS, door_open: float = 0.0, occupants=()) -> dict:
    """occupants: [(seat 'front'|'rear', pose, mood, shirt, oid)] — drawn seated INSIDE (visible through the windows)."""
    f = facing
    body = Pts(-210, -30, -214, -78, -192, -98, -120, -104, -78, -156, 62, -158, 122, -106, 196, -98, 214, -72, 212, -30)
    P.poly(offset(body, x, yg, s, f), fill=col, ink=INK, w=7 * s)
    w1 = Pts(-68, -146, -6, -146, -6, -108, -106, -108)
    w2 = Pts(6, -146, 56, -146, 104, -108, 6, -108)
    P.poly(offset(w1, x, yg, s, f), fill=window_tint, ink=INK, w=5 * s)
    if door_open <= 0:
        P.poly(offset(w2, x, yg, s, f), fill=window_tint, ink=INK, w=5 * s)
    if occupants:
        from src.lidi.figure import stickman
        for seat, pose, mood, shirt, ooid in occupants:
            sx = x + f * (32 if seat == "front" else -58) * s
            stickman(P, sx, yg - 62 * s, pose, s=0.42 * s, mood=mood, shirt=shirt, facing=f, anchor="hip", oid=ooid)
        lower = Pts(-210, -30, -214, -78, -192, -98, -120, -104, 122, -106, 196, -98, 214, -72, 212, -30)
        P.poly(offset(lower, x, yg, s, f), fill=col, ink=INK, w=7 * s)
        P.stroke(offset(Pts(-120, -104, 122, -106), x, yg, s, f), INK, 5 * s)
        P.line((x + f * 0 * s, yg - 104 * s), (x + f * 0 * s, yg - 38 * s), INK, 4 * s)
        P.line((x - f * 28 * s, yg - 84 * s), (x - f * 12 * s, yg - 84 * s), INK, 4 * s)
    P.line((x - f * 110 * s, yg - 104 * s), (x - f * 110 * s, yg - 38 * s), INK, 4 * s)
    if lights:
        P.ellipse((x + f * 206 * s, yg - 80 * s), 9 * s, 7 * s, fill=(255, 240, 180), ink=INK, w=3 * s)
        P.glow((x + f * 230 * s, yg - 80 * s), 90 * s, (255, 230, 160), 0.35)
        P.rect(x - f * 216 * s - 4 * s, yg - 86 * s, x - f * 206 * s + 4 * s, yg - 70 * s, fill=RED)
    wheels = []
    for wx in (-130, 130):
        c = (x + f * wx * s, yg - 34 * s)
        P.circle(c, 34 * s, fill=(26, 26, 30), ink=INK, w=5 * s)
        P.circle(c, 15 * s, fill=(170, 174, 184))
        a = spin * t
        for k in range(3):
            ang = a + k * 2.094
            P.line(c, (c[0] + 14 * s * math.cos(ang), c[1] + 14 * s * math.sin(ang)), INK, 3 * s)
        wheels.append(c)
    if oid:
        P.reg("roda", (x - 164 * s, yg - 68 * s, x + 164 * s, yg))
        P.reg("kaca_jendela", (x - 106 * s, yg - 146 * s, x + 104 * s, yg - 108 * s))
        if lights:
            P.reg("lampu_depan", (x + f * 196 * s - 10 * s, yg - 88 * s, x + f * 216 * s + 10 * s, yg - 72 * s))
    if door_open > 0:
        d0 = (x + f * 6 * s, yg - 146 * s)
        L = 110 * s
        ang = math.radians(70 * door_open)
        tip = (d0[0] + f * L * math.cos(ang), d0[1] + L * math.sin(ang) * 0.25)
        P.poly([d0, tip, (tip[0], tip[1] + 100 * s), (d0[0], yg - 40 * s)], fill=col, ink=INK, w=5 * s)
    box = (x - 216 * s, yg - 160 * s, x + 216 * s, yg)
    if oid:
        P.reg(oid, box)
    return dict(front_seat=(x + f * 32 * s, yg - 62 * s), rear_seat=(x - f * 58 * s, yg - 62 * s), wheels=wheels, box=box,
                window_front=(x + f * 40 * s, yg - 125 * s), window_rear=(x - f * 50 * s, yg - 125 * s))


def truck_rear(P: Pen, x: float, yg: float, s: float = 1.0, oid: str = "truk_depan", lit: float = 1.0) -> None:
    P.rect(x - 150 * s, yg - 330 * s, x + 150 * s, yg - 60 * s, fill=(120, 110, 96), ink=INK, w=7 * s, r=6 * s)
    for k in range(1, 4):
        P.line((x - 150 * s + k * 75 * s, yg - 325 * s), (x - 150 * s + k * 75 * s, yg - 66 * s), INK, 3 * s)
    P.rect(x - 160 * s, yg - 70 * s, x + 160 * s, yg - 40 * s, fill=(60, 60, 66), ink=INK, w=5 * s)
    for sx in (-1, 1):
        c = (x + sx * 125 * s, yg - 84 * s)
        P.rect(c[0] - 18 * s, c[1] - 9 * s, c[0] + 18 * s, c[1] + 9 * s, fill=mix((90, 20, 20), RED, lit), ink=INK, w=3 * s)
        P.glow(c, 70 * s, (255, 60, 60), 0.5 * lit)
        P.circle((x + sx * 105 * s, yg - 28 * s), 28 * s, fill=(24, 24, 28), ink=INK, w=4 * s)
    P.rect(x - 40 * s, yg - 64 * s, x + 40 * s, yg - 46 * s, fill=(240, 220, 120), ink=INK, w=3 * s)
    P.reg(oid, (x - 160 * s, yg - 330 * s, x + 160 * s, yg))


def truck_side(P: Pen, x: float, yg: float, s: float = 1.0, facing=1, oid: str = "truk", col=(60, 110, 170)) -> None:
    f = facing
    P.rect(x - f * 230 * s, yg - 270 * s, x + f * 90 * s, yg - 60 * s, fill=(200, 196, 186), ink=INK, w=7 * s)
    cab = Pts(90, -60, 90, -230, 170, -230, 220, -150, 222, -60)
    P.poly(offset(cab, x, yg, s, f), fill=col, ink=INK, w=7 * s)
    P.poly(offset(Pts(110, -210, 160, -210, 196, -150, 110, -150), x, yg, s, f), fill=GLASS, ink=INK, w=5 * s)
    for wx in (-170, -100, 160):
        P.circle((x + f * wx * s, yg - 34 * s), 34 * s, fill=(26, 26, 30), ink=INK, w=5 * s)
        P.circle((x + f * wx * s, yg - 34 * s), 13 * s, fill=STEEL)
    x0, x1 = sorted((x - f * 230 * s, x + f * 222 * s))
    P.reg(oid, (x0, yg - 270 * s, x1, yg))


def sign_board(P: Pen, x: float, y: float, lines, oid: str, w: float = 300, col=(22, 120, 72), size: float = 40, post: float = 0.0) -> None:
    h = 30 + len(lines) * size * 1.2
    if post:
        P.rect(x - 8, y + h / 2, x + 8, y + h / 2 + post, fill=(80, 84, 96), ink=INK, w=3)
    P.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, fill=col, ink=INK, w=6, r=12)
    P.rect(x - w / 2 + 8, y - h / 2 + 8, x + w / 2 - 8, y + h / 2 - 8, ink=WHITE, w=3, r=8)
    for i, ln in enumerate(lines):
        P.text(x, y - h / 2 + 15 + size * 0.6 + i * size * 1.2, ln, size, WHITE)
    P.reg(oid, (x - w / 2, y - h / 2, x + w / 2, y + h / 2 + post))


def clock(P: Pen, x: float, y: float, r: float, hh: float, mm: float, oid: str = "jam", face=(245, 245, 240)) -> None:
    P.circle((x, y), r, fill=face, ink=INK, w=max(4, r * 0.09))
    for k in range(12):
        a = math.radians(k * 30)
        P.line((x + 0.8 * r * math.sin(a), y - 0.8 * r * math.cos(a)), (x + 0.9 * r * math.sin(a), y - 0.9 * r * math.cos(a)), INK, max(2, r * 0.04))
    am = math.radians(mm * 6)
    ah = math.radians((hh % 12) * 30 + mm * 0.5)
    P.line((x, y), (x + 0.5 * r * math.sin(ah), y - 0.5 * r * math.cos(ah)), INK, r * 0.08)
    P.line((x, y), (x + 0.75 * r * math.sin(am), y - 0.75 * r * math.cos(am)), INK, r * 0.05)
    P.dot((x, y), r * 0.07, RED)
    P.reg(oid, (x - r, y - r, x + r, y + r))


def gauge(P: Pen, x: float, y: float, r: float, val: float, vmax: float, label: str, oid: str = "spidometer", col=(240, 240, 236), danger: float = 0.75) -> None:
    P.circle((x, y), r, fill=(30, 32, 40), ink=INK, w=r * 0.08)
    P.arc((x, y), r * 0.8, 135, 135 + 270 * danger, col, r * 0.08)
    P.arc((x, y), r * 0.8, 135 + 270 * danger, 405, RED, r * 0.08)
    a = math.radians(135 + 270 * max(0.0, min(1.0, val / vmax)))
    P.line((x, y), (x + 0.72 * r * math.cos(a), y + 0.72 * r * math.sin(a)), (255, 120, 60), r * 0.07)
    P.dot((x, y), r * 0.1, WHITE)
    P.text(x, y + r * 0.45, label, r * 0.3, WHITE)
    P.reg(oid, (x - r, y - r, x + r, y + r))


def stopwatch(P: Pen, x: float, y: float, r: float, frac: float, oid: str = "stopwatch", label: Optional[str] = None, col=YELLOW) -> None:
    P.rect(x - r * 0.18, y - r * 1.32, x + r * 0.18, y - r * 1.08, fill=STEEL, ink=INK, w=4)
    P.circle((x, y), r, fill=(245, 245, 240), ink=INK, w=r * 0.1)
    frac = max(0.0, min(1.0, frac))
    if frac > 0.002:
        pts = [(x, y)] + list(map(tuple, circle_pts((x, y), r * 0.82, 40, -90, -90 + 360 * frac)))
        P.poly(pts, fill=col, alpha=0.85)
    a = math.radians(-90 + 360 * frac)
    P.line((x, y), (x + 0.8 * r * math.cos(a), y + 0.8 * r * math.sin(a)), INK, r * 0.07)
    P.dot((x, y), r * 0.08, INK)
    if label:
        P.text(x, y + r * 1.45, label, r * 0.42, WHITE, stroke=4)
    P.reg(oid, (x - r, y - r * 1.32, x + r, y + r))


def zzz(P: Pen, x: float, y: float, t: float, s: float = 1.0, oid: str = "zzz") -> None:
    for k in range(3):
        ph = (t * 0.8 + k / 3) % 1
        P.text(x + 30 * s * k + 18 * s * ph, y - 70 * s * ph - k * 34 * s, "Z", (28 + 12 * k) * s, (220, 230, 255), stroke=4 * s, alpha=1 - 0.6 * ph)
    P.reg(oid, (x - 10 * s, y - 150 * s, x + 110 * s, y + 20 * s))


def brain(P: Pen, x: float, y: float, s: float = 1.0, asleep: float = 0.0, oid: str = "otak") -> None:
    col = mix((244, 160, 180), (110, 90, 140), asleep)
    lobes = [(-60, -10, 62), (0, -40, 66), (60, -12, 60), (-30, 34, 56), (34, 36, 56)]
    for lx, ly, r in lobes:
        P.circle((x + lx * s, y + ly * s), r * s, fill=col, ink=INK, w=7 * s)
    for lx, ly, r in lobes:
        P.circle((x + lx * s, y + ly * s), (r - 6) * s, fill=col)
    for k in range(5):
        a = k * 1.2
        P.arc((x + (-50 + k * 25) * s, y + (-10 + 12 * math.sin(a)) * s), 18 * s, 200, 340, mix(INK, col, 0.4), 4 * s)
    P.line((x, y - 90 * s), (x, y + 70 * s), mix(INK, col, 0.3), 5 * s)
    P.stroke([(x + 20 * s, y + 80 * s), (x + 30 * s, y + 130 * s)], col, 26 * s)
    P.reg(oid, (x - 122 * s, y - 106 * s, x + 120 * s, y + 130 * s))


def eye(P: Pen, x: float, y: float, s: float, openness: float, oid: str = "mata", look=(0, 0)) -> None:
    rx, ry = 90 * s, 54 * s * max(0.06, openness)
    P.ellipse((x, y), rx, 54 * s, fill=(200, 160, 140), ink=INK, w=6 * s)   # lid skin
    P.ellipse((x, y), rx, ry, fill=(250, 250, 250), ink=INK, w=5 * s)
    if openness > 0.25:
        P.circle((x + look[0] * s, y + look[1] * s), min(34 * s, ry * 0.9), fill=(70, 110, 160), ink=INK, w=4 * s)
        P.circle((x + look[0] * s, y + look[1] * s), min(15 * s, ry * 0.45), fill=INK)
    for k in range(-3, 4):
        P.line((x + k * 22 * s, y - ry - 2 * s), (x + k * 26 * s, y - ry - 16 * s), INK, 4 * s)
    P.reg(oid, (x - rx, y - 60 * s, x + rx, y + 60 * s))


def coffee(P: Pen, x: float, y: float, s: float, t: float, oid: str = "kopi") -> None:
    P.poly([(x - 50 * s, y - 110 * s), (x + 50 * s, y - 110 * s), (x + 38 * s, y), (x - 38 * s, y)], fill=(245, 245, 240), ink=INK, w=6 * s)
    P.rect(x - 52 * s, y - 128 * s, x + 52 * s, y - 108 * s, fill=(110, 70, 40), ink=INK, w=5 * s, r=6 * s)
    P.rect(x - 46 * s, y - 80 * s, x + 46 * s, y - 50 * s, fill=(160, 100, 60))
    for k in range(3):
        ph = (t * 0.7 + k * 0.33) % 1
        xs = x + (-25 + 25 * k) * s
        P.stroke([(xs + 8 * s * math.sin(ph * 6 + j), y - 140 * s - j * 18 * s - ph * 30 * s) for j in range(4)], (220, 220, 230), 5 * s, alpha=0.8 * (1 - ph))
    P.reg(oid, (x - 52 * s, y - 210 * s, x + 52 * s, y))


def phone(P: Pen, x: float, y: float, s: float, ang: float = 0.0, oid: str = "hp", screen=(80, 160, 230), ring: float = 0.0) -> None:
    pts = rrect_pts(-30, -56, 30, 56, 10)
    c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    rot = [(x + s * (px * c - py * sn), y + s * (px * sn + py * c)) for px, py in pts]
    P.poly(rot, fill=(30, 30, 36), ink=INK, w=5 * s)
    scr = rrect_pts(-24, -46, 24, 44, 6)
    P.poly([(x + s * (px * c - py * sn), y + s * (px * sn + py * c)) for px, py in scr], fill=screen)
    if ring > 0:
        for k in range(2):
            P.arc((x, y), (70 + 22 * k) * s, -40, 40, YELLOW, 5 * s, alpha=ring)
            P.arc((x, y), (70 + 22 * k) * s, 140, 220, YELLOW, 5 * s, alpha=ring)
    P.reg(oid, (x - 60 * s, y - 60 * s, x + 60 * s, y + 60 * s))


def football_field(P: Pen, x0: float, x1: float, y: float, oid: str = "lapangan_bola") -> None:
    P.poly([(x0 + 40, y - 120), (x1 - 40, y - 120), (x1, y), (x0, y)], fill=(40, 128, 70), ink=INK, w=6)
    for k in range(1, 6):
        xa = x0 + (x1 - x0) * k / 6
        P.line((xa + 40 * (0.5 - k / 6) * 2 * 0.0, y - 118), (xa, y - 2), (70, 160, 100), 10)
    P.stroke([(x0 + 6, y - 6), (x1 - 6, y - 6), (x1 - 46, y - 114), (x0 + 46, y - 114)], WHITE, 4, closed=True)
    mx = (x0 + x1) / 2
    P.line((mx, y - 114), (mx, y - 6), WHITE, 4)
    P.ellipse((mx, y - 60), 60, 28, ink=WHITE, w=4)
    for gx, d in ((x0 + 22, -1), (x1 - 22, 1)):
        P.stroke([(gx, y - 20), (gx, y - 150), (gx - d * 10, y - 160)], WHITE, 7)
        P.stroke([(gx, y - 150), (gx - d * 40, y - 140), (gx - d * 40, y - 30)], (220, 220, 220), 4, alpha=0.8)
    P.reg(oid, (x0, y - 160, x1, y))


def tape(P: Pen, x0: float, x1: float, y: float, label: str, oid: str = "pita_ukur", grow: float = 1.0, col=YELLOW, size: float = 52) -> None:
    xe = x0 + (x1 - x0) * max(0.0, min(1.0, grow))
    P.line((x0, y), (xe, y), col, 8)
    for xx in (x0, xe):
        P.line((xx, y - 26), (xx, y + 26), col, 8)
    n = int(abs(xe - x0) / 40)
    for k in range(n):
        xx = x0 + k * 40 * (1 if x1 > x0 else -1)
        P.line((xx, y), (xx, y - 12), col, 3)
    if grow > 0.6:
        P.text((x0 + xe) / 2, y - 52, label, size, col, stroke=6)
    P.reg(oid, (min(x0, x1), y - 90, max(x0, x1), y + 26))


def arrow(P: Pen, a, b, col, w: float = 12, head: float = 34, alpha: float = 1.0) -> None:
    ax, ay = a
    bx, by = b
    ang = math.atan2(by - ay, bx - ax)
    hb = (bx - head * 0.8 * math.cos(ang), by - head * 0.8 * math.sin(ang))
    P.stroke([a, hb], col, w, alpha=alpha)
    P.poly([(bx, by), (bx - head * math.cos(ang - 0.45), by - head * math.sin(ang - 0.45)),
            (bx - head * math.cos(ang + 0.45), by - head * math.sin(ang + 0.45))], fill=col, ink=INK, w=3, alpha=alpha)


def big_num(P: Pen, x: float, y: float, s: str, size: float, col=YELLOW, oid: Optional[str] = None, pop: float = 1.0) -> None:
    if pop <= 0.01:
        return
    sz = size * (0.6 + 0.4 * ease(pop)) if pop < 1 else size
    P.text(x, y, s, sz, col, stroke=max(4, sz * 0.07), alpha=min(1.0, pop * 1.5))
    if oid:
        P.reg(oid, P.text_box(x, y, s, size))


def car_seat(P: Pen, x: float, yg: float, s: float = 1.0, col=(70, 74, 90), facing=1, oid: str = "jok", recline: float = 0.0) -> None:
    f = facing
    P.rect(x - 70 * s, yg - 100 * s, x + 70 * s, yg - 60 * s, fill=col, ink=INK, w=6 * s, r=12 * s)
    ang = math.radians(12 + 50 * recline)
    bx = x - f * 66 * s
    top = (bx - f * 180 * s * math.sin(ang), yg - 90 * s - 180 * s * math.cos(ang))
    nx, ny = math.cos(ang) * 26 * s, -math.sin(ang) * 26 * s
    P.poly([(bx - f * 0, yg - 96 * s), top, (top[0] - f * nx * 1.6, top[1] - ny * 1.6), (bx - f * 50 * s, yg - 70 * s)], fill=col, ink=INK, w=6 * s)
    P.circle((top[0] - f * 10 * s, top[1] - 26 * s), 26 * s, fill=col, ink=INK, w=5 * s)
    P.rect(x - 10 * s, yg - 60 * s, x + 10 * s, yg, fill=(60, 60, 66), ink=INK, w=4 * s)
    xs = [x - 90 * s, x + 90 * s, top[0] - 50 * s, top[0] + 50 * s]
    P.reg(oid, (min(xs), top[1] - 56 * s, max(xs), yg))


def steering(P: Pen, x: float, y: float, s: float = 1.0, oid: str = "setir", facing=1) -> None:
    P.stroke([(x, y), (x + facing * 90 * s, y + 70 * s)], (60, 62, 70), 14 * s)
    P.ellipse((x, y), 16 * s, 62 * s, rot=-facing * 18, fill=None, ink=INK, w=14 * s)
    P.ellipse((x, y), 16 * s, 62 * s, rot=-facing * 18, fill=None, ink=(70, 72, 82), w=7 * s)
    P.reg(oid, (x - 30 * s, y - 64 * s, x + facing * 92 * s, y + 72 * s))


def dashboard(P: Pen, x: float, y: float, s: float = 1.0, facing=1, oid: str = "dasbor") -> None:
    f = facing
    P.poly(offset(Pts(0, 0, 160, -30, 230, -20, 240, 70, 60, 90, 0, 60), x, y, s, f), fill=(40, 42, 52), ink=INK, w=6 * s)
    P.stroke(offset(Pts(150, -30, 300, -260), x, y, s, f), (90, 120, 140), 10 * s)
    xs = sorted((x, x + f * 300 * s))
    P.reg(oid, (xs[0], y - 260 * s, xs[1], y + 90 * s))


def seatbelt(P: Pen, shoulder, hip_far, hip_near, s: float = 1.0, col=(40, 40, 46), oid: str = "sabuk", click: float = 1.0) -> None:
    P.stroke([shoulder, hip_far], col, 16 * s)
    P.stroke([shoulder, hip_far], (90, 90, 100), 5 * s)
    P.stroke([hip_near, hip_far], col, 14 * s)
    P.rect(hip_far[0] - 16 * s, hip_far[1] - 12 * s, hip_far[0] + 16 * s, hip_far[1] + 12 * s, fill=STEEL if click >= 1 else RED, ink=INK, w=4 * s)
    pts = np.array([shoulder, hip_far, hip_near])
    P.reg(oid, (pts[:, 0].min() - 16, pts[:, 1].min() - 16, pts[:, 0].max() + 16, pts[:, 1].max() + 16))


def law_book(P: Pen, x: float, y: float, s: float = 1.0, title: str = "UU 22/2009", oid: str = "buku_uu") -> None:
    P.rect(x - 110 * s, y - 140 * s, x + 110 * s, y + 140 * s, fill=(130, 30, 40), ink=INK, w=7 * s, r=10 * s)
    P.rect(x - 92 * s, y - 140 * s, x - 80 * s, y + 140 * s, fill=(90, 20, 28))
    P.rect(x - 70 * s, y - 70 * s, x + 96 * s, y - 10 * s, fill=(230, 200, 120), ink=INK, w=4 * s)
    P.text(x + 13 * s, y - 40 * s, title, 22 * s, INK)
    P.text(x + 13 * s, y + 50 * s, "LLAJ", 40 * s, (240, 220, 160))
    P.reg(oid, (x - 110 * s, y - 140 * s, x + 110 * s, y + 140 * s))


def elephant(P: Pen, x: float, yg: float, s: float = 1.0, oid: str = "gajah", col=(150, 150, 160)) -> None:
    for lx in (-80, -40, 50, 90):
        P.rect(x + (lx - 18) * s, yg - 120 * s, x + (lx + 18) * s, yg, fill=col, ink=INK, w=6 * s, r=8 * s)
    P.ellipse((x, yg - 170 * s), 150 * s, 95 * s, fill=col, ink=INK, w=7 * s)
    P.circle((x + 150 * s, yg - 210 * s), 66 * s, fill=col, ink=INK, w=7 * s)
    P.ellipse((x + 112 * s, yg - 200 * s), 46 * s, 62 * s, fill=mix(col, (230, 180, 190), 0.3), ink=INK, w=5 * s)
    P.stroke([(x + 200 * s, yg - 200 * s), (x + 228 * s, yg - 140 * s), (x + 222 * s, yg - 80 * s), (x + 240 * s, yg - 64 * s)], INK, 30 * s)
    P.stroke([(x + 200 * s, yg - 200 * s), (x + 228 * s, yg - 140 * s), (x + 222 * s, yg - 80 * s), (x + 240 * s, yg - 64 * s)], col, 18 * s)
    P.dot((x + 170 * s, yg - 226 * s), 7 * s, INK)
    P.stroke([(x - 148 * s, yg - 180 * s), (x - 176 * s, yg - 120 * s)], INK, 6 * s)
    P.reg(oid, (x - 180 * s, yg - 276 * s, x + 245 * s, yg))


def weight(P: Pen, x: float, yg: float, s: float, label: str, oid: str = "beban", col=(70, 74, 86)) -> None:
    P.poly([(x - 120 * s, yg), (x + 120 * s, yg), (x + 90 * s, yg - 170 * s), (x - 90 * s, yg - 170 * s)], fill=col, ink=INK, w=7 * s)
    P.stroke([(x - 40 * s, yg - 170 * s), (x - 30 * s, yg - 220 * s), (x + 30 * s, yg - 220 * s), (x + 40 * s, yg - 170 * s)], INK, 12 * s)
    P.text(x, yg - 85 * s, label, 56 * s, WHITE)
    P.reg(oid, (x - 120 * s, yg - 225 * s, x + 120 * s, yg))


def barrier(P: Pen, x: float, yg: float, s: float = 1.0, oid: str = "tembok_beton") -> None:
    P.poly([(x - 70 * s, yg), (x + 70 * s, yg), (x + 40 * s, yg - 70 * s), (x + 30 * s, yg - 190 * s), (x - 30 * s, yg - 190 * s), (x - 40 * s, yg - 70 * s)], fill=(170, 170, 160), ink=INK, w=7 * s)
    for k in range(3):
        y0 = yg - 180 * s + k * 40 * s
        P.poly([(x - 30 * s, y0), (x + 30 * s, y0 + 20 * s), (x + 30 * s, y0 + 34 * s), (x - 30 * s, y0 + 14 * s)], fill=YELLOW if k % 2 == 0 else INK)
    P.reg(oid, (x - 70 * s, yg - 190 * s, x + 70 * s, yg))


def impact_star(P: Pen, x: float, y: float, r: float, k: float, col=YELLOW, oid: Optional[str] = None) -> None:
    if k <= 0:
        return
    pts = []
    for i in range(16):
        rr = r * (1.0 if i % 2 == 0 else 0.5) * (0.5 + 0.5 * k)
        a = i * math.pi / 8
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    P.poly(pts, fill=col, ink=INK, w=6, alpha=min(1.0, 1.3 * k))
    if oid:
        P.reg(oid, (x - r, y - r, x + r, y + r))


def fuel_pump(P: Pen, x: float, yg: float, s: float = 1.0, digits: str = "25.0", oid: str = "pompa_bensin", col=(220, 40, 40), holster: bool = True) -> dict:
    P.rect(x - 90 * s, yg - 420 * s, x + 90 * s, yg, fill=col, ink=INK, w=7 * s, r=14 * s)
    P.rect(x - 70 * s, yg - 390 * s, x + 70 * s, yg - 300 * s, fill=(20, 30, 26), ink=INK, w=5 * s, r=6 * s)
    P.text(x, yg - 345 * s, digits, 44 * s, (120, 255, 160))
    P.rect(x - 70 * s, yg - 280 * s, x + 70 * s, yg - 230 * s, fill=(250, 250, 250), ink=INK, w=4 * s, r=6 * s)
    P.text(x, yg - 255 * s, "BBM", 30 * s, INK)
    P.rect(x - 110 * s, yg - 24 * s, x + 110 * s, yg, fill=(150, 150, 150), ink=INK, w=5 * s)
    nz = (x + 90 * s, yg - 200 * s)
    if holster:
        P.rect(nz[0] - 4 * s, nz[1] - 40 * s, nz[0] + 30 * s, nz[1] + 40 * s, fill=(40, 40, 46), ink=INK, w=4 * s)
    P.reg(oid, (x - 110 * s, yg - 420 * s, x + 110 * s, yg))
    P.reg("layar_angka", (x - 70 * s, yg - 390 * s, x + 70 * s, yg - 300 * s))
    return dict(hose_root=(x + 90 * s, yg - 120 * s), holster=nz)


def nozzle(P: Pen, root, tip, s: float = 1.0, oid: str = "nosel", sag: float = 120, tank_flap: bool = True) -> None:
    mid = ((root[0] + tip[0]) / 2, max(root[1], tip[1]) + sag * s)
    pts = [root]
    for k in range(1, 12):
        u = k / 12
        pts.append(((1 - u) ** 2 * root[0] + 2 * u * (1 - u) * mid[0] + u * u * tip[0],
                    (1 - u) ** 2 * root[1] + 2 * u * (1 - u) * mid[1] + u * u * tip[1]))
    pts.append(tip)
    P.stroke(pts, INK, 16 * s)
    P.stroke(pts, (60, 60, 66), 9 * s)
    P.reg("selang", _bb(pts))
    P.poly([(tip[0] - 10 * s, tip[1] - 22 * s), (tip[0] + 50 * s, tip[1] - 22 * s), (tip[0] + 80 * s, tip[1] - 6 * s),
            (tip[0] + 50 * s, tip[1] + 8 * s), (tip[0] - 10 * s, tip[1] + 30 * s)], fill=(30, 140, 70), ink=INK, w=5 * s)
    a = np.array(pts)
    P.reg(oid, (a[:, 0].min() - 10, a[:, 1].min() - 30, a[:, 0].max() + 80, a[:, 1].max() + 30))
    if tank_flap:      # open fuel-filler flap behind the nozzle tip
        P.rect(tip[0] + 40 * s, tip[1] - 34 * s, tip[0] + 74 * s, tip[1] + 18 * s, fill=(46, 46, 52), ink=INK, w=4 * s, r=6 * s)
        P.rect(tip[0] + 74 * s, tip[1] - 34 * s, tip[0] + 86 * s, tip[1] + 18 * s, fill=(170, 174, 184), ink=INK, w=3 * s)
        P.reg("tutup_tangki", (tip[0] + 40 * s, tip[1] - 34 * s, tip[0] + 86 * s, tip[1] + 18 * s))


def canopy(P: Pen, y: float, oid: str = "atap_spbu", col=(220, 40, 40)) -> None:
    P.rect(-200, y - 90, 1280, y, fill=(236, 236, 230), ink=INK, w=7)
    P.rect(-200, y - 40, 1280, y - 18, fill=col)
    for x in (140, 540, 940):
        P.rect(x - 70, y + 2, x + 70, y + 16, fill=(255, 250, 230), ink=INK, w=3)
        P.glow((x, y + 30), 150, (255, 240, 200), 0.35)
    P.reg(oid, (0, y - 90, 1080, y + 16))
    P.reg("lampu_kanopi", (70, y, 1010, y + 18))


def flame(P: Pen, x: float, yb: float, s: float, t: float, oid: str = "api", k: float = 1.0) -> None:
    if k <= 0:
        return
    s = s * (0.3 + 0.7 * k)
    for col, sc in (((239, 68, 68), 1.0), ((251, 146, 60), 0.72), ((253, 224, 71), 0.42)):
        pts = []
        for i in range(25):
            a = math.pi * i / 24
            r = 60 * s * sc
            wob = 1 + 0.12 * math.sin(t * 13 + i * 1.3)
            pts.append((x + math.cos(a) * r * wob, yb - 6 * s - math.sin(a) * r * 0.6))
        pts += [(x + 10 * s * math.sin(t * 9) * sc, yb - 220 * s * sc * (1 + 0.08 * math.sin(t * 11)))]
        P.poly(pts, fill=col, ink=INK if sc == 1.0 else None, w=5 * s if sc == 1.0 else 0)
    P.glow((x, yb - 80 * s), 260 * s, (255, 150, 60), 0.6 * k)
    P.reg(oid, (x - 66 * s, yb - 230 * s, x + 66 * s, yb))


def vapor(P: Pen, x: float, y: float, s: float, t: float, oid: str = "uap_bensin", alpha: float = 0.5) -> None:
    for k in range(5):
        ph = (t * 0.5 + k * 0.2) % 1
        yy = y - ph * 120 * s
        pts = [(x + (-80 + 16 * j) * s, yy + 10 * s * math.sin(j * 0.9 + t * 3 + k)) for j in range(11)]
        P.stroke(pts, (190, 220, 160), 6 * s, alpha=alpha * (1 - ph))
    P.reg(oid, (x - 80 * s, y - 130 * s, x + 80 * s, y + 12 * s))


def spark(P: Pen, a, b, t: float, k: float = 1.0, oid: str = "percikan", s: float = 1.0) -> None:
    if k <= 0:
        return
    rng = np.random.default_rng(int(t * 30))
    n = 7
    pts = [a]
    for i in range(1, n):
        u = i / n
        pts.append((a[0] + (b[0] - a[0]) * u + rng.uniform(-18, 18) * s, a[1] + (b[1] - a[1]) * u + rng.uniform(-18, 18) * s))
    pts.append(b)
    P.stroke(pts, (255, 255, 200), 7 * s, alpha=k)
    P.stroke(pts, (120, 200, 255), 3 * s, alpha=k)
    P.glow(b, 90 * s, (180, 220, 255), 0.8 * k)
    P.reg(oid, (min(a[0], b[0]) - 20, min(a[1], b[1]) - 20, max(a[0], b[0]) + 20, max(a[1], b[1]) + 20))


def charges(P: Pen, cx: float, cy: float, r: float, t: float, n: int = 10, k: float = 1.0, oid: str = "muatan_statis") -> None:
    if k <= 0:
        return
    for i in range(int(n * k)):
        a = i * 2.4 + t * 0.9
        rr = r * (0.55 + 0.45 * math.sin(i * 1.7 + t))
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a) * 1.2
        P.text(x, y, "+", 40, YELLOW, stroke=4)
    P.reg(oid, (cx - r, cy - r * 1.2, cx + r, cy + r * 1.2))


def clipboard(P: Pen, x: float, y: float, s: float, title: str, bars, oid: str = "laporan", labels=None) -> None:
    P.rect(x - 150 * s, y - 200 * s, x + 150 * s, y + 200 * s, fill=(160, 120, 80), ink=INK, w=7 * s, r=14 * s)
    P.rect(x - 130 * s, y - 170 * s, x + 130 * s, y + 182 * s, fill=(248, 248, 244), ink=INK, w=4 * s)
    P.rect(x - 50 * s, y - 214 * s, x + 50 * s, y - 180 * s, fill=STEEL, ink=INK, w=4 * s, r=6 * s)
    P.text(x, y - 135 * s, title, 34 * s, INK)
    n = len(bars)
    for i, (v, col) in enumerate(bars):
        bx = x - 100 * s + i * (200 * s / max(1, n - 1 if n > 1 else 1)) if n > 1 else x
        h = 220 * s * v
        P.rect(bx - 26 * s, y + 150 * s - h, bx + 26 * s, y + 150 * s, fill=col, ink=INK, w=4 * s)
        if labels:
            P.text(bx, y + 168 * s, labels[i], 22 * s, INK)
    P.reg(oid, (x - 150 * s, y - 214 * s, x + 150 * s, y + 200 * s))


def magnifier(P: Pen, x: float, y: float, s: float, oid: str = "kaca_pembesar") -> None:
    P.stroke([(x + 50 * s, y + 50 * s), (x + 120 * s, y + 120 * s)], (110, 70, 40), 22 * s)
    P.circle((x, y), 70 * s, fill=(180, 220, 240), ink=INK, w=10 * s, alpha=1.0)
    P.circle((x, y), 60 * s, fill=(200, 230, 245))
    P.arc((x, y), 44 * s, 200, 260, WHITE, 6 * s)
    P.reg(oid, (x - 70 * s, y - 70 * s, x + 125 * s, y + 125 * s))


def no_phone_sign(P: Pen, x: float, y: float, r: float, oid: str = "stiker_dilarang_hp") -> None:
    P.circle((x, y), r, fill=WHITE, ink=RED, w=r * 0.16)
    P.rect(x - r * 0.25, y - r * 0.45, x + r * 0.25, y + r * 0.45, fill=INK, r=r * 0.08)
    P.rect(x - r * 0.19, y - r * 0.36, x + r * 0.19, y + r * 0.32, fill=(80, 160, 230))
    P.line((x - r * 0.68, y - r * 0.68), (x + r * 0.68, y + r * 0.68), RED, r * 0.16)
    P.reg(oid, (x - r, y - r, x + r, y + r))


def bolt(P: Pen, x: float, y: float, s: float, oid: str = "petir_listrik", col=YELLOW) -> None:
    P.poly(offset(Pts(10, -90, -40, 10, 0, 10, -20, 90, 50, -20, 8, -20, 30, -90), x, y, s), fill=col, ink=INK, w=6 * s)
    P.reg(oid, (x - 40 * s, y - 90 * s, x + 50 * s, y + 90 * s))


def check(P: Pen, x: float, y: float, s: float, ok: bool, oid: str) -> None:
    P.circle((x, y), 50 * s, fill=GREEN if ok else RED, ink=INK, w=6 * s)
    if ok:
        P.stroke([(x - 24 * s, y), (x - 6 * s, y + 20 * s), (x + 26 * s, y - 20 * s)], WHITE, 10 * s)
    else:
        P.line((x - 20 * s, y - 20 * s), (x + 20 * s, y + 20 * s), WHITE, 10 * s)
        P.line((x - 20 * s, y + 20 * s), (x + 20 * s, y - 20 * s), WHITE, 10 * s)
    P.reg(oid, (x - 50 * s, y - 50 * s, x + 50 * s, y + 50 * s))


def heart_line(P: Pen, x0: float, x1: float, y: float, t: float, oid: str = "detak_jantung", col=GREEN) -> None:
    pts = []
    n = 60
    for i in range(n + 1):
        u = i / n
        xx = x0 + (x1 - x0) * u
        ph = (u * 3 - t * 1.2) % 1
        yy = y - (80 if 0.45 < ph < 0.5 else (-40 if 0.5 <= ph < 0.55 else 0))
        pts.append((xx, yy))
    P.stroke(pts, col, 6)
    P.reg(oid, (x0, y - 80, x1, y + 40))


def pillow(P: Pen, x: float, y: float, s: float, oid: str = "bantal") -> None:
    P.ellipse((x, y), 90 * s, 44 * s, fill=(236, 236, 250), ink=INK, w=6 * s)
    P.arc((x - 20 * s, y), 30 * s, 200, 320, (180, 180, 200), 4 * s)
    P.reg(oid, (x - 90 * s, y - 44 * s, x + 90 * s, y + 44 * s))


def window_wind(P: Pen, x: float, y: float, t: float, s: float = 1.0, oid: str = "angin") -> None:
    for k in range(4):
        ph = (t * 1.6 + k * 0.25) % 1
        xx = x + 200 * s - ph * 320 * s
        P.stroke([(xx, y + k * 26 * s), (xx + 90 * s, y + k * 26 * s - 6 * s), (xx + 130 * s, y + k * 26 * s + 6 * s)], (210, 230, 250), 5 * s, alpha=0.8 * (1 - abs(ph - 0.5) * 1.6))
    P.reg(oid, (x - 120 * s, y - 20 * s, x + 330 * s, y + 110 * s))


def film_strip(P: Pen, x: float, y: float, s: float, missing: int = 2, oid: str = "rol_film") -> None:
    P.rect(x - 400 * s, y - 90 * s, x + 400 * s, y + 90 * s, fill=(26, 26, 30), ink=INK, w=6 * s)
    for k in range(5):
        fx = x - 320 * s + k * 160 * s
        if k == missing:
            P.rect(fx - 64 * s, y - 60 * s, fx + 64 * s, y + 60 * s, fill=(10, 10, 12), ink=RED, w=5 * s)
            P.text(fx, y, "?", 80 * s, RED)
        else:
            P.rect(fx - 64 * s, y - 60 * s, fx + 64 * s, y + 60 * s, fill=(90, 110, 140), ink=INK, w=4 * s)
            P.rect(fx - 50 * s, y + 10 * s, fx + 50 * s, y + 24 * s, fill=(60, 60, 70))
            P.rect(fx - 6 * s + (k - 2) * 8 * s, y - 20 * s, fx + 30 * s + (k - 2) * 8 * s, y + 4 * s, fill=(220, 60, 60))
        for hy in (-78, 78):
            for j in range(3):
                P.rect(fx - 50 * s + j * 40 * s, y + hy * s - 6 * s, fx - 34 * s + j * 40 * s, y + hy * s + 6 * s, fill=(200, 200, 200))
    P.reg(oid, (x - 400 * s, y - 90 * s, x + 400 * s, y + 90 * s))


def pedal(P: Pen, x: float, y: float, s: float, label: str, oid: str, col=(60, 62, 70)) -> None:
    P.stroke([(x, y - 110 * s), (x, y - 30 * s)], (80, 80, 90), 12 * s)
    P.rect(x - 34 * s, y - 40 * s, x + 34 * s, y + 20 * s, fill=col, ink=INK, w=5 * s, r=8 * s)
    for k in range(3):
        P.line((x - 24 * s, y - 26 * s + k * 16 * s), (x + 24 * s, y - 26 * s + k * 16 * s), (110, 110, 120), 4 * s)
    P.text(x, y + 56 * s, label, 30 * s, WHITE, stroke=3)
    P.reg(oid, (x - 34 * s, y - 110 * s, x + 34 * s, y + 70 * s))


def sun(P: Pen, x: float, y: float, r: float, oid: str = "matahari_terbit") -> None:
    P.glow((x, y), r * 4, (255, 180, 90), 0.5)
    P.circle((x, y), r, fill=(255, 196, 90), ink=INK, w=5)
    P.reg(oid, (x - r, y - r, x + r, y + r))


def thermo_bar(P: Pen, x: float, y0: float, y1: float, frac: float, col, oid: str, label: str = "", wdt: float = 70) -> None:
    P.rect(x - wdt / 2, y0, x + wdt / 2, y1, fill=(30, 32, 40), ink=INK, w=6, r=14)
    yt = y1 - (y1 - y0) * max(0.0, min(1.0, frac))
    if frac > 0.003:
        P.rect(x - wdt / 2 + 8, yt, x + wdt / 2 - 8, y1 - 8, fill=col, r=8)
    if label:
        P.text(x, y1 + 46, label, 40, WHITE, stroke=4)
    P.reg(oid, (x - wdt / 2, y0, x + wdt / 2, y1 + 60))


def door_handle_hand(P: Pen, x: float, y: float, s: float = 1.0, oid: str = "bodi_logam") -> None:
    P.rect(x - 60 * s, y - 20 * s, x + 60 * s, y + 20 * s, fill=STEEL, ink=INK, w=5 * s, r=10 * s)
    P.reg(oid, (x - 60 * s, y - 20 * s, x + 60 * s, y + 20 * s))


def grey_person(P: Pen, *a, **k):
    from src.lidi.figure import stickman
    k.setdefault("shirt", (96, 165, 250))
    return stickman(P, *a, **k)


__all__ = [n for n in dir() if not n.startswith("_")]
_ = (CYAN, GREY)


# ---------------------------------------------------------------- V13 density props (real-world objects)
def _bb(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def speed_sign(P: Pen, x: float, yg: float, num: str, oid: str = "rambu_kecepatan", r: float = 46, h: float = 300) -> None:
    P.rect(x - 7, yg - h, x + 7, yg, fill=(150, 154, 166), ink=INK, w=3)
    P.circle((x, yg - h), r, fill=WHITE, ink=INK, w=4)
    P.circle((x, yg - h), r - 4, fill=None, ink=RED, w=r * 0.2)
    P.text(x, yg - h, num, r * 0.72, INK)
    P.reg(oid, (x - r, yg - h - r, x + r, yg))


def km_post(P: Pen, x: float, yg: float, txt: str = "KM 57", oid: str = "patok_km") -> None:
    P.rect(x - 34, yg - 120, x + 34, yg, fill=WHITE, ink=INK, w=4, r=6)
    P.rect(x - 34, yg - 120, x + 34, yg - 84, fill=(22, 120, 72), ink=INK, w=4, r=6)
    P.text(x, yg - 102, txt.split()[0], 16, WHITE)
    P.text(x, yg - 56, txt.split()[-1], 28, INK)
    P.reg(oid, (x - 34, yg - 120, x + 34, yg))


def cone(P: Pen, x: float, yg: float, s: float = 1.0, oid: str = "kerucut") -> None:
    P.poly([(x - 14 * s, yg - 90 * s), (x + 14 * s, yg - 90 * s), (x + 40 * s, yg - 10 * s), (x - 40 * s, yg - 10 * s)], fill=(250, 120, 30), ink=INK, w=4 * s)
    P.poly([(x - 24 * s, yg - 62 * s), (x + 24 * s, yg - 62 * s), (x + 30 * s, yg - 42 * s), (x - 30 * s, yg - 42 * s)], fill=WHITE)
    P.rect(x - 50 * s, yg - 12 * s, x + 50 * s, yg, fill=(220, 90, 20), ink=INK, w=4 * s)
    P.reg(oid, (x - 50 * s, yg - 90 * s, x + 50 * s, yg))


def bottle(P: Pen, x: float, y: float, s: float = 1.0, rot: float = 0.0, oid: str = "botol_air") -> None:
    c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def tr(px, py):
        return (x + (px * c - py * sn) * s, y + (px * sn + py * c) * s)
    P.poly([tr(-16, 40), tr(16, 40), tr(16, -18), tr(7, -32), tr(-7, -32), tr(-16, -18)], fill=(170, 220, 250), ink=INK, w=4 * s)
    P.poly([tr(-16, 18), tr(16, 18), tr(16, -4), tr(-16, -4)], fill=(40, 120, 220))
    P.poly([tr(-8, -32), tr(8, -32), tr(8, -44), tr(-8, -44)], fill=(30, 90, 200), ink=INK, w=3 * s)
    P.reg(oid, (x - 46 * s, y - 46 * s, x + 46 * s, y + 46 * s))


def bag(P: Pen, x: float, yg: float, s: float = 1.0, oid: str = "tas") -> None:
    P.rect(x - 40 * s, yg - 70 * s, x + 40 * s, yg, fill=(60, 110, 90), ink=INK, w=5 * s, r=14 * s)
    P.rect(x - 28 * s, yg - 36 * s, x + 28 * s, yg - 10 * s, fill=(50, 92, 76), ink=INK, w=3 * s, r=6 * s)
    P.stroke([(x - 20 * s, yg - 70 * s), (x - 14 * s, yg - 96 * s), (x + 14 * s, yg - 96 * s), (x + 20 * s, yg - 70 * s)], INK, 5 * s)
    P.reg(oid, (x - 40 * s, yg - 96 * s, x + 40 * s, yg))


def mirror(P: Pen, x: float, y: float, s: float = 1.0, oid: str = "spion") -> None:
    P.line((x, y - 30 * s), (x, y - 8 * s), INK, 4 * s)
    P.rect(x - 34 * s, y - 8 * s, x + 34 * s, y + 12 * s, fill=(150, 186, 205), ink=INK, w=4 * s, r=6 * s)
    P.reg(oid, (x - 34 * s, y - 30 * s, x + 34 * s, y + 12 * s))


def gavel(P: Pen, x: float, y: float, s: float = 1.0, k: float = 0.0, oid: str = "palu_hakim") -> None:
    a = math.radians(-35 + 40 * k)
    hx, hy = x + 90 * s * math.cos(a), y + 90 * s * math.sin(a)
    P.line((x, y), (hx, hy), (140, 90, 50), 12 * s)
    P.line((x, y), (hx, hy), INK, 3 * s)
    nx, ny = -math.sin(a) * 34 * s, math.cos(a) * 34 * s
    P.poly([(hx - nx - 18 * s * math.cos(a), hy - ny - 18 * s * math.sin(a)), (hx + nx - 18 * s * math.cos(a), hy + ny - 18 * s * math.sin(a)),
            (hx + nx + 18 * s * math.cos(a), hy + ny + 18 * s * math.sin(a)), (hx - nx + 18 * s * math.cos(a), hy - ny + 18 * s * math.sin(a))],
           fill=(120, 76, 40), ink=INK, w=4 * s)
    P.rect(x - 60 * s, y + 70 * s, x + 60 * s, y + 90 * s, fill=(120, 76, 40), ink=INK, w=4 * s, r=6 * s)
    P.reg(oid, (x - 60 * s, y - 60 * s, x + 120 * s, y + 90 * s))


def extinguisher(P: Pen, x: float, yg: float, s: float = 1.0, oid: str = "apar") -> None:
    P.rect(x - 26 * s, yg - 150 * s, x + 26 * s, yg, fill=(210, 30, 30), ink=INK, w=5 * s, r=22 * s)
    P.rect(x - 22 * s, yg - 100 * s, x + 22 * s, yg - 60 * s, fill=WHITE)
    P.text(x, yg - 80 * s, "APAR", 13 * s, INK)
    P.rect(x - 10 * s, yg - 172 * s, x + 10 * s, yg - 148 * s, fill=(60, 60, 66), ink=INK, w=3 * s)
    P.stroke([(x + 8 * s, yg - 168 * s), (x + 42 * s, yg - 150 * s), (x + 40 * s, yg - 60 * s)], INK, 6 * s)
    P.reg(oid, (x - 26 * s, yg - 172 * s, x + 44 * s, yg))


def bin_(P: Pen, x: float, yg: float, s: float = 1.0, oid: str = "tempat_sampah") -> None:
    P.poly([(x - 36 * s, yg - 100 * s), (x + 36 * s, yg - 100 * s), (x + 30 * s, yg), (x - 30 * s, yg)], fill=(40, 120, 80), ink=INK, w=5 * s)
    P.rect(x - 42 * s, yg - 112 * s, x + 42 * s, yg - 98 * s, fill=(30, 96, 64), ink=INK, w=4 * s, r=4 * s)
    for k in (-14, 0, 14):
        P.line((x + k * s, yg - 86 * s), (x + k * s * 0.8, yg - 14 * s), INK, 3 * s)
    P.reg(oid, (x - 42 * s, yg - 112 * s, x + 42 * s, yg))


def warn_sign(P: Pen, x: float, y: float, lines, oid: str, w: float = 190, icon: str = "") -> None:
    h = 40 + 30 * len(lines)
    P.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, fill=(250, 210, 40), ink=INK, w=5, r=8)
    for i, ln in enumerate(lines):
        P.text(x, y - h / 2 + 34 + i * 30, ln, 22, INK)
    if icon == "smoke":
        cx, cy = x + w / 2 + 50, y
        P.circle((cx, cy), 42, fill=WHITE, ink=RED, w=8)
        P.rect(cx - 26, cy - 5, cx + 18, cy + 5, fill=(240, 240, 240), ink=INK, w=2)
        P.rect(cx + 18, cy - 5, cx + 26, cy + 5, fill=(255, 120, 40))
        P.line((cx - 30, cy - 30), (cx + 30, cy + 30), RED, 8)
        P.reg("dilarang_merokok", (cx - 42, cy - 42, cx + 42, cy + 42))
    P.reg(oid, (x - w / 2, y - h / 2, x + w / 2, y + h / 2))


def car_key(P: Pen, x: float, y: float, s: float = 1.0, oid: str = "kunci_mobil") -> None:
    P.rect(x - 16 * s, y - 22 * s, x + 16 * s, y + 10 * s, fill=(40, 40, 46), ink=INK, w=3 * s, r=8 * s)
    P.circle((x, y - 8 * s), 5 * s, fill=RED)
    P.rect(x - 4 * s, y + 10 * s, x + 4 * s, y + 40 * s, fill=(200, 200, 210), ink=INK, w=2 * s)
    P.reg(oid, (x - 30 * s, y - 30 * s, x + 30 * s, y + 40 * s))


def price_board(P: Pen, x: float, y: float, oid: str = "papan_harga") -> None:
    P.rect(x - 85, y - 120, x + 85, y + 120, fill=(250, 250, 246), ink=INK, w=5, r=10)
    P.rect(x - 85, y - 120, x + 85, y - 76, fill=(220, 40, 40), ink=INK, w=5, r=10)
    P.text(x, y - 98, "HARGA", 24, WHITE)
    for i, (nm, col) in enumerate((("RON 90", (40, 120, 220)), ("RON 92", (40, 160, 90)), ("SOLAR", (60, 60, 66)))):
        yy = y - 44 + i * 52
        P.rect(x - 72, yy - 18, x + 72, yy + 18, fill=col, r=6)
        P.text(x, yy, nm, 20, WHITE)
    P.reg(oid, (x - 85, y - 120, x + 85, y + 120))
