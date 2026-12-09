"""
The recurring hero + extras (`src/lidi/figure.py`).

Joint angles in degrees: 0 = straight down, positive = towards the facing direction. Elbows/knees are relative bends
(elbow: forearm rotates forward; knee: shin swings back). `stickman()` returns the joint dict so props (steering wheel,
nozzle, phone) can be attached to a hand.
"""
from __future__ import annotations

import math
from typing import Dict, Optional

from src.lidi.core import HEAD, HERO, INK, Pen, lerp

L_TORSO, L_UP, L_LO, L_TH, L_SH, R_HEAD = 108, 62, 56, 72, 68, 37

POSES: Dict[str, dict] = {
    "stand":     dict(lean=0, head=0, ls=-12, le=10, rs=14, re=10, lh=-6, lk=0, rh=6, rk=0),
    "point":     dict(lean=2, head=4, ls=-14, le=8, rs=96, re=4, lh=-8, lk=0, rh=8, rk=0),
    "point_up":  dict(lean=0, head=-8, ls=-14, le=8, rs=150, re=6, lh=-6, lk=0, rh=6, rk=0),
    "point_dn":  dict(lean=6, head=12, ls=-14, le=8, rs=55, re=0, lh=-6, lk=0, rh=6, rk=0),
    "shrug":     dict(lean=0, head=-6, ls=-70, le=-95, rs=70, re=95, lh=-6, lk=0, rh=6, rk=0),
    "think":     dict(lean=2, head=8, ls=-10, le=12, rs=30, re=140, lh=-5, lk=0, rh=5, rk=0),
    "worried":   dict(lean=-2, head=4, ls=-150, le=-70, rs=150, re=70, lh=-8, lk=0, rh=8, rk=0),
    "celebrate": dict(lean=0, head=-10, ls=-160, le=-10, rs=160, re=10, lh=-10, lk=0, rh=10, rk=0),
    "flex":      dict(lean=-4, head=-6, ls=-14, le=8, rs=95, re=120, lh=-8, lk=0, rh=8, rk=0),
    "shock":     dict(lean=-8, head=-10, ls=-55, le=-40, rs=55, re=40, lh=-10, lk=0, rh=10, rk=0),
    "reach":     dict(lean=10, head=6, ls=-10, le=10, rs=80, re=0, lh=-10, lk=0, rh=14, rk=10),
    "hold_up":   dict(lean=0, head=-4, ls=-120, le=-30, rs=120, re=30, lh=-8, lk=0, rh=8, rk=0),
    "drive":     dict(lean=-8, head=2, ls=55, le=30, rs=65, re=25, lh=82, lk=80, rh=88, rk=84),
    "doze":      dict(lean=-2, head=38, ls=25, le=10, rs=32, re=8, lh=82, lk=80, rh=88, rk=84),
    "sit":       dict(lean=-6, head=0, ls=10, le=40, rs=18, re=45, lh=85, lk=85, rh=90, rk=88),
    "sit_brace": dict(lean=4, head=6, ls=70, le=10, rs=78, re=6, lh=85, lk=85, rh=90, rk=88),
    "fly":       dict(lean=55, head=-20, ls=110, le=-10, rs=120, re=-6, lh=60, lk=40, rh=70, rk=30),
    "nap":       dict(lean=-48, head=-18, ls=40, le=60, rs=30, re=80, lh=80, lk=60, rh=86, rk=64),
    "sit_click": dict(lean=-4, head=14, ls=40, le=60, rs=48, re=95, lh=85, lk=85, rh=90, rk=88),
    "walk_a":    dict(lean=4, head=0, ls=-28, le=20, rs=28, re=20, lh=-22, lk=10, rh=24, rk=6),
    "walk_b":    dict(lean=4, head=0, ls=28, le=20, rs=-28, re=20, lh=24, lk=6, rh=-22, rk=10),
    "touch":     dict(lean=8, head=4, ls=-12, le=8, rs=70, re=8, lh=-6, lk=0, rh=10, rk=0),
    "phone":     dict(lean=4, head=22, ls=-10, le=10, rs=30, re=110, lh=-6, lk=0, rh=6, rk=0),
}


def pose_mix(a, b, k: float) -> dict:
    a = POSES[a] if isinstance(a, str) else a
    b = POSES[b] if isinstance(b, str) else b
    return {key: lerp(a[key], b[key], k) for key in a}


def walk(t: float, speed: float = 2.4) -> dict:
    k = 0.5 + 0.5 * math.sin(t * speed * math.pi)
    return pose_mix("walk_a", "walk_b", k)


def _d(ang: float, f: int):
    r = math.radians(ang)
    return f * math.sin(r), math.cos(r)


def stickman(P: Pen, x: float, y: float, pose="stand", s: float = 1.0, mood: str = "neutral", shirt=HERO,
             facing: int = 1, anchor: str = "feet", oid: Optional[str] = None, blink_t: Optional[float] = None,
             ink=INK, head_col=HEAD) -> dict:
    p = POSES[pose] if isinstance(pose, str) else pose
    f = facing
    lw = 11 * s
    if anchor == "feet":
        legs = []
        for h, k in ((p["lh"], p["lk"]), (p["rh"], p["rk"])):
            a1, a2 = _d(h, f), _d(h - k, f)
            legs.append(L_TH * a1[1] + L_SH * a2[1])
        hip = (x, y - max(legs) * s - 6 * s)
    else:
        hip = (x, y)
    td = _d(180 - p["lean"], f)                 # torso points up
    neck = (hip[0] + td[0] * L_TORSO * s, hip[1] + td[1] * L_TORSO * s)
    hd = _d(180 - p["lean"] - p["head"], f)
    hc = (neck[0] + hd[0] * (R_HEAD + 8) * s, neck[1] + hd[1] * (R_HEAD + 8) * s)
    sh = (lerp(neck[0], hip[0], 0.1), lerp(neck[1], hip[1], 0.1))

    def limb(root, a_up, bend, l1, l2, sign):
        d1 = _d(a_up + p["lean"] * sign, f)
        j = (root[0] + d1[0] * l1 * s, root[1] + d1[1] * l1 * s)
        d2 = _d(a_up + p["lean"] * sign + bend, f)
        e = (j[0] + d2[0] * l2 * s, j[1] + d2[1] * l2 * s)
        return j, e

    nx, ny = -td[1], td[0]
    so = 24 * s * f
    sh_b = (sh[0] - nx * so, sh[1] - ny * so)       # back shoulder (away from facing)
    sh_f = (sh[0] + nx * so, sh[1] + ny * so)
    hp_b = (hip[0] - nx * 9 * s * f, hip[1] - ny * 9 * s * f)
    hp_f = (hip[0] + nx * 9 * s * f, hip[1] + ny * 9 * s * f)
    l_el, l_ha = limb(sh_b, p["ls"], p["le"], L_UP, L_LO, 1)
    r_el, r_ha = limb(sh_f, p["rs"], p["re"], L_UP, L_LO, 1)
    l_kn, l_ft = limb(hp_b, p["lh"], -p["lk"], L_TH, L_SH, 0)
    r_kn, r_ft = limb(hp_f, p["rh"], -p["rk"], L_TH, L_SH, 0)

    def arm(root, el, ha):
        P.stroke([root, el, ha], ink, lw)
        P.circle(ha, 10 * s, fill=ink)

    raised_b = abs(p["ls"]) > 100
    # back limbs
    P.stroke([hp_b, l_kn, l_ft], ink, lw)
    P.stroke([l_ft, (l_ft[0] + f * 16 * s, l_ft[1])], ink, lw)
    if not raised_b:
        arm(sh_b, l_el, l_ha)
    # front leg
    P.stroke([hp_f, r_kn, r_ft], ink, lw)
    P.stroke([r_ft, (r_ft[0] + f * 16 * s, r_ft[1])], ink, lw)
    # torso / shirt
    if shirt is not None:
        sw, hw = 28 * s, 21 * s
        top = (lerp(neck[0], hip[0], 0.02), lerp(neck[1], hip[1], 0.02))
        bot = (lerp(neck[0], hip[0], 1.06), lerp(neck[1], hip[1], 1.06))
        P.poly([(top[0] + nx * sw, top[1] + ny * sw), (top[0] - nx * sw, top[1] - ny * sw),
                (bot[0] - nx * hw, bot[1] - ny * hw), (bot[0] + nx * hw, bot[1] + ny * hw)], fill=shirt, ink=ink, w=6 * s)
    else:
        P.stroke([neck, hip], ink, lw)
    # neck + head
    P.stroke([neck, (lerp(neck[0], hc[0], 0.3), lerp(neck[1], hc[1], 0.3))], ink, lw)
    P.circle(hc, R_HEAD * s, fill=head_col, ink=ink, w=7 * s)
    face(P, hc, s, mood, f, p["head"] if pose != "nap" else 0, blink_t)
    if raised_b:
        arm(sh_b, l_el, l_ha)
    arm(sh_f, r_el, r_ha)
    pts = [hc, neck, hip, l_ha, r_ha, l_ft, r_ft, l_kn, r_kn]
    x0 = min(q[0] for q in pts) - R_HEAD * s
    x1 = max(q[0] for q in pts) + R_HEAD * s
    y0 = min(q[1] for q in pts) - R_HEAD * s
    y1 = max(q[1] for q in pts) + 6 * s
    if oid:
        P.reg(oid, (x0, y0, x1, y1))
    return dict(head=hc, neck=neck, hip=hip, l_hand=l_ha, r_hand=r_ha, l_foot=l_ft, r_foot=r_ft, box=(x0, y0, x1, y1))


def mixc(a, b, k):
    return tuple(int(lerp(x, y, k)) for x, y in zip(a, b))


def face(P: Pen, c, s: float, mood: str, f: int, tilt: float = 0.0, blink_t: Optional[float] = None) -> None:
    cx, cy = c[0] + f * 7 * s, c[1] + 2 * s
    ex = 11 * s
    closed = mood in ("sleep", "nap") or (blink_t is not None and (blink_t % 3.1) < 0.12)
    for sx in (-1, 1):
        ep = (cx + sx * ex, cy - 4 * s)
        if closed:
            P.arc((ep[0], ep[1] - 2 * s), 6 * s, 20, 160, INK, 3.5 * s)
        elif mood == "tired":
            P.dot(ep, 4.5 * s, INK)
            P.line((ep[0] - 7 * s, ep[1] - 3 * s), (ep[0] + 7 * s, ep[1] - 3 * s), INK, 4 * s)
        elif mood == "shock":
            P.circle(ep, 6.5 * s, fill=(255, 255, 255), ink=INK, w=3 * s)
            P.dot(ep, 3 * s, INK)
        else:
            P.dot(ep, 5 * s, INK)
        # brows carry the mood
        by = ep[1] - 13 * s
        if mood in ("worried", "sad", "tired"):
            # inner ends raised
            P.line((ep[0] - 7 * s, by + (0 if sx < 0 else -5 * s)), (ep[0] + 7 * s, by + (-5 * s if sx < 0 else 0)), INK, 3.5 * s)
        elif mood in ("angry", "determined"):
            # inner ends lowered
            P.line((ep[0] - 7 * s, by + (-4 * s if sx < 0 else 3 * s)), (ep[0] + 7 * s, by + (3 * s if sx < 0 else -4 * s)), INK, 3.5 * s)
        elif mood in ("shock", "happy", "think"):
            P.arc((ep[0], by + 4 * s), 8 * s, 205, 335, INK, 3.5 * s)
    my = cy + 13 * s
    if mood in ("happy", "proud"):
        P.arc((cx, my - 6 * s), 11 * s, 25, 155, INK, 4 * s)
    elif mood in ("worried", "sad", "tired"):
        P.arc((cx, my + 9 * s), 9 * s, 210, 330, INK, 4 * s)
    elif mood == "shock":
        P.ellipse((cx, my + 2 * s), 6 * s, 8 * s, fill=INK)
    elif mood in ("sleep", "nap"):
        P.ellipse((cx, my), 4 * s, 4.5 * s, fill=INK)
    elif mood == "think":
        P.line((cx - 6 * s, my + 1 * s), (cx + 8 * s, my - 3 * s), INK, 4 * s)
    else:
        P.line((cx - 7 * s, my), (cx + 7 * s, my), INK, 4 * s)
