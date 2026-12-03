"""
Knot Theory V12 — recognisable hero-model library (`src/knot_v12_models.py`).

Rule (docs/STANDAR_V12_BENTUK_JELAS.md): every hero object must be nameable at 360 px WITHOUT its label.
So every model below carries >= 3 "signature features" — the details a viewer uses to recognise the real
thing (a speaker is a box *with a cone, a dust cap, a tweeter horn and metal corners*; a generator is a
block *with a radiator grille, an exhaust stack and a control panel*). No abstract cubes for quantities.

Conventions: Y up, model sits on y = 0, centred on x = z = 0. Fixed objects face +Z (toward the default
camera); vehicles face +X (same as `knot_v4_models.heavy_truck`). Units ~ metres / 2 (a person ~0.9 tall).
Every builder returns one `Mesh`; `MODELS` maps a name -> zero-arg builder for the gallery QA tool.
"""

from __future__ import annotations

import math
from typing import Callable, Dict, List, Sequence, Tuple

from src.knot_shapes import (
    circle_poly,
    extrude,
    grille,
    lathe,
    rbox,
    ring_poly,
    slab,
    smooth_closed,
    torus,
)
from src.knot_v8_scenes import M, bx, cy, sp, tb
from src.renderer3d import Mesh

Vec = Tuple[float, float, float]
PI = math.pi

BLACK = "#16181D"
STEEL = "#A8B0BA"
DARK_STEEL = "#4B5563"
GLASS = "#7DD3FC"
RUBBER = "#1F2023"


# =============================================================================
# Shared parts
# =============================================================================
def wheel(r: float = 0.17, w: float = 0.11, pos: Vec = (0.0, 0.0, 0.0), axis: str = "z", rim_hx=STEEL) -> Mesh:
    """Tyre (torus + tread blocks) + dished rim + hub nuts. Axis 'z' = rolls along X."""
    tr = w * 0.5
    parts = [
        torus(r - tr * 0.75, tr, RUBBER, seg=24, sides=8),
        lathe([(r * 0.62, -w * 0.42), (r * 0.66, -w * 0.30), (r * 0.40, -w * 0.18), (r * 0.18, -w * 0.22),
               (r * 0.18, w * 0.05)], rim_hx, seg=20, rough=0.25),
        cy(r * 0.12, r * 0.12, w * 0.5, DARK_STEEL, pos=(0, -w * 0.05, 0), seg=10),
    ]
    for k in range(16):                           # tread blocks — the cue that says "tyre", not "donut"
        a = 2 * PI * k / 16
        parts.append(bx(0.022 * r / 0.17, w * 0.8, 0.028 * r / 0.17, RUBBER, pos=(r * 0.97 * math.cos(a), 0, r * 0.97 * math.sin(a)),
                        rot=(0, -a, 0), bevel=0.004))
    for k in range(5):
        a = 2 * PI * k / 5
        parts.append(sp(r * 0.035, "#E5E7EB", pos=(r * 0.25 * math.cos(a), -w * 0.24, r * 0.25 * math.sin(a))))
    m = M(parts)                                   # built around +Y
    if axis == "z":
        m = m.transformed(rot=(PI / 2, 0, 0))      # axle along Z
    elif axis == "x":
        m = m.transformed(rot=(0, 0, PI / 2))
    return m.transformed(pos=pos)


def seven_seg(text: str, h: float, hx: str, pos: Vec = (0.0, 0.0, 0.0), emit: float = 2.4, depth: float = 0.02,
              rot: Vec = (0.0, 0.0, 0.0)) -> Mesh:
    """Digits 0-9, '%', 'x', '+', '-', '.' as glowing 7-segment bars in the XY plane (centred)."""
    segs = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc",
            "7": "abc", "8": "abcdefg", "9": "abcdfg", "-": "g", "+": "g|", "x": "X", "%": "%", ".": "."}
    w = h * 0.55
    t = h * 0.12
    gap = w * 0.45
    parts: List[Mesh] = []
    xs = 0.0
    for ch in text:
        if ch == " ":
            xs += w * 0.6
            continue
        code = segs.get(ch, "")
        cx = xs + w * 0.5
        bars = {
            "a": (cx, h * 0.5, w, t), "g": (cx, 0.0, w, t), "d": (cx, -h * 0.5, w, t),
            "f": (cx - w * 0.5, h * 0.25, t, h * 0.5), "b": (cx + w * 0.5, h * 0.25, t, h * 0.5),
            "e": (cx - w * 0.5, -h * 0.25, t, h * 0.5), "c": (cx + w * 0.5, -h * 0.25, t, h * 0.5),
        }
        for s in code:
            if s in bars:
                x, y, bw, bh = bars[s]
                parts.append(bx(bw, bh, depth, hx, pos=(x, y, 0), bevel=t * 0.3, emit=emit))
        if "|" in code:
            parts.append(bx(t, w, depth, hx, pos=(cx, 0, 0), bevel=t * 0.3, emit=emit))
        if "X" in code:
            for s in (1, -1):
                parts.append(bx(w * 1.2, t, depth, hx, pos=(cx, 0, 0), rot=(0, 0, s * 0.8), bevel=t * 0.3, emit=emit))
        if "%" in code:
            parts.append(bx(w * 1.25, t, depth, hx, pos=(cx, 0, 0), rot=(0, 0, 1.1), bevel=t * 0.3, emit=emit))
            parts.append(torus(w * 0.17, t * 0.4, hx, pos=(cx - w * 0.3, h * 0.3, 0), rot=(PI / 2, 0, 0), emit=emit))
            parts.append(torus(w * 0.17, t * 0.4, hx, pos=(cx + w * 0.3, -h * 0.3, 0), rot=(PI / 2, 0, 0), emit=emit))
        if "." in code:
            parts.append(bx(t, t, depth, hx, pos=(xs + t, -h * 0.5, 0), bevel=t * 0.3, emit=emit))
            xs -= w * 0.6
        xs += w + gap
    total = xs - gap
    return M(parts).transformed(pos=(-total * 0.5, 0, 0)).transformed(rot=rot).transformed(pos=pos)


# =============================================================================
# Vehicles (face +X)
# =============================================================================
def truck_cab(col: str = "#F59E0B", pos: Vec = (0.0, 0.0, 0.0), s: float = 1.0) -> Mesh:
    """Cab-over truck cab: windscreen, side window, grille, headlights, bumper, mirrors, steps."""
    p = [
        rbox(0.55, 0.62, 0.70, col, pos=(0.0, 0.55, 0.0), r=0.06),
        rbox(0.04, 0.24, 0.58, "#1E3A5F", pos=(0.28, 0.70, 0.0), r=0.02, rough=0.15),        # windscreen
        rbox(0.30, 0.20, 0.04, "#1E3A5F", pos=(0.05, 0.70, 0.35), r=0.02, rough=0.15),      # side windows
        rbox(0.30, 0.20, 0.04, "#1E3A5F", pos=(0.05, 0.70, -0.35), r=0.02, rough=0.15),
        grille(0.46, 0.16, 5, DARK_STEEL, pos=(0.285, 0.38, 0.0), rot=(0, PI / 2, 0), bar=0.018),
        rbox(0.08, 0.10, 0.76, "#374151", pos=(0.29, 0.20, 0.0), r=0.02),                   # bumper
        bx(0.03, 0.07, 0.11, "#FEF9C3", pos=(0.30, 0.31, 0.25), emit=2.0),                 # headlights
        bx(0.03, 0.07, 0.11, "#FEF9C3", pos=(0.30, 0.31, -0.25), emit=2.0),
        bx(0.03, 0.12, 0.05, "#111827", pos=(0.30, 0.74, 0.40)),                          # mirrors
        bx(0.03, 0.12, 0.05, "#111827", pos=(0.30, 0.74, -0.40)),
        bx(0.16, 0.03, 0.08, DARK_STEEL, pos=(0.12, 0.26, 0.37)),                        # step
        wheel(0.17, 0.12, pos=(0.08, 0.17, 0.33)),
        wheel(0.17, 0.12, pos=(0.08, 0.17, -0.33)),
    ]
    return M(p).transformed(scale=s).transformed(pos=pos)


def chassis(length: float, pos: Vec = (0.0, 0.0, 0.0), axles: Sequence[float] = (), r: float = 0.17) -> Mesh:
    p = [bx(length, 0.08, 0.50, "#1F2937", pos=(-length * 0.5, 0.26, 0.0))]
    for ax in axles:
        p += [wheel(r, 0.12, pos=(ax, r, 0.33)), wheel(r, 0.12, pos=(ax, r, -0.33)),
              cy(0.03, 0.03, 0.66, DARK_STEEL, pos=(ax, r, 0), rot=(PI / 2, 0, 0))]
    return M(p).transformed(pos=pos)


def overloaded_truck(load: float = 1.0, pos: Vec = (0.0, 0.0, 0.0), col: str = "#F59E0B", sag: float = 0.0) -> Mesh:
    """Cargo truck with sacks piled ABOVE the box (ODOL = over-dimension): straps, bulging tarp, sagging springs."""
    p = [truck_cab(col), chassis(1.75, pos=(-0.28, -sag * 0.05, 0), axles=(-1.20, -1.62))]
    box_h = 0.55
    p.append(rbox(1.70, box_h, 0.74, "#E5E7EB", pos=(-1.15, 0.30 + box_h * 0.5, 0.0), r=0.03))
    for k in range(6):                                   # box ribs
        p.append(bx(0.03, box_h, 0.76, "#CBD5E1", pos=(-0.40 - k * 0.30, 0.30 + box_h * 0.5, 0.0)))
    layers = max(1, int(round(1 + 3 * load)))
    for L in range(layers):                              # sacks (rounded pillows) stacked over the top
        for i in range(5):
            for j in range(2):
                x = -0.45 - i * 0.30 + (0.08 if L % 2 else 0.0)
                y = 0.30 + box_h + 0.09 + L * 0.15
                z = -0.18 + j * 0.36
                hue = ("#C8A165", "#B98E52", "#D6B47A")[(i + j + L) % 3]           # burlap karung
                p.append(rbox(0.28, 0.15, 0.34, hue, pos=(x, y, z), r=0.072, rough=0.9))
                p.append(bx(0.03, 0.155, 0.345, "#8B6A3A", pos=(x - 0.11, y, z), bevel=0.01))   # tied end
    top = 0.30 + box_h + 0.09 + (layers - 1) * 0.15 + 0.08
    for xk in (-0.55, -1.15, -1.75):                     # tie-down straps over the pile
        p.append(tb([(xk, 0.32, 0.38), (xk, top, 0.30), (xk, top + 0.02, 0.0), (xk, top, -0.30), (xk, 0.32, -0.38)],
                    0.012, "#F8FAFC", sides=5))
    return M(p).transformed(pos=pos)


def dump_truck_coal(pos: Vec = (0.0, 0.0, 0.0), fill: float = 1.0) -> Mesh:
    """Tipper truck with a heaped load of black coal lumps."""
    p = [truck_cab("#DC2626"), chassis(1.6, pos=(-0.28, 0, 0), axles=(-1.1, -1.5))]
    bed = [(-0.80, 0.0), (0.80, 0.0), (0.88, 0.42), (-0.88, 0.42)]
    p.append(extrude(bed, 0.76, "#6B7280", pos=(-1.10, 0.33, 0.0), rough=0.6))
    for k in range(4):
        p.append(bx(0.04, 0.40, 0.78, "#4B5563", pos=(-0.55 - k * 0.38, 0.54, 0.0)))
    p.append(coal_heap(1.5, 0.30 * fill + 0.05, 0.62, pos=(-1.10, 0.74, 0.0), n=55))
    return M(p).transformed(pos=pos)


def coal_heap(w: float = 1.0, h: float = 0.4, d: float = 0.8, pos: Vec = (0.0, 0.0, 0.0), n: int = 60, seed: int = 3) -> Mesh:
    """Heap of irregular coal lumps (faceted dark spheres, glossy)."""
    import random
    rnd = random.Random(seed)
    p = []
    for _ in range(n):
        u, v = rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5)
        hh = h * max(0.0, 1.0 - (2 * abs(u)) ** 2) * max(0.0, 1.0 - (2 * abs(v)) ** 2)
        r = rnd.uniform(0.05, 0.09) * (w / 1.0) ** 0.3
        p.append(sp(r, rnd.choice(("#0B0B0D", "#1C1C21", "#2A2A31")), pos=(u * w, rnd.uniform(0, hh), v * d),
                    sub=0, rough=0.25))
    return M(p).transformed(pos=pos)


# =============================================================================
# Audio (sound horeg)
# =============================================================================
def speaker_cabinet(w: float = 0.50, h: float = 0.78, d: float = 0.42, pos: Vec = (0.0, 0.0, 0.0),
                    pump: float = 0.0, woofers: int = 1) -> Mesh:
    """PA speaker (taller than wide): metal mesh grille band, grey paper cone with ribbed rings + bulging dust
    cap, rubber surround, flared tweeter horn on top, steel corners, handles. Reads 'speaker', not 'washer'."""
    p = [rbox(w, h, d, BLACK, pos=(0, h * 0.5, 0), r=0.02, rough=0.75)]
    fz = d * 0.5
    if woofers == 1:
        centres, cone_r = [(0.0, h * 0.36)], w * 0.40
    else:
        centres, cone_r = [(0.0, h * 0.27), (0.0, h * 0.73)], min(w * 0.40, h * 0.22)
    for cx, cyy in centres:
        bulge = 0.025 * pump
        p += [
            torus(cone_r * 0.96, cone_r * 0.08, "#1C1D22", pos=(cx, cyy, fz + 0.004), rot=(PI / 2, 0, 0), seg=28),
            lathe([(cone_r * 0.90, 0.0), (cone_r * 0.62, -0.035 + bulge), (cone_r * 0.32, -0.055 + bulge)],
                  "#8B8F99", pos=(cx, cyy, fz + 0.010), rot=(-PI / 2, 0, 0), seg=28, cap_bottom=False, cap_top=False,
                  rough=0.9),                                                                   # grey paper cone
            torus(cone_r * 0.62, 0.006, "#6B6F79", pos=(cx, cyy, fz - 0.025 + bulge), rot=(PI / 2, 0, 0), seg=24),
            lathe([(cone_r * 0.32, 0.0), (cone_r * 0.27, 0.035), (cone_r * 0.14, 0.06), (0.0, 0.065)], "#2A2C33",
                  pos=(cx, cyy, fz - 0.055 + bulge), rot=(PI / 2, 0, 0), seg=20, rough=0.2),    # dust cap dome
            torus(cone_r * 1.05, 0.014, STEEL, pos=(cx, cyy, fz + 0.008), rot=(PI / 2, 0, 0), seg=28, rough=0.2),
        ]
        for k in range(4):                                                                       # mounting bolts
            a = PI / 4 + k * PI / 2
            p.append(sp(0.012, STEEL, pos=(cx + cone_r * 1.12 * math.cos(a), cyy + cone_r * 1.12 * math.sin(a), fz + 0.01), sub=0))
    if woofers == 1:                                       # tweeter: flared horn mouth with throat
        p.append(rbox(w * 0.78, h * 0.20, 0.02, "#2B2D33", pos=(0, h * 0.82, fz + 0.005), r=0.015))
        mouth = [(-w * 0.34, -h * 0.07), (w * 0.34, -h * 0.07), (w * 0.38, h * 0.08), (-w * 0.38, h * 0.08)]
        p.append(extrude(mouth, 0.03, "#3A3D45", pos=(0, h * 0.82, fz + 0.015), side_hx="#202227"))
        p.append(extrude([(-w * 0.12, -h * 0.025), (w * 0.12, -h * 0.025), (w * 0.12, h * 0.025), (-w * 0.12, h * 0.025)],
                         0.02, "#0B0B0D", pos=(0, h * 0.82, fz + 0.032)))
        for k in range(5):
            p.append(bx(0.006, h * 0.13, 0.01, "#55595F", pos=(-w * 0.24 + k * w * 0.12, h * 0.82, fz + 0.034)))
        p.append(rbox(w * 0.55, 0.03, 0.02, "#0E0F12", pos=(0, h * 0.07, fz + 0.01), r=0.01))     # bass port
    for sx in (-1, 1):                                    # steel corner protectors
        for sy in (0, 1):
            p.append(bx(0.06, 0.06, 0.06, STEEL, pos=(sx * (w * 0.5 - 0.015), 0.015 + sy * (h - 0.03), fz - 0.015),
                        bevel=0.012, rough=0.2))
        p.append(rbox(0.02, 0.05, 0.16, "#0E0F12", pos=(sx * w * 0.5, h * 0.62, 0), r=0.01))   # handle recess
    return M(p).transformed(pos=pos)


def speaker_wall(cols: int = 4, rows: int = 5, pos: Vec = (0.0, 0.0, 0.0), pump: float = 0.0, cell: float = 0.42) -> Mesh:
    """Stacked wall of cabinets (the 'sound horeg' tower), steel frame + LED strip on top."""
    p = []
    for r in range(rows):
        for c in range(cols):
            woof = 2 if r < 2 else 1                      # bass bins at the bottom, mid-highs on top
            p.append(speaker_cabinet(cell * 0.98, cell * 1.38, cell * 0.8, pump=pump * (1.0 if woof == 2 else 0.4),
                                     woofers=woof, pos=((c - (cols - 1) * 0.5) * cell, r * cell * 1.4, 0.0)))
    W, H = cols * cell, rows * cell * 1.4
    for sx in (-1, 1):
        p.append(bx(0.035, H + 0.1, 0.035, DARK_STEEL, pos=(sx * (W * 0.5 + 0.03), (H + 0.1) * 0.5, cell * 0.42)))
    p.append(bx(W + 0.1, 0.035, 0.035, DARK_STEEL, pos=(0, H + 0.08, cell * 0.42)))
    for k in range(cols * 3):
        hue = ("#F472B6", "#22D3EE", "#A78BFA")[k % 3]
        p.append(sp(0.025, hue, pos=(-W * 0.5 + (k + 0.5) * W / (cols * 3), H + 0.12, cell * 0.42), emit=3.0, sub=0))
    return M(p).transformed(pos=pos)


def horeg_truck(pos: Vec = (0.0, 0.0, 0.0), pump: float = 0.0, cols: int = 4, rows: int = 3) -> Mesh:
    """Flatbed truck carrying a speaker wall taller than the cab (faces +X; wall faces +Z side)."""
    p = [truck_cab("#7C3AED"), chassis(1.9, pos=(-0.28, 0, 0), axles=(-1.25, -1.70)),
         bx(1.9, 0.06, 0.78, "#374151", pos=(-1.23, 0.33, 0))]
    wall = speaker_wall(cols, rows, pump=pump, cell=0.36).transformed(rot=(0, PI / 2, 0))
    p.append(wall.transformed(pos=(-1.23, 0.36, 0.0)))
    p.append(diesel_generator(s=0.45, pos=(-2.05, 0.36, 0.0)))
    return M(p).transformed(pos=pos)


def sound_level_meter(reading: str = "135", pos: Vec = (0.0, 0.0, 0.0), s: float = 1.0, warn: bool = True) -> Mesh:
    """Handheld sound-level meter: tapered body, foam mic ball, glowing LCD reading, buttons, 'dB' bar."""
    body = [(-0.11, 0.0), (0.11, 0.0), (0.14, 0.55), (0.10, 0.70), (-0.10, 0.70), (-0.14, 0.55)]
    lcd_hx = "#F87171" if warn else "#4ADE80"
    p = [
        extrude(body, 0.07, "#F1F5F9", side_hx="#CBD5E1", rough=0.4),
        cy(0.035, 0.05, 0.10, "#334155", pos=(0, 0.75, 0)),
        sp(0.075, "#1E293B", pos=(0, 0.86, 0), sub=2, rough=0.95),                      # foam windscreen
        rbox(0.20, 0.14, 0.012, "#0B1220", pos=(0, 0.46, 0.036), r=0.01, rough=0.1),
        seven_seg(reading, 0.065, lcd_hx, pos=(0.0, 0.47, 0.045), emit=2.6, depth=0.006),
        bx(0.14, 0.012, 0.006, lcd_hx, pos=(0, 0.405, 0.045), emit=1.6),
    ]
    for k, hue in enumerate(("#EF4444", "#22C55E", "#3B82F6")):
        p.append(cy(0.018, 0.018, 0.02, hue, pos=(-0.06 + k * 0.06, 0.28, 0.04), rot=(PI / 2, 0, 0), seg=10))
    p.append(rbox(0.16, 0.10, 0.01, "#CBD5E1", pos=(0, 0.13, 0.037), r=0.01))
    return M(p).transformed(scale=s).transformed(pos=pos)


def ear(pos: Vec = (0.0, 0.0, 0.0), s: float = 1.0, skin: str = "#E8B48A", cut: bool = False) -> Mesh:
    """Outer ear seen from the side: helix rim, antihelix, concha bowl, lobe, canal (+ optional eardrum)."""
    outline = smooth_closed([(0.00, 0.42), (0.16, 0.40), (0.26, 0.28), (0.27, 0.10), (0.20, -0.04),
                             (0.14, -0.18), (0.14, -0.30), (0.06, -0.40), (-0.06, -0.36), (-0.08, -0.22),
                             (-0.12, 0.02), (-0.13, 0.24), (-0.08, 0.36)], 2)
    darker = "#C98B62"
    p = [
        extrude(outline, 0.06, skin, side_hx=darker, rough=0.7),
        tb([(-0.06, 0.32, 0.04), (0.08, 0.36, 0.045), (0.20, 0.26, 0.045), (0.22, 0.10, 0.045),
            (0.15, -0.04, 0.045), (0.10, -0.18, 0.045)], 0.03, skin, sides=8),            # helix rim
        tb([(0.02, 0.24, 0.035), (0.12, 0.20, 0.04), (0.14, 0.06, 0.04), (0.07, -0.08, 0.04)], 0.022, skin, sides=8),
        lathe([(0.0, -0.03), (0.07, -0.02), (0.10, 0.02)], darker, pos=(0.02, -0.02, 0.035), rot=(PI / 2, 0, 0),
              seg=20, cap_top=False),                                                         # concha bowl
        sp(0.035, "#5B3A29", pos=(0.0, -0.02, 0.02), sub=1),                                  # canal opening
        sp(0.07, skin, pos=(0.04, -0.33, 0.02), sub=2),                                       # lobe
        sp(0.03, skin, pos=(-0.07, -0.05, 0.05), sub=1),                                      # tragus
    ]
    if cut:
        p.append(tb([(0.0, -0.02, 0.0), (-0.08, -0.03, -0.15), (-0.20, -0.02, -0.25)], 0.035, "#B7795A", sides=10))
        p.append(cy(0.06, 0.06, 0.01, "#F9A8D4", pos=(-0.22, -0.02, -0.27), rot=(PI / 2, 0, 0.6), seg=18, alpha=0.9))
    return M(p).transformed(scale=s).transformed(pos=pos)


# =============================================================================
# Money / cost
# =============================================================================
def banknote(pos: Vec = (0.0, 0.0, 0.0), yaw: float = 0.0, col: str = "#E11D48") -> Mesh:
    """Rp100.000-style note (red): paper, white margin, portrait oval, value block, security stripe."""
    w, d = 0.50, 0.24
    p = [bx(w, 0.006, d, "#F8FAFC", pos=(0, 0.003, 0), bevel=0.002),
         bx(w * 0.93, 0.007, d * 0.86, col, pos=(0, 0.004, 0), bevel=0.002),
         cy(0.06, 0.06, 0.008, "#FECDD3", pos=(-0.11, 0.005, 0), seg=16),
         bx(0.10, 0.008, 0.05, "#9F1239", pos=(0.15, 0.005, -0.06), bevel=0.002),
         bx(0.012, 0.008, d * 0.86, "#94A3B8", pos=(0.04, 0.005, 0), bevel=0.001)]
    return M(p).transformed(rot=(0, yaw, 0)).transformed(pos=pos)


def money_bundle(pos: Vec = (0.0, 0.0, 0.0), yaw: float = 0.0, notes: int = 12) -> Mesh:
    """A bank bundle: stacked notes with a paper band."""
    p = [banknote(pos=(0, k * 0.007, 0), yaw=0.03 * math.sin(k * 1.7)) for k in range(notes)]
    hgt = notes * 0.007 + 0.006
    p.append(bx(0.07, hgt + 0.004, 0.25, "#FDE68A", pos=(0, hgt * 0.5, 0), bevel=0.002))
    return M(p).transformed(rot=(0, yaw, 0)).transformed(pos=pos)


def money_pile(n: int = 9, pos: Vec = (0.0, 0.0, 0.0), seed: int = 2) -> Mesh:
    import random
    rnd = random.Random(seed)
    p = []
    for k in range(n):
        layer = int(math.sqrt(k))
        p.append(money_bundle(pos=(rnd.uniform(-0.35, 0.35), layer * 0.095, rnd.uniform(-0.25, 0.25)),
                              yaw=rnd.uniform(-0.6, 0.6)))
    return M(p).transformed(pos=pos)


def coin(pos: Vec = (0.0, 0.0, 0.0), r: float = 0.08, hx: str = "#EAB308", rot: Vec = (0.0, 0.0, 0.0)) -> Mesh:
    t = r * 0.18
    return lathe([(r, 0.0), (r, t), (r * 0.86, t), (r * 0.84, t * 0.8), (r * 0.5, t * 1.05), (0.0, t * 1.05)], hx,
                 seg=24, rough=0.25, pos=pos, rot=rot)


# =============================================================================
# Energy / nuclear
# =============================================================================
def diesel_generator(pos: Vec = (0.0, 0.0, 0.0), s: float = 1.0, running: float = 1.0, flooded: float = 0.0) -> Mesh:
    """Backup diesel generator set on a skid (faces +Z): radiator+fan, engine, alternator, panel, exhaust."""
    eng = "#EAB308"
    p = [
        bx(1.30, 0.06, 0.08, "#1F2937", pos=(0, 0.03, 0.22)), bx(1.30, 0.06, 0.08, "#1F2937", pos=(0, 0.03, -0.22)),
        rbox(1.20, 0.10, 0.50, "#374151", pos=(0, 0.11, 0), r=0.02),                       # fuel tank base
        rbox(0.12, 0.46, 0.50, DARK_STEEL, pos=(0.56, 0.39, 0), r=0.02),                  # radiator frame
        grille(0.40, 0.40, 9, "#9CA3AF", pos=(0.625, 0.39, 0), rot=(0, PI / 2, 0), bar=0.016),
        torus(0.15, 0.012, "#111827", pos=(0.63, 0.39, 0), rot=(0, 0, PI / 2)),
        rbox(0.58, 0.36, 0.40, eng, pos=(0.15, 0.36, 0), r=0.04),                          # engine block
        rbox(0.50, 0.08, 0.30, "#CA8A04", pos=(0.15, 0.58, 0), r=0.02),                   # valve cover
        cy(0.17, 0.17, 0.40, "#475569", pos=(-0.33, 0.36, 0), rot=(0, 0, PI / 2), seg=20),  # alternator
        grille(0.34, 0.28, 6, "#334155", pos=(-0.33, 0.36, 0.172), vertical=True, bar=0.014),
        rbox(0.20, 0.30, 0.06, "#111827", pos=(-0.50, 0.62, 0.20), r=0.02),               # control panel
    ]
    for k in range(4):                                    # cylinders / injector bumps on the head
        p.append(cy(0.035, 0.035, 0.05, "#A16207", pos=(-0.03 + k * 0.12, 0.645, 0), seg=10))
    for k, hue in enumerate(("#22C55E" if running > 0.5 else "#334155", "#EF4444" if running < 0.5 else "#3F1D1D")):
        p.append(sp(0.022, hue, pos=(-0.55 + k * 0.08, 0.70, 0.235), emit=2.5 if (k == 0) == (running > 0.5) else 0.0))
    p.append(torus(0.035, 0.008, "#E5E7EB", pos=(-0.47, 0.57, 0.235), rot=(PI / 2, 0, 0)))  # gauge
    ex = [(0.30, 0.60, -0.10), (0.30, 0.80, -0.12), (0.30, 1.05, -0.12)]
    p.append(tb(ex, 0.035, "#6B7280", sides=10))
    p.append(cy(0.07, 0.07, 0.22, "#9CA3AF", pos=(0.30, 0.86, -0.12), seg=14))           # muffler
    p.append(cy(0.05, 0.05, 0.012, "#4B5563", pos=(0.33, 1.07, -0.12), rot=(0, 0, 0.5), seg=12))  # rain cap
    if running > 0.5 and flooded < 0.5:
        for k in range(3):
            p.append(sp(0.05 + 0.02 * k, "#D1D5DB", pos=(0.30 + 0.03 * k, 1.13 + 0.09 * k, -0.12), alpha=0.6, sub=1))
    return M(p).transformed(scale=s).transformed(pos=pos)


def water_pump(pos: Vec = (0.0, 0.0, 0.0), s: float = 1.0, spinning: float = 1.0, flow: float = 1.0) -> Mesh:
    """Centrifugal pump: finned electric motor + snail-shaped volute + flanged suction/discharge pipes."""
    blue = "#2563EB"
    p = [rbox(1.10, 0.06, 0.40, "#374151", pos=(0, 0.03, 0), r=0.015)]
    p.append(cy(0.15, 0.15, 0.46, blue, pos=(-0.25, 0.22, 0), rot=(0, 0, PI / 2), seg=22))      # motor
    for k in range(9):
        p.append(torus(0.152, 0.012, "#1D4ED8", pos=(-0.45 + k * 0.05, 0.22, 0), rot=(0, 0, PI / 2), seg=22, sides=5))
    p.append(lathe([(0.15, 0.0), (0.12, 0.05), (0.0, 0.06)], "#1E40AF", pos=(-0.48, 0.22, 0), rot=(0, 0, PI / 2), seg=22))
    p.append(rbox(0.10, 0.10, 0.12, "#1E3A8A", pos=(-0.25, 0.40, 0), r=0.02))                  # terminal box
    p.append(cy(0.04, 0.04, 0.12, STEEL, pos=(0.04, 0.22, 0), rot=(0, 0, PI / 2), seg=12))      # coupling
    snail = [(0.21 * (0.55 + 0.45 * k / 20) * math.cos(2 * PI * k / 20),
              0.21 * (0.55 + 0.45 * k / 20) * math.sin(2 * PI * k / 20)) for k in range(21)]
    snail += [(0.21, 0.30), (0.12, 0.30)]
    p.append(extrude(snail, 0.16, "#3B82F6", pos=(0.22, 0.22, 0), rot=(0, PI / 2, 0), side_hx="#1D4ED8"))
    p.append(cy(0.07, 0.07, 0.22, STEEL, pos=(0.40, 0.22, 0), rot=(0, 0, PI / 2), seg=16))      # suction pipe
    p.append(cy(0.10, 0.10, 0.02, DARK_STEEL, pos=(0.50, 0.22, 0), rot=(0, 0, PI / 2), seg=16))  # flange
    p.append(cy(0.06, 0.06, 0.30, STEEL, pos=(0.22, 0.62, 0.0), seg=16))                       # discharge
    p.append(cy(0.09, 0.09, 0.02, DARK_STEEL, pos=(0.22, 0.48, 0.0), seg=16))
    for k in range(6 if spinning > 0.5 else 0):
        a = 2 * PI * k / 6
        p.append(sp(0.018, "#38BDF8", pos=(0.22, 0.52 + 0.06 * k, 0.04 * math.sin(a)), emit=1.5, alpha=0.8 * flow, sub=0))
    return M(p).transformed(scale=s).transformed(pos=pos)


def radiation_sign(pos: Vec = (0.0, 0.0, 0.0), r: float = 0.25, rot: Vec = (0.0, 0.0, 0.0), board: str = "disc") -> Mesh:
    """ISO trefoil (black on yellow): centre disc + three 60-degree blades, on a disc or triangle board."""
    p = []
    if board == "disc":
        p.append(extrude(circle_poly(r, 32), 0.02, "#FACC15", rough=0.4))
    else:
        tri = [(0.0, r * 1.15), (-r * 1.1, -r * 0.75), (r * 1.1, -r * 0.75)]
        p.append(extrude(tri, 0.02, "#FACC15", rough=0.4))
        p.append(extrude([(0.0, r * 1.30), (-r * 1.27, -r * 0.85), (r * 1.27, -r * 0.85)], 0.012, BLACK,
                         pos=(0, 0, -0.008)))
    rr = r * (0.80 if board == "disc" else 0.62)
    p.append(extrude(circle_poly(rr * 0.18, 18), 0.03, BLACK, pos=(0, 0, 0.006)))
    for k in range(3):
        a0 = PI / 2 + k * 2 * PI / 3 - PI / 6
        p.append(extrude(ring_poly(rr, rr * 0.30, a0, a0 + PI / 3, 10), 0.03, BLACK, pos=(0, 0, 0.006)))
    return M(p).transformed(rot=rot).transformed(pos=pos)


def waste_cask(pos: Vec = (0.0, 0.0, 0.0), s: float = 1.0) -> Mesh:
    """Dry-storage cask: ribbed steel cylinder, bolted lid, lifting trunnions, trefoil label."""
    prof = [(0.0, 0.0), (0.24, 0.0)]
    for k in range(7):
        y = 0.06 + k * 0.10
        prof += [(0.24, y), (0.255, y + 0.02), (0.255, y + 0.04), (0.24, y + 0.06)]
    prof += [(0.24, 0.80), (0.22, 0.84), (0.0, 0.84)]
    p = [lathe(prof, "#9CA3AF", seg=28, rough=0.35)]
    for k in range(10):
        a = 2 * PI * k / 10
        p.append(cy(0.012, 0.012, 0.02, "#4B5563", pos=(0.18 * math.cos(a), 0.85, 0.18 * math.sin(a)), seg=6))
    for sx in (-1, 1):
        p.append(cy(0.04, 0.04, 0.06, "#6B7280", pos=(sx * 0.27, 0.70, 0), rot=(0, 0, PI / 2), seg=10))
    p.append(radiation_sign(pos=(0, 0.45, 0.258), r=0.09))
    return M(p).transformed(scale=s).transformed(pos=pos)


def fuel_pellet(pos: Vec = (0.0, 0.0, 0.0), s: float = 1.0, glow: float = 0.0) -> Mesh:
    """Uranium-oxide fuel pellet: short dark-grey ceramic cylinder with chamfers and dished ends."""
    r, h = 0.05, 0.065
    prof = [(0.0, 0.004), (r * 0.8, 0.0), (r, 0.006), (r, h - 0.006), (r * 0.8, h), (0.0, h - 0.004)]
    return lathe(prof, "#3F3F46", seg=24, rough=0.3, emit=glow).transformed(scale=s).transformed(pos=pos)


def pellet_in_tweezers(pos: Vec = (0.0, 0.0, 0.0), s: float = 1.0, glow: float = 0.0) -> Mesh:
    """Steel tweezers gripping one upright fuel pellet across its diameter, a coin beside it for scale."""
    y0 = 0.22
    p = [fuel_pellet(glow=glow, pos=(0.0, y0, 0.0))]
    for sz in (-1, 1):                                    # two arms meeting at the hinge (x = -0.55)
        p.append(tb([(0.02, y0 + 0.032, sz * 0.056), (-0.20, y0 + 0.04, sz * 0.05), (-0.55, y0 + 0.06, sz * 0.008)],
                    0.011, "#CBD5E1", sides=6))
        p.append(bx(0.05, 0.03, 0.006, "#94A3B8", pos=(0.0, y0 + 0.032, sz * 0.058)))          # grip tips
    p.append(sp(0.016, "#94A3B8", pos=(-0.55, y0 + 0.06, 0.0), sub=1))
    p.append(cy(0.24, 0.24, 0.015, "#E2E8F0", pos=(0.0, 0.0075, 0.0), seg=28))               # lab dish
    p.append(coin(pos=(0.13, 0.015, 0.09), r=0.075, hx="#D4A017"))
    return M(p).transformed(scale=s).transformed(pos=pos)


def cooling_tower(pos: Vec = (0.0, 0.0, 0.0), h: float = 1.6, steam: float = 1.0) -> Mesh:
    """Hyperboloid concrete cooling tower on leg columns, with a steam plume."""
    prof = []
    for k in range(13):
        y = h * k / 12
        r = 0.34 * math.sqrt(1.0 + ((y - h * 0.68) / (h * 0.30)) ** 2) * 0.82
        prof.append((r, y + 0.10))
    p = [lathe(prof, "#D6D3D1", seg=32, rough=0.85, cap_bottom=False, cap_top=False)]
    r0 = prof[0][0]
    for k in range(16):
        a = 2 * PI * k / 16
        p.append(bx(0.025, 0.12, 0.025, "#A8A29E", pos=(r0 * math.cos(a), 0.06, r0 * math.sin(a)), rot=(0, -a, 0.25)))
    p.append(torus(prof[-1][0], 0.018, "#A8A29E", pos=(0, prof[-1][1], 0)))
    for k in range(int(5 * steam)):
        p.append(sp(0.20 + 0.06 * k, "#F8FAFC", pos=(0.06 * k, h + 0.25 + 0.20 * k, -0.03 * k), alpha=0.75, sub=2))
    return M(p).transformed(pos=pos)


def nuclear_plant(pos: Vec = (0.0, 0.0, 0.0), s: float = 1.0, with_tower: bool = False) -> Mesh:
    """Small modular reactor site: domed containment, turbine hall, vent stack, switchyard pylon, fence."""
    dome = [(0.36, 0.0), (0.36, 0.55)] + [(0.36 * math.cos(a), 0.55 + 0.36 * math.sin(a))
                                           for a in [k * PI / 2 / 8 for k in range(1, 9)]]
    p = [lathe(dome, "#E5E7EB", seg=32, rough=0.4, pos=(0.0, 0.0, 0.0)),
         torus(0.362, 0.015, "#94A3B8", pos=(0, 0.55, 0)),
         rbox(0.90, 0.48, 0.55, "#CBD5E1", pos=(0.82, 0.24, 0.0), r=0.02),                     # turbine hall
         rbox(0.92, 0.04, 0.57, "#64748B", pos=(0.82, 0.50, 0.0), r=0.01)]
    for k in range(5):
        p.append(bx(0.14, 0.08, 0.01, "#38BDF8", pos=(0.50 + k * 0.17, 0.36, 0.28), emit=0.6))     # windows
    p.append(cy(0.05, 0.04, 1.10, "#E2E8F0", pos=(-0.55, 0.55, -0.20), seg=12))                 # vent stack
    p.append(cy(0.052, 0.052, 0.05, "#EF4444", pos=(-0.55, 1.02, -0.20), seg=12))
    for x in (1.55,):                                                                          # pylon
        for sx in (-1, 1):
            p.append(tb([(x + sx * 0.10, 0.0, 0.0), (x, 0.85, 0.0)], 0.012, "#64748B", sides=4))
        p.append(bx(0.40, 0.02, 0.02, "#64748B", pos=(x, 0.70, 0)))
    if with_tower:
        p.append(cooling_tower(pos=(-1.15, 0, -0.5), h=1.2))
    return M(p).transformed(scale=s).transformed(pos=pos)


def location_pin(pos: Vec = (0.0, 0.0, 0.0), s: float = 1.0, hx: str = "#EF4444", emit: float = 0.6) -> Mesh:
    """Map pin (teardrop) standing on its tip, white dot in the head."""
    prof = [(0.0, 0.0)] + [(0.10 * math.sin(k / 10 * PI / 2) ** 1.3, 0.22 * k / 10) for k in range(1, 11)]
    prof += [(0.10 * math.cos(a), 0.22 + 0.10 * math.sin(a)) for a in [k * PI / 2 / 8 for k in range(1, 9)]]
    p = [lathe(prof, hx, seg=24, emit=emit, rough=0.3),
         sp(0.04, "#FFFFFF", pos=(0, 0.25, 0.075), emit=0.8, sub=1)]
    return M(p).transformed(scale=s).transformed(pos=pos)


# Simplified real coastlines (lon, lat). Accuracy ~0.3 deg: enough for instant recognition of the archipelago.
COAST = {
    "sumatra": [(95.3, 5.6), (97.0, 5.3), (98.3, 4.2), (99.6, 3.0), (100.8, 2.1), (102.0, 1.6), (103.0, 0.6),
                (103.8, -0.9), (104.5, -1.9), (105.9, -3.0), (105.9, -4.5), (105.8, -5.8), (104.6, -5.9),
                (103.6, -4.9), (102.3, -3.9), (101.2, -2.6), (100.4, -1.0), (99.6, 0.3), (98.7, 1.7),
                (97.6, 2.9), (96.5, 4.0), (95.4, 5.0)],
    "java": [(105.2, -6.8), (106.0, -6.0), (107.0, -5.95), (108.3, -6.3), (109.5, -6.8), (110.4, -6.9),
             (111.0, -6.4), (112.0, -6.9), (112.7, -7.0), (114.4, -7.7), (114.5, -8.6), (113.0, -8.3),
             (111.0, -8.2), (110.0, -8.0), (108.5, -7.8), (107.0, -7.5), (106.0, -7.0)],
    "madura": [(112.7, -6.95), (114.1, -6.9), (113.9, -7.2), (112.8, -7.2)],
    "bali": [(114.4, -8.1), (115.2, -8.05), (115.7, -8.4), (115.2, -8.8), (114.6, -8.45)],
    "lombok": [(115.9, -8.3), (116.6, -8.25), (116.7, -8.85), (116.0, -8.9)],
    "sumbawa": [(116.8, -8.4), (117.6, -8.1), (118.4, -8.3), (119.1, -8.5), (118.8, -8.9), (117.6, -9.0), (116.9, -8.8)],
    "flores": [(119.8, -8.5), (121.0, -8.4), (122.0, -8.3), (123.0, -8.3), (122.8, -8.7), (121.5, -8.8), (120.0, -8.8)],
    "sumba": [(118.9, -9.6), (119.9, -9.3), (120.8, -9.9), (120.4, -10.3), (119.3, -10.0)],
    "timor": [(123.5, -10.3), (124.5, -9.5), (125.8, -8.7), (127.2, -8.4), (126.8, -8.8), (125.2, -9.6), (124.0, -10.4)],
    "borneo": [(109.0, 1.4), (109.2, 0.0), (109.6, -1.0), (110.1, -1.7), (110.3, -3.0), (111.6, -3.1), (112.6, -3.4),
               (114.0, -3.5), (114.6, -4.1), (116.0, -3.6), (116.3, -2.5), (116.6, -1.3), (117.5, 0.0), (117.8, 1.0),
               (118.8, 1.0), (118.0, 2.0), (117.9, 3.5), (118.5, 4.4), (119.3, 5.2), (117.0, 7.0), (116.0, 6.0),
               (115.3, 5.0), (114.0, 4.5), (113.0, 3.2), (111.5, 2.6), (111.0, 1.6), (109.6, 2.0)],
    "sulawesi": [(125.2, 1.5), (124.0, 0.9), (122.5, 1.0), (121.0, 1.3), (120.0, 0.7), (119.8, -0.6), (119.4, -1.5),
                 (119.0, -3.5), (119.4, -5.5), (120.4, -5.6), (120.3, -3.5), (120.6, -2.6), (121.2, -3.0),
                 (121.5, -4.5), (122.8, -4.6), (123.2, -4.2), (122.4, -3.4), (121.6, -2.2), (122.5, -1.6),
                 (123.4, -1.0), (122.0, -0.8), (121.0, -1.0), (120.5, -0.9), (120.3, 0.4), (121.5, 0.5),
                 (123.0, 0.4), (124.5, 0.6)],
    "halmahera": [(127.5, 1.9), (128.0, 2.0), (128.6, 1.2), (128.0, 0.5), (128.8, -0.4), (128.2, -0.9), (127.7, 0.2),
                  (127.4, 1.0)],
    "seram": [(128.0, -3.0), (129.5, -2.8), (130.8, -3.4), (129.8, -3.6), (128.3, -3.5)],
    "buru": [(126.0, -3.1), (126.9, -3.1), (127.2, -3.6), (126.4, -3.9)],
    "papua": [(131.0, -1.0), (132.5, -0.4), (134.0, -0.9), (134.2, -2.0), (135.0, -3.3), (137.5, -1.6),
              (138.8, -1.8), (141.0, -2.6), (141.0, -9.1), (139.0, -8.1), (138.0, -8.4), (137.8, -7.3),
              (138.4, -6.5), (136.0, -4.8), (134.2, -3.9), (133.4, -4.0), (132.8, -3.0), (132.0, -2.8), (131.3, -1.5)],
    "bangka": [(105.1, -1.5), (106.0, -1.6), (106.8, -2.5), (106.7, -3.1), (106.0, -2.9), (105.2, -2.1)],
    "belitung": [(107.6, -2.6), (108.0, -2.5), (108.3, -2.8), (108.2, -3.2), (107.7, -3.2), (107.5, -2.9)],
}
# Sunda + Banda subduction arc (the "ring of fire" segment through Indonesia)
RING_OF_FIRE = [(94.5, 4.0), (96.5, 0.5), (99.5, -3.5), (103.0, -7.0), (107.0, -9.0), (111.0, -9.5), (115.0, -10.0),
                (119.0, -10.5), (123.0, -11.0), (127.0, -9.5), (130.5, -7.0), (131.5, -5.0), (130.0, -3.8),
                (127.5, -2.0), (126.5, 0.5), (127.0, 3.0)]


def _ll(lon: float, lat: float, k: float, lon0: float = 118.0, lat0: float = -2.0) -> Tuple[float, float]:
    return ((lon - lon0) * k, -(lat - lat0) * k)


def indonesia_map(pos: Vec = (0.0, 0.0, 0.0), k: float = 0.09, highlight: Sequence[str] = (), sea: bool = True,
                  ring: bool = False, land_hx: str = "#4ADE80", hi_hx: str = "#FACC15", pins: Sequence[Tuple[float, float]] = ()) -> Mesh:
    """Flat diorama map (lies in XZ, north = -Z): extruded islands from real coastlines, optional sea plate,
    highlighted islands, ring-of-fire arc with volcano cones, map pins at (lon, lat)."""
    p = []
    if sea:
        w, d = (141.5 - 94.5) * k, (8.0 + 11.5) * k
        p.append(rbox(w + 0.2, 0.03, d + 0.2, "#1D4ED8", pos=((118.0 - 118.0) * k + (141.5 + 94.5 - 236.0) * 0.5 * k,
                                                             -0.015, -((8.0 - 11.5) * 0.5 + 2.0) * k), r=0.01, rough=0.3))
    for name, pts in COAST.items():
        poly = [_ll(lo, la, k) for lo, la in pts]
        poly = smooth_closed(poly, 1)
        hx = hi_hx if name in highlight else land_hx
        p.append(slab(poly, 0.035 if name not in highlight else 0.06, hx, side_hx="#166534" if name not in highlight else "#A16207",
                      emit=0.35 if name in highlight else 0.0))
    if ring:
        path = [(_ll(lo, la, k)[0], 0.05, _ll(lo, la, k)[1]) for lo, la in RING_OF_FIRE]
        p.append(tb(path, 0.018, "#F97316", emit=2.2, sides=6))
        for lo, la in RING_OF_FIRE[1:-1:2]:
            x, z = _ll(lo, la, k)
            p.append(cy(0.07, 0.012, 0.10, "#7C2D12", pos=(x, 0.05, z), seg=10))
            p.append(sp(0.022, "#FB923C", pos=(x, 0.11, z), emit=2.5, sub=0))
    for lo, la in pins:
        x, z = _ll(lo, la, k)
        p.append(location_pin(pos=(x, 0.05, z), s=0.9))
    return M(p).transformed(pos=pos)


def map_point(lon: float, lat: float, k: float = 0.09) -> Tuple[float, float]:
    return _ll(lon, lat, k)


# =============================================================================
# Road / traffic enforcement
# =============================================================================
def etle_gantry(pos: Vec = (0.0, 0.0, 0.0), span: float = 1.8, flash: float = 0.0) -> Mesh:
    """Overhead enforcement camera gantry: two posts, truss beam, 2 CCTV housings with sun hoods + IR panel."""
    H = 1.35
    p = []
    for sx in (-1, 1):
        p.append(cy(0.045, 0.045, H, "#9CA3AF", pos=(sx * span * 0.5, H * 0.5, 0), seg=12))
        p.append(bx(0.22, 0.04, 0.22, "#6B7280", pos=(sx * span * 0.5, 0.02, 0)))
    for dy in (0.0, 0.14):
        p.append(cy(0.022, 0.022, span, "#9CA3AF", pos=(0, H - dy, 0), rot=(0, 0, PI / 2), seg=8))
    for k in range(9):
        x = -span * 0.5 + (k + 0.5) * span / 9
        p.append(tb([(x - 0.07, H - 0.14, 0), (x + 0.07, H, 0)], 0.009, "#9CA3AF", sides=4))
    for cx in (-0.35, 0.35):
        cam = [
            rbox(0.24, 0.20, 0.52, "#F1F5F9", pos=(0, 0, 0), r=0.05),
            bx(0.30, 0.016, 0.60, "#E2E8F0", pos=(0, 0.12, 0.05)),                               # sun hood
            cy(0.08, 0.08, 0.03, "#0F172A", pos=(0, 0, 0.265), rot=(PI / 2, 0, 0), seg=18),
            cy(0.05, 0.05, 0.032, "#38BDF8", pos=(0, 0, 0.275), rot=(PI / 2, 0, 0), seg=16, emit=1.4),
            bx(0.03, 0.10, 0.03, "#6B7280", pos=(0, 0.11, -0.06)),
        ]
        p.append(M(cam).transformed(rot=(0.45, 0, 0)).transformed(pos=(cx, H - 0.34, 0.12)))
        p.append(rbox(0.12, 0.08, 0.03, "#111827", pos=(cx + 0.14, H - 0.28, 0.16), r=0.01))      # IR panel
        for i in range(3):
            for j in range(2):
                p.append(sp(0.011, "#F87171", pos=(cx + 0.11 + i * 0.03, H - 0.30 + j * 0.03, 0.18),
                            emit=1.2 + 4.0 * flash, sub=0))
    return M(p).transformed(pos=pos)


def pothole_road(pos: Vec = (0.0, 0.0, 0.0), w: float = 2.2, d: float = 1.4, damage: float = 1.0, seed: int = 5) -> Mesh:
    """Asphalt patch with lane line, real potholes (dark recess + broken lip + muddy water), crack network."""
    import random
    rnd = random.Random(seed)
    p = [bx(w, 0.06, d, "#3F3F46", pos=(0, -0.03, 0), bevel=0.01, rough=0.9)]
    for k in range(5):
        p.append(bx(w * 0.12, 0.004, 0.05, "#F8FAFC", pos=(-w * 0.45 + k * w * 0.22, 0.002, 0.0)))
    holes = [(-0.55, 0.30, 0.28), (0.35, -0.35, 0.22), (0.65, 0.35, 0.16), (-0.15, -0.15, 0.12)]
    for i, (hx_, hz_, hr) in enumerate(holes[: max(1, int(round(len(holes) * damage)))]):
        rr = hr * (0.4 + 0.6 * damage)
        outline = smooth_closed([(rr * (0.8 + 0.4 * rnd.random()) * math.cos(a), rr * (0.7 + 0.4 * rnd.random()) * math.sin(a))
                                 for a in [k * 2 * PI / 9 for k in range(9)]], 1)
        lip = [(x * 1.18, z * 1.18) for x, z in outline]
        p.append(slab(lip, 0.006, "#71717A", pos=(hx_, 0.0, hz_)))                               # broken lip
        p.append(slab(outline, 0.008, "#0C0A09", pos=(hx_, 0.002, hz_)))                         # dark recess
        p.append(slab([(x * 0.7, z * 0.6) for x, z in outline], 0.004, "#6B4F2A", pos=(hx_, 0.008, hz_ + 0.01),
                      alpha=0.9, rough=0.15))                                                    # muddy water
        for _ in range(5):
            a = rnd.uniform(0, 2 * PI)
            p.append(sp(0.02 + 0.015 * rnd.random(), "#52525B", pos=(hx_ + rr * 1.35 * math.cos(a), 0.012,
                                                                    hz_ + rr * 1.35 * math.sin(a)), sub=0))
    for c in range(int(6 * damage)):                                                             # cracks
        x, z = rnd.uniform(-w * 0.4, w * 0.4), rnd.uniform(-d * 0.4, d * 0.4)
        pts = [(x, 0.004, z)]
        for _ in range(4):
            x += rnd.uniform(-0.12, 0.12)
            z += rnd.uniform(-0.10, 0.10)
            pts.append((x, 0.004, z))
        p.append(tb(pts, 0.008, "#0C0A09", sides=4))
    return M(p).transformed(pos=pos)


# =============================================================================
# Misc story props
# =============================================================================
def hourglass(pos: Vec = (0.0, 0.0, 0.0), s: float = 1.0, sand: float = 0.5) -> Mesh:
    """Wooden-frame hourglass: two glass bulbs, sand cones top/bottom, three pillars."""
    glass = [(0.02, 0.06), (0.16, 0.10), (0.18, 0.20), (0.12, 0.30), (0.025, 0.36), (0.12, 0.42), (0.18, 0.52),
             (0.16, 0.62), (0.02, 0.66)]
    p = [lathe(glass, "#BAE6FD", seg=24, alpha=0.35, rough=0.05, cap_bottom=False, cap_top=False)]
    top_h = 0.20 * (1 - sand)
    bot_h = 0.20 * sand
    if top_h > 0.01:
        p.append(lathe([(0.13, 0.42 + top_h * 0.6), (0.03, 0.37)], "#F59E0B", seg=18))
    if bot_h > 0.01:
        p.append(lathe([(0.16, 0.08), (0.02, 0.08 + bot_h)], "#F59E0B", seg=18))
    for y in (0.03, 0.69):
        p.append(cy(0.22, 0.22, 0.06, "#92400E", pos=(0, y, 0), seg=20))
    for k in range(3):
        a = 2 * PI * k / 3
        p.append(cy(0.02, 0.02, 0.66, "#78350F", pos=(0.19 * math.cos(a), 0.36, 0.19 * math.sin(a)), seg=8))
    return M(p).transformed(scale=s).transformed(pos=pos)


def draft_document(pos: Vec = (0.0, 0.0, 0.0), s: float = 1.0, stamp: str = "#DC2626", signed: bool = False) -> Mesh:
    """Policy document on a desk: paper stack, text lines, empty signature box, red 'draft' stamp, pen."""
    p = []
    for k in range(5):
        p.append(bx(0.42, 0.006, 0.58, "#F8FAFC" if k == 4 else "#E2E8F0", pos=(0.004 * k, 0.003 + k * 0.006, -0.003 * k), bevel=0.001))
    top = 0.03
    p.append(bx(0.26, 0.004, 0.035, "#1E293B", pos=(0, top + 0.002, -0.22)))                       # title
    for k in range(8):
        p.append(bx(0.32 - 0.05 * (k % 3 == 2), 0.003, 0.012, "#94A3B8", pos=(-0.01, top + 0.002, -0.15 + k * 0.035)))
    p.append(tb([(0.03, top + 0.004, 0.20), (0.17, top + 0.004, 0.20), (0.17, top + 0.004, 0.25),
                 (0.03, top + 0.004, 0.25), (0.03, top + 0.004, 0.20)], 0.004, "#64748B", sides=4))  # signature box
    if signed:
        p.append(tb([(0.05, top + 0.006, 0.235), (0.08, top + 0.006, 0.215), (0.11, top + 0.006, 0.24),
                     (0.15, top + 0.006, 0.22)], 0.005, "#1D4ED8", sides=4))
    else:
        stamp_box = [(-0.17, top + 0.006, 0.08), (0.05, top + 0.006, 0.02), (0.07, top + 0.006, 0.09),
                     (-0.15, top + 0.006, 0.15), (-0.17, top + 0.006, 0.08)]
        p.append(tb(stamp_box, 0.008, stamp, sides=4, emit=0.4))
        p.append(tb([(-0.13, top + 0.006, 0.10), (0.03, top + 0.006, 0.06)], 0.008, stamp, sides=4, emit=0.4))
    pen = [cy(0.012, 0.012, 0.30, "#111827", seg=10), cy(0.012, 0.0, 0.04, "#EAB308", pos=(0, -0.17, 0), seg=10),
           cy(0.014, 0.014, 0.05, "#EAB308", pos=(0, 0.12, 0), seg=10)]
    p.append(M(pen).transformed(rot=(PI / 2, 0, 0.6)).transformed(pos=(0.27, 0.02, 0.05)))
    return M(p).transformed(scale=s).transformed(pos=pos)


def thermometer(pos: Vec = (0.0, 0.0, 0.0), s: float = 1.0, level: float = 0.8) -> Mesh:
    p = [lathe([(0.0, 0.0), (0.06, 0.02), (0.07, 0.07), (0.03, 0.13), (0.03, 0.70), (0.0, 0.73)], "#E0F2FE",
               seg=20, alpha=0.45, rough=0.05),
         sp(0.05, "#EF4444", pos=(0, 0.07, 0), emit=1.0, sub=2),
         cy(0.014, 0.014, 0.55 * level, "#EF4444", pos=(0, 0.11 + 0.275 * level, 0), seg=10, emit=1.0)]
    for k in range(8):
        p.append(bx(0.035 if k % 2 else 0.05, 0.006, 0.006, "#334155", pos=(0.045, 0.18 + k * 0.065, 0.02)))
    return M(p).transformed(scale=s).transformed(pos=pos)


def beam_balance(pos: Vec = (0.0, 0.0, 0.0), tilt: float = 0.0, s: float = 1.0) -> Mesh:
    """Scales of justice: column, beam, hanging chains, dished pans. tilt>0 drops the left pan."""
    p = [lathe([(0.20, 0.0), (0.20, 0.03), (0.06, 0.06), (0.035, 0.10), (0.035, 0.80), (0.06, 0.84), (0.0, 0.86)],
               "#CA8A04", seg=20, rough=0.3)]
    L = 0.55
    dx, dy = L * math.cos(tilt), L * math.sin(tilt)
    p.append(tb([(-dx, 0.84 - dy, 0), (dx, 0.84 + dy, 0)], 0.018, "#EAB308", sides=8))
    p.append(sp(0.04, "#EAB308", pos=(0, 0.88, 0), sub=1))
    for sgn in (-1, 1):
        ex, ey = sgn * dx, 0.84 + sgn * dy
        for a in (0.0, 2 * PI / 3, 4 * PI / 3):
            p.append(tb([(ex, ey, 0), (ex + 0.13 * math.cos(a), ey - 0.32, 0.13 * math.sin(a))], 0.005, "#A16207", sides=4))
        p.append(lathe([(0.0, 0.0), (0.12, 0.01), (0.16, 0.05)], "#EAB308", pos=(ex, ey - 0.37, 0), seg=22,
                       cap_top=False, rough=0.25))
    return M(p).transformed(scale=s).transformed(pos=pos)


def house_genteng(pos: Vec = (0.0, 0.0, 0.0), s: float = 1.0, shake: float = 0.0, t: float = 0.0) -> Mesh:
    """Kampung house: plastered walls, door, windows with frames, terracotta tile roof with visible tile rows."""
    p = [rbox(1.0, 0.62, 0.80, "#FEF3C7", pos=(0, 0.31, 0), r=0.015, rough=0.8),
         rbox(0.22, 0.40, 0.02, "#7C2D12", pos=(0, 0.20, 0.405), r=0.01),
         sp(0.015, "#EAB308", pos=(0.07, 0.20, 0.42), sub=0)]
    for sx in (-1, 1):
        p.append(rbox(0.20, 0.18, 0.02, "#7DD3FC", pos=(sx * 0.30, 0.38, 0.405), r=0.01, rough=0.1))
        p.append(bx(0.012, 0.18, 0.025, "#FFFFFF", pos=(sx * 0.30, 0.38, 0.41)))
        p.append(bx(0.20, 0.012, 0.025, "#FFFFFF", pos=(sx * 0.30, 0.38, 0.41)))
    rows = 6
    for side in (-1, 1):
        for r in range(rows):
            u = r / rows
            y = 0.62 + 0.36 * (1 - u) - 0.01
            z = side * (0.50 * u + 0.02)
            for c in range(9):
                jit = shake * 0.025 * math.sin(t * 40 + c * 1.3 + r * 2.1)
                p.append(rbox(0.125, 0.025, 0.10, ("#C2410C", "#B45309", "#9A3412")[(c + r) % 3],
                              pos=(-0.56 + c * 0.14, y + jit, z), rot=(side * 0.62, 0, 0), r=0.01, rough=0.75))
    p.append(cy(0.035, 0.035, 1.20, "#9A3412", pos=(0, 0.99, 0), rot=(0, 0, PI / 2), seg=10))
    return M(p).transformed(scale=s).transformed(pos=pos)


# =============================================================================
# Gallery registry (name -> builder, short Indonesian name the viewer should say)
# =============================================================================
MODELS: Dict[str, Tuple[Callable[[], Mesh], str]] = {
    "overloaded_truck": (lambda: overloaded_truck(1.0), "truk muatan lebih (ODOL)"),
    "dump_truck_coal": (lambda: dump_truck_coal(), "truk batu bara"),
    "horeg_truck": (lambda: horeg_truck(), "truk sound horeg"),
    "speaker_cabinet": (lambda: speaker_cabinet(), "speaker"),
    "speaker_wall": (lambda: speaker_wall(3, 4), "tumpukan speaker"),
    "sound_level_meter": (lambda: sound_level_meter("135"), "alat ukur desibel"),
    "ear": (lambda: ear(), "telinga"),
    "money_pile": (lambda: money_pile(), "tumpukan uang"),
    "coin": (lambda: coin(r=0.2, rot=(PI / 2.4, 0, 0)), "koin"),
    "diesel_generator": (lambda: diesel_generator(), "generator diesel"),
    "water_pump": (lambda: water_pump(), "pompa air"),
    "radiation_sign": (lambda: radiation_sign(r=0.4), "tanda radiasi"),
    "waste_cask": (lambda: waste_cask(), "tabung limbah nuklir"),
    "pellet_in_tweezers": (lambda: pellet_in_tweezers(), "pelet uranium (dijepit pinset)"),
    "cooling_tower": (lambda: cooling_tower(), "menara pendingin"),
    "nuclear_plant": (lambda: nuclear_plant(), "PLTN"),
    "indonesia_map": (lambda: indonesia_map(highlight=("bangka", "belitung"), pins=((106.1, -2.2), (109.3, -0.03))),
                      "peta Indonesia + pin"),
    "ring_of_fire_map": (lambda: indonesia_map(ring=True), "cincin api"),
    "etle_gantry": (lambda: etle_gantry(), "kamera tilang (ETLE)"),
    "pothole_road": (lambda: pothole_road(), "jalan berlubang"),
    "hourglass": (lambda: hourglass(), "jam pasir"),
    "draft_document": (lambda: draft_document(), "dokumen belum diteken"),
    "thermometer": (lambda: thermometer(), "termometer"),
    "beam_balance": (lambda: beam_balance(0.15), "timbangan pro-kontra"),
    "house_genteng": (lambda: house_genteng(), "rumah genteng"),
    "wheel": (lambda: wheel(0.3, 0.2), "ban truk"),
}
