"""
V14 "toon" cast for relatable Indonesian story Shorts (`src/lidi/toon.py`).

Why: the V13 stick figure (dot eyes, ink limbs) cannot carry comedy — the creator judged the shapes too weak. The toon
keeps the V13 pose system (same joint angles as `figure.POSES`) but draws a full cartoon person:
  * big head (chibi 1:2.6), skin tone, ears, hair style or hijab
  * expressive face: white eyes with pupils that LOOK somewhere, highlights, lids, thick brows, 13 mouth shapes,
    blush / sweat drop / tears / anger mark
  * clothes: T-shirt with short sleeves, trousers or long dress, shoes/sandals; one-sided cel shadow
`toon(P, x, y, CAST["bima"], pose, mood, look=(dx,dy))` returns the same joint dict as `stickman()`.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from typing import Dict, Optional, Tuple

from src.lidi.core import INK, Pen, lerp
from src.lidi.figure import POSES

Col = Tuple[int, int, int]
WHITE = (255, 255, 255)

L_TORSO, L_UP, L_LO, L_TH, L_SH, R_HEAD = 92, 50, 46, 56, 54, 60
OL = 5.5            # outline width at s=1


def shade(c: Col, k: float = 0.78) -> Col:
    return tuple(int(v * k) for v in c)


def tint(c: Col, k: float = 0.25) -> Col:
    return tuple(int(v + (255 - v) * k) for v in c)


@dataclass(frozen=True)
class Look:
    skin: Col = (214, 160, 118)
    hair: Col = (34, 28, 30)
    hair_style: str = "spiky"         # spiky | neat | curly | bald | hijab | bun
    shirt: Col = (245, 158, 11)
    shirt_print: str = ""             # "", "stripe", "logo"
    pants: Col = (52, 64, 92)
    dress: bool = False               # long dress / daster instead of trousers
    shoes: Col = (40, 40, 46)
    hijab: Col = (180, 70, 90)
    glasses: bool = False
    mustache: bool = False
    body_w: float = 1.0               # >1 = chubby
    extra: Dict[str, object] = field(default_factory=dict)


CAST: Dict[str, Look] = {
    # hero: anak kos / pekerja muda, orange tee = channel colour
    "bima": Look(skin=(210, 156, 112), hair=(30, 26, 28), hair_style="spiky", shirt=(245, 158, 11),
                 shirt_print="logo", pants=(48, 62, 96)),
    # roommate: chubby, glasses, green tee
    "dodi": Look(skin=(196, 138, 96), hair=(40, 30, 26), hair_style="curly", shirt=(52, 168, 110),
                 pants=(90, 84, 78), glasses=True, body_w=1.28),
    # mother: hijab + batik daster
    "ibu": Look(skin=(222, 172, 130), hair_style="hijab", hijab=(176, 64, 96), shirt=(70, 120, 170),
                shirt_print="stripe", dress=True, shoes=(150, 90, 60)),
    # father / neighbour / bapak kos: mustache, neat hair, polo
    "pak_kos": Look(skin=(188, 132, 92), hair=(60, 60, 64), hair_style="neat", shirt=(150, 60, 50),
                    pants=(40, 40, 46), mustache=True, body_w=1.12),
    # ojol driver: green jacket, helmet drawn by sets.ojol_gear
    "ojol": Look(skin=(180, 126, 88), hair=(30, 28, 30), hair_style="neat", shirt=(0, 160, 76), shirt_print="stripe",
                 pants=(40, 40, 46), mustache=True),
    # sister / friend: bun hair, purple tee
    "sari": Look(skin=(226, 176, 136), hair=(46, 30, 26), hair_style="bun", shirt=(150, 110, 210),
                 pants=(60, 60, 70)),
}


def _d(ang: float, f: int):
    r = math.radians(ang)
    return f * math.sin(r), math.cos(r)


def _capsule(P: Pen, pts, col: Col, w: float, ol: float) -> None:
    P.stroke(pts, INK, w + 2 * ol)
    P.stroke(pts, col, w)


def toon(P: Pen, x: float, y: float, look: Look = CAST["bima"], pose="stand", mood: str = "neutral", s: float = 1.0,
         facing: int = 1, anchor: str = "feet", oid: Optional[str] = None, look_at: Tuple[float, float] = (0.0, 0.0),
         blink_t: Optional[float] = None, talk: float = 0.0, held=None, behind=None) -> dict:
    """look_at: pupil direction (-1..1, -1..1). talk: 0..1 mouth opening for lip-flap while the character speaks."""
    p = POSES[pose] if isinstance(pose, str) else pose
    f = facing
    ol = OL * s
    bw = look.body_w
    if anchor == "feet":
        legs = []
        for h, k in ((p["lh"], p["lk"]), (p["rh"], p["rk"])):
            a1, a2 = _d(h, f), _d(h - k, f)
            legs.append(L_TH * a1[1] + L_SH * a2[1])
        hip = (x, y - max(legs) * s - 14 * s)
    else:
        hip = (x, y)
    td = _d(180 - p["lean"], f)
    neck = (hip[0] + td[0] * L_TORSO * s, hip[1] + td[1] * L_TORSO * s)
    hd = _d(180 - p["lean"] - p["head"] * 0.7, f)
    hc = (neck[0] + hd[0] * (R_HEAD - 4) * s, neck[1] + hd[1] * (R_HEAD - 4) * s)
    nx, ny = -td[1], td[0]

    def limb(root, a_up, bend, l1, l2, lean_k):
        d1 = _d(a_up + p["lean"] * lean_k, f)
        j = (root[0] + d1[0] * l1 * s, root[1] + d1[1] * l1 * s)
        d2 = _d(a_up + p["lean"] * lean_k + bend, f)
        e = (j[0] + d2[0] * l2 * s, j[1] + d2[1] * l2 * s)
        return j, e

    sh_c = (lerp(neck[0], hip[0], 0.12), lerp(neck[1], hip[1], 0.12))
    so = 30 * s * bw * f
    sh_b = (sh_c[0] - nx * so, sh_c[1] - ny * so)
    sh_f = (sh_c[0] + nx * so, sh_c[1] + ny * so)
    ho = 14 * s * bw * f
    hp_b = (hip[0] - nx * ho, hip[1] - ny * ho)
    hp_f = (hip[0] + nx * ho, hip[1] + ny * ho)
    l_el, l_ha = limb(sh_b, p["ls"], p["le"], L_UP, L_LO, 1)
    r_el, r_ha = limb(sh_f, p["rs"], p["re"], L_UP, L_LO, 1)
    l_kn, l_ft = limb(hp_b, p["lh"], -p["lk"], L_TH, L_SH, 0)
    r_kn, r_ft = limb(hp_f, p["rh"], -p["rk"], L_TH, L_SH, 0)

    limb_w = 21 * s
    leg_col = look.shirt if look.dress else look.pants

    def leg(hp, kn, ft, back: bool):
        c = shade(leg_col, 0.82) if back else leg_col
        _capsule(P, [hp, kn, ft], c, limb_w * (1.12 if look.dress else 1.0) * min(bw, 1.15), ol)
        # shoe: rounded toe towards facing
        P.ellipse((ft[0] + f * 9 * s, ft[1] + 4 * s), 19 * s, 10 * s, fill=shade(look.shoes, 0.85) if back else look.shoes,
                  ink=INK, w=ol)
        P.ellipse((ft[0] + f * 13 * s, ft[1] + 1 * s), 6 * s, 3 * s, fill=tint(look.shoes, 0.35))

    def arm(sh, el, ha, back: bool):
        sleeve = shade(look.shirt, 0.82) if back else look.shirt
        skin = shade(look.skin, 0.86) if back else look.skin
        if look.dress:   # long sleeves for daster/hijab
            _capsule(P, [sh, el, ha], sleeve, limb_w * 0.95, ol)
        else:
            mid = (lerp(sh[0], el[0], 0.62), lerp(sh[1], el[1], 0.62))
            _capsule(P, [mid, el, ha], skin, limb_w * 0.82, ol)
            _capsule(P, [sh, mid], sleeve, limb_w * 1.12, ol)
        # mitten hand + thumb
        P.circle(ha, 13 * s, fill=skin, ink=INK, w=ol)
        tx, ty = _d(p["rs" if not back else "ls"] + 60, f)
        P.circle((ha[0] + tx * 9 * s, ha[1] + ty * 9 * s - 4 * s), 6 * s, fill=skin, ink=INK, w=ol * 0.8)

    ear = 100 < p["ls"] < 175 and p["le"] > 40          # hand up at the ear: stays BEHIND the head
    raised_b = abs(p["ls"]) > 100 and not ear
    leg(hp_b, l_kn, l_ft, True)
    if not raised_b:
        arm(sh_b, l_el, l_ha, True)
        if behind is not None:
            behind(P, l_ha)
    leg(hp_f, r_kn, r_ft, False)

    # ---- torso (shirt) with one-sided cel shadow
    top_w, bot_w = 36 * s * bw, 32 * s * bw * (1.15 if look.dress else 1.0)
    top = (lerp(neck[0], hip[0], 0.02), lerp(neck[1], hip[1], 0.02))
    bot = (lerp(neck[0], hip[0], 1.12 if not look.dress else 1.45), lerp(neck[1], hip[1], 1.12 if not look.dress else 1.45))
    belly = (lerp(neck[0], hip[0], 0.6), lerp(neck[1], hip[1], 0.6))
    bulge = 1.0 + 0.18 * (bw - 1.0) / 0.3
    torso = [(top[0] + nx * top_w, top[1] + ny * top_w),
             (belly[0] + nx * top_w * bulge, belly[1] + ny * top_w * bulge),
             (bot[0] + nx * bot_w, bot[1] + ny * bot_w),
             (bot[0] - nx * bot_w, bot[1] - ny * bot_w),
             (belly[0] - nx * top_w * bulge, belly[1] - ny * top_w * bulge),
             (top[0] - nx * top_w, top[1] - ny * top_w)]
    P.poly(torso, fill=look.shirt, ink=INK, w=ol)
    back_half = [torso[3], torso[4], torso[5], ((torso[5][0] + torso[0][0]) / 2, (torso[5][1] + torso[0][1]) / 2),
                 ((torso[2][0] + torso[3][0]) / 2, (torso[2][1] + torso[3][1]) / 2)]
    P.poly(back_half, fill=shade(look.shirt, 0.86), alpha=0.85)
    if look.shirt_print == "stripe":
        for k in (0.3, 0.55, 0.8, 1.05, 1.3):
            if k > (1.4 if look.dress else 1.05):
                break
            a = (lerp(neck[0], hip[0], k), lerp(neck[1], hip[1], k))
            P.line((a[0] - nx * top_w * 0.95, a[1] - ny * top_w * 0.95), (a[0] + nx * top_w * 0.95, a[1] + ny * top_w * 0.95),
                   tint(look.shirt, 0.45), 5 * s)
    elif look.shirt_print == "logo":   # small white lightning badge on the chest (channel mark)
        c = (lerp(neck[0], hip[0], 0.38) + nx * 14 * s * f, lerp(neck[1], hip[1], 0.38) + ny * 14 * s * f)
        P.poly([(c[0] + 3 * s, c[1] - 14 * s), (c[0] - 8 * s, c[1] + 2 * s), (c[0] - 1 * s, c[1] + 2 * s),
                (c[0] - 4 * s, c[1] + 14 * s), (c[0] + 8 * s, c[1] - 3 * s), (c[0] + 1 * s, c[1] - 3 * s)],
               fill=WHITE, ink=INK, w=2.5 * s)
    P.poly(torso, ink=INK, w=ol)
    # collar
    P.arc((top[0], top[1] + 2 * s), 13 * s, 20, 160, INK, ol * 0.8)

    # ---- head
    if look.hair_style == "hijab":
        _hijab_back(P, hc, s, look, f)
    else:
        P.circle((hc[0] - f * R_HEAD * 0.86 * s, hc[1] + 6 * s), 13 * s, fill=look.skin, ink=INK, w=ol)   # ear (back side)
    P.circle(hc, R_HEAD * s, fill=look.skin, ink=INK, w=ol)
    P.ellipse((hc[0] - f * 26 * s, hc[1] + 8 * s), 30 * s, 46 * s, fill=shade(look.skin, 0.9), alpha=0.55)
    P.circle(hc, R_HEAD * s, ink=INK, w=ol)
    _hair(P, hc, s, look, f)
    _face(P, hc, s, mood, f, look, look_at, blink_t, talk)
    if look.hair_style == "hijab":
        _hijab_front(P, hc, s, look, f)

    if raised_b:
        arm(sh_b, l_el, l_ha, True)
    if held is not None:
        held(P, r_ha)
    arm(sh_f, r_el, r_ha, False)

    pts = [hc, neck, hip, l_ha, r_ha, l_ft, r_ft]
    x0 = min(q[0] for q in pts) - R_HEAD * s
    x1 = max(q[0] for q in pts) + R_HEAD * s
    y0 = min(q[1] for q in pts) - R_HEAD * s - 14 * s
    y1 = max(q[1] for q in pts) + 14 * s
    if oid:
        P.reg(oid, (x0, y0, x1, y1))
    return dict(head=hc, neck=neck, hip=hip, l_hand=l_ha, r_hand=r_ha, l_foot=l_ft, r_foot=r_ft, box=(x0, y0, x1, y1))


# ----------------------------------------------------------------------------------------------- hair / hijab
def _hair(P: Pen, c, s: float, look: Look, f: int) -> None:
    R = R_HEAD * s
    st = look.hair_style
    if st in ("bald", "hijab"):
        return
    pts = []
    if st == "spiky":
        n = 9
        for i in range(n + 1):
            a = math.radians(185 + 170 * i / n)
            r = R + (16 * s if i % 2 else 2 * s)
            pts.append((c[0] + r * math.cos(a) + f * 4 * s, c[1] + r * math.sin(a) + 4 * s))
        pts += [(c[0] + f * R * 0.88, c[1] - R * 0.42), (c[0] + f * R * 0.45, c[1] - R * 0.58),
                (c[0] + f * R * 0.1, c[1] - R * 0.48), (c[0] - f * R * 0.3, c[1] - R * 0.62), (c[0] - f * R * 0.98, c[1] + R * 0.1)]
    elif st == "neat":
        for i in range(13):
            a = math.radians(180 + 180 * i / 12)
            pts.append((c[0] + (R + 7 * s) * math.cos(a), c[1] + (R + 7 * s) * math.sin(a) + 2 * s))
        pts += [(c[0] + f * R * 0.9, c[1] - R * 0.4), (c[0] + f * R * 0.1, c[1] - R * 0.6), (c[0] - f * R, c[1] + R * 0.05)]
    elif st == "curly":
        for i in range(11):
            a = math.radians(180 + 180 * i / 10)
            P.circle((c[0] + (R + 2 * s) * math.cos(a), c[1] + (R + 2 * s) * math.sin(a) + 6 * s), 17 * s,
                     fill=look.hair, ink=INK, w=OL * s * 0.8)
        P.ellipse((c[0], c[1] - R * 0.72), R * 0.9, R * 0.34, fill=look.hair)
        return
    elif st == "bun":
        P.circle((c[0] - f * R * 0.55, c[1] - R * 0.95), 24 * s, fill=look.hair, ink=INK, w=OL * s)
        for i in range(13):
            a = math.radians(180 + 180 * i / 12)
            pts.append((c[0] + (R + 6 * s) * math.cos(a), c[1] + (R + 6 * s) * math.sin(a) + 2 * s))
        pts += [(c[0] + f * R * 0.95, c[1] - R * 0.1), (c[0] + f * R * 0.4, c[1] - R * 0.52),
                (c[0] - f * R * 0.3, c[1] - R * 0.45), (c[0] - f * R * 1.02, c[1] + R * 0.45)]
    P.poly(pts, fill=look.hair, ink=INK, w=OL * s)
    P.arc((c[0] - f * R * 0.2, c[1] - R * 0.55), R * 0.35, 200, 260, tint(look.hair, 0.35), 4 * s)


def _hijab_back(P: Pen, c, s: float, look: Look, f: int) -> None:
    R = R_HEAD * s
    pts = []
    for i in range(25):
        a = math.radians(160 + 220 * i / 24)
        pts.append((c[0] + (R + 14 * s) * math.cos(a), c[1] + (R + 14 * s) * math.sin(a)))
    pts += [(c[0] + R * 1.25, c[1] + R * 1.25), (c[0] - R * 1.25, c[1] + R * 1.25)]
    P.poly(pts, fill=look.hijab, ink=INK, w=OL * s)


def _hijab_front(P: Pen, c, s: float, look: Look, f: int) -> None:
    R = R_HEAD * s
    # frame around the face: band over the forehead + chin wrap
    band = []
    for i in range(15):
        a = math.radians(195 + 150 * i / 14)
        band.append((c[0] + (R + 12 * s) * math.cos(a), c[1] + (R + 12 * s) * math.sin(a)))
    for i in range(15):
        a = math.radians(345 - 150 * i / 14)
        band.append((c[0] + f * 6 * s + R * 0.86 * math.cos(a), c[1] - 6 * s + R * 0.8 * math.sin(a)))
    P.poly(band, fill=look.hijab, ink=INK, w=OL * s)
    chin = []
    for i in range(13):
        a = math.radians(20 + 140 * i / 12)
        chin.append((c[0] + (R + 13 * s) * math.cos(a), c[1] + (R + 10 * s) * math.sin(a)))
    for i in range(13):
        a = math.radians(160 - 140 * i / 12)
        chin.append((c[0] + f * 4 * s + R * 0.9 * math.cos(a), c[1] + R * 0.88 * math.sin(a)))
    P.poly(chin, fill=look.hijab, ink=INK, w=OL * s)
    P.arc((c[0] - f * R * 0.45, c[1] - R * 0.7), R * 0.3, 200, 280, tint(look.hijab, 0.4), 4 * s)


# ----------------------------------------------------------------------------------------------------- face
MOODS = ("neutral", "happy", "laugh", "shock", "sad", "cry", "angry", "tired", "sleep", "smirk", "worried",
         "embarrassed", "think", "talk")


def _face(P: Pen, c, s: float, mood: str, f: int, look: Look, look_at, blink_t, talk: float) -> None:
    R = R_HEAD * s
    cx, cy = c[0] + f * R * 0.2, c[1] + R * 0.08
    ex, ey = R * 0.31, cy - R * 0.12
    rx, ry = R * 0.19, R * 0.25
    closed = mood in ("sleep",) or (blink_t is not None and (blink_t % 3.3) < 0.1)
    lx, ly = look_at
    for side in (-1, 1):
        e = (cx + side * ex * (0.86 if side == -f else 1.0), ey)
        k = 0.86 if side == -f else 1.0            # far eye slightly narrower (3/4 view)
        if closed or mood == "laugh":
            if mood == "laugh":
                P.arc((e[0], e[1] + 4 * s), rx * 0.9, 200, 340, INK, 5 * s)
            else:
                P.arc((e[0], e[1] - 2 * s), rx * 0.9, 20, 160, INK, 5 * s)
        else:
            sy = ry * (1.12 if mood == "shock" else 1.0)
            erx = rx * k * (1.1 if mood == "shock" else 1.0)
            P.ellipse(e, erx, sy, fill=WHITE, ink=INK, w=OL * s * 0.75)
            pr = rx * (0.42 if mood == "shock" else 0.72)
            pc = (e[0] + (lx * 0.3 + f * 0.12) * rx * k, e[1] + ly * 0.25 * sy + (3 * s if mood in ("sad", "cry") else 1 * s))
            P.circle(pc, pr, fill=(28, 22, 20))
            P.circle((pc[0] - pr * 0.32, pc[1] - pr * 0.38), pr * 0.34, fill=WHITE)
            if mood in ("tired", "smirk", "angry"):
                lid_y = e[1] - sy * (0.05 if mood != "angry" else 0.45)
                lid = [(e[0] + (erx + 2 * s) * math.cos(math.radians(a)),
                        min(e[1] + (sy + 2 * s) * math.sin(math.radians(a)), lid_y)) for a in range(180, 361, 12)]
                P.poly(lid, fill=look.skin)
                P.line((e[0] - erx * 1.02, lid_y), (e[0] + erx * 1.02, lid_y), INK, 5 * s)
        # brows
        by = ey - ry - 9 * s
        bx0, bx1 = e[0] - rx * 1.05, e[0] + rx * 1.05
        inner = 1 if side == -1 else 0        # which end is closer to the nose
        if mood in ("angry",):
            ys = (by + 2 * s, by + 12 * s) if inner == 0 else (by + 12 * s, by + 2 * s)
            ys = ys if side == 1 else ys[::-1]
            P.line((bx0, by + (12 * s if side == 1 else 2 * s)), (bx1, by + (2 * s if side == 1 else 12 * s)), INK, 7 * s)
        elif mood in ("sad", "cry", "worried", "embarrassed"):
            P.line((bx0, by + (-2 * s if side == 1 else 8 * s)), (bx1, by + (8 * s if side == 1 else -2 * s)), INK, 6 * s)
        elif mood in ("shock",):
            P.arc((e[0], by - 2 * s), rx * 1.1, 205, 335, INK, 6 * s)
        elif mood in ("smirk",) and side == f:
            P.arc((e[0], by + 2 * s), rx * 1.1, 210, 330, INK, 6 * s)
        else:
            P.line((bx0, by + 2 * s), (bx1, by), INK, 6 * s)
    if look.glasses:
        for side in (-1, 1):
            e = (cx + side * ex * (0.86 if side == -f else 1.0), ey)
            P.circle(e, rx * 1.45, ink=INK, w=4.5 * s)
        P.line((cx - ex + rx * 1.4, ey), (cx + ex - rx * 1.4, ey), INK, 4 * s)
    # nose: small "u" stroke on the facing side
    P.arc((cx + f * R * 0.14, cy + R * 0.1), R * 0.075, 25, 155, shade(look.skin, 0.55), 4.5 * s)
    # mouth
    my = cy + R * 0.42
    mw = R * 0.26
    if look.mustache:
        P.ellipse((cx, my - R * 0.1), mw * 1.1, R * 0.07, fill=look.hair if look.hair_style != "hijab" else INK)
    open_k = talk if mood not in ("happy", "laugh", "shock", "sleep") else 0.0
    if open_k > 0.05:
        P.ellipse((cx, my + 2 * s), mw * (0.75 - 0.15 * open_k), mw * (0.18 + 0.5 * open_k), fill=(120, 30, 40),
                  ink=INK, w=OL * s * 0.8)
        if open_k > 0.4:
            P.ellipse((cx, my + 2 * s + mw * 0.3 * open_k), mw * 0.35, mw * 0.16 * open_k, fill=(230, 100, 110))
    elif mood == "happy":
        P.poly(_arc_pts(cx, my - mw * 0.35, mw, 10, 170), fill=(120, 30, 40), ink=INK, w=OL * s * 0.8)
        P.poly(_arc_pts(cx, my - mw * 0.35, mw * 0.98, 15, 165)[:8] + [(cx + mw * 0.7, my - mw * 0.3)], fill=WHITE)
    elif mood == "laugh":
        P.ellipse((cx, my + 2 * s), mw * 1.15, mw * 0.85, fill=(120, 30, 40), ink=INK, w=OL * s * 0.8)
        P.ellipse((cx, my + mw * 0.45), mw * 0.6, mw * 0.32, fill=(230, 100, 110))
        P.rect(cx - mw * 0.8, my - mw * 0.75, cx + mw * 0.8, my - mw * 0.45, fill=WHITE)
    elif mood == "shock":
        P.ellipse((cx, my + 4 * s), mw * 0.55, mw * 0.75, fill=(120, 30, 40), ink=INK, w=OL * s * 0.8)
    elif mood in ("sad", "cry"):
        P.arc((cx, my + mw * 0.7), mw * 0.85, 215, 325, INK, 5.5 * s)
    elif mood == "angry":
        P.rect(cx - mw * 0.85, my - mw * 0.25, cx + mw * 0.85, my + mw * 0.25, fill=WHITE, ink=INK, w=OL * s * 0.8, r=4 * s)
        P.line((cx - mw * 0.85, my), (cx + mw * 0.85, my), INK, 3 * s)
    elif mood == "smirk":
        P.stroke([(cx - mw * 0.7, my + 2 * s), (cx + f * mw * 0.2, my + 4 * s), (cx + f * mw * 0.9, my - 6 * s)], INK, 5.5 * s)
    elif mood == "embarrassed":
        P.stroke([(cx - mw * 0.7, my), (cx - mw * 0.25, my - 4 * s), (cx + mw * 0.2, my + 2 * s), (cx + mw * 0.7, my - 3 * s)],
                 INK, 5 * s)
    elif mood == "sleep":
        P.ellipse((cx, my), mw * 0.3, mw * 0.35, fill=(120, 30, 40), ink=INK, w=OL * s * 0.7)
    elif mood == "think":
        P.stroke([(cx - mw * 0.5, my + 2 * s), (cx + f * mw * 0.6, my - 3 * s)], INK, 5 * s)
    else:
        P.arc((cx, my - mw * 0.6), mw * 0.8, 55, 125, INK, 5.5 * s)
    # extras
    if mood in ("embarrassed", "happy", "laugh"):
        for side in (-1, 1):
            P.ellipse((cx + side * ex * 1.25, cy + R * 0.25), R * 0.15, R * 0.08, fill=(240, 120, 120), alpha=0.55)
    if mood in ("worried", "embarrassed", "shock"):
        d = (c[0] + f * R * 0.95, c[1] - R * 0.55)
        P.poly([(d[0], d[1] - 16 * s), (d[0] + 9 * s, d[1] + 2 * s), (d[0], d[1] + 10 * s), (d[0] - 9 * s, d[1] + 2 * s)],
               fill=(150, 210, 250), ink=INK, w=3 * s)
    if mood == "cry":
        for side in (-1, 1):
            e = (cx + side * ex, ey + ry)
            P.stroke([e, (e[0] + side * 2 * s, e[1] + 30 * s), (e[0], e[1] + 44 * s)], (110, 190, 250), 9 * s)
    if mood == "angry":
        a = (c[0] - f * R * 0.55, c[1] - R * 0.75)
        for ang in (0, 90, 180, 270):
            r = math.radians(ang + 45)
            P.arc((a[0] + 9 * s * math.cos(r), a[1] + 9 * s * math.sin(r)), 7 * s, ang + 90, ang + 180, (220, 40, 40), 4.5 * s)


def _arc_pts(cx, cy, r, a0, a1, n=16):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / (n - 1))),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / (n - 1)))) for i in range(n)]


def with_(look: Look, **kw) -> Look:
    return replace(look, **kw)


# ------------------------------------------------------------------------------------------- V14 story poses
POSES.update({
    "belly":     dict(lean=6, head=10, ls=30, le=40, rs=8, re=-95, lh=-6, lk=0, rh=6, rk=0),
    "kneel":     dict(lean=18, head=26, ls=8, le=10, rs=14, re=8, lh=0, lk=95, rh=4, rk=95),
    "stir":      dict(lean=6, head=14, ls=30, le=60, rs=62, re=36, lh=-6, lk=0, rh=6, rk=0),
    "wave_a":    dict(lean=0, head=-6, ls=-160, le=-34, rs=150, re=30, lh=-10, lk=0, rh=10, rk=0),
    "wave_b":    dict(lean=0, head=-6, ls=-140, le=26, rs=172, re=-24, lh=-10, lk=0, rh=10, rk=0),
    "phone_ear": dict(lean=2, head=-4, ls=140, le=70, rs=12, re=10, lh=-6, lk=0, rh=6, rk=0),
    "phone_look": dict(lean=4, head=18, ls=20, le=80, rs=34, re=96, lh=-6, lk=0, rh=6, rk=0),
    "lie":       dict(lean=-90, head=-10, ls=250, le=-30, rs=262, re=-40, lh=90, lk=0, rh=86, rk=8),
    "lie_relax": dict(lean=-90, head=-10, ls=-20, le=-150, rs=-10, re=-150, lh=90, lk=0, rh=80, rk=30),
    "eat":       dict(lean=4, head=6, ls=20, le=60, rs=80, re=110, lh=-6, lk=0, rh=6, rk=0),
    "hide":      dict(lean=-4, head=-6, ls=-30, le=-50, rs=-36, re=-60, lh=-6, lk=0, rh=6, rk=0),
    "knock":     dict(lean=4, head=0, ls=-12, le=10, rs=96, re=-70, lh=-6, lk=0, rh=6, rk=0),
    "fist_up":   dict(lean=4, head=-4, ls=-12, le=10, rs=140, re=-30, lh=-8, lk=0, rh=8, rk=0),
    "sit_floor": dict(lean=-4, head=4, ls=20, le=50, rs=30, re=60, lh=88, lk=28, rh=84, rk=40),
    "sit_eat":   dict(lean=-2, head=6, ls=30, le=70, rs=80, re=110, lh=88, lk=28, rh=84, rk=40),
    "sila":      dict(lean=-2, head=4, ls=20, le=50, rs=30, re=60, lh=80, lk=170, rh=74, rk=160),
    "sila_eat":  dict(lean=0, head=6, ls=30, le=70, rs=80, re=110, lh=80, lk=170, rh=74, rk=160),
    "push":      dict(lean=10, head=6, ls=20, le=40, rs=84, re=6, lh=88, lk=28, rh=84, rk=40),
    "arms_cross": dict(lean=-2, head=-4, ls=40, le=-100, rs=30, re=-110, lh=-6, lk=0, rh=6, rk=0),
    "tap_shoulder": dict(lean=6, head=4, ls=-12, le=10, rs=110, re=-20, lh=-6, lk=0, rh=6, rk=0),
    "hold_box":  dict(lean=0, head=4, ls=40, le=60, rs=50, re=54, lh=-6, lk=0, rh=6, rk=0),
    "run_a":     dict(lean=14, head=-4, ls=-50, le=80, rs=50, re=90, lh=-30, lk=40, rh=40, rk=20),
    "run_b":     dict(lean=14, head=-4, ls=50, le=90, rs=-50, re=80, lh=40, lk=20, rh=-30, rk=40),
})


def head_hip(hx: float, hy: float, s: float) -> tuple:
    """Hip position that puts the head centre at (hx, hy) for an upright pose (anchor='hip')."""
    return hx, hy + (L_TORSO + R_HEAD - 4) * s + 2 * s
