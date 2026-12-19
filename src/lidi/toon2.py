"""
V15.1 "toon2" cast renderer (`src/lidi/toon2.py`).

Creator feedback (12-19, on BK-01): "dari struktur udah bagus cuma animasi dan property nya perlu sedikit di upgrade
terutama bentuk tokoh nya". The V14 toon was built from primitives (circle head, trapezoid torso, uniform capsules,
ball hands) and read as clip-art. toon2 keeps the SAME skeleton (joint maths and lengths as `toon.toon`, so every
scene composition and every prop attached to a hand still lines up) but redraws the person properly:

  * head: egg/bean silhouette with cheek + soft chin pushed towards the facing side (3/4 view), ear, neck, jaw shadow
  * limbs: tapered shoulder->elbow->wrist and hip->knee->ankle, drawn as ONE outlined silhouette (no joint seams)
  * hands: palm + fingers + thumb, posed per gesture (relax / open / fist / point)
  * feet: sneakers with sole, toe cap and laces; sandals for the daster/hijab look
  * clothes: curved T-shirt with rounded shoulders, sleeve hems, crew collar, fold lines, stripes clipped inside
  * cel shading everywhere from ONE world light (upper-left), clipped inside each part (`Pen.poly_in`)
  * hair: layered silhouettes (spiky / curly / bun / neat) with highlights; hijab drapes over the shoulders
  * face: iris + pupil + 2 highlights, lash line, mood eyelids, tapered brows, 3/4 nose, mouths with teeth/tongue

`toon(P, x, y, look, pose, mood, s, facing, anchor, oid, look_at, blink_t, talk, held, behind, hands, t, breath)`
returns the same joint dict as `toon.toon`.
"""
from __future__ import annotations

import math
from typing import Optional, Sequence, Tuple

import cv2
import numpy as np

from src.lidi.core import INK, Pen, lerp
from src.lidi.figure import POSES
from src.lidi.toon import CAST, L_LO, L_SH, L_TH, L_TORSO, L_UP, R_HEAD, Look, shade, tint  # noqa: F401  (re-export)

Col = Tuple[int, int, int]
Pt = Tuple[float, float]
WHITE = (255, 255, 255)
OL = 5.0                                  # outer outline at s=1
LIGHT = (-0.55, -0.83)                    # world light direction (from upper-left)
MOUTH = (110, 28, 40)
TONGUE = (232, 104, 112)
IRIS = (92, 56, 34)


# =============================================================================================== geometry
def crs(pts: Sequence[Pt], n: int = 6, closed: bool = True) -> np.ndarray:
    """Catmull-Rom spline through pts (smooth organic silhouettes)."""
    p = np.asarray(pts, float)
    m = len(p)
    out = []
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        p0 = p[(i - 1) % m] if closed or i > 0 else p[i]
        p1, p2 = p[i], p[(i + 1) % m]
        p3 = p[(i + 2) % m] if closed or i + 2 < m else p2
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not closed:
        out.append(p[-1])
    return np.asarray(out)


def hull2(a: Pt, ra: float, b: Pt, rb: float, n: int = 12) -> np.ndarray:
    """Convex hull of two circles: a tapered capsule."""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    d = math.hypot(dx, dy)
    if d < 1e-6 or d <= abs(ra - rb):
        c, r = (a, ra) if ra >= rb else (b, rb)
        return np.asarray([(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 2 * n, endpoint=False)])
    base = math.atan2(dy, dx)
    th = math.acos(max(-1.0, min(1.0, (ra - rb) / d)))
    pts = []
    for t in np.linspace(base + th, base + 2 * math.pi - th, n):            # around a (back side)
        pts.append((ax + ra * math.cos(t), ay + ra * math.sin(t)))
    for t in np.linspace(base - th, base + th, n):                          # around b (front side)
        pts.append((bx + rb * math.cos(t), by + rb * math.sin(t)))
    return np.asarray(pts)


def unit(v) -> Tuple[float, float]:
    d = math.hypot(v[0], v[1]) or 1.0
    return v[0] / d, v[1] / d


def ell(c: Pt, rx: float, ry: float, rot: float = 0.0, n: int = 28) -> np.ndarray:
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    x, y = rx * np.cos(a), ry * np.sin(a)
    return np.stack([c[0] + x * cr - y * sr, c[1] + x * sr + y * cr], 1)


def chain(P: Pen, parts, col: Col, ol: float, shade_col: Optional[Col] = None) -> list:
    """Draw a union of tapered capsules [(a, ra, b, rb), ...] with ONE outer outline + light-side cel shade."""
    polys = [hull2(a, ra, b, rb) for a, ra, b, rb in parts]
    for a, ra, b, rb in parts:
        P.poly(hull2(a, ra + ol, b, rb + ol), fill=INK)
    for pg in polys:
        P.poly(pg, fill=col)
    if shade_col is not None:
        for (a, ra, b, rb), pg in zip(parts, polys):
            d = unit((b[0] - a[0], b[1] - a[1]))
            nrm = (-d[1], d[0])
            if nrm[0] * LIGHT[0] + nrm[1] * LIGHT[1] > 0:                   # point AWAY from the light
                nrm = (-nrm[0], -nrm[1])
            off = 0.55
            P.poly_in(hull2((a[0] + nrm[0] * ra * off, a[1] + nrm[1] * ra * off), ra * 0.78,
                            (b[0] + nrm[0] * rb * off, b[1] + nrm[1] * rb * off), rb * 0.78), pg, shade_col, 0.9)
    return polys


def union(P: Pen, polys, col: Col, ol: float) -> None:
    """Several polygons merged into one silhouette (outline only on the outside)."""
    for pg in polys:
        P.poly(pg, fill=INK, ink=INK, w=ol * 2)
    for pg in polys:
        P.poly(pg, fill=col)


def _d(ang: float, f: int):
    r = math.radians(ang)
    return f * math.sin(r), math.cos(r)


# =============================================================================================== hands
HAND_OF = {
    "open": {"wave_a", "wave_b", "shrug", "celebrate", "worried", "shock", "hold_up", "reach", "push", "tap_shoulder", "touch",
             "hide", "belly"},
    "fist": {"fist_up", "flex", "knock", "run_a", "run_b", "stir", "phone_ear", "phone_look", "phone", "hold_box", "eat",
             "sit_eat", "sila_eat", "drive", "sit_brace", "sit_click"},
    "point": {"point", "point_up", "point_dn"},
}
_ARMK = ("ls", "le", "rs", "re")


def hands_for(pose) -> Tuple[str, str]:
    """(back hand, front hand) gesture for a named pose — or for the nearest named pose when given a mixed dict."""
    name = pose
    if not isinstance(pose, str):
        best, name = 1e9, "stand"
        for k, p in POSES.items():
            d = sum(abs(p[a] - pose[a]) for a in _ARMK)
            if d < best:
                best, name = d, k
    for kind, names in HAND_OF.items():
        if name in names:
            if kind == "point":
                return "relax", "point"
            if name in ("stir", "phone_ear", "phone_look", "phone", "eat", "sit_eat", "sila_eat", "knock", "fist_up", "flex"):
                return ("fist" if name == "phone_ear" else "relax"), "fist"
            return kind, kind
    return "relax", "relax"


def hand(P: Pen, wrist: Pt, elbow: Pt, kind: str, skin: Col, s: float, side: int, ol: float) -> None:
    v = unit((wrist[0] - elbow[0], wrist[1] - elbow[1]))
    n = (-v[1] * side, v[0] * side)                                          # thumb side

    def at(a, b):
        return wrist[0] + v[0] * a * s + n[0] * b * s, wrist[1] + v[1] * a * s + n[1] * b * s

    parts = []
    if kind == "open":
        parts.append(hull2(at(4, 0), 9.5 * s, at(12, 0), 9 * s))
        for k, (b, l, spread) in enumerate(((-6.5, 12, -16), (-2.2, 14, -5), (2.2, 14, 5), (6.2, 11, 15))):
            base = at(14, b)
            ang = math.atan2(v[1], v[0]) + math.radians(spread * side)
            tip = (base[0] + math.cos(ang) * l * s, base[1] + math.sin(ang) * l * s)
            parts.append(hull2(base, 3.6 * s, tip, 3.1 * s))
        th0, th1 = at(7, 8), at(13, 17)
        parts.append(hull2(th0, 4.2 * s, th1, 3.4 * s))
        union(P, parts, skin, ol * 0.8)
    elif kind in ("fist", "point"):
        parts.append(hull2(at(5, 0), 10.5 * s, at(12, 0), 10.5 * s))
        if kind == "point":
            parts.append(hull2(at(16, -4), 3.8 * s, at(31, -4), 3.3 * s))
        union(P, parts, skin, ol * 0.8)
        for b in (-5, 0, 5):
            P.line(at(15, b - 2), at(19, b - 2.5), shade(skin, 0.62), 2.4 * s)
        P.poly(hull2(at(7, 8), 4.2 * s, at(14, 3), 3.8 * s), fill=skin, ink=INK, w=ol * 0.55)
    else:                                                                    # relax: soft mitten + thumb
        parts.append(hull2(at(4, 0), 9.5 * s, at(15, -1), 8 * s))
        parts.append(hull2(at(6, 7), 4.2 * s, at(13, 12), 3.5 * s))
        union(P, parts, skin, ol * 0.8)
        P.line(at(14, -4), at(18, -4.5), shade(skin, 0.65), 2.2 * s)
        P.line(at(14, 0), at(18.5, 0), shade(skin, 0.65), 2.2 * s)


# =============================================================================================== feet
def shoe(P: Pen, ankle: Pt, knee: Pt, look: Look, s: float, f: int, back: bool, ol: float) -> None:
    d = unit((ankle[0] - knee[0], ankle[1] - knee[1]))
    fw = (f * d[1], -f * d[0])                                               # forward along the ground
    up = (-d[0], -d[1])

    def m(u, v):
        u, v = u * 1.32, v * 1.12 - 2.0
        return ankle[0] + fw[0] * u * s + up[0] * v * s, ankle[1] + fw[1] * u * s + up[1] * v * s

    if look.dress:                                                           # sandal: foot + strap + sole
        foot = crs([m(-10, -3), m(-9, 4), m(2, 3), m(14, -2), m(22, -6), m(22, -10), m(-10, -10)], 4)
        sk = shade(look.skin, 0.86) if back else look.skin
        P.poly(crs([m(-12, -10), m(24, -10), m(25, -14), m(-12, -14)], 3), fill=shade(look.shoes, 0.8) if back else look.shoes,
               ink=INK, w=ol * 0.8)
        P.poly(foot, fill=sk, ink=INK, w=ol * 0.8)
        P.stroke([m(4, 2), m(9, -9)], shade(look.shoes, 0.7), 6 * s)
        return
    c = shade(look.shoes, 0.8) if back else look.shoes
    upper = crs([m(-11, -9), m(-12, -1), m(-8, 8), m(1, 9), m(9, 5), m(17, 1), m(24, -3), m(26, -8), m(25, -10)], 4)
    sole = crs([m(-13, -8), m(26, -8), m(27, -11), m(25, -14.5), m(-12, -14.5), m(-13.5, -11)], 3)
    P.poly(upper, fill=c, ink=INK, w=ol)
    P.poly(sole, fill=(236, 236, 232) if not back else (200, 200, 196), ink=INK, w=ol * 0.8)
    P.poly_in(crs([m(14, 4), m(28, -2), m(28, -9), m(12, -9)], 3), upper, tint(c, 0.25), 0.9)           # toe cap
    for u in (4, 9):
        P.line(m(u, 5), m(u + 4, 1), WHITE, 2.6 * s)
    P.line(m(-12, -11.5), m(26, -11.5), (190, 190, 186), 1.8 * s)


# =============================================================================================== main

def _seated_skirt(hips, legs, s):
    """Outline of a long skirt on a seated body: hull(hips+knees) unioned with a fat capsule along each shin."""
    pts = list(hips)
    for kn, _ in legs:
        pts += [(kn[0] + 19 * s * math.cos(math.radians(a)), kn[1] + 19 * s * math.sin(math.radians(a))) for a in range(0, 360, 45)]
    allp = np.asarray(pts + [q for kn, ft in legs for q in (kn, ft)], np.float32)
    x0, y0 = allp.min(0) - 60 * s
    x1, y1 = allp.max(0) + 60 * s
    k = 2.0
    W, H = int((x1 - x0) * k) + 2, int((y1 - y0) * k) + 2
    m = np.zeros((H, W), np.uint8)
    tr = lambda q: (int((q[0] - x0) * k), int((q[1] - y0) * k))
    lap = cv2.convexHull(np.asarray([tr(q) for q in pts], np.int32))
    cv2.fillConvexPoly(m, lap, 255)
    for kn, ft in legs:
        end = (lerp(kn[0], ft[0], 0.82), lerp(kn[1], ft[1], 0.82))
        cv2.line(m, tr(kn), tr(end), 255, int(2 * 18 * s * k), cv2.LINE_AA)
        cv2.circle(m, tr(end), int(17 * s * k), 255, -1, cv2.LINE_AA)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(24 * s * k) | 1,) * 2))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    c = max(cs, key=cv2.contourArea).reshape(-1, 2).astype(np.float32)
    c = cv2.approxPolyDP(c, 1.5 * s * k, True).reshape(-1, 2)
    return [(float(q[0]) / k + x0, float(q[1]) / k + y0) for q in c]

def toon(P: Pen, x: float, y: float, look: Look = CAST["bima"], pose="stand", mood: str = "neutral", s: float = 1.0,
         facing: int = 1, anchor: str = "feet", oid: Optional[str] = None, look_at: Tuple[float, float] = (0.0, 0.0),
         blink_t: Optional[float] = None, talk: float = 0.0, held=None, behind=None, hands=None, t: float = 0.0,
         breath: float = 0.0) -> dict:
    p = POSES[pose] if isinstance(pose, str) else pose
    hb, hf = hands or hands_for(pose)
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
    LT = L_TORSO * (1.0 + breath)
    td = _d(180 - p["lean"], f)
    neck = (hip[0] + td[0] * LT * s, hip[1] + td[1] * LT * s)
    hd = _d(180 - p["lean"] - p["head"] * 0.7, f)
    hc = (neck[0] + hd[0] * (R_HEAD - 4) * s, neck[1] + hd[1] * (R_HEAD - 4) * s)
    nx, ny = -td[1], td[0]

    def limb(root, a_up, bend, l1, l2, lean_k):
        d1 = _d(a_up + p["lean"] * lean_k, f)
        j = (root[0] + d1[0] * l1 * s, root[1] + d1[1] * l1 * s)
        d2 = _d(a_up + p["lean"] * lean_k + bend, f)
        e = (j[0] + d2[0] * l2 * s, j[1] + d2[1] * l2 * s)
        return j, e

    def TP(k: float, w: float) -> Pt:                                        # torso frame: k along neck->hip, w to the front
        return (lerp(neck[0], hip[0], k) + nx * w * s * f, lerp(neck[1], hip[1], k) + ny * w * s * f)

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

    leg_col = look.extra.get("skirt", (150, 86, 54)) if look.dress else look.pants
    lw = min(bw, 1.2)

    def leg(hp, kn, ft, back: bool):
        c = shade(leg_col, 0.8) if back else leg_col
        th, sh_d = unit((kn[0] - hp[0], kn[1] - hp[1])), unit((ft[0] - kn[0], ft[1] - kn[1]))
        if th[0] * sh_d[0] + th[1] * sh_d[1] < -0.5:                        # folded (bersila): bare tucked foot
            sk = shade(look.skin, 0.86) if back else look.skin
            tip = (ft[0] + sh_d[0] * 22 * s, ft[1] + sh_d[1] * 22 * s + 4 * s)
            P.poly(hull2(ft, 10 * s, tip, 8 * s), fill=sk, ink=INK, w=ol * 0.8)
        else:
            shoe(P, ft, kn, look, s, f, back, ol)
        r0, r1, r2 = (14, 12.5, 11) if look.dress else (13.5, 11.2, 9.6)
        chain(P, [(hp, r0 * s * lw, kn, r1 * s * lw), (kn, r1 * s * lw, ft, r2 * s * lw)], c, ol, shade(c, 0.82))
        a = (lerp(kn[0], ft[0], 0.84), lerp(kn[1], ft[1], 0.84))
        dd = unit((ft[0] - kn[0], ft[1] - kn[1]))
        q = (-dd[1] * r2 * s * lw, dd[0] * r2 * s * lw)
        P.line((a[0] - q[0], a[1] - q[1]), (a[0] + q[0], a[1] + q[1]), shade(c, 0.6), 2.6 * s)     # cuff / hem
        if not look.dress:                                                                          # knee crease
            P.stroke([(kn[0] - 4 * s * f, kn[1] - 3 * s), (kn[0] + 3 * s * f, kn[1] + 2 * s)], shade(c, 0.62), 2.4 * s)

    def arm(sh, el, ha, back: bool, kind: str, side: int):
        shirt = shade(look.shirt, 0.82) if back else look.shirt
        skin = shade(look.skin, 0.86) if back else look.skin
        r_sh, r_el, r_wr = 11.5 * s * math.sqrt(bw), 9.4 * s, 7.6 * s
        if look.dress:                                                       # long sleeve with a cuff
            chain(P, [(sh, r_sh + 1.5 * s, el, r_el + 1.5 * s), (el, r_el + 1.5 * s, ha, r_wr + 2 * s)], shirt, ol, shade(shirt, 0.82))
            cf = (lerp(el[0], ha[0], 0.78), lerp(el[1], ha[1], 0.78))
            P.poly(hull2(cf, r_wr + 3.5 * s, (lerp(el[0], ha[0], 0.9), lerp(el[1], ha[1], 0.9)), r_wr + 3 * s),
                   fill=tint(shirt, 0.25), ink=INK, w=ol * 0.7)
        else:
            chain(P, [(sh, r_sh, el, r_el), (el, r_el, ha, r_wr)], skin, ol, shade(skin, 0.86))
            mid = (lerp(sh[0], el[0], 0.58), lerp(sh[1], el[1], 0.58))
            sl = hull2(sh, r_sh + 4 * s, mid, r_sh + 2.5 * s)
            P.poly(sl, fill=shirt, ink=INK, w=ol)
            dd = unit((el[0] - sh[0], el[1] - sh[1]))
            nrm = (-dd[1], dd[0])
            if nrm[0] * LIGHT[0] + nrm[1] * LIGHT[1] > 0:
                nrm = (-nrm[0], -nrm[1])
            P.poly_in(hull2((sh[0] + nrm[0] * 8 * s, sh[1] + nrm[1] * 8 * s), r_sh,
                            (mid[0] + nrm[0] * 8 * s, mid[1] + nrm[1] * 8 * s), r_sh), sl, shade(shirt, 0.84), 0.9)
            hem = (lerp(sh[0], el[0], 0.5), lerp(sh[1], el[1], 0.5))
            q = (-dd[1] * (r_sh + 2 * s), dd[0] * (r_sh + 2 * s))
            P.line((hem[0] - q[0], hem[1] - q[1]), (hem[0] + q[0], hem[1] + q[1]), shade(shirt, 0.66), 2.4 * s)
        hand(P, ha, el, kind, skin, s, side, ol)

    ear = 100 < p["ls"] < 175 and p["le"] > 40
    raised_b = abs(p["ls"]) > 100 and not ear
    if ear:                                                                  # IK: hand ON the (back) ear, elbow out & down
        Rr = R_HEAD * s
        tgt = (hc[0] - f * Rr * 0.78, hc[1] + Rr * 0.16)
        L1, L2 = L_UP * s, L_LO * s
        dx, dy = tgt[0] - sh_b[0], tgt[1] - sh_b[1]
        dd = max(1e-6, min(math.hypot(dx, dy), (L1 + L2) * 0.98))
        base = math.atan2(dy, dx)
        aa = math.acos(max(-1.0, min(1.0, (L1 * L1 + dd * dd - L2 * L2) / (2 * L1 * dd))))
        cands = [(sh_b[0] + L1 * math.cos(base + sg * aa), sh_b[1] + L1 * math.sin(base + sg * aa)) for sg in (1, -1)]
        l_el = max(cands, key=lambda e: e[1] - f * e[0] * 0.6)
        ux, uy = unit((tgt[0] - l_el[0], tgt[1] - l_el[1]))
        l_ha = (l_el[0] + ux * L2, l_el[1] + uy * L2)
    leg(hp_b, l_kn, l_ft, True)
    if not raised_b and not ear:
        arm(sh_b, l_el, l_ha, True, hb, -f)
        if behind is not None:
            behind(P, l_ha)
    leg(hp_f, r_kn, r_ft, False)
    if not look.dress:                                                       # pelvis bridge between the legs
        P.poly(hull2(TP(1.0, -13 * bw), 14 * s * lw, TP(1.0, 13 * bw), 14 * s * lw), fill=look.pants)
    else:                                                                    # long batik skirt draped over both legs
        sk = look.extra.get("skirt", (150, 86, 54))
        cloud = [TP(0.8, -34 * bw), TP(0.8, 34 * bw), TP(1.0, -37 * bw), TP(1.0, 37 * bw)]
        for kn, ft in ((l_kn, l_ft), (r_kn, r_ft)):
            for q in (kn, (lerp(kn[0], ft[0], 0.8), lerp(kn[1], ft[1], 0.8))):
                for a in range(0, 360, 45):
                    cloud.append((q[0] + 19 * s * math.cos(math.radians(a)), q[1] + 19 * s * math.sin(math.radians(a))))
        seated = max(l_kn[1], r_kn[1]) - hip[1] < 0.62 * L_TH * s
        if not seated:
            hull = cv2.convexHull(np.asarray(cloud, np.float32)).reshape(-1, 2)
            skirt = crs([tuple(q) for q in hull], 3)
        else:                                                                # seated: drape = union of lap + each shin
            skirt = _seated_skirt([TP(0.8, -34 * bw), TP(0.8, 34 * bw), TP(1.0, -37 * bw), TP(1.0, 37 * bw)],
                                  [(l_kn, l_ft), (r_kn, r_ft)], s)
            hull = np.asarray(skirt, np.float32)
        P.poly(skirt, fill=sk, ink=INK, w=ol)
        mot = look.extra.get("motif", (236, 196, 110))
        bx0, by0 = hull.min(0)
        bx1, by1 = hull.max(0)
        step = 26 * s
        for i, yy in enumerate(np.arange(by0, by1 + step, step)):
            for xx in np.arange(bx0 - step, bx1 + step, step):
                c = (xx + (step / 2 if i % 2 else 0), yy)
                P.poly_in(crs([(c[0], c[1] - 7 * s), (c[0] + 7 * s, c[1]), (c[0], c[1] + 7 * s), (c[0] - 7 * s, c[1])], 2),
                          skirt, mot, 0.9)
                P.poly_in(ell(c, 2.2 * s, 2.2 * s, n=8), skirt, sk, 1.0)
        P.poly_in([TP(0.0, -120), TP(0.0, -6), TP(3.0, -10), TP(3.0, -120)], skirt, shade(sk, 0.8), 0.6)
        P.poly(skirt, ink=INK, w=ol)

    # ---------------------------------------------------------------- torso
    bul = 1.0 + 0.3 * (bw - 1.0) / 0.3
    hem_k = 1.12
    hem_w = 33
    ctrl = [TP(-0.02, 13), TP(0.03, 27 * bw), TP(0.15, 36 * bw), TP(0.4, 33 * bw * (1 + 0.1 * (bul - 1))),
            TP(0.7, 32 * bw * bul), TP(hem_k, hem_w * bw), TP(hem_k + 0.02, 0), TP(hem_k, -(hem_w - 2) * bw),
            TP(0.7, -31 * bw), TP(0.4, -32 * bw), TP(0.15, -35 * bw), TP(0.03, -26 * bw), TP(-0.02, -13)]
    torso = crs(ctrl, 5)
    P.poly(torso, fill=look.shirt, ink=INK, w=ol)
    if look.shirt_print == "stripe":
        for k in np.arange(0.18, hem_k, 0.17):
            P.poly_in([TP(k, -80), TP(k, 80), TP(k + 0.06, 80), TP(k + 0.06, -80)], torso, tint(look.shirt, 0.42), 1.0)
    P.poly_in([TP(-0.3, -90), TP(-0.3, -10), TP(0.45, -16), TP(hem_k + 0.3, -8), TP(hem_k + 0.3, -90)], torso,
              shade(look.shirt, 0.84), 0.85)
    P.poly(torso, ink=INK, w=ol)
    P.stroke([TP(0.36, 24 * bw), TP(0.46, 16 * bw), TP(0.5, 9 * bw)], shade(look.shirt, 0.7), 2.6 * s)         # folds
    P.stroke([TP(0.62, -26 * bw), TP(0.7, -18 * bw)], shade(look.shirt, 0.62), 2.6 * s)
    if not look.dress:
        P.stroke([TP(hem_k - 0.07, -28 * bw), TP(hem_k - 0.065, 29 * bw)], shade(look.shirt, 0.72), 2.6 * s)     # hem stitch
    if look.shirt_print == "logo":
        c = TP(0.36, 15)
        k = s * 1.05
        bolt = [(c[0] + 3 * k, c[1] - 14 * k), (c[0] - 8 * k, c[1] + 2 * k), (c[0] - 1 * k, c[1] + 2 * k),
                (c[0] - 4 * k, c[1] + 14 * k), (c[0] + 8 * k, c[1] - 3 * k), (c[0] + 1 * k, c[1] - 3 * k)]
        P.poly(bolt, fill=WHITE, ink=INK, w=2.4 * s)

    # ---------------------------------------------------------------- neck + head
    R = R_HEAD * s
    hij = look.hair_style == "hijab"
    if not hij:
        nb, nt = TP(0.02, 0), (lerp(neck[0], hc[0], 0.55), lerp(neck[1], hc[1], 0.55))
        P.poly(hull2(nb, 12.5 * s, nt, 12 * s), fill=look.skin, ink=INK, w=ol)
        P.poly_in(ell((hc[0] + f * 4 * s, hc[1] + R * 0.95), R * 0.55, R * 0.3), hull2(nb, 12.5 * s, nt, 12 * s),
                  shade(look.skin, 0.72), 0.9)
        col_pts = crs([TP(-0.04, -15), TP(0.02, -16), TP(0.08, 0), TP(0.02, 16), TP(-0.04, 15), TP(0.01, 0)], 4)
        P.poly(col_pts, fill=shade(look.shirt, 0.78), ink=INK, w=ol * 0.7)                     # crew collar rib
    if hij:
        _hijab(P, hc, R, s, look, f, ol, t)
    else:
        ec = (hc[0] - f * R * 0.84, hc[1] + R * 0.12)
        P.poly(ell(ec, R * 0.17, R * 0.23), fill=look.skin, ink=INK, w=ol)
        P.arc((ec[0] + f * 2 * s, ec[1]), R * 0.09, 100 if f > 0 else -80, 260 if f > 0 else 80, shade(look.skin, 0.62), 3 * s)
        head = _head_shape(hc, R, f)
        P.poly(head, fill=look.skin, ink=INK, w=ol)
        P.poly_in(ell((hc[0] - f * R * 0.95, hc[1] + R * 0.12), R * 0.5, R * 1.1), head, shade(look.skin, 0.88), 0.9)
        P.poly_in(ell((hc[0] + f * R * 0.15, hc[1] + R * 1.15), R * 0.9, R * 0.25), head, shade(look.skin, 0.9), 0.8)
        _hair(P, hc, R, s, look, f, ol, t)
    _face(P, hc, R, s, mood, f, look, look_at, blink_t, talk)
    if look.glasses:
        _glasses(P, hc, R, s, f)

    if ear:                                                                  # phone at the ear: phone + hand over the head side
        if behind is not None:
            behind(P, l_ha)
        arm(sh_b, l_el, l_ha, False, hb, -f)
    if raised_b:
        arm(sh_b, l_el, l_ha, True, hb, -f)
    if held is not None:
        held(P, r_ha)
    arm(sh_f, r_el, r_ha, False, hf, f)

    pts = [hc, neck, hip, l_ha, r_ha, l_ft, r_ft]
    x0 = min(q[0] for q in pts) - R_HEAD * s
    x1 = max(q[0] for q in pts) + R_HEAD * s
    y0 = min(q[1] for q in pts) - R_HEAD * s - 14 * s
    y1 = max(q[1] for q in pts) + 14 * s
    if oid:
        P.reg(oid, (x0, y0, x1, y1))
    return dict(head=hc, neck=neck, hip=hip, l_hand=l_ha, r_hand=r_ha, l_foot=l_ft, r_foot=r_ft, box=(x0, y0, x1, y1))


# =============================================================================================== head / hair
def _L(hc, R, f, pts):
    return [(hc[0] + f * x * R, hc[1] + y * R) for x, y in pts]


def _head_shape(hc, R, f) -> np.ndarray:
    return crs(_L(hc, R, f, [(-0.97, 0.05), (-0.98, -0.45), (-0.7, -0.86), (0.0, -1.02), (0.72, -0.87), (0.99, -0.4),
                             (1.04, 0.12), (0.9, 0.6), (0.5, 0.93), (0.14, 1.01), (-0.32, 0.94), (-0.76, 0.64)]), 6)


def _hair(P: Pen, hc, R, s, look: Look, f, ol, t):
    st, hcol = look.hair_style, look.hair
    hi = tint(hcol, 0.3)
    if st == "bald":
        return
    if st == "spiky":
        cap = crs(_L(hc, R, f, [(-0.97, 0.28), (-1.07, -0.22), (-0.95, -0.72), (-0.55, -1.06), (0.0, -1.13), (0.56, -1.03),
                                (0.95, -0.64), (1.04, -0.36), (0.86, -0.3), (0.72, -0.52), (0.52, -0.36), (0.34, -0.6),
                                (0.12, -0.44), (-0.08, -0.64), (-0.4, -0.5), (-0.6, -0.1), (-0.62, 0.18), (-0.76, 0.34)]), 3)
        spikes = []
        for i, a in enumerate((-150, -122, -95, -68)):
            sw = 2.0 * math.sin(t * 2.6 + i * 1.3)
            b0, b1 = math.radians(a - 15), math.radians(a + 15)
            tip = math.radians(a - 14 + sw)
            rr = 1.34 if i in (1, 2) else 1.26
            spikes.append(np.asarray(_L(hc, R, f, [(math.cos(b0) * 0.98, math.sin(b0) * 0.98), (math.cos(tip) * rr, math.sin(tip) * rr),
                                                   (math.cos(b1) * 0.98, math.sin(b1) * 0.98)])))
        union(P, spikes + [cap], hcol, ol)
        P.poly_in(crs(_L(hc, R, f, [(-1.2, -0.2), (-1.2, -1.6), (-0.35, -1.6), (-0.4, -0.5)]), 3), cap, shade(hcol, 0.7), 0.9)
        P.stroke(_L(hc, R, f, [(-0.55, -0.82), (-0.1, -0.95), (0.4, -0.86)]), hi, 6 * s)
        P.stroke(_L(hc, R, f, [(0.5, -0.66), (0.72, -0.5)]), hi, 4 * s)
    elif st == "curly":
        blobs = []
        for i, a in enumerate(range(160, 385, 22)):
            r = math.radians(a)
            blobs.append(ell((hc[0] + f * math.cos(r) * R * 1.0, hc[1] + math.sin(r) * R * 0.98 - 0.04 * R), R * 0.3, R * 0.3, n=18))
        blobs.append(crs(_L(hc, R, f, [(-0.95, 0.2), (-0.9, -0.75), (0.0, -1.05), (0.85, -0.7), (0.9, -0.42), (0.3, -0.52),
                                       (-0.4, -0.45), (-0.62, 0.15)]), 4))
        for x, y in ((0.55, -0.58), (0.2, -0.66), (-0.15, -0.62)):
            blobs.append(ell((hc[0] + f * x * R, hc[1] + y * R), R * 0.19, R * 0.17, n=16))
        union(P, blobs, hcol, ol)
        for i, a in enumerate(range(170, 380, 30)):
            r = math.radians(a)
            c = (hc[0] + f * math.cos(r) * R * 0.98, hc[1] + math.sin(r) * R * 0.96)
            P.arc(c, R * 0.13, 200, 330, hi, 3.2 * s)
        P.poly_in(ell((hc[0] - f * R * 1.0, hc[1] - R * 0.2), R * 0.5, R * 0.9), blobs[-4], shade(hcol, 0.7), 0.8)
    elif st == "bun":
        bun_c = (hc[0] - f * R * 0.5, hc[1] - R * 1.08)
        bun = ell(bun_c, R * 0.42, R * 0.38, n=26)
        P.poly(bun, fill=hcol, ink=INK, w=ol)
        for k in (0.2, 0.0, -0.2):
            P.arc((bun_c[0] + k * R * 0.4, bun_c[1] + R * 0.06), R * 0.26, 200, 320, hi, 3 * s)
        P.poly(hull2((bun_c[0] - R * 0.3, bun_c[1] + R * 0.3), 7 * s, (bun_c[0] + R * 0.3, bun_c[1] + R * 0.3), 7 * s),
               fill=(240, 90, 130), ink=INK, w=ol * 0.7)                                                     # scrunchie
        cap = crs(_L(hc, R, f, [(-1.0, 0.42), (-1.09, -0.22), (-0.82, -0.84), (-0.2, -1.1), (0.5, -1.02), (0.95, -0.58),
                                (1.04, -0.18), (0.78, -0.3), (0.36, -0.52), (-0.08, -0.56), (-0.5, -0.3), (-0.62, 0.1),
                                (-0.74, 0.52)]), 4)
        P.poly(cap, fill=hcol, ink=INK, w=ol)
        P.poly_in(ell((hc[0] - f * R * 1.0, hc[1]), R * 0.45, R * 1.0), cap, shade(hcol, 0.72), 0.85)
        P.stroke(_L(hc, R, f, [(0.9, -0.5), (0.5, -0.78), (-0.1, -0.88)]), hi, 5 * s)
        P.stroke(_L(hc, R, f, [(0.98, -0.2), (1.06, 0.15), (1.0, 0.42)]), hcol, 4.5 * s)                    # loose strand
    else:                                                                                                    # neat
        cap = crs(_L(hc, R, f, [(-0.98, 0.25), (-1.07, -0.25), (-0.85, -0.82), (-0.2, -1.1), (0.55, -1.03), (0.98, -0.55),
                                (1.03, -0.3), (0.6, -0.5), (0.1, -0.62), (-0.4, -0.5), (-0.62, 0.0), (-0.66, 0.3)]), 4)
        P.poly(cap, fill=hcol, ink=INK, w=ol)
        P.poly_in(ell((hc[0] - f * R * 1.0, hc[1]), R * 0.45, R * 1.0), cap, shade(hcol, 0.72), 0.85)
        P.stroke(_L(hc, R, f, [(0.15, -1.0), (0.05, -0.75), (0.1, -0.6)]), shade(hcol, 0.55), 3 * s)
        P.stroke(_L(hc, R, f, [(0.3, -0.88), (0.75, -0.66)]), hi, 5 * s)


def _hijab(P: Pen, hc, R, s, look: Look, f, ol, t):
    c = look.hijab
    sway = 0.03 * math.sin(t * 1.7)
    outer = crs(_L(hc, R, f, [(-1.12, 0.2), (-1.15, -0.4), (-0.85, -0.95), (-0.1, -1.16), (0.65, -1.02), (1.05, -0.5),
                              (1.12, 0.15), (1.02, 0.8), (0.72 + sway, 1.36), (0.1 + sway, 1.62), (-0.6 + sway, 1.5),
                              (-1.08, 1.1)]), 5)
    P.poly(outer, fill=c, ink=INK, w=ol)
    P.poly_in(ell((hc[0] - f * R * 1.1, hc[1] + R * 0.5), R * 0.55, R * 1.6), outer, shade(c, 0.78), 0.9)
    for pts in ([(0.82, 0.7), (0.55, 1.15), (0.3, 1.42)], [(-0.75, 0.8), (-0.55, 1.25)], [(0.15, 1.0), (0.05, 1.38)]):
        P.stroke(_L(hc, R, f, pts), shade(c, 0.68), 3 * s)
    P.stroke(_L(hc, R, f, [(-0.6, -0.92), (0.0, -1.05), (0.5, -0.94)]), tint(c, 0.35), 5 * s)
    face = ell((hc[0] + f * R * 0.12, hc[1] + R * 0.1), R * 0.8, R * 0.88, n=40)
    P.poly(face, fill=look.skin, ink=INK, w=ol * 0.8)
    P.poly_in(ell((hc[0] - f * R * 0.75, hc[1] + R * 0.1), R * 0.35, R * 1.0), face, shade(look.skin, 0.88), 0.9)
    band = crs(_L(hc, R, f, [(-0.62, -0.42), (-0.2, -0.76), (0.4, -0.78), (0.86, -0.42), (0.8, -0.3), (0.35, -0.6),
                             (-0.2, -0.6), (-0.56, -0.3)]), 4)
    P.poly(band, fill=(236, 222, 196), ink=INK, w=ol * 0.6)                                                 # ciput (inner cap)
    pin = (hc[0] + f * R * 0.62, hc[1] + R * 0.9)
    P.circle(pin, 6 * s, fill=(240, 200, 80), ink=INK, w=2.5 * s)


def _glasses(P: Pen, hc, R, s, f):
    cx, cy = hc[0] + f * R * 0.22, hc[1] + R * 0.1
    for side, k in ((1, 1.0), (-1, 0.82)):
        e = (cx + f * side * R * (0.33 if side == 1 else 0.27), cy - R * 0.1)
        rim = crs([(e[0] - R * 0.25 * k, e[1] - R * 0.2), (e[0] + R * 0.25 * k, e[1] - R * 0.21),
                   (e[0] + R * 0.26 * k, e[1] + R * 0.17), (e[0] - R * 0.26 * k, e[1] + R * 0.18)], 5)
        P.poly(rim, fill=(200, 230, 250), alpha=0.22)
        P.poly_in([(e[0] - R * 0.2, e[1] + R * 0.2), (e[0] - R * 0.02, e[1] - R * 0.25), (e[0] + R * 0.06, e[1] - R * 0.25),
                   (e[0] - R * 0.12, e[1] + R * 0.2)], rim, WHITE, 0.45)
        P.poly(rim, ink=INK, w=4.2 * s)
    P.stroke([(cx + f * R * 0.08, cy - R * 0.16), (cx - f * R * 0.02, cy - R * 0.19)], INK, 4 * s)
    P.stroke([(cx - f * R * 0.5, cy - R * 0.14), (hc[0] - f * R * 0.8, hc[1] + R * 0.02)], INK, 4 * s)


# =============================================================================================== face
def _face(P: Pen, hc, R, s, mood, f, look: Look, look_at, blink_t, talk):
    cx, cy = hc[0] + f * R * 0.22, hc[1] + R * 0.1
    closed = mood == "sleep" or (blink_t is not None and ((blink_t % 3.7) < 0.11 or 1.9 < (blink_t % 7.4) < 2.0))
    lx, ly = look_at
    brow_col = shade(look.hair, 0.9) if look.hair_style != "hijab" else (60, 40, 32)
    fem = look.hair_style in ("bun", "hijab")
    for side in (1, -1):                                                     # 1 = near eye (facing side)
        k = 1.0 if side == 1 else 0.8
        e = (cx + f * side * R * (0.33 if side == 1 else 0.27), cy - R * 0.1)
        rx, ry = R * 0.19 * k, R * 0.26
        if mood == "shock":
            rx, ry = rx * 1.12, ry * 1.12
        inner = -f * side                                                    # x-direction towards the nose
        if closed or mood in ("laugh", "sleep"):
            if mood == "laugh":
                P.stroke([(e[0] - rx, e[1] + 4 * s), (e[0], e[1] - ry * 0.45), (e[0] + rx, e[1] + 4 * s)], INK, 5.5 * s)
            else:
                P.stroke(crs([(e[0] - rx, e[1]), (e[0], e[1] + ry * 0.35), (e[0] + rx, e[1])], 5, False), INK, 5 * s)
        else:
            eye = ell(e, rx, ry, n=32)
            P.poly(eye, fill=WHITE)
            ir = rx * (0.4 if mood == "shock" else 0.66)
            pc = (e[0] + (lx * 0.38 + f * 0.14) * rx, e[1] + ly * 0.3 * ry + (0.1 * ry if mood in ("sad", "cry") else 0.04 * ry))
            P.poly_in(ell(pc, ir, ir * 1.08, n=24), eye, IRIS, 1.0)
            P.poly_in(ell(pc, ir * 0.52, ir * 0.56, n=18), eye, (18, 14, 14), 1.0)
            P.poly_in(ell((pc[0] - ir * 0.35, pc[1] - ir * 0.42), ir * 0.34, ir * 0.34, n=14), eye, WHITE, 1.0)
            P.poly_in(ell((pc[0] + ir * 0.35, pc[1] + ir * 0.4), ir * 0.15, ir * 0.15, n=10), eye, WHITE, 0.9)
            lid = None
            if mood in ("tired", "smirk"):
                lid = (0.15, 0.15) if mood == "tired" else (0.3, 0.3)
            elif mood == "angry":
                lid = (0.15, -0.55)                                          # (outer, inner) lid line height in ry units
            elif mood in ("sad", "cry", "worried"):
                lid = (-0.35, -0.05)
            elif mood == "happy":
                P.poly_in(ell((e[0], e[1] + ry * 1.25), rx * 1.4, ry * 0.65), eye, look.skin, 1.0)
                P.stroke(crs([(e[0] - rx, e[1] + ry * 0.55), (e[0], e[1] + ry * 0.62), (e[0] + rx, e[1] + ry * 0.55)], 4, False),
                         shade(look.skin, 0.6), 2.4 * s)
            if lid is not None:
                yo, yi = e[1] - ry + (1 + lid[0]) * ry * 0.5, e[1] - ry + (1 + lid[1]) * ry * 0.5
                xo, xi = e[0] - inner * rx * 1.3, e[0] + inner * rx * 1.3
                P.poly_in([(xo, e[1] - ry * 2), (xi, e[1] - ry * 2), (xi, yi), (xo, yo)], eye, look.skin, 1.0)
                P.line((xo, yo), (xi, yi), INK, 4.5 * s)
            P.poly(eye, ink=INK, w=3 * s)
            lash = ell(e, rx * 1.02, ry * 1.02, n=32)[17:31]
            P.stroke(lash, INK, 6.2 * s)
            if fem:
                oc = (e[0] - inner * rx * 0.95, e[1] - ry * 0.35)
                P.stroke([oc, (oc[0] - inner * 7 * s, oc[1] - 6 * s)], INK, 4 * s)
        # ---- brows (tapered, inner end thicker)
        by = e[1] - ry - 11 * s
        xin, xout = e[0] + inner * rx * 0.95, e[0] - inner * rx * 1.15
        hin, hout = 0.0, 0.0
        if mood == "angry":
            hin, hout = 10 * s, -4 * s
        elif mood in ("sad", "cry", "worried", "embarrassed"):
            hin, hout = -8 * s, 4 * s
        elif mood == "shock":
            hin, hout = -12 * s, -9 * s
        elif mood in ("happy", "laugh"):
            hin, hout = -4 * s, -2 * s
        elif mood == "smirk":
            hin, hout = (-8 * s, -10 * s) if side == 1 else (3 * s, 2 * s)
        elif mood == "think":
            hin, hout = (-9 * s, -6 * s) if side == 1 else (2 * s, 3 * s)
        a, b = (xin, by + hin), (xout, by + hout)
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - (4 * s if mood not in ("angry",) else 0))
        P.poly(crs([(a[0], a[1] - 4.5 * s), (mid[0], mid[1] - 3.5 * s), (b[0], b[1] - 1 * s), (b[0], b[1] + 1.4 * s),
                    (mid[0], mid[1] + 3 * s), (a[0], a[1] + 4.5 * s)], 3), fill=brow_col)
    # ---- nose (3/4)
    nb = (cx + f * R * 0.12, cy + R * 0.2)
    P.poly_in(ell((nb[0] - f * R * 0.04, nb[1] + R * 0.02), R * 0.09, R * 0.05), ell(nb, R * 0.3, R * 0.3), shade(look.skin, 0.78), 0.8)
    P.stroke(crs([(cx + f * R * 0.08, cy + R * 0.0), (cx + f * R * 0.2, cy + R * 0.17), (cx + f * R * 0.1, cy + R * 0.24)], 5, False),
             shade(look.skin, 0.5), 3.6 * s)
    # ---- cheeks
    blush = 0.5 if mood in ("embarrassed", "laugh", "happy") else 0.2
    for side in (1, -1):
        P.ellipse((cx + f * side * R * (0.44 if side == 1 else 0.36), cy + R * 0.3), R * 0.13 * (1 if side == 1 else 0.8), R * 0.07,
                  fill=(240, 120, 120), alpha=blush)
    # ---- mouth
    mx, my, mw = cx + f * R * 0.06, cy + R * 0.45, R * 0.27
    if look.mustache:
        P.poly(crs([(mx - mw * 1.0, my - R * 0.06), (mx, my - R * 0.15), (mx + mw * 1.0, my - R * 0.06), (mx, my - R * 0.05)], 4),
               fill=look.hair if look.hair_style != "hijab" else INK)
    ok = talk if mood not in ("happy", "laugh", "shock", "sleep") else 0.0

    def open_mouth(w, h, teeth=True, smile=0.0):
        m = crs([(mx - w, my - h * 0.15 - smile * h * 0.3), (mx, my - h * 0.25), (mx + w, my - h * 0.15 - smile * h * 0.3),
                 (mx + w * 0.6, my + h * 0.7), (mx, my + h), (mx - w * 0.6, my + h * 0.7)], 5)
        P.poly(m, fill=MOUTH, ink=INK, w=3.8 * s)
        if teeth:
            P.poly_in([(mx - w * 1.2, my - h), (mx + w * 1.2, my - h), (mx + w * 1.2, my + h * 0.14), (mx - w * 1.2, my + h * 0.14)], m, WHITE, 1.0)
        P.poly_in(ell((mx, my + h * 0.95), w * 0.62, h * 0.42), m, TONGUE, 1.0)
        P.poly(m, ink=INK, w=3.8 * s)

    if ok > 0.06:
        open_mouth(mw * (0.62 - 0.1 * ok), mw * (0.18 + 0.55 * ok), teeth=ok > 0.3)
    elif mood == "happy":
        open_mouth(mw * 0.95, mw * 0.62, smile=1.0)
    elif mood == "laugh":
        open_mouth(mw * 1.12, mw * 0.95, smile=1.0)
    elif mood == "shock":
        m = ell((mx, my + mw * 0.3), mw * 0.48, mw * 0.68, n=24)
        P.poly(m, fill=MOUTH, ink=INK, w=3.8 * s)
        P.poly_in(ell((mx, my + mw * 0.85), mw * 0.35, mw * 0.25), m, TONGUE, 1.0)
        P.poly(m, ink=INK, w=3.8 * s)
    elif mood == "cry":
        open_mouth(mw * 0.7, mw * 0.4, teeth=False, smile=-1.2)
    elif mood == "sad":
        P.stroke(crs([(mx - mw * 0.7, my + mw * 0.35), (mx, my + mw * 0.05), (mx + mw * 0.7, my + mw * 0.35)], 5, False), INK, 5 * s)
    elif mood == "angry":
        m = crs([(mx - mw * 0.85, my - mw * 0.12), (mx + mw * 0.85, my - mw * 0.12), (mx + mw * 0.8, my + mw * 0.3), (mx - mw * 0.8, my + mw * 0.3)], 3)
        P.poly(m, fill=WHITE, ink=INK, w=3.8 * s)
        P.line((mx - mw * 0.8, my + mw * 0.09), (mx + mw * 0.8, my + mw * 0.09), INK, 2.4 * s)
        for k in (-0.4, 0.0, 0.4):
            P.line((mx + k * mw, my - mw * 0.1), (mx + k * mw, my + mw * 0.28), INK, 2 * s)
    elif mood == "smirk":
        P.stroke(crs([(mx - mw * 0.6, my + 2 * s), (mx + f * mw * 0.25, my + 4 * s), (mx + f * mw * 0.85, my - 7 * s)], 5, False), INK, 5 * s)
        P.arc((mx + f * mw * 0.95, my - 4 * s), 5 * s, 0 if f > 0 else 180, 90 if f > 0 else 270, shade(look.skin, 0.55), 2.4 * s)
    elif mood == "embarrassed":
        P.stroke(crs([(mx - mw * 0.7, my), (mx - mw * 0.25, my - 4 * s), (mx + mw * 0.2, my + 3 * s), (mx + mw * 0.7, my - 3 * s)], 5, False),
                 INK, 4.8 * s)
    elif mood == "worried":
        P.stroke(crs([(mx - mw * 0.55, my + 4 * s), (mx - mw * 0.1, my), (mx + mw * 0.3, my + 4 * s), (mx + mw * 0.6, my + 1 * s)], 5, False),
                 INK, 4.8 * s)
    elif mood == "sleep":
        P.poly(ell((mx, my + 2 * s), mw * 0.22, mw * 0.26, n=14), fill=MOUTH, ink=INK, w=3 * s)
    elif mood == "think":
        P.stroke([(mx - mw * 0.45, my + 2 * s), (mx + f * mw * 0.55, my - 3 * s)], INK, 5 * s)
    elif mood == "tired":
        P.stroke([(mx - mw * 0.5, my + 3 * s), (mx + mw * 0.5, my + 3 * s)], INK, 4.8 * s)
    else:                                                                    # neutral: soft smile
        P.stroke(crs([(mx - mw * 0.6, my - 2 * s), (mx, my + 4 * s), (mx + mw * 0.65, my - 3 * s)], 5, False), INK, 5 * s)
    # ---- extras
    if mood in ("worried", "embarrassed", "shock"):
        d = (hc[0] + f * R * 0.98, hc[1] - R * 0.5)
        drop = crs([(d[0], d[1] - 18 * s), (d[0] + 10 * s, d[1] + 3 * s), (d[0], d[1] + 12 * s), (d[0] - 10 * s, d[1] + 3 * s)], 4)
        P.poly(drop, fill=(150, 210, 250), ink=INK, w=3 * s)
        P.line((d[0] - 3 * s, d[1] - 2 * s), (d[0] - 4 * s, d[1] + 5 * s), WHITE, 2.4 * s)
    if mood == "cry":
        for side in (1, -1):
            e = (cx + f * side * R * (0.33 if side == 1 else 0.27), cy - R * 0.1 + R * 0.24)
            P.stroke([e, (e[0] + side * f * 3 * s, e[1] + 26 * s), (e[0] + side * f * 1 * s, e[1] + 46 * s)], (100, 180, 245), 9 * s)
            P.ellipse((e[0], e[1] - 2 * s), R * 0.18, R * 0.06, fill=(140, 205, 250), alpha=0.85)
    if mood == "angry":
        a = (hc[0] - f * R * 0.5, hc[1] - R * 0.78)
        for ang in (0, 90, 180, 270):
            r = math.radians(ang + 45)
            P.arc((a[0] + 9 * s * math.cos(r), a[1] + 9 * s * math.sin(r)), 7 * s, ang + 90, ang + 180, (220, 40, 40), 4.5 * s)
