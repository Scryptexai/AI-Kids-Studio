"""
Stickman ("orang lidi") style prototypes for the possible Knot Theory visual pivot (12-04).
Renders the SAME beat — KT-K1 hook "Muatan dua kali. Jalan rusak 16 kali." — in three candidate looks so the
user can choose one before any pipeline work:

  A  doodle_kertas   2D, off-white paper, black ink lines, ONE accent colour (Bang Lidi / explainer look)
  B  lidi_sinematik  2D, white round-head figure with ink outline on a dark set with one motivated light
                     (the "white head" story-short look)
  C  lidi_3d         our existing 3D renderer + camera grammar, figure built from tubes + a sphere head

Everything is drawn in code (no AI images), so the look is ours and stays consistent across episodes.
Usage: .venv/bin/python tools/stickman_proto.py  -> output/qa/stickman/{A,B,C}_*.png + sheet.jpg
"""
from __future__ import annotations

import math
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "output/qa/stickman"
W, H, SS = 1080, 1920, 2
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
INK = (22, 22, 26)


# ----------------------------------------------------------------------------- 2D figure
def _pt(o, ang_deg, ln):
    a = math.radians(ang_deg)
    return (o[0] + ln * math.sin(a), o[1] + ln * math.cos(a))   # 0 deg = straight down


def ink_line(d, pts, w, col=INK):
    d.line(pts, fill=col, width=w, joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=col)


def stickman(d, x, y_feet, s=1.0, pose=None, mood="worried", head_fill=(255, 255, 255), ink=INK, torso=None,
             headband=None):
    """Round-head stick figure, feet at (x, y_feet). Angles: 0 = down, +ve swings to the right."""
    pose = dict(dict(l_up=-25, l_lo=-5, r_up=40, r_lo=95, hip_l=-12, knee_l=0, hip_r=12, knee_r=0), **(pose or {}))
    lw = int(14 * s * SS)
    leg, arm, body, r = 150 * s * SS, 120 * s * SS, 210 * s * SS, 78 * s * SS
    hip = (x, y_feet - 2 * leg * 0.98)
    neck = (x, hip[1] - body)
    head_c = (x, neck[1] - r * 0.92)
    for hp, kn in (("hip_l", "knee_l"), ("hip_r", "knee_r")):
        k = _pt(hip, pose[hp], leg)
        f = _pt(k, pose[kn] + pose[hp], leg)
        ink_line(d, [hip, k, f], lw, ink)
        d.ellipse([f[0] - lw * 1.6, f[1] - lw * 0.7, f[0] + lw * 1.6, f[1] + lw * 0.7], fill=ink)   # shoe
    if torso:   # optional shirt / vest (one costume colour)
        d.polygon([(neck[0] - 46 * s * SS, neck[1] + 18 * s * SS), (neck[0] + 46 * s * SS, neck[1] + 18 * s * SS),
                   (hip[0] + 40 * s * SS, hip[1]), (hip[0] - 40 * s * SS, hip[1])], fill=torso, outline=ink, width=int(lw * 0.6))
    else:
        ink_line(d, [neck, hip], lw, ink)
    sh = (x, neck[1] + 24 * s * SS)
    for up, lo in (("l_up", "l_lo"), ("r_up", "r_lo")):
        el = _pt(sh, pose[up], arm)
        hd = _pt(el, pose[lo], arm * 0.95)
        ink_line(d, [sh, el, hd], lw, ink)
        d.ellipse([hd[0] - lw, hd[1] - lw, hd[0] + lw, hd[1] + lw], fill=head_fill, outline=ink, width=int(lw * 0.5))
    # head
    d.ellipse([head_c[0] - r, head_c[1] - r, head_c[0] + r, head_c[1] + r], fill=head_fill, outline=ink, width=lw)
    if headband:
        d.chord([head_c[0] - r, head_c[1] - r, head_c[0] + r, head_c[1] + r], 200, 340, fill=headband, outline=ink, width=int(lw * 0.6))
    ex, ey, er = 26 * s * SS, head_c[1] - 4 * s * SS, 9 * s * SS
    for sx in (-1, 1):
        cx = head_c[0] + sx * ex + 10 * s * SS
        d.ellipse([cx - er, ey - er * 1.3, cx + er, ey + er * 1.3], fill=ink)
        if mood == "worried":   # brows tilted up toward the middle
            d.line([(cx - sx * 14 * s * SS, ey - 32 * s * SS), (cx + sx * 12 * s * SS, ey - 22 * s * SS)], fill=ink, width=int(lw * 0.55))
    mx, my = head_c[0] + 10 * s * SS, head_c[1] + 34 * s * SS
    if mood == "worried":
        d.arc([mx - 22 * s * SS, my - 4 * s * SS, mx + 22 * s * SS, my + 26 * s * SS], 200, 340, fill=ink, width=int(lw * 0.55))
    else:
        d.arc([mx - 26 * s * SS, my - 22 * s * SS, mx + 26 * s * SS, my + 12 * s * SS], 20, 160, fill=ink, width=int(lw * 0.55))
    return head_c, r


# ----------------------------------------------------------------------------- 2D props
def doodle_truck(d, x, y_ground, s, ink, cab, box, sack, sag=10, lw=12):
    S = s * SS
    lw = int(lw * SS)
    # chassis
    d.rounded_rectangle([x - 520 * S, y_ground - 150 * S + sag * S, x + 300 * S, y_ground - 110 * S + sag * S], 10 * S, fill=(70, 70, 76), outline=ink, width=lw)
    # cargo box
    d.rounded_rectangle([x - 520 * S, y_ground - 380 * S + sag * S, x + 80 * S, y_ground - 150 * S + sag * S], 14 * S, fill=box, outline=ink, width=lw)
    for k in range(1, 6):
        xx = x - 520 * S + k * 100 * S
        d.line([(xx, y_ground - 370 * S + sag * S), (xx, y_ground - 160 * S + sag * S)], fill=ink, width=int(lw * 0.4))
    # sacks piled ABOVE the box (ODOL)
    rows = [(6, 0), (5, 50), (4, 100), (3, 150)]
    for i, (n, off) in enumerate(rows):
        for j in range(n):
            cx = x - 470 * S + off * S + j * 105 * S
            cy = y_ground - 430 * S - i * 78 * S + sag * S
            d.rounded_rectangle([cx - 55 * S, cy - 40 * S, cx + 55 * S, cy + 40 * S], 30 * S, fill=sack, outline=ink, width=int(lw * 0.7))
            d.line([(cx - 20 * S, cy - 8 * S), (cx + 22 * S, cy - 8 * S)], fill=ink, width=int(lw * 0.35))
    # rope straps over the pile
    for k in range(3):
        xx = x - 430 * S + k * 200 * S
        d.line([(xx, y_ground - 380 * S + sag * S), (xx + 60 * S, y_ground - 700 * S + sag * S)], fill=(180, 40, 40), width=int(lw * 0.5))
    # cab (nose to the right)
    cab_poly = [(x + 100 * S, y_ground - 120 * S), (x + 100 * S, y_ground - 430 * S), (x + 250 * S, y_ground - 430 * S),
                (x + 330 * S, y_ground - 300 * S), (x + 340 * S, y_ground - 120 * S)]
    d.polygon(cab_poly, fill=cab, outline=ink, width=lw)
    d.polygon([(x + 135 * S, y_ground - 300 * S), (x + 135 * S, y_ground - 400 * S), (x + 235 * S, y_ground - 400 * S),
               (x + 295 * S, y_ground - 300 * S)], fill=(190, 225, 240), outline=ink, width=int(lw * 0.7))
    d.ellipse([x + 310 * S, y_ground - 210 * S, x + 345 * S, y_ground - 175 * S], fill=(255, 236, 140), outline=ink, width=int(lw * 0.5))
    # wheels: squashed (bulging tyres = overload)
    for wx in (x - 430 * S, x - 300 * S, x + 220 * S):
        d.ellipse([wx - 72 * S, y_ground - 136 * S, wx + 72 * S, y_ground + 4 * S], fill=(40, 40, 44), outline=ink, width=lw)
        d.ellipse([wx - 28 * S, y_ground - 94 * S, wx + 28 * S, y_ground - 38 * S], fill=(200, 200, 205), outline=ink, width=int(lw * 0.5))


def road_cracks(d, x0, x1, y, S, ink, lw):
    d.line([(x0, y), (x1, y)], fill=ink, width=lw)
    import random
    rnd = random.Random(4)
    for k in range(9):
        cx = x0 + (x1 - x0) * (0.12 + 0.09 * k)
        pts = [(cx, y)]
        for j in range(4):
            pts.append((pts[-1][0] + rnd.uniform(-40, 40) * S, pts[-1][1] + rnd.uniform(18, 40) * S))
        d.line(pts, fill=ink, width=int(lw * 0.45), joint="curve")


def big_label(d, text, xy, size, fill, stroke=None, sw=0, anchor="mm"):
    f = ImageFont.truetype(FONT, int(size * SS))
    d.text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=int(sw * SS), stroke_fill=stroke)


# ----------------------------------------------------------------------------- A: doodle on paper
def style_a() -> Image.Image:
    im = Image.new("RGB", (W * SS, H * SS), (250, 247, 240))
    d = ImageDraw.Draw(im)
    for k in range(0, H * SS, 64 * SS):   # faint notebook lines
        d.line([(0, k), (W * SS, k)], fill=(232, 228, 218), width=2 * SS)
    acc = (245, 158, 11)
    yg = 1080 * SS
    road_cracks(d, 40 * SS, 1040 * SS, yg + 8 * SS, SS, INK, 10 * SS)
    doodle_truck(d, 700 * SS, yg, 0.85, INK, acc, (255, 255, 255), (236, 222, 190), lw=9)
    stickman(d, 250 * SS, 1720 * SS, s=1.55, mood="worried", torso=None,
             pose=dict(l_up=-35, l_lo=-150, r_up=40, r_lo=150, hip_l=-10, hip_r=10))
    big_label(d, "2x", (560 * SS, 330 * SS), 120, INK)
    big_label(d, "16x", (790 * SS, 1420 * SS), 190, acc, INK, 6)
    return im.resize((W, H), Image.LANCZOS)


# ----------------------------------------------------------------------------- B: cinematic white-head
def style_b() -> Image.Image:
    im = Image.new("RGB", (W * SS, H * SS), (0, 0, 0))
    d = ImageDraw.Draw(im)
    for yy in range(H * SS):   # night sky -> asphalt gradient
        t = yy / (H * SS)
        c = (int(18 + 20 * t), int(22 + 16 * t), int(34 + 6 * t))
        d.line([(0, yy), (W * SS, yy)], fill=c)
    yg = 1080 * SS
    d.rectangle([0, yg, W * SS, H * SS], fill=(34, 34, 40))
    # one motivated light: street lamp cone
    glow = Image.new("L", im.size, 0)
    gd = ImageDraw.Draw(glow)
    gd.polygon([(620 * SS, 260 * SS), (60 * SS, H * SS), (1080 * SS, H * SS)], fill=120)
    glow = glow.filter(ImageFilter.GaussianBlur(60 * SS))
    im = Image.composite(Image.new("RGB", im.size, (255, 196, 120)), im, glow.point(lambda v: int(v * 0.55)))
    d = ImageDraw.Draw(im)
    d.line([(620 * SS, 250 * SS), (620 * SS, yg - 700 * SS)], fill=(70, 70, 78), width=14 * SS)
    d.ellipse([590 * SS, 230 * SS, 650 * SS, 280 * SS], fill=(255, 230, 170))
    ink = (12, 12, 14)
    road_cracks(d, 40 * SS, 1040 * SS, yg + 8 * SS, SS, (10, 10, 12), 10 * SS)
    doodle_truck(d, 700 * SS, yg, 0.85, ink, (217, 119, 6), (90, 90, 98), (150, 130, 100), lw=8)
    stickman(d, 250 * SS, 1720 * SS, s=1.55, mood="worried", ink=ink, torso=(245, 158, 11),
             pose=dict(l_up=-35, l_lo=-150, r_up=40, r_lo=150, hip_l=-10, hip_r=10))
    for k in range(60):   # dust in the light
        import random
        r = random.Random(k)
        x, y = r.uniform(150, 950) * SS, r.uniform(400, 1250) * SS
        d.ellipse([x, y, x + 5 * SS, y + 5 * SS], fill=(255, 220, 170))
    big_label(d, "16x", (790 * SS, 1420 * SS), 190, (245, 158, 11), (0, 0, 0), 6)
    return im.resize((W, H), Image.LANCZOS)


# ----------------------------------------------------------------------------- C: 3D stick figure
def style_c() -> Image.Image:
    import numpy as np
    from src.knot_v8_scenes import M, sp, tb
    from src.knot_v9_scenes import ground
    from src.knot_v12_scenes import truck12
    from src.renderer3d import SceneRenderer

    def stick3d(pos, s=1.0, col="#F8FAFC", ink="#111827", shirt=None):
        x, y, z = pos
        k = s
        leg, body, arm, r = 0.42 * k, 0.55 * k, 0.34 * k, 0.21 * k
        hip = (x, y + 2 * leg, z)
        neck = (x, hip[1] + body, z)
        hc = (x, neck[1] + r * 0.95, z)
        lr = 0.035 * k
        parts = [
            tb([hip, (x - 0.10 * k, y + leg, z + 0.02), (x - 0.16 * k, y + 0.02, z)], lr, ink),
            tb([hip, (x + 0.10 * k, y + leg, z - 0.02), (x + 0.16 * k, y + 0.02, z)], lr, ink),
            tb([neck, hip], lr * (2.6 if shirt else 1.0), shirt or ink),
            tb([(x, neck[1] - 0.05 * k, z), (x - 0.24 * k, neck[1] - 0.25 * k, z + 0.05), (x - 0.12 * k, neck[1] + 0.12 * k, z + 0.16)], lr, ink),
            tb([(x, neck[1] - 0.05 * k, z), (x + 0.24 * k, neck[1] - 0.25 * k, z + 0.05), (x + 0.12 * k, neck[1] + 0.12 * k, z + 0.16)], lr, ink),
            sp(r, col, pos=hc, sub=3, rough=0.4),
            sp(0.028 * k, ink, pos=(x - 0.07 * k, hc[1] + 0.02 * k, z + r * 0.93)),
            sp(0.028 * k, ink, pos=(x + 0.07 * k, hc[1] + 0.02 * k, z + r * 0.93)),
            tb([(x - 0.09 * k, hc[1] - 0.08 * k, z + r * 0.9), (x, hc[1] - 0.055 * k, z + r * 0.98), (x + 0.09 * k, hc[1] - 0.08 * k, z + r * 0.9)], 0.012 * k, ink),
            tb([(x - 0.12 * k, hc[1] + 0.10 * k, z + r * 0.85), (x - 0.04 * k, hc[1] + 0.12 * k, z + r * 0.92)], 0.012 * k, ink),
            tb([(x + 0.04 * k, hc[1] + 0.12 * k, z + r * 0.92), (x + 0.12 * k, hc[1] + 0.10 * k, z + r * 0.85)], 0.012 * k, ink),
        ]
        return M(*parts)

    scene = M(ground("#3F4A3A"), tb([(-6, 0.01, 0.9), (6, 0.01, 0.9)], 0.02, "#E5E7EB"),
              truck12((0.9, 0.0, -1.2), load=1.0, sag=0.6), stick3d((-0.75, 0.0, 1.1), s=1.25, shirt="#F59E0B"))
    r = SceneRenderer(out_w=W, out_h=H, ssaa=1.0, shadow_res=1024)
    rgb = r.render(scene, cam_pos=(-0.2, 1.05, 4.6), cam_target=(0.1, 1.0, 0.0), fov_x_deg=56,
                   bg_top=(0.20, 0.17, 0.12), bg_bot=(0.55, 0.45, 0.30))
    im = Image.fromarray(np.asarray(rgb))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, 170)
    d.text((790, 1420), "16x", font=f, fill=(245, 158, 11), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
    return im


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    ims = {"A_doodle_kertas": style_a(), "B_lidi_sinematik": style_b(), "C_lidi_3d": style_c()}
    for k, im in ims.items():
        im.save(OUT / f"{k}.png")
    tw = 360
    th = int(tw * 16 / 9)
    sheet = Image.new("RGB", (tw * 3 + 40, th + 70), (8, 12, 22))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(FONT, 22)
    for i, (k, im) in enumerate(ims.items()):
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (10 + i * (tw + 10), 10))
        d.text((10 + i * (tw + 10), th + 22), k.replace("_", " "), font=f, fill=(226, 232, 240))
    sheet.save(OUT / "sheet.jpg", quality=90)
    print(OUT / "sheet.jpg")


if __name__ == "__main__":
    main()
