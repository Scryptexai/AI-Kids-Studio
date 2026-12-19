"""
BK-02 "Bintang Satu" sets + props (`src/lidi/sets_bk02.py`).

Same toon language as `sets.py` / `sets_v15.py`: flat colour, bold ink, a cel-shade band, real-world proportions.
Everything here is a recognisable object (V11/V12 rule): matic scooter with every part, a rainy city street with ruko
shop-houses, an office tower + lobby, the ojol app rating screen, an open leather wallet with KTP/cards/cash/photo...
"""
from __future__ import annotations

import math
from typing import Optional

from src.lidi.core import INK, Pen, lerp
from src.lidi.toon import shade, tint

WHITE = (255, 255, 255)
OL = 5.0
RED = (214, 46, 40)
OJOL = (0, 170, 80)
OJOL_D = (0, 120, 60)
GOLD = (250, 196, 40)
ASPHALT = (74, 76, 84)


def _reg(P: Pen, oid: Optional[str], box) -> None:
    if oid:
        P.reg(oid, box)


# ============================================================================================== scooter
def matic(P: Pen, x: float, yb: float, s: float = 1.0, f: int = 1, t: float = 0.0, moving: float = 0.0, wet: float = 0.0,
          col=(214, 40, 44), oid: Optional[str] = "motor_matic") -> dict:
    """Indonesian matic scooter, side view, front wheel toward `f`. Returns rider anchors (driver/passenger hip, hands, feet)."""
    def X(dx):
        return x + f * dx * s

    def Y(dy):
        return yb - dy * s

    def pts(seq):
        return [(X(a), Y(b)) for a, b in seq]
    P.ellipse((x, yb + 4 * s), 250 * s, 18 * s, fill=(0, 0, 0), alpha=0.22)
    wr = 50 * s
    wheels = (-165, 170)
    for wx in wheels:                                                                     # tyres + mags
        c = (X(wx), Y(50))
        P.circle(c, wr, fill=(28, 28, 32), ink=INK, w=OL * s)
        P.circle(c, wr * 0.64, fill=(190, 194, 202), ink=INK, w=3 * s)
        a0 = t * 16 * moving * f
        for k in range(5):
            a = a0 + k * 2 * math.pi / 5
            P.line(c, (c[0] + wr * 0.6 * math.cos(a), c[1] + wr * 0.6 * math.sin(a)), (120, 124, 132), 6 * s)
        P.circle(c, wr * 0.2, fill=(90, 94, 102), ink=INK, w=2.5 * s)
        P.arc(c, wr * 0.85, 200, 250, (90, 90, 96), 3 * s)
    P.poly(pts([(-215, 95), (-200, 70), (-110, 75), (-120, 100)]), fill=(150, 154, 162), ink=INK, w=3 * s)   # exhaust
    P.ellipse((X(-212), Y(84)), 8 * s, 12 * s, fill=(40, 40, 44))
    P.poly(pts([(120, 60), (150, 200), (170, 205), (150, 60)]), fill=(60, 62, 70), ink=INK, w=3 * s)         # fork
    body = pts([(-230, 130), (-215, 175), (-120, 200), (-20, 190), (20, 130), (95, 128), (130, 230), (160, 290), (205, 300),
                (225, 250), (215, 160), (190, 120), (140, 92), (60, 88), (-60, 96), (-200, 108)])
    P.poly(body, fill=col, ink=INK, w=OL * s)
    P.poly(pts([(-200, 112), (-60, 100), (60, 92), (140, 96), (150, 112), (60, 108), (-60, 116), (-196, 126)]),
           fill=shade(col, 0.72))                                                                              # cel band
    P.poly(pts([(-20, 128), (95, 126), (95, 108), (-20, 110)]), fill=(52, 54, 60), ink=INK, w=3 * s)          # footboard
    P.poly(pts([(-215, 178), (-120, 204), (-20, 194), (-12, 214), (-130, 224), (-222, 198)]), fill=(36, 36, 42), ink=INK, w=OL * s)  # seat
    P.line((X(-200), Y(206)), (X(-40), Y(214)), (80, 80, 90), 3 * s)
    P.poly(pts([(-150, 176), (-60, 182), (-62, 168), (-152, 162)]), fill=WHITE, alpha=0.25)
    P.poly(pts([(140, 236), (160, 288), (200, 298), (196, 268)]), fill=tint(col, 0.35), alpha=0.8)              # shine
    P.poly(pts([(205, 230), (222, 236), (220, 205), (204, 200)]), fill=(255, 244, 170), ink=INK, w=3 * s)      # headlamp
    if moving > 0 or wet > 0:
        P.glow((X(250), Y(220)), 110 * s, (255, 240, 170), 0.18)
    P.ellipse((X(-226), Y(148)), 7 * s, 12 * s, fill=RED, ink=INK, w=2.5 * s)                                  # tail lamp
    P.line((X(160), Y(300)), (X(150), Y(345)), (60, 62, 70), 10 * s)                                             # steering column
    P.line((X(120), Y(350)), (X(185), Y(344)), INK, 13 * s)                                                     # handlebar
    P.line((X(118), Y(350)), (X(140), Y(348)), (40, 40, 44), 16 * s)                                            # grip
    for mx in (128, 178):                                                                                        # mirrors
        P.line((X(mx), Y(350)), (X(mx - 6), Y(400)), INK, 4 * s)
        P.ellipse((X(mx - 6), Y(410)), 14 * s, 10 * s, fill=(170, 200, 220), ink=INK, w=3 * s)
    P.rect(X(-170) - 36 * s, Y(128), X(-170) + 36 * s, Y(104), fill=WHITE, ink=INK, w=2.5 * s, r=3 * s)          # plate
    P.text(X(-170), Y(116), "AB 2102 KS", 11 * s, INK)
    if wet > 0:
        for k in range(6):
            dx = -180 + k * 70
            P.ellipse((X(dx), Y(186 - (k % 2) * 60) + (t * 120 + k * 33) % 30 * s), 3 * s, 6 * s, fill=(200, 226, 250), alpha=0.8 * wet)
    if moving > 0:
        for k in range(4):
            yy = Y(80 + k * 60)
            P.line((X(-270 - 30 * k), yy), (X(-380 - 50 * k), yy), WHITE, 6 * s, alpha=0.55 * moving)
    _reg(P, oid, (x - 260 * s, Y(420), x + 260 * s, yb))
    return dict(driver=(X(-40), Y(212)), passenger=(X(-172), Y(222)), bar=(X(140), Y(352)),
                foot_d=(X(40), Y(126)), foot_p=(X(-110), Y(110)))


# ============================================================================================== street & weather
def sky(P: Pen, mood: str = "day") -> None:
    cols = {"day": ((150, 206, 240), (226, 240, 250)), "grey": ((110, 118, 132), (168, 174, 184)),
            "storm": ((58, 64, 80), (104, 110, 124)), "night": ((22, 28, 54), (60, 66, 100)),
            "dawn": ((250, 170, 110), (252, 226, 170))}[mood]
    for i in range(14):
        P.rect(-600, -400 + i * 110, 1700, -290 + i * 110 + 2, fill=tuple(int(lerp(a, b, i / 13)) for a, b in zip(*cols)))


def clouds(P: Pen, t: float, dark: float = 0.0, y: float = 260) -> None:
    col = tuple(int(lerp(a, b, dark)) for a, b in zip((250, 250, 252), (80, 84, 96)))
    for k, (cx, cy, r) in enumerate(((120, y, 90), (420, y - 40, 120), (760, y + 10, 100), (1000, y - 30, 80))):
        cx += (t * 8 + k * 50) % 60 - 30
        for dx, dy, rr in ((-1, 0.2, 0.8), (0, 0, 1.0), (1, 0.25, 0.75), (0.5, -0.4, 0.7)):
            P.circle((cx + dx * r * 0.9, cy + dy * r), r * rr, fill=col)
        P.circle((cx, cy + r * 0.3), r * 0.9, fill=shade(col, 0.92))


def ruko(P: Pen, x0: float, w: float, yb: float, k: int, night: bool = False, shutter: float = 0.0) -> None:
    """Two-storey ruko shop-house with signboard, awning, shop goods behind the counter."""
    wall = [(236, 214, 170), (206, 222, 214), (238, 200, 190), (214, 210, 236)][k % 4]
    awn = [(214, 46, 40), (40, 110, 200), (0, 150, 80), (240, 150, 30)][k % 4]
    sign = ["WARUNG BU TIN", "FOTOKOPI", "APOTEK", "BENGKEL"][k % 4]
    P.rect(x0, yb - 720, x0 + w, yb, fill=wall, ink=INK, w=OL)
    P.rect(x0 - 10, yb - 740, x0 + w + 10, yb - 712, fill=shade(wall, 0.8), ink=INK, w=4)
    for j in range(2):                                                             # upper windows
        wx = x0 + 40 + j * (w - 80) / 2
        P.rect(wx, yb - 660, wx + (w - 120) / 2, yb - 520, fill=(255, 220, 120) if night else (170, 200, 220), ink=INK, w=4)
        P.line((wx + (w - 120) / 4, yb - 660), (wx + (w - 120) / 4, yb - 520), INK, 3)
    P.rect(x0 + 20, yb - 490, x0 + w - 20, yb - 420, fill=WHITE, ink=INK, w=4, r=6)   # signboard
    P.text(x0 + w / 2, yb - 455, sign, 30, awn)
    P.rect(x0 + 10, yb - 390, x0 + w - 10, yb, fill=(60, 50, 46))                       # shop opening
    for j in range(3):                                                             # shelves with goods
        yy = yb - 330 + j * 90
        P.rect(x0 + 20, yy + 50, x0 + w - 20, yy + 58, fill=(150, 104, 66))
        for g in range(int((w - 60) / 38)):
            gc = [(240, 200, 60), (220, 60, 40), (90, 170, 220), (250, 250, 250), (120, 200, 90)][(g + j + k) % 5]
            P.rect(x0 + 30 + g * 38, yy + 10, x0 + 58 + g * 38, yy + 50, fill=gc, ink=INK, w=2, r=3)
    if shutter > 0:                                                                # rolling shutter (closed shops at night)
        P.rect(x0 + 10, yb - 390, x0 + w - 10, yb - 390 + 390 * shutter, fill=(170, 174, 182), ink=INK, w=3)
        for j in range(int(390 * shutter / 22)):
            P.line((x0 + 10, yb - 390 + j * 22), (x0 + w - 10, yb - 390 + j * 22), (130, 134, 142), 3)
    for st in range(int(w / 60) + 1):                                              # striped awning
        sx = x0 - 10 + st * 60
        P.poly([(sx, yb - 400), (sx + 60, yb - 400), (sx + 70, yb - 330), (sx + 10, yb - 330)], fill=awn if st % 2 == 0 else WHITE, ink=INK, w=3)
    P.reg(f"ruko_{k}", (x0, yb - 740, x0 + w, yb))


def street(P: Pen, t: float, mood: str = "day", rain: float = 0.0, horizon: float = 1180, scroll: float = 0.0, lamps: bool = True) -> None:
    """City street: sky, ruko row, sidewalk with kerb, asphalt with lane dashes, street lamps, wet reflections."""
    night = mood == "night"
    sky(P, mood)
    clouds(P, t, dark=0.85 if mood in ("storm", "night") else (0.5 if mood == "grey" else 0.0))
    off = -((scroll % 1) * 340)
    for k in range(6):
        ruko(P, -400 + off + k * 340, 330, horizon, k + int(scroll), night=night, shutter=0.0)
    P.rect(-600, horizon, 1700, horizon + 70, fill=(176, 172, 164), ink=INK, w=4)                    # sidewalk
    for k in range(12):
        P.line((-400 + off + k * 160, horizon), (-430 + off + k * 160, horizon + 70), (150, 146, 140), 3)
    P.rect(-600, horizon + 70, 1700, horizon + 92, fill=(220, 214, 200), ink=INK, w=4)              # kerb
    for k in range(14):
        P.rect(-500 + off + k * 160, horizon + 70, -420 + off + k * 160, horizon + 92, fill=(40, 40, 44))
    P.rect(-600, horizon + 92, 1700, 2200, fill=ASPHALT)
    ly = horizon + 380
    for k in range(10):                                                                             # lane dashes
        P.rect(-500 + off * 1.4 + k * 260, ly, -360 + off * 1.4 + k * 260, ly + 18, fill=(236, 236, 230))
    if lamps:
        for k in range(3):
            lx = -100 + off + k * 680
            P.rect(lx - 7, horizon - 640, lx + 7, horizon + 40, fill=(90, 94, 104), ink=INK, w=3)
            P.line((lx, horizon - 640), (lx + 90, horizon - 660), (90, 94, 104), 10)
            P.ellipse((lx + 100, horizon - 650), 34, 14, fill=(255, 240, 180) if (night or mood == "storm") else (220, 220, 220), ink=INK, w=3)
            if night or mood == "storm":
                P.poly([(lx + 80, horizon - 640), (lx + 120, horizon - 640), (lx + 240, horizon + 60), (lx - 40, horizon + 60)],
                       fill=(255, 236, 170), alpha=0.10)
        P.reg("lampu_jalan", (0, horizon - 700, 1080, horizon))
    if rain > 0:                                                                                     # wet road sheen + puddles
        for k in range(6):
            px = (k * 233 + off * 1.4) % 1300 - 100
            P.ellipse((px, horizon + 200 + (k % 3) * 160), 120, 22, fill=(130, 140, 160), alpha=0.5 * rain)
            ph = (t * 1.5 + k * 0.37) % 1
            P.ellipse((px, horizon + 200 + (k % 3) * 160), 30 + 80 * ph, 6 + 14 * ph, ink=(200, 210, 230), w=2, alpha=rain * (1 - ph))
        P.reg("genangan_air", (0, horizon + 150, 1080, horizon + 600))
    P.reg("jalan_raya", (0, horizon, 1080, 1920))
    P.flush_texts()


def rain_fx(P: Pen, t: float, k: float = 1.0, wind: float = 0.25, n: int = 140) -> None:
    """Foreground rain streaks (call after the characters)."""
    if k <= 0:
        return
    for i in range(int(n * k)):
        x0 = (i * 97.31) % 1400 - 160
        sp = 2200 + (i % 7) * 160
        y0 = ((t * sp + i * 211) % 2300) - 300
        L = 46 + (i % 5) * 12
        P.line((x0, y0), (x0 - wind * L, y0 + L), (210, 224, 244), 2.4 + (i % 3) * 0.8, alpha=0.55 * k)
    P.rect(-600, -400, 1700, 2200, fill=(60, 70, 96), alpha=0.12 * k)


def lightning(P: Pen, t0: float, t: float) -> None:
    """Sky flash + bolt shortly after t0."""
    d = t - t0
    if 0 <= d < 0.5:
        a = (1 - d / 0.5) * (1 if int(d * 20) % 2 == 0 else 0.4)
        P.rect(-600, -400, 1700, 2200, fill=(240, 244, 255), alpha=0.45 * a)
        pts = [(760, -20), (700, 160), (760, 170), (660, 380), (720, 390), (620, 600)]
        P.stroke(pts, (255, 255, 220), 10)
        P.stroke(pts, WHITE, 4)


def awning_shelter(P: Pen, x0: float, x1: float, y: float, yb: float) -> None:
    """Warung front with a deep tarp canopy to shelter under (the 'neduh' spot)."""
    P.rect(x0, y - 60, x1, yb, fill=(120, 84, 56))
    P.rect(x0 + 30, y + 80, x1 - 30, yb - 200, fill=(70, 56, 48), ink=INK, w=4)
    for g in range(int((x1 - x0 - 80) / 46)):                                       # hanging sachets
        gx = x0 + 50 + g * 46
        P.line((gx, y + 80), (gx, y + 120), INK, 2)
        P.rect(gx - 16, y + 120, gx + 16, y + 200, fill=[(240, 90, 60), (250, 200, 60), (60, 150, 220)][g % 3], ink=INK, w=2)
    P.rect(x0 + 30, yb - 200, x1 - 30, yb - 120, fill=(200, 150, 90), ink=INK, w=4)     # counter
    for st in range(int((x1 - x0) / 70) + 1):
        sx = x0 - 30 + st * 70
        P.poly([(sx, y - 80), (sx + 70, y - 80), (sx + 90, y + 40), (sx + 20, y + 40)], fill=(40, 110, 200) if st % 2 == 0 else (236, 236, 236), ink=INK, w=3)
    for k in range(int((x1 - x0) / 50)):                                            # drips from the canopy edge
        dx = x0 + 20 + k * 50
        P.line((dx, y + 40), (dx - 4, y + 40 + 40 + (k % 3) * 30), (200, 220, 245), 3, alpha=0.8)
    P.reg("warung_tenda", (x0, y - 80, x1, yb))
    P.flush_texts()


def office_tower(P: Pen, t: float, mood: str = "storm", door_y: float = 1500) -> None:
    """Glass office tower entrance with canopy, revolving glass doors, planters and a satpam post."""
    sky(P, mood)
    clouds(P, t, dark=0.85)
    P.rect(80, -400, 1000, door_y, fill=(120, 150, 180), ink=INK, w=OL)
    for i in range(6):
        for j in range(14):
            gx, gy = 110 + i * 148, -380 + j * 130
            lit = (i * 7 + j * 3) % 5 == 0
            P.rect(gx, gy, gx + 130, gy + 112, fill=(250, 226, 150) if lit else (150, 184, 214), ink=(70, 90, 120), w=3)
            P.line((gx + 14, gy + 96), (gx + 50, gy + 14), WHITE, 3, alpha=0.4)
    P.rect(220, door_y - 360, 860, door_y - 310, fill=(60, 66, 80), ink=INK, w=OL)                   # canopy
    P.text(540, door_y - 335, "MENARA SEJAHTERA", 34, GOLD)
    P.rect(300, door_y - 310, 780, door_y, fill=(190, 216, 236), ink=INK, w=OL)                      # glass doors
    for dx in (420, 540, 660):
        P.line((dx, door_y - 310), (dx, door_y), (110, 130, 150), 5)
    P.line((330, door_y - 200), (380, door_y - 280), WHITE, 5, alpha=0.5)
    for px in (190, 890):                                                           # planters
        P.rect(px - 60, door_y - 90, px + 60, door_y, fill=(120, 120, 128), ink=INK, w=4)
        for a in range(-60, 61, 30):
            r = math.radians(a - 90)
            P.ellipse((px + 50 * math.cos(r), door_y - 120 + 40 * math.sin(r)), 40, 14, rot=a, fill=(70, 150, 70), ink=INK, w=3)
    P.rect(-600, door_y, 1700, door_y + 60, fill=(190, 186, 178), ink=INK, w=4)                     # steps
    P.rect(-600, door_y + 60, 1700, 2200, fill=ASPHALT)
    P.reg("gedung_kantor", (80, 0, 1000, door_y))
    P.reg("pintu_kaca", (300, door_y - 310, 780, door_y))
    P.flush_texts()


def lobby(P: Pen, t: float, rain_out: bool = True, clock: tuple = (19, 0)) -> None:
    """Office lobby: marble floor, reception desk, elevator, waiting bench, glass front with rain outside, wall clock."""
    P.rect(-600, -400, 1700, 1380, fill=(226, 222, 214))
    for k in range(8):
        P.rect(-600 + k * 300, -400, -590 + k * 300, 1380, fill=(206, 202, 194))
    P.rect(-600, 1380, 1700, 2200, fill=(236, 232, 226))                                             # marble floor
    for k in range(10):
        P.line((540 + (k - 5) * 260, 1380), (540 + (k - 5) * 700, 2200), (210, 206, 200), 3)
    for k in range(5):
        P.line((-600, 1380 + k * k * 30 + k * 40), (1700, 1380 + k * k * 30 + k * 40), (210, 206, 200), 3)
    P.rect(60, 420, 440, 1380, fill=(150, 160, 172), ink=INK, w=OL)                                  # elevator
    P.rect(90, 470, 250, 1380, fill=(196, 204, 214), ink=INK, w=4)
    P.rect(250, 470, 410, 1380, fill=(196, 204, 214), ink=INK, w=4)
    P.rect(200, 360, 300, 410, fill=(30, 30, 36), ink=INK, w=3, r=6)
    P.text(250, 385, "▲ 12", 26, (255, 120, 60))
    P.circle((470, 900), 16, fill=(240, 240, 240), ink=INK, w=3)
    P.reg("lift", (60, 360, 440, 1380))
    P.rect(620, 420, 1040, 1000, fill=(170, 196, 220), ink=INK, w=OL)                               # glass front
    if rain_out:
        for i in range(40):
            xx = 630 + (i * 53) % 400
            yy = 430 + ((t * 900 + i * 97) % 560)
            P.line((xx, yy), (xx - 8, yy + 30), WHITE, 2, alpha=0.6)
    P.line((830, 420), (830, 1000), INK, 4)
    P.reg("kaca_depan_hujan", (620, 420, 1040, 1000))
    from src.lidi.sets_v15 import clock_face
    clock_face(P, 830, 250, 70, clock[0] % 12, clock[1], t=t, oid="jam_lobi")
    P.rect(600, 1160, 1060, 1260, fill=(150, 104, 66), ink=INK, w=OL)                                # bench
    for lx in (640, 1020):
        P.rect(lx - 10, 1260, lx + 10, 1380, fill=(80, 80, 86), ink=INK, w=3)
    P.reg("bangku_lobi", (600, 1160, 1060, 1380))
    P.flush_texts()


def satpam_hat(P: Pen, j: dict, s: float, f: int = 1) -> None:
    hc = j["head"]
    R = 60 * s
    P.poly([(hc[0] - R * 0.95, hc[1] - R * 0.55), (hc[0] + R * 0.95, hc[1] - R * 0.55), (hc[0] + R * 0.8, hc[1] - R * 1.15),
            (hc[0] - R * 0.8, hc[1] - R * 1.15)], fill=(30, 40, 80), ink=INK, w=OL * s * 0.8)
    P.poly([(hc[0] + f * R * 0.1, hc[1] - R * 0.55), (hc[0] + f * R * 1.3, hc[1] - R * 0.45), (hc[0] + f * R * 0.9, hc[1] - R * 0.7)],
           fill=(20, 24, 40), ink=INK, w=3 * s)
    P.circle((hc[0], hc[1] - R * 0.85), 10 * s, fill=GOLD, ink=INK, w=2 * s)


def helmet(P: Pen, j: dict, s: float, f: int = 1, visor_fog: float = 0.0, col=OJOL, oid: Optional[str] = "helm_ojol") -> None:
    """Open-face ojol helmet sitting on the crown (face stays visible); visor flipped up, fogging when wet."""
    hx, hy = j["head"]
    R = 66 * s
    cy = hy - R * 0.18                                         # shell centre a bit above the head centre
    brow = hy - R * 0.42                                       # rim sits on the brow line, eyes stay clear
    shell = [(hx + R * 1.04 * math.cos(math.radians(a)), cy + R * 1.0 * math.sin(math.radians(a))) for a in range(180, 361, 8)]
    shell = [(x, min(y, brow)) for x, y in shell]
    shell += [(hx + R * 1.04, brow), (hx - R * 1.04, brow)]
    P.poly(shell, fill=col, ink=INK, w=OL * s)
    P.poly([(hx - R * 1.06, brow - 4 * s), (hx + R * 1.06, brow - 4 * s), (hx + R * 1.02, brow + 12 * s), (hx - R * 1.02, brow + 12 * s)],
           fill=shade(col, 0.7), ink=INK, w=3 * s)                                        # rim
    for side in (-1, 1):                                                                   # ear flaps + chin strap
        ex = hx + side * R * 0.98
        P.poly([(ex - 8 * s, brow + 8 * s), (ex + 8 * s, brow + 8 * s), (ex + 7 * s, hy + R * 0.05), (ex - 7 * s, hy + R * 0.05)],
               fill=shade(col, 0.8), ink=INK, w=2.5 * s)
    P.stroke([(hx - R * 0.95, hy + R * 0.25), (hx - R * 0.3, hy + R * 0.95), (hx + R * 0.3, hy + R * 0.95), (hx + R * 0.95, hy + R * 0.25)],
             (40, 40, 44), 3 * s)
    P.arc((hx - f * 22 * s, cy - 30 * s), 30 * s, 205, 285, WHITE, 6 * s)                  # shine
    P.rect(hx - 10 * s, cy - R * 0.98, hx + 10 * s, cy - R * 0.62, fill=WHITE, r=4 * s)    # centre stripe
    fog = tuple(int(lerp(a, b, visor_fog)) for a, b in zip((70, 80, 96), (220, 226, 232)))
    if visor_fog > 0.3:                                                                    # visor down & fogged (eyes hidden by fog only)
        P.poly([(hx - R * 0.9, brow + 6 * s), (hx + R * 0.9, brow + 6 * s), (hx + R * 0.86, hy + R * 0.22), (hx - R * 0.86, hy + R * 0.22)],
               fill=fog, ink=INK, w=3 * s, alpha=0.35 + 0.45 * visor_fog)
    else:                                                                                  # visor flipped up on the shell
        P.poly([(hx - R * 0.8, brow - 2 * s), (hx + R * 0.8, brow - 2 * s), (hx + R * 0.7, brow - 30 * s), (hx - R * 0.7, brow - 30 * s)],
               fill=fog, ink=INK, w=3 * s, alpha=0.85)
    _reg(P, oid, (hx - R * 1.06, cy - R, hx + R * 1.06, hy + R))


def tie(P: Pen, j: dict, s: float, col=(150, 30, 40)) -> None:
    """Necktie hanging from the collar (neck joint) toward the hip."""
    nx, ny = j["neck"]
    hx, hy = j["hip"]
    dx, dy = hx - nx, hy - ny
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    px, py = -uy, ux

    def Q(a, b):
        return (nx + ux * a * s + px * b * s, ny + uy * a * s + py * b * s)
    P.poly([Q(4, -8), Q(4, 8), Q(16, 6), Q(16, -6)], fill=shade(col, 0.8), ink=INK, w=2.5 * s)
    P.poly([Q(16, -6), Q(16, 6), Q(80, 11), Q(94, 0), Q(80, -11)], fill=col, ink=INK, w=2.5 * s)
    P.line(Q(40, -6), Q(50, 6), tint(col, 0.3), 2 * s)


def drips(P: Pen, j: dict, s: float, t: float, k: float = 1.0) -> None:
    """Water dripping off a soaked character."""
    if k <= 0:
        return
    hx, hy = j["head"]
    for i in range(5):
        ph = (t * 1.6 + i * 0.23) % 1
        x0 = hx + (i - 2) * 26 * s
        P.ellipse((x0, hy + 50 * s + ph * 200 * s), 4 * s, 8 * s, fill=(170, 210, 250), ink=INK, w=1.5 * s, alpha=k * (1 - ph))
    for side in (-1, 1):
        P.ellipse((hx + side * 58 * s, hy - 10 * s), 6 * s, 10 * s, fill=(170, 210, 250), ink=INK, w=1.5 * s, alpha=0.9 * k)


# ============================================================================================== phone app
def phone_app(P: Pen, x: float, y: float, s: float, mode: str, t: float = 0.0, stars: float = 5.0, comment: str = "",
              k: float = 1.0, rot: float = 0.0, oid: str = "aplikasi_ojol") -> None:
    """Big smartphone with the ojol driver app: mode = rating | order | map | home."""
    c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def R(px, py):
        return (x + (px * c - py * sn) * s, y + (px * sn + py * c) * s)

    def Rect(x0, y0, x1, y1):
        return [R(x0, y0), R(x1, y0), R(x1, y1), R(x0, y1)]
    P.poly(Rect(-170, -340, 182, 352), fill=(0, 0, 0), alpha=0.25)
    P.poly(Rect(-180, -350, 180, 350), fill=(26, 28, 34), ink=INK, w=OL * s)
    P.poly(Rect(-160, -320, 160, 330), fill=(246, 248, 246))
    P.poly(Rect(-40, -338, 40, -326), fill=(60, 62, 70))
    P.poly(Rect(-160, -320, 160, -230), fill=OJOL)
    P.text(*R(-20, -285), "OJEK KITA", 34 * s, WHITE)
    P.circle(R(110, -280), 26 * s, fill=WHITE, ink=OJOL_D, w=3 * s)
    P.text(*R(110, -280), "B", 28 * s, OJOL)
    if mode == "rating":
        P.text(*R(0, -170), "Penilaian Penumpang", 26 * s, (60, 64, 74))
        for i in range(5):
            cx, cy = R(-120 + i * 60, -90)
            fill = GOLD if i < int(stars + 1e-6) else ((GOLD if stars - i > 0 else (210, 212, 216)))
            pts = []
            for a in range(10):
                rr = (30 if a % 2 == 0 else 13) * s
                ang = math.radians(-90 + a * 36 + rot)
                pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
            P.poly(pts, fill=fill if i < stars else (210, 212, 216), ink=INK, w=3 * s)
        P.text(*R(0, -20), f"{stars:.1f}", 64 * s, RED if stars < 2 else OJOL_D)
        if comment:
            P.poly(Rect(-140, 40, 140, 200), fill=(236, 238, 242), ink=(190, 194, 200), w=3 * s)
            words = comment.split()
            lines, cur = [], ""
            for w in words:
                if len(cur) + len(w) > 16:
                    lines.append(cur)
                    cur = w
                else:
                    cur = (cur + " " + w).strip()
            lines.append(cur)
            for li, ln in enumerate(lines[:4]):
                P.text(*R(0, 80 + li * 36), ln, 28 * s, (40, 44, 54))
        P.poly(Rect(-140, 240, 140, 300), fill=(220, 224, 230))
        P.text(*R(0, 270), "Lihat detail", 24 * s, (90, 94, 104))
    elif mode == "order":
        P.text(*R(0, -180), "ORDER MASUK!", 38 * s, OJOL_D)
        P.circle(R(-90, -80), 40 * s, fill=(210, 214, 222), ink=INK, w=3 * s)
        P.circle(R(-90, -94), 16 * s, fill=(110, 116, 128))
        P.ellipse(R(-90, -62), 26 * s, 14 * s, fill=(110, 116, 128))
        P.text(*R(40, -100), "Pak Hendra", 30 * s, (30, 32, 40))
        P.text(*R(40, -62), "15 km", 26 * s, (110, 114, 124))
        P.circle(R(-120, 20), 10 * s, fill=OJOL)
        P.line(R(-120, 30), R(-120, 90), (180, 184, 190), 4 * s)
        P.circle(R(-120, 100), 10 * s, fill=RED)
        P.text(*R(20, 20), "Jl. Melati", 24 * s, (60, 64, 74))
        P.text(*R(20, 100), "Menara Sejahtera", 24 * s, (60, 64, 74))
        P.poly(Rect(-140, 200, 140, 280), fill=OJOL)
        P.text(*R(0, 240), "TERIMA", 34 * s, WHITE)
    elif mode == "map":
        P.poly(Rect(-160, -230, 160, 330), fill=(232, 236, 226))
        for k2 in range(6):
            P.line(R(-160, -200 + k2 * 100), R(160, -160 + k2 * 90), WHITE, 16 * s)
        for k2 in range(3):
            P.line(R(-100 + k2 * 110, -230), R(-60 + k2 * 100, 330), WHITE, 16 * s)
        P.rect(*R(60, -150), *R(140, -60), fill=(170, 214, 150))
        route = [R(-90, 280), R(-80, 120), R(30, 100), R(50, -40), R(110, -180)]
        P.stroke(route, (40, 130, 240), 12 * s)
        P.circle(route[0], 16 * s, fill=OJOL, ink=INK, w=3 * s)
        prog = (t * 0.15) % 1
        i = min(3, int(prog * 4))
        u = prog * 4 - i
        P.circle((lerp(route[i][0], route[i + 1][0], u), lerp(route[i][1], route[i + 1][1], u)), 14 * s, fill=WHITE, ink=OJOL_D, w=4 * s)
        P.poly([R(98, -190), R(122, -190), R(110, -160)], fill=RED)
        P.circle(R(110, -200), 18 * s, fill=RED, ink=INK, w=3 * s)
        P.poly(Rect(-150, 250, 150, 320), fill=WHITE, ink=(200, 204, 210), w=2 * s)
        P.text(*R(0, 285), "Rute tercepat · 40 mnt", 22 * s, (40, 44, 54))
    else:                                                                            # home: driver rating badge
        P.text(*R(0, -170), "Rating kamu", 30 * s, (60, 64, 74))
        P.text(*R(0, -80), f"{stars:.1f}", 96 * s, OJOL_D)
        for i in range(5):
            cx, cy = R(-100 + i * 50, 10)
            pts = [(cx + (24 if a % 2 == 0 else 10) * s * math.cos(math.radians(-90 + a * 36)),
                    cy + (24 if a % 2 == 0 else 10) * s * math.sin(math.radians(-90 + a * 36))) for a in range(10)]
            P.poly(pts, fill=GOLD, ink=INK, w=2.5 * s)
        P.poly(Rect(-140, 80, 140, 160), fill=(232, 246, 236), ink=OJOL, w=3 * s)
        P.text(*R(0, 120), "Online · siap narik", 24 * s, OJOL_D)
    P.poly(Rect(-180, -350, 180, 350), ink=INK, w=OL * s)
    P.poly([R(-150, -300), R(-100, -300), R(-150, -200)], fill=WHITE, alpha=0.2)
    _reg(P, oid, (x - 180 * s, y - 350 * s, x + 180 * s, y + 350 * s))


def star_burst(P: Pen, x: float, y: float, r: float, col=GOLD, rot: float = 0.0) -> None:
    pts = [(x + (r if a % 2 == 0 else r * 0.45) * math.cos(math.radians(-90 + a * 36 + rot)),
            y + (r if a % 2 == 0 else r * 0.45) * math.sin(math.radians(-90 + a * 36 + rot))) for a in range(10)]
    P.poly(pts, fill=col, ink=INK, w=max(3, r * 0.08))


# ============================================================================================== wallet & co.
def dompet(P: Pen, x: float, y: float, s: float = 1.0, open_k: float = 0.0, rot: float = 0.0, oid: str = "dompet_kulit") -> None:
    """Thick brown leather bifold wallet; open_k 0 closed .. 1 fully open (KTP, cards, cash, photo visible)."""
    leather = (124, 74, 40)
    if open_k < 0.5:
        P.rect(x - 130 * s, y - 85 * s, x + 130 * s, y + 85 * s, fill=leather, ink=INK, w=OL * s, r=18 * s)
        P.rect(x - 116 * s, y - 72 * s, x + 116 * s, y + 72 * s, ink=shade(leather, 0.7), w=3 * s, r=14 * s)
        for k in range(12):
            P.circle((x - 104 * s + k * 19 * s, y + 72 * s), 2.2 * s, fill=(230, 200, 150))
        P.rect(x - 120 * s, y - 100 * s, x - 40 * s, y - 84 * s, fill=(90, 160, 110), ink=INK, w=2 * s, r=3 * s)   # note peeking
        P.rect(x - 30 * s, y - 96 * s, x + 50 * s, y - 84 * s, fill=(240, 120, 150), ink=INK, w=2 * s, r=3 * s)
        P.arc((x - 60 * s, y - 30 * s), 40 * s, 200, 260, tint(leather, 0.3), 4 * s)
        _reg(P, oid, (x - 130 * s, y - 100 * s, x + 130 * s, y + 85 * s))
        return
    k = (open_k - 0.5) * 2
    w = 130 * s
    for side in (-1, 1):
        cx = x + side * w * (0.2 + 0.8 * k)
        P.rect(cx - w, y - 90 * s, cx + w, y + 90 * s, fill=leather, ink=INK, w=OL * s, r=16 * s)
        P.rect(cx - w + 14 * s, y - 76 * s, cx + w - 14 * s, y + 76 * s, fill=shade(leather, 0.85), ink=INK, w=3 * s, r=10 * s)
    lx, rx = x - w * (0.2 + 0.8 * k), x + w * (0.2 + 0.8 * k)
    # left flap: KTP + cards in slots
    P.rect(lx - 104 * s, y - 64 * s, lx + 104 * s, y + 4 * s, fill=(130, 190, 236), ink=INK, w=3 * s, r=6 * s)
    P.text(lx - 40 * s, y - 50 * s, "KTP", 18 * s, (20, 60, 140))
    P.rect(lx + 40 * s, y - 50 * s, lx + 90 * s, y - 4 * s, fill=(236, 220, 200), ink=INK, w=2 * s)
    P.circle((lx + 65 * s, y - 36 * s), 9 * s, fill=(90, 70, 60))
    for li in range(3):
        P.line((lx - 90 * s, y - 30 * s + li * 10 * s), (lx + 20 * s, y - 30 * s + li * 10 * s), (40, 80, 150), 2 * s)
    for ci, cc in enumerate(((230, 180, 40), (40, 70, 160), (200, 40, 50))):
        yy = y + 14 * s + ci * 18 * s
        P.rect(lx - 104 * s, yy, lx + 104 * s, yy + 40 * s, fill=cc, ink=INK, w=2.5 * s, r=6 * s)
    P.rect(lx - 104 * s, y + 46 * s, lx + 104 * s, y + 76 * s, fill=shade(leather, 0.8), ink=INK, w=3 * s)
    # right flap: cash fan + small photo
    for ni, nc in enumerate(((236, 110, 130), (236, 110, 130), (90, 150, 220), (236, 110, 130))):
        a = math.radians(-14 + ni * 9)
        cx2, cy2 = rx + 6 * s, y - 50 * s
        pts = [(cx2 + (px * math.cos(a) - py * math.sin(a)) * s, cy2 + (px * math.sin(a) + py * math.cos(a)) * s)
               for px, py in ((-100, -30), (100, -30), (100, 30), (-100, 30))]
        P.poly(pts, fill=nc, ink=INK, w=2.5 * s)
    P.text(rx + 50 * s, y - 64 * s, "100.000", 14 * s, (120, 30, 50))
    foto_anak(P, rx, y + 30 * s, 0.42 * s, oid=None)
    _reg(P, oid, (lx - w, y - 110 * s, rx + w, y + 90 * s))


def foto_anak(P: Pen, x: float, y: float, s: float = 1.0, oid: Optional[str] = "foto_anak_wisuda_tk") -> None:
    """Small printed photo: a little kid in a TK graduation gown + mortarboard, holding a rolled diploma."""
    P.rect(x - 120 * s, y - 150 * s, x + 120 * s, y + 150 * s, fill=WHITE, ink=INK, w=OL * s, r=6 * s)
    P.rect(x - 104 * s, y - 134 * s, x + 104 * s, y + 104 * s, fill=(170, 210, 240))
    P.rect(x - 104 * s, y + 30 * s, x + 104 * s, y + 104 * s, fill=(130, 190, 120))
    P.poly([(x - 60 * s, y + 104 * s), (x - 46 * s, y + 6 * s), (x + 46 * s, y + 6 * s), (x + 60 * s, y + 104 * s)], fill=(40, 60, 150), ink=INK, w=3 * s)
    P.poly([(x - 20 * s, y + 6 * s), (x, y + 30 * s), (x + 20 * s, y + 6 * s)], fill=GOLD, ink=INK, w=2 * s)
    P.circle((x, y - 34 * s), 40 * s, fill=(222, 170, 126), ink=INK, w=3 * s)
    for side in (-1, 1):
        P.circle((x + side * 14 * s, y - 38 * s), 5 * s, fill=INK)
    P.arc((x, y - 24 * s), 14 * s, 20, 160, INK, 3 * s)
    P.circle((x - 24 * s, y - 24 * s), 6 * s, fill=(250, 150, 150))
    P.circle((x + 24 * s, y - 24 * s), 6 * s, fill=(250, 150, 150))
    P.poly([(x - 56 * s, y - 72 * s), (x, y - 94 * s), (x + 56 * s, y - 72 * s), (x, y - 52 * s)], fill=(30, 30, 40), ink=INK, w=3 * s)
    P.line((x + 40 * s, y - 70 * s), (x + 52 * s, y - 36 * s), GOLD, 4 * s)
    P.rect(x + 34 * s, y + 40 * s, x + 90 * s, y + 58 * s, fill=(250, 246, 230), ink=INK, w=2.5 * s, r=8 * s)
    P.line((x + 60 * s, y + 40 * s), (x + 60 * s, y + 58 * s), RED, 3 * s)
    P.text(x, y + 126 * s, "Wisuda TK", 22 * s, (60, 64, 80))
    _reg(P, oid, (x - 120 * s, y - 150 * s, x + 120 * s, y + 150 * s))


def jas_hujan(P: Pen, x: float, y: float, s: float = 1.0, unfold: float = 0.0, oid: str = "jas_hujan") -> None:
    """Translucent blue rain poncho, folded (0) or held up unfolded (1)."""
    col = (70, 140, 230)
    if unfold < 0.5:
        P.rect(x - 70 * s, y - 40 * s, x + 70 * s, y + 40 * s, fill=col, ink=INK, w=OL * s, r=10 * s, alpha=0.9)
        for k in range(3):
            P.line((x - 60 * s, y - 20 * s + k * 20 * s), (x + 60 * s, y - 20 * s + k * 20 * s), shade(col, 0.75), 3 * s)
        P.rect(x - 70 * s, y - 52 * s, x + 70 * s, y - 36 * s, fill=(240, 240, 240), ink=INK, w=2 * s)
        _reg(P, oid, (x - 70 * s, y - 52 * s, x + 70 * s, y + 40 * s))
        return
    P.poly([(x - 40 * s, y - 60 * s), (x + 40 * s, y - 60 * s), (x + 150 * s, y + 240 * s), (x - 150 * s, y + 240 * s)],
           fill=col, ink=INK, w=OL * s, alpha=0.75)
    P.ellipse((x, y - 60 * s), 46 * s, 30 * s, fill=shade(col, 0.8), ink=INK, w=3 * s, alpha=0.85)
    for k in range(4):
        P.line((x - 30 * s + k * 20 * s, y - 30 * s), (x - 120 * s + k * 80 * s, y + 230 * s), tint(col, 0.4), 3 * s, alpha=0.7)
    _reg(P, oid, (x - 150 * s, y - 90 * s, x + 150 * s, y + 240 * s))


def kopi_cup(P: Pen, x: float, yb: float, s: float = 1.0, t: float = 0.0, oid: Optional[str] = "kopi") -> None:
    """Takeaway coffee cup with sleeve, lid and steam."""
    P.poly([(x - 40 * s, yb - 150 * s), (x + 40 * s, yb - 150 * s), (x + 30 * s, yb), (x - 30 * s, yb)], fill=WHITE, ink=INK, w=4 * s)
    P.poly([(x - 37 * s, yb - 110 * s), (x + 37 * s, yb - 110 * s), (x + 33 * s, yb - 50 * s), (x - 33 * s, yb - 50 * s)], fill=(150, 100, 60), ink=INK, w=3 * s)
    P.text(x, yb - 80 * s, "KOPI", 18 * s, WHITE)
    P.rect(x - 46 * s, yb - 166 * s, x + 46 * s, yb - 148 * s, fill=(60, 50, 46), ink=INK, w=3 * s, r=6 * s)
    for k in range(2):
        ph = (t * 0.8 + k * 0.5) % 1
        P.stroke([(x - 10 * s + k * 20 * s, yb - 176 * s - ph * 80 * s), (x + 4 * s + k * 20 * s, yb - 196 * s - ph * 80 * s),
                  (x - 6 * s + k * 20 * s, yb - 220 * s - ph * 80 * s)], (240, 240, 240), 5 * s, alpha=0.7 * (1 - ph))
    _reg(P, oid, (x - 46 * s, yb - 170 * s, x + 46 * s, yb))


def kuitansi_kos(P: Pen, x: float, y: float, s: float = 1.0, rot: float = -6, oid: str = "kuitansi_kos") -> None:
    a = math.radians(rot)

    def R(px, py):
        return (x + (px * math.cos(a) - py * math.sin(a)) * s, y + (px * math.sin(a) + py * math.cos(a)) * s)
    P.poly([R(-150, -100), R(150, -100), R(150, 100), R(-150, 100)], fill=(252, 250, 236), ink=INK, w=4 * s)
    P.text(*R(0, -62), "KUITANSI KOS", 28 * s, (40, 60, 150))
    P.text(*R(0, -10), "2 bulan", 34 * s, (30, 32, 40))
    P.text(*R(0, 44), "Rp 1.600.000", 30 * s, RED)
    _reg(P, oid, (x - 150 * s, y - 100 * s, x + 150 * s, y + 100 * s))


def gerbang_rumah(P: Pen, t: float, mood: str = "dawn") -> None:
    """Quiet morning housing street: house with fence + gate, mango tree, electric pole."""
    from src.lidi import sets as S
    sky(P, mood)
    clouds(P, t, dark=0.0, y=300)
    P.glow((900, 420), 300, (255, 210, 140), 0.35)
    P.circle((900, 420), 80, fill=(255, 220, 140))
    P.rect(-600, 1340, 1700, 2200, fill=ASPHALT)
    P.rect(-600, 1270, 1700, 1340, fill=(190, 186, 178), ink=INK, w=4)
    S.tiang_listrik(P, 960, 1280, 1000)
    S.mango_tree(P, 120, 1280, 1.1, t)
    S.house(P, 560, 1280, w=640, num="12", oid="rumah_pak_hendra")
    S.gate(P, 560, 1290, w=700, h=190, open_k=0.35)
    for k in range(8):
        P.rect(-200 + k * 260, 1640, -60 + k * 260, 1656, fill=(236, 236, 230))
    P.reg("jalan_perumahan", (0, 1280, 1080, 1920))
    P.flush_texts()
