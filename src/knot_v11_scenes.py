"""
Knot Theory V11 — 3D scene builders for the pro/kontra batch (`src/knot_v11_scenes.py`)

Same contract as `src/knot_v9_scenes.py` / `src/knot_v10_scenes.py`: one builder per (episode, scene), named objects
in a `SceneObjectRegistry`, builder camera (eye, target, fov), p in [0, 1] animates. Registers into the V9
`SCENE_META` / `_BUILDERS` tables so the V9 director, camera grammar and QA run unchanged.

Scale: HumanRigV3 person = 1.4 units tall (1 unit ~ 1.2 m).
  KT-K1 Zero ODOL (hukum pangkat empat)   KT-K2 Sound horeg (desibel logaritmik)   KT-K3 PLTN di negeri gempa
Recipes with "fail_" get the fail SFX in the V6 mix (kontra / failure beats).
"""

from __future__ import annotations

import math

from src.knot_v4_models import V4HeroModels
from src.knot_v6_objects import SceneObjectRegistry
from src.knot_v8_scenes import (
    PI, Cam, M, Vec, _car, arrow, bx, check_mark, cta_stage, cy, ease, person, poll_stage, question_mark, ring_xy,
    ring_xz, smoke, sp, stop_ring, tb,
)
from src.knot_v9_scenes import _BUILDERS, _CTA, SCENE_META, _house, _m, ground
from src.knot_v10_scenes import _bolt, _clouds, _minus, _number, _plus
from src.renderer3d import Mesh

LAB = "#0B1120"


# =============================================================================
# Shared helpers
# =============================================================================
def _xmark(c: Vec, s: float = 0.2, hx: str = "#EF4444", emit: float = 3.0) -> Mesh:
    r = 0.035 * s / 0.2
    return M(tb([(c[0] - s, c[1] - s, c[2]), (c[0] + s, c[1] + s, c[2])], r, hx, emit=emit),
             tb([(c[0] - s, c[1] + s, c[2]), (c[0] + s, c[1] - s, c[2])], r, hx, emit=emit))


def _times(c: Vec, s: float = 0.2, hx: str = "#FACC15") -> Mesh:
    """Small 'x' multiplication sign."""
    return _xmark(c, s * 0.5, hx, 2.8)


def _percent(c: Vec, s: float = 0.3, hx: str = "#FACC15") -> Mesh:
    return M(ring_xy((c[0] - s * 0.22, c[1] + s * 0.25, c[2]), s * 0.13, s * 0.035, hx, emit=2.8, n=14),
             ring_xy((c[0] + s * 0.22, c[1] - s * 0.25, c[2]), s * 0.13, s * 0.035, hx, emit=2.8, n=14),
             tb([(c[0] - s * 0.3, c[1] - s * 0.45, c[2]), (c[0] + s * 0.3, c[1] + s * 0.45, c[2])], s * 0.04, hx, emit=2.8))


def _coins(c: Vec, n: int, r: float = 0.12, hx: str = "#FACC15") -> Mesh:
    return M([cy(r, r, r * 0.28, hx, pos=(c[0] + 0.006 * math.sin(k * 1.7), c[1] + r * 0.15 + k * r * 0.3, c[2]), seg=18, emit=0.5, rough=0.3)
              for k in range(max(1, n))])


def _bills(c: Vec, n: int, w: float = 0.42, hx: str = "#16A34A") -> Mesh:
    return M([bx(w, 0.035, w * 0.48, hx if k % 2 else "#22C55E", pos=(c[0] + 0.01 * math.sin(k * 2.3), c[1] + 0.02 + k * 0.037, c[2] + 0.01 * math.cos(k * 1.3)),
                 rot=(0, 0.05 * math.sin(k), 0), bevel=0.004) for k in range(max(1, n))])


def _balance(c: Vec, tilt: float = 0.0, s: float = 1.0, left_hx: str = "#38BDF8", right_hx: str = "#FB923C") -> Mesh:
    x, y, z = c
    h = 1.1 * s
    L = 0.75 * s
    lx, ly = x - L * math.cos(tilt), y + h + L * math.sin(tilt)
    rx, ry = x + L * math.cos(tilt), y + h - L * math.sin(tilt)
    return M(cy(0.32 * s, 0.38 * s, 0.1 * s, "#334155", pos=(x, y + 0.05 * s, z), seg=24),
             cy(0.035 * s, 0.035 * s, h, "#CBD5E1", pos=(x, y + h / 2, z), seg=10),
             tb([(lx, ly, z), (rx, ry, z)], 0.03 * s, "#E2E8F0"),
             sp(0.07 * s, "#FACC15", (x, y + h, z), emit=1.5),
             tb([(lx, ly, z), (lx, ly - 0.4 * s, z)], 0.008 * s, "#94A3B8"), tb([(rx, ry, z), (rx, ry - 0.4 * s, z)], 0.008 * s, "#94A3B8"),
             cy(0.26 * s, 0.2 * s, 0.05 * s, left_hx, pos=(lx, ly - 0.42 * s, z), seg=20, emit=0.8),
             cy(0.26 * s, 0.2 * s, 0.05 * s, right_hx, pos=(rx, ry - 0.42 * s, z), seg=20, emit=0.8))


def _versus(reg: SceneObjectRegistry, p: float, tag: str, left: Mesh, right: Mesh) -> Cam:
    """Neutral pro/kontra stage: two plinths, a level-seeking balance and a question mark."""
    t = p * 2.0
    reg.add("versus_floor_" + tag, M(ground("#0F172A"), ring_xz((0, 0.02, 0), 2.6, 0.03, "#475569", emit=1.0)))
    reg.add("versus_plinth_pro_" + tag, M(cy(0.62, 0.7, 0.5, "#1E3A8A", pos=(-1.55, 0.25, 0.0), seg=28), ring_xz((-1.55, 0.51, 0), 0.64, 0.03, "#38BDF8", emit=2.6),
                                          left.transformed(pos=(-1.55, 0.5, 0.0))))
    reg.add("versus_plinth_kontra_" + tag, M(cy(0.62, 0.7, 0.5, "#7C2D12", pos=(1.55, 0.25, 0.0), seg=28), ring_xz((1.55, 0.51, 0), 0.64, 0.03, "#FB923C", emit=2.6),
                                             right.transformed(pos=(1.55, 0.5, 0.0))))
    reg.add("balance_scale_" + tag, _balance((0.0, 0.0, 0.3), 0.22 * math.sin(t * 3.0) * (1.0 - 0.6 * p), 1.0))
    reg.add("versus_question_" + tag, question_mark((0.0, 1.85 + 0.05 * math.sin(t * 4), 0.3), 0.42))
    return (0.0, 1.5, 5.0), (0.0, 0.9, 0.0), 44.0


def _clock(c: Vec, frac: float, r: float = 0.5, wedge: str = "#22C55E", face: str = "#F8FAFC") -> Mesh:
    x, y, z = c
    parts = [cy(r, r, 0.05, face, pos=c, rot=(PI / 2, 0, 0), seg=32), ring_xy((x, y, z + 0.03), r, 0.025, "#1E293B")]
    parts += [bx(0.02, 0.07 * r / 0.5, 0.02, "#1E293B", pos=(x + 0.86 * r * math.sin(k * PI / 6), y + 0.86 * r * math.cos(k * PI / 6), z + 0.04), rot=(0, 0, -k * PI / 6)) for k in range(12)]
    n = max(1, int(36 * frac))
    parts += [tb([(x, y, z + 0.035), (x + 0.8 * r * math.sin(2 * PI * frac * q / n), y + 0.8 * r * math.cos(2 * PI * frac * q / n), z + 0.035)], 0.02 * r / 0.5 + 0.005, wedge, emit=1.8)
              for q in range(n + 1)]
    parts.append(tb([(x, y, z + 0.05), (x + 0.75 * r * math.sin(2 * PI * frac), y + 0.75 * r * math.cos(2 * PI * frac), z + 0.05)], 0.02, "#EF4444", emit=1.5))
    return M(parts)


def _hourglass(c: Vec, s: float = 0.5, u: float = 0.5) -> Mesh:
    x, y, z = c
    return M(cy(0.3 * s, 0.3 * s, 0.06 * s, "#78350F", pos=(x, y, z), seg=18), cy(0.3 * s, 0.3 * s, 0.06 * s, "#78350F", pos=(x, y + 1.0 * s, z), seg=18),
             cy(0.26 * s, 0.03 * s, 0.46 * s, "#E0F2FE", pos=(x, y + 0.27 * s, z), seg=18, alpha=0.4),
             cy(0.03 * s, 0.26 * s, 0.46 * s, "#E0F2FE", pos=(x, y + 0.73 * s, z), seg=18, alpha=0.4),
             cy(0.22 * s * (1 - u * 0.7), 0.04 * s, 0.3 * s * (1 - u) + 0.02, "#FBBF24", pos=(x, y + 0.65 * s, z), seg=14, emit=0.6),
             cy(0.22 * s, 0.05 * s, 0.05 * s + 0.25 * s * u, "#FBBF24", pos=(x, y + 0.05 * s + 0.12 * s * u, z), seg=14, emit=0.6),
             *[cy(0.02 * s, 0.02 * s, 1.0 * s, "#92400E", pos=(x + 0.27 * s * math.cos(a), y + 0.5 * s, z + 0.27 * s * math.sin(a)), seg=6) for a in (0.6, 2.7, 4.8)])


def _calendar(c: Vec, num: str, s: float = 1.0, head: str = "#DC2626") -> Mesh:
    x, y, z = c
    w = max(0.9, 0.36 * len(num)) * s
    return M(bx(w, 0.9 * s, 0.12 * s, "#F8FAFC", pos=(x, y, z)), bx(w, 0.24 * s, 0.14 * s, head, pos=(x, y + 0.45 * s, z), emit=0.6),
             *[cy(0.03 * s, 0.03 * s, 0.16 * s, "#475569", pos=(x + d * w * 0.3, y + 0.6 * s, z), seg=8) for d in (-1, 1)],
             _number((x, y - 0.06 * s, z + 0.08 * s), num, 0.42 * s, "#0F172A"))


def _flower(c: Vec, s: float = 1.0, hx: str = "#F8FAFC") -> Mesh:
    x, y, z = c
    return M(tb([(x, y, z), (x + 0.02 * s, y + 0.3 * s, z)], 0.01 * s, "#15803D"),
             *[sp(0.045 * s, hx, (x + 0.02 * s + 0.05 * s * math.cos(a), y + 0.32 * s, z + 0.05 * s * math.sin(a)), emit=0.6) for a in [k * 1.257 for k in range(5)]],
             sp(0.03 * s, "#FACC15", (x + 0.02 * s, y + 0.33 * s, z), emit=1.2))


def _waves_xy(c: Vec, t: float, n: int = 5, r0: float = 0.3, r_max: float = 2.4, hx: str = "#F472B6", yaw: float = 0.0) -> Mesh:
    out = []
    for k in range(n):
        f = (k / n + t * 0.45) % 1.0
        rr = r0 + (r_max - r0) * f
        out.append(ring_xy((0, 0, 0), rr, 0.025 + 0.01 * (1 - f), hx, emit=3.0 * (1.0 - f) + 0.3, alpha=0.95 - 0.6 * f, n=32))
    return M(out).transformed(rot=(0, yaw, 0), pos=c)


def _sine(x0: float, x1: float, y: float, z: float, amp: float, wl: float, phase: float = 0.0, hx: str = "#F472B6", r: float = 0.04, n: int = 60) -> Mesh:
    pts = [(x0 + (x1 - x0) * k / n, y + amp * math.sin(2 * PI * ((x1 - x0) * k / n) / wl + phase), z) for k in range(n + 1)]
    return tb(pts, r, hx, emit=2.8)


def _bar(c: Vec, h: float, hx: str, w: float = 0.3, emit: float = 1.6) -> Mesh:
    h = max(0.02, h)
    return bx(w, h, w, hx, pos=(c[0], c[1] + h / 2, c[2]), emit=emit, bevel=0.01)


def _plinth_mini(c: Vec, hx: str = "#334155") -> Mesh:
    return cy(0.3, 0.34, 0.12, hx, pos=(c[0], c[1] + 0.06, c[2]), seg=20)


# =============================================================================
# KT-K1 — Zero ODOL: hukum pangkat empat
# =============================================================================
ROAD = "#27272A"
TRUCK_S = 1.5


def _truck(pos: Vec, s: float = TRUCK_S, yaw: float = 0.0, cab: str = "#F59E0B", box: str = "#E2E8F0", spin: float = 0.0) -> Mesh:
    return V4HeroModels.heavy_truck(pos=pos, rot_y=yaw, scale=s, cab_hex=cab, box_hex=box, wheel_spin=spin)


def _cargo_heap(pos: Vec, s: float = TRUCK_S, yaw: float = 0.0, over: float = 1.0, t: float = 0.0) -> Mesh:
    """Overloaded sacks piled above the cargo box (local truck frame, +X forward), bulging past its sides."""
    cols = ("#A16207", "#CA8A04", "#B45309", "#92400E")
    parts = []
    levels = 1 + int(round(2 * over))
    for k in range(levels):
        bulge = 0.08 * over * (1 + k * 0.4)
        for i in range(4):
            for j in range(3):
                px = -1.05 + 0.32 * i + 0.02 * math.sin(i + k)
                pz = (-0.34 - bulge) + (0.68 + 2 * bulge) * j / 2
                parts.append(sp(1.0, cols[(i + j + k) % 4], (0, 0, 0), sub=1).transformed(scale=(0.2, 0.12, 0.19 + 0.03 * over),
                                                                                         pos=(px, 1.36 + 0.21 * k + 0.012 * math.sin(t * 8 + i), pz)))
    parts.append(tb([(-1.2, 1.3, 0.52), (-0.38, 1.36 + 0.21 * levels, 0.52 + 0.1 * over), (0.42, 1.3, 0.52)], 0.012, "#F8FAFC"))
    parts.append(tb([(-1.2, 1.3, -0.52), (-0.38, 1.36 + 0.21 * levels, -0.52 - 0.1 * over), (0.42, 1.3, -0.52)], 0.012, "#F8FAFC"))
    return M(parts).transformed(pos=pos, rot=(0.0, yaw, 0.0), scale=s)


def _tyre_bulge(pos: Vec, s: float = TRUCK_S, yaw: float = 0.0, t: float = 0.0) -> Mesh:
    parts = []
    for wx in (-0.88, -0.32):
        for wz in (-0.51, 0.51):
            parts.append(ring_xy((wx, 0.2, wz), 0.25 + 0.015 * math.sin(t * 9), 0.018, "#F97316", emit=3.0))
            parts.append(sp(1.0, "#0F172A", (0, 0, 0)).transformed(scale=(0.26, 0.05, 0.08), pos=(wx, 0.03, wz)))
    return M(parts).transformed(pos=pos, rot=(0.0, yaw, 0.0), scale=s)


def _highway(reg: SceneObjectRegistry, t: float, shoulder: bool = True, scroll: float = 0.0) -> None:
    reg.add("highway_asphalt", M(ground("#3F4A2A"), bx(26.0, 0.03, 4.4, ROAD, pos=(0, 0.015, 0), rough=0.8)))
    reg.add("lane_markings", M([bx(1.0, 0.012, 0.09, "#F8FAFC", pos=(-12 + 2.0 * k + (scroll % 2.0), 0.035, 0.0), emit=0.6) for k in range(13)],
                               bx(26.0, 0.012, 0.07, "#FACC15", pos=(0, 0.035, 2.05), emit=0.5), bx(26.0, 0.012, 0.07, "#FACC15", pos=(0, 0.035, -2.05), emit=0.5)))
    if shoulder:
        reg.add("road_guardrail", M(bx(26.0, 0.12, 0.05, "#CBD5E1", pos=(0, 0.55, -2.6), rough=0.3),
                                    *[bx(0.08, 0.55, 0.08, "#64748B", pos=(-12 + 1.5 * k, 0.27, -2.6)) for k in range(17)]))


def _odol(reg: SceneObjectRegistry, pos: Vec, t: float, over: float = 1.0, spin: float = 0.0, yaw: float = 0.0, heap: bool = True) -> None:
    reg.add("overloaded_truck", _truck(pos, yaw=yaw, spin=spin))
    if heap:
        reg.add("cargo_heap_bulging", _cargo_heap(pos, yaw=yaw, over=over, t=t))


def _cracks(c: Vec, n: int = 7, length: float = 1.6, grow: float = 1.0, hx: str = "#0A0A0A", seed: float = 0.0) -> Mesh:
    out = []
    for k in range(n):
        a = seed + k * 2 * PI / n + 0.3 * math.sin(k * 3.1)
        pts = []
        for j in range(6):
            r = length * grow * j / 5
            pts.append((c[0] + r * math.cos(a + 0.25 * math.sin(j * 2.0 + k)), 0.035, c[2] + r * math.sin(a + 0.25 * math.sin(j * 2.0 + k))))
        out.append(tb(pts, 0.022, hx))
    return M(out)


def _road_layers(reg: SceneObjectRegistry, dip: float = 0.0, cx: float = 0.0) -> None:
    """Cutaway pavement slab (x in [-2.4, 2.4], z in [-0.9, 0.9]); `dip` = deflection bowl under the wheel at cx."""
    def layer(y0: float, th: float, col: str, scale: float) -> Mesh:
        cols = []
        n = 24
        for k in range(n):
            x = -2.4 + 4.8 * (k + 0.5) / n
            d = dip * scale * math.exp(-((x - cx) / 0.7) ** 2)
            cols.append(bx(4.8 / n + 0.002, th, 1.8, col, pos=(x, y0 - d, 0.0), bevel=0.003, rough=0.85))
        return M(cols)
    reg.add("lab_floor", ground(LAB))
    reg.add("asphalt_layer", M(layer(1.62, 0.16, "#1F2937", 1.0), *[tb([(cx - 0.6 + 0.3 * k, 1.7, 0.91), (cx - 0.55 + 0.3 * k, 1.55, 0.91)], 0.01, "#0A0A0A") for k in range(5)]))
    reg.add("base_course", M(layer(1.32, 0.42, "#78716C", 0.8), *[sp(0.035, "#A8A29E", (-2.3 + 0.19 * k, 1.32 + 0.12 * math.sin(k * 1.9), 0.91)) for k in range(25)]))
    reg.add("subbase_layer", M(layer(0.88, 0.46, "#A16207", 0.55), *[sp(0.025, "#CA8A04", (-2.3 + 0.23 * k, 0.88 + 0.15 * math.cos(k * 2.3), 0.91)) for k in range(21)]))
    reg.add("subgrade_soil", layer(0.33, 0.62, "#57361C", 0.3))
    reg.add("layer_markers", M(*[tb([(2.55, y, 0.9), (2.85, y, 0.9)], 0.015, c, emit=2.4) for y, c in ((1.62, "#F8FAFC"), (1.32, "#D6D3D1"), (0.88, "#FBBF24"), (0.33, "#B45309"))],
                               tb([(2.7, 0.02, 0.9), (2.7, 1.72, 0.9)], 0.012, "#94A3B8", emit=1.2)))


def _wheel_pair(c: Vec, s: float = 1.0, glow: float = 0.0) -> Mesh:
    x, y, z = c
    return M(*[cy(0.42 * s, 0.42 * s, 0.26 * s, "#111827", pos=(x, y + 0.42 * s, z + dz * s), rot=(PI / 2, 0, 0), seg=26, rough=0.9) for dz in (-0.17, 0.17)],
             *[cy(0.22 * s, 0.22 * s, 0.28 * s, "#9CA3AF", pos=(x, y + 0.42 * s, z + dz * s), rot=(PI / 2, 0, 0), seg=16) for dz in (-0.17, 0.17)],
             cy(0.06 * s, 0.06 * s, 1.6 * s, "#475569", pos=(x, y + 0.42 * s, z - 0.6 * s), rot=(PI / 2, 0, 0), seg=10),
             ring_xy((x, y + 0.42 * s, z + 0.32 * s), 0.45 * s, 0.02, "#F97316", emit=3.0 * glow, alpha=max(0.05, glow)))


def _weights(c: Vec, n: int, hx: str = "#64748B") -> Mesh:
    return M([M(cy(0.24, 0.24, 0.16, hx, pos=(c[0], c[1] + 0.08 + 0.18 * k, c[2]), seg=20, rough=0.4),
                bx(0.16, 0.05, 0.05, "#CBD5E1", pos=(c[0], c[1] + 0.18 + 0.18 * k, c[2]))) for k in range(max(1, n))])


def _build_k1(scene: str, p: float, reg: SceneObjectRegistry) -> Cam:
    t = p * 2.0
    u = ease(p)
    if scene == "truck_hook":
        _highway(reg, t, scroll=-t)
        x = 1.2 - 1.6 * u
        _odol(reg, (x, 0.0, 0.7), t, over=1.0, spin=-t * 6)
        reg.add("tyre_bulge", _tyre_bulge((x, 0.0, 0.7), t=t))
        reg.add("cracks_spreading", M(_cracks((x - 1.0, 0, 0.7), 8, 1.5, 0.4 + 0.6 * u), _cracks((x + 1.6, 0, 0.75), 6, 0.9, 0.3 + 0.7 * u, seed=0.7)))
        reg.add("road_dust", smoke((x - 2.4, 0.2, 0.7), 1.6, 7, "#A8A29E", 0.5))
        return (4.8, 0.45, 3.6), (x, 1.3, 0.6), 50.0

    if scene == "etle_gantry":
        _highway(reg, t)
        _odol(reg, (-0.8 + 0.8 * u, 0.0, 0.7), t, spin=-t * 4)
        reg.add("etle_gantry_frame", M(bx(0.22, 4.4, 0.22, "#64748B", pos=(0.6, 2.2, -2.4)), bx(0.22, 4.4, 0.22, "#64748B", pos=(0.6, 2.2, 2.4)),
                                       bx(0.3, 0.3, 5.0, "#475569", pos=(0.6, 4.3, 0.0)), bx(0.06, 0.6, 1.2, "#16A34A", pos=(0.75, 3.85, -1.2), emit=0.5)))
        reg.add("etle_cameras", M(*[M(bx(0.32, 0.18, 0.2, "#0F172A", pos=(0.85, 4.05, z)), sp(0.06, "#EF4444", (1.02, 4.05, z), emit=3.5 * (0.5 + 0.5 * math.sin(t * 9)))) for z in (0.0, 1.2)]))
        reg.add("scan_beams", M(*[tb([(1.02, 4.05, z), (2.0 + 0.6 * math.sin(t * 2), 0.05, z + dz)], 0.02, "#F87171", emit=3.0, alpha=0.6) for z in (0.0, 1.2) for dz in (-0.5, 0.5)],
                                bx(0.9, 0.012, 3.2, "#38BDF8", pos=(0.6, 0.04, 0.4), emit=1.4, alpha=0.6)))
        reg.add("overload_screen_47", M(bx(1.9, 1.0, 0.08, "#0F172A", pos=(-2.3, 3.0, -2.2)), _number((-2.6, 3.05, -2.13), "47", 0.5, "#EF4444"),
                                        _plus((-1.85, 3.05, -2.13), 0.3, "#EF4444"), bx(0.1, 2.5, 0.1, "#64748B", pos=(-2.3, 1.25, -2.25))))
        return (4.2, 1.2, 6.0), (0.0, 2.0, 0.0), 52.0

    if scene == "deadline":
        _highway(reg, t, shoulder=False)
        _odol(reg, (-2.2, 0.0, 0.7), t)
        reg.add("weigh_bridge_scale", M(bx(3.8, 0.08, 1.8, "#475569", pos=(-2.0, 0.05, 0.7)), bx(0.5, 0.9, 0.3, "#1E293B", pos=(0.4, 0.45, 2.2)),
                                        bx(0.4, 0.22, 0.04, "#EF4444", pos=(0.4, 0.75, 2.36), emit=2.8)))
        reg.add("zero_tolerance_barrier", M(bx(0.3, 1.0, 0.3, "#DC2626", pos=(0.9, 0.5, -1.0)),
                                            *[bx(0.42, 0.12, 0.12, "#EF4444" if k % 2 else "#F8FAFC", pos=(0.9, 0.95, -0.8 + 0.42 * k), emit=0.5) for k in range(7)]))
        reg.add("calendar_2027", _calendar((1.9, 2.3 + 0.1 * math.sin(t * 2), 0.0), "2027", 0.9))
        reg.add("calendar_day_1", M(_calendar((3.3, 1.55, 0.4), "1", 0.7), _minus((3.3, 2.3, 0.45), 0.3, "#FACC15")))
        return (5.5, 1.6, 6.4), (0.6, 1.3, 0.3), 48.0

    if scene == "versus":
        left = M(person((0.0, 0.0, 0.0), 0.0, 0.62, role="civilian_m", jacket="#F59E0B"), _truck((0.25, 0.0, -0.15), 0.32, cab="#F59E0B"))
        right = M(bx(1.0, 0.08, 0.7, ROAD, pos=(0, 0.05, 0)), _cracks((0, 0.03, 0), 6, 0.35).transformed(pos=(0, 0.06, 0)), cy(0.12, 0.0, 0.3, "#F97316", pos=(0.3, 0.24, 0.2), seg=12))
        return _versus(reg, p, "k1", left, right)

    if scene == "road_damage":
        reg.add("highway_asphalt", M(ground("#3F4A2A"), bx(26.0, 0.03, 4.4, ROAD, pos=(0, 0.015, 0), rough=0.8)))
        reg.add("potholes", M(*[M(cy(r, r * 0.8, 0.05, "#0A0A0A", pos=(x, 0.02, z), seg=18), cy(r * 0.75, r * 0.6, 0.03, "#38BDF8", pos=(x, 0.03, z), seg=16, alpha=0.6, emit=0.3))
                                for x, z, r in ((-1.2, 0.6, 0.35), (0.8, -0.7, 0.45), (1.9, 0.9, 0.25), (-2.4, -0.9, 0.3))]))
        reg.add("alligator_cracks", M(*[tb([(x0 + 0.25 * i, 0.04, z0 + 0.25 * j), (x0 + 0.25 * i + 0.25, 0.04, z0 + 0.25 * j + 0.08 * math.sin(i + j))], 0.014, "#0A0A0A")
                                        for x0, z0 in ((-0.4, -0.3), (1.2, 0.2)) for i in range(4) for j in range(4)]))
        reg.add("wheel_ruts", M(*[bx(10.0, 0.012, 0.34, "#18181B", pos=(0, 0.034, z), rough=0.3) for z in (-1.3, -0.5, 0.5, 1.3)]))
        reg.add("repair_patches", M(bx(1.0, 0.02, 0.8, "#111827", pos=(-3.4, 0.04, 0.2)), bx(0.7, 0.02, 0.6, "#111827", pos=(3.1, 0.04, -0.4)),
                                    *[cy(0.1, 0.0, 0.32, "#F97316", pos=(-3.4 + 0.6 * k, 0.17, -1.2), seg=10) for k in range(3)]))
        _odol(reg, (-5.2 + 4.0 * u, 0.0, -1.0), t, spin=-t * 5)
        return (0.3, 8.0, 3.0), (0.0, 0.0, 0.0), 50.0

    if scene == "repair_cost":
        reg.add("highway_asphalt", M(ground("#3F4A2A"), bx(26.0, 0.03, 4.4, ROAD, pos=(0, 0.015, 0), rough=0.8)))
        reg.add("money_stack_41", M(*[_bills((-1.6 + 0.5 * (k % 3), 0.0, -0.6 + 0.4 * (k // 3)), 6 + int(10 * u) + k) for k in range(6)],
                                    _number((-1.2, 1.6 + 0.2 * u, -0.2), "41", 0.6, "#FACC15")))
        reg.add("road_roller", M(cy(0.5, 0.5, 1.2, "#FACC15", pos=(1.6, 0.5, 0.2), rot=(PI / 2, 0, 0), seg=24, rough=0.3), bx(1.2, 0.7, 1.0, "#F59E0B", pos=(2.5, 0.75, 0.2)),
                                 bx(0.6, 0.6, 0.8, "#0F172A", pos=(2.6, 1.4, 0.2), alpha=0.6)))
        reg.add("road_worker", person((0.6, 0.0, 1.3), -0.6, 1.0, role="engineer", jacket="#F97316", t=t))
        reg.add("asphalt_patch_hot", M(bx(1.4, 0.04, 1.0, "#111827", pos=(0.3, 0.04, 0.0)), smoke((0.3, 0.2, 0.0), 0.7, 5, "#94A3B8", 0.4)))
        return (0.0, 2.0, 5.6), (0.0, 1.0, 0.0), 46.0

    if scene == "brake_fail":
        _highway(reg, t, scroll=-t * 2)
        x = -0.4 + 1.0 * u
        _odol(reg, (x, 0.0, 0.7), t, spin=-t * 2)
        reg.add("brake_disc_glow", M(cy(0.2, 0.2, 0.04, "#EF4444", pos=(x * 1.0 + 1.14, 0.33, 1.42), rot=(PI / 2, 0, 0), seg=20, emit=3.5),
                                     *[sp(0.025, "#FDE047", (x + 1.14 + 0.3 * math.cos(k), 0.2 + 0.1 * ((t * 3 + k * 0.2) % 1.0), 1.5 + 0.1 * math.sin(k)), emit=4.0) for k in range(10)]))
        reg.add("skid_marks", M(bx(4.0 * (0.3 + 0.7 * u), 0.012, 0.16, "#0A0A0A", pos=(x - 2.0 * (0.3 + 0.7 * u) + 1.1, 0.036, 1.36)),
                                bx(4.0 * (0.3 + 0.7 * u), 0.012, 0.16, "#0A0A0A", pos=(x - 2.0 * (0.3 + 0.7 * u) + 1.1, 0.036, 0.04))))
        reg.add("car_ahead", _car((x + 4.0, 0.0, 0.7), PI / 2 * 0 + 0.0, "#DC2626", s=1.6))
        reg.add("stopping_bars", M(_bar((x + 2.2, 0.0, 2.6), 0.15, "#22C55E", 0.2), bx(1.4, 0.06, 0.12, "#22C55E", pos=(x + 2.0, 0.08, 2.6), emit=2.0),
                                   bx(2.8, 0.06, 0.12, "#EF4444", pos=(x + 2.7, 0.08, 2.9), emit=2.4)))
        return (x + 5.5, 1.0, 4.2), (x + 1.8, 0.9, 0.9), 48.0

    if scene == "accident_share":
        reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 3.0, 0.03, "#F59E0B", emit=1.2)))
        reg.add("truck_icon_row", M(*[_truck((-3.0 + 0.68 * k, 0.0, 0.0), 0.26, cab="#64748B", box="#94A3B8") for k in range(10) if k != 6]))
        reg.add("red_truck_icon", M(_truck((-3.0 + 0.68 * 6, 0.0 + 0.15 * u, 0.0), 0.26, cab="#EF4444", box="#FCA5A5"),
                                    ring_xz((-3.0 + 0.68 * 6, 0.03, 0.0), 0.42, 0.025, "#EF4444", emit=3.0)))
        reg.add("percent_10", M(_number((-0.3, 1.25, 0.0), "10", 0.5, "#FACC15"), _percent((0.55, 1.25, 0.0), 0.5)))
        reg.add("crash_star", M(*[tb([(1.08, 0.5, 0.25), (1.08 + 0.3 * math.cos(a), 0.5 + 0.3 * math.sin(a), 0.25)], 0.025, "#FDE047", emit=3.5) for a in [k * 0.785 for k in range(8)]]))
        return (0.0, 1.0, 5.2), (0.0, 0.6, 0.0), 46.0

    if scene == "driver_ticket":
        _highway(reg, t, shoulder=False)
        _odol(reg, (-1.2, 0.0, -0.4), t, heap=True)
        reg.add("truck_driver", person((0.3, 0.0, 0.75), 0.4, 1.0, role="civilian_m", jacket="#F59E0B", startled=0.3, t=t))
        reg.add("traffic_officer", person((1.4, 0.0, 1.1), -1.9, 1.02, role="captain", jacket="#1E3A8A", point=0.8, t=t))
        reg.add("ticket_paper", M(bx(0.22, 0.3, 0.01, "#F8FAFC", pos=(0.85, 1.0 + 0.04 * math.sin(t * 3), 1.05), rot=(0, -0.4, 0.1), emit=0.8),
                                  *[bx(0.16, 0.012, 0.012, "#EF4444", pos=(0.85, 0.94 + 0.05 * k, 1.06), rot=(0, -0.4, 0.1), emit=1.5) for k in range(3)]))
        reg.add("owner_office", M(bx(1.6, 1.4, 1.0, "#E2E8F0", pos=(3.2, 0.7, -2.6)), bx(1.3, 0.5, 0.03, "#7DD3FC", pos=(3.2, 0.9, -2.09), emit=0.6),
                                  person((3.0, 0.0, -1.7), -0.3, 0.9, role="civilian_m", jacket="#111827", t=t), _bills((3.55, 0.0, -1.6), 4)))
        return (2.6, 1.6, 4.8), (0.6, 0.9, 0.2), 50.0

    if scene == "driver_wage":
        reg.add("lab_floor", M(ground("#1C1917"), ring_xz((0, 0.02, 0), 2.0, 0.03, "#FACC15", emit=1.2)))
        reg.add("wage_coins", M(*[_coins((-0.9 + 0.36 * k, 0.0, 0.2), 3 + (k % 3) * 2) for k in range(6)]))
        reg.add("wage_number_200", M(_number((-0.15, 1.35, 0.0), "200", 0.45, "#FACC15"), bx(1.6, 0.03, 0.03, "#FACC15", pos=(-0.15, 1.0, 0.0), emit=2.0)))
        reg.add("driver_wallet", M(bx(0.5, 0.06, 0.36, "#78350F", pos=(0.9, 0.04, 0.6), rot=(0, 0.3, 0)), bx(0.42, 0.02, 0.3, "#16A34A", pos=(0.9, 0.09, 0.6), rot=(0, 0.3, 0))))
        reg.add("fuel_receipts", M(*[bx(0.18, 0.005, 0.32, "#F8FAFC", pos=(-1.3 + 0.12 * k, 0.02 + 0.006 * k, 0.8), rot=(0, 0.3 * k, 0), emit=0.5) for k in range(5)],
                                   cy(0.08, 0.08, 0.2, "#DC2626", pos=(-1.6, 0.1, 0.4), seg=12)))
        return (0.4, 1.2, 3.0), (-0.1, 0.7, 0.2), 44.0

    if scene == "more_trucks":
        _highway(reg, t, scroll=-t)
        reg.add("half_load_truck_a", M(_truck((-1.5 - 0.4 * u, 0.0, -0.7), spin=-t * 4), _cargo_heap((-1.5 - 0.4 * u, 0.0, -0.7), over=0.0)))
        reg.add("half_load_truck_b", M(_truck((1.6 + 0.4 * u, 0.0, 0.9 * u + 0.1), spin=-t * 4, cab="#0EA5E9"), _cargo_heap((1.6 + 0.4 * u, 0.0, 0.9 * u + 0.1), over=0.0)))
        reg.add("fuel_pump", M(bx(0.4, 1.0, 0.3, "#DC2626", pos=(3.8, 0.5, -2.6)), bx(0.3, 0.25, 0.02, "#0F172A", pos=(3.8, 0.75, -2.44), emit=1.5),
                               tb([(4.0, 0.7, -2.5), (4.3, 0.4, -2.3), (4.3, 0.1, -2.2)], 0.02, "#111827")))
        reg.add("truck_plus_sign", _plus((1.6, 3.3, 0.5), 0.5, "#FACC15"))
        return (0.0, 3.0, 7.5), (0.2, 1.2, 0.0), 50.0

    if scene == "price_up":
        reg.add("market_floor", ground("#44403C"))
        reg.add("market_stall", M(bx(3.0, 0.9, 1.0, "#92400E", pos=(0, 0.45, -0.4)), *[cy(0.04, 0.04, 2.2, "#78350F", pos=(x, 1.1, z), seg=8) for x in (-1.45, 1.45) for z in (-0.85, 0.05)],
                                  *[bx(0.42, 0.04, 1.2, "#DC2626" if k % 2 else "#F8FAFC", pos=(-1.3 + 0.37 * k, 2.25, -0.4), rot=(0.12, 0, 0)) for k in range(8)]))
        reg.add("food_crates", M(*[M(bx(0.6, 0.3, 0.5, "#B45309", pos=(-1.0 + 1.0 * k, 1.05, -0.4)), *[sp(0.07, c, (-1.15 + 1.0 * k + 0.13 * (q % 3), 1.24, -0.55 + 0.13 * (q // 3)), sub=1)
                                                                                                    for q in range(9)]) for k, c in enumerate(("#F8FAFC", "#DC2626", "#FDE68A"))]))
        reg.add("price_tags_up", M(*[M(bx(0.32, 0.2, 0.02, "#FACC15", pos=(-1.0 + 1.0 * k, 1.5 + 0.25 * u * (k + 1) / 2, 0.1), emit=1.0),
                                       arrow((-0.8 + 1.0 * k, 1.35, 0.15), (-0.8 + 1.0 * k, 1.7 + 0.35 * u, 0.15), "#EF4444", 0.025, 2.8)) for k in range(3)]))
        reg.add("shopper", person((0.8, 0.0, 1.0), PI + 0.3, 1.0, role="civilian_f", jacket="#DB2777", startled=0.5 * u, t=t))
        return (0.4, 1.6, 4.6), (0.0, 1.2, 0.0), 46.0

    if scene == "road_cut":
        _road_layers(reg, 0.0)
        reg.add("cut_saw_line", M(tb([(-2.5, 1.72, 0.92), (2.5, 1.72, 0.92)], 0.02, "#38BDF8", emit=3.0), *[sp(0.04, "#BAE6FD", (-2.4 + 4.8 * ((t * 0.5 + k * 0.1) % 1.0), 1.74, 0.95), emit=3.0) for k in range(6)]))
        return (1.6, 1.6, 5.2), (0.0, 1.0, 0.0), 46.0

    if scene == "axle_press":
        _road_layers(reg, 0.12 * u)
        reg.add("axle_wheel_pair", _wheel_pair((0.0, 1.7 - 0.12 * u, 0.4), 1.0, glow=u))
        reg.add("stress_bulb", M(*[M(sp(1.0, c, (0, 0, 0), alpha=0.22, emit=0.8).transformed(scale=(0.35 + 0.32 * k, 0.25 + 0.3 * k * (0.5 + 0.5 * u), 0.5), pos=(0.0, 1.62, 0.9)))
                                   for k, c in enumerate(("#EF4444", "#F97316", "#FACC15", "#FDE68A"))]))
        reg.add("load_arrow_down", arrow((0.0, 3.4, 0.4), (0.0, 2.7, 0.4), "#EF4444", 0.07, 3.0))
        return (0.6, 1.8, 4.6), (0.0, 1.5, 0.3), 44.0

    if scene == "power_law":
        reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 3.0, 0.03, "#F59E0B", emit=1.0)))
        reg.add("load_weight_1x", M(_weights((-2.2, 0.0, 0.0), 1), _plinth_mini((-2.2, -0.12, 0.0))))
        reg.add("load_weight_2x", M(_weights((-1.3, 0.0, 0.0), 2, "#F59E0B"), _number((-1.3, 0.85, 0.0), "2", 0.3), _times((-1.62, 0.85, 0.0), 0.3)))
        reg.add("damage_bar_1", M(_bar((0.0, 0.0, 0.0), 0.18, "#22C55E", 0.32), _number((0.0, 0.45, 0.0), "1", 0.25, "#22C55E")))
        n16 = max(1, int(16 * u))
        reg.add("damage_bars_16", M(*[bx(0.3, 0.16, 0.3, "#EF4444" if k > 7 else "#F97316", pos=(1.0 + 0.35 * (k % 4), 0.09 + 0.18 * (k // 4), 0.35 * (k // 8) * 0), emit=1.6) for k in range(n16)]))
        reg.add("damage_number_16", M(_number((1.55, 1.25, 0.0), "16", 0.45, "#EF4444"), _times((1.0, 1.25, 0.0), 0.4, "#EF4444")))
        return (0.0, 1.3, 5.4), (0.0, 0.7, 0.0), 44.0

    if scene == "ten_percent":
        reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 2.6, 0.03, "#F59E0B", emit=1.0)))
        reg.add("load_bar_110", M(_bar((-1.4, 0.0, 0.0), 1.0, "#64748B", 0.4), _bar((-1.4, 1.0, 0.0), 0.1 * (0.3 + 0.7 * u), "#F59E0B", 0.4, 2.6),
                                  _plus((-1.95, 1.0, 0.0), 0.16, "#F59E0B"), _number((-1.4, 1.5, 0.0), "10", 0.24, "#F59E0B")))
        reg.add("damage_bar_146", M(_bar((0.6, 0.0, 0.0), 1.0, "#94A3B8", 0.4), _bar((0.6, 1.0, 0.0), 0.46 * (0.2 + 0.8 * u), "#EF4444", 0.4, 2.6)))
        reg.add("number_plus_46", M(_plus((0.95, 2.05, 0.0), 0.2, "#EF4444"), _number((1.55, 2.05, 0.0), "46", 0.36, "#EF4444"), _percent((2.25, 2.05, 0.0), 0.34, "#EF4444")))
        reg.add("compare_arrow", arrow((-0.9, 1.1, 0.0), (0.1, 1.3, 0.0), "#FACC15", 0.04, 2.6))
        return (0.2, 1.4, 5.0), (0.2, 1.1, 0.0), 44.0

    if scene == "tridem":
        _highway(reg, t, shoulder=False)
        pos = (-0.6, 0.0, 0.4)
        reg.add("tridem_truck", M(_truck(pos, cab="#0EA5E9"), _cargo_heap(pos, over=0.5)))
        reg.add("tridem_axles", M(*[cy(0.22 * TRUCK_S, 0.22 * TRUCK_S, 0.12 * TRUCK_S, "#0F172A", pos=(pos[0] + wx * TRUCK_S, 0.22 * TRUCK_S, pos[2] + wz * TRUCK_S), rot=(PI / 2, 0, 0), seg=16)
                                    for wx in (-0.6, -1.12) for wz in (-0.44, 0.44)],
                                  bx(0.9 * TRUCK_S, 0.06, 0.06, "#38BDF8", pos=(pos[0] - 0.86 * TRUCK_S, 0.5, pos[2] + 0.75), emit=2.6)))
        reg.add("pressure_footprints", M(*[ring_xz((pos[0] + wx * TRUCK_S, 0.04, pos[2] + 1.0), 0.18 + 0.03 * math.sin(t * 6 + wx), 0.02, "#22C55E", emit=2.8)
                                           for wx in (-1.12, -0.88, -0.6, -0.32, 0.76)]))
        reg.add("tridem_check", check_mark((pos[0] - 0.8, 2.9, pos[2] + 0.8), 0.32))
        return (1.6, 1.0, 5.6), (pos[0] - 0.4, 0.9, pos[2]), 48.0

    if scene == "axle_not_driver":
        _highway(reg, t, shoulder=False)
        _odol(reg, (-0.3, 0.0, -0.3), t)
        ax = (-0.3 - 0.6 * TRUCK_S, 0.33, -0.3 + 0.66 * TRUCK_S)
        reg.add("axle_spotlight", M(cy(0.65, 0.05, 2.6, "#FDE68A", pos=(ax[0], 1.6, ax[2]), seg=20, alpha=0.18, emit=1.2), ring_xz((ax[0], 0.04, ax[2]), 0.6, 0.03, "#FACC15", emit=3.0)))
        reg.add("axle_magnifier", M(ring_xy((ax[0] + 0.1, ax[1] + 0.1, ax[2] + 0.55), 0.38, 0.04, "#E2E8F0", emit=1.0), cy(0.36, 0.36, 0.01, "#BAE6FD", pos=(ax[0] + 0.1, ax[1] + 0.1, ax[2] + 0.55), rot=(PI / 2, 0, 0), seg=24, alpha=0.3),
                                    tb([(ax[0] + 0.37, ax[1] - 0.17, ax[2] + 0.55), (ax[0] + 0.7, ax[1] - 0.5, ax[2] + 0.55)], 0.05, "#78350F")))
        reg.add("truck_driver", person((1.9, 0.0, 1.0), -0.8, 1.0, role="civilian_m", jacket="#F59E0B", t=t))
        reg.add("driver_shield_check", check_mark((1.9, 1.8, 1.0), 0.2))
        return (0.6, 0.6, 3.6), (ax[0] + 0.5, 0.7, ax[2] - 0.2), 48.0

    if scene == "boundary":
        reg.add("test_field", ground("#3F6212"))
        reg.add("test_loop_track", M(*[ring_xz((0, 0.02, 0), r, 0.12, "#3F3F46", n=48) for r in (2.6, 2.75, 2.9)], ring_xz((0, 0.03, 0), 2.75, 0.015, "#F8FAFC", emit=0.6, n=48)))
        a = t * 1.5
        reg.add("old_test_trucks", M(*[_truck((2.75 * math.cos(a + k * 2.1), 0.0, 2.75 * math.sin(a + k * 2.1)), 0.45, yaw=-(a + k * 2.1) - PI / 2, cab="#4D7C0F", box="#A3A3A3") for k in range(3)]))
        reg.add("year_1958", M(_number((-0.5, 0.9, 0.0), "1958", 0.4, "#FDE68A"), bx(1.9, 0.6, 0.05, "#1C1917", pos=(-0.5, 0.9, -0.05))))
        reg.add("exponent_range", M(_number((1.0, 1.9, 0.0), "2", 0.34, "#38BDF8"), _minus((1.4, 1.9, 0.0), 0.2, "#F8FAFC"), _number((1.8, 1.9, 0.0), "4", 0.34, "#38BDF8"),
                                    bx(1.3 * (0.2 + 0.8 * u), 0.06, 0.06, "#38BDF8", pos=(0.75 + 0.65 * (0.2 + 0.8 * u), 1.5, 0.0), emit=2.6)))
        return (0.0, 3.4, 6.0), (0.3, 0.9, 0.0), 48.0

    if scene == "poll":
        left = M(_truck((-0.25, 0.0, 0.0), 0.3, cab="#0EA5E9"), check_mark((0.0, 0.75, 0.2), 0.16))
        right = _hourglass((0.0, 0.0, 0.0), 0.62, 0.4 + 0.4 * p)
        return poll_stage(reg, p, ("poll_plinth_zero_odol", "poll_plinth_tunda"), left, right)

    if scene == "cta":
        return cta_stage(reg, p, "k1")
    raise KeyError(scene)


SCENE_META["KT-K1"] = {
    "truck_hook": _m("hook_danger", ["overloaded_truck", "cargo_heap_bulging", "cracks_spreading", "tyre_bulge"], (0.0, 2.6, 0.7)),
    "etle_gantry": _m("story_detail", ["etle_gantry_frame", "etle_cameras", "overloaded_truck", "overload_screen_47"], (0.85, 4.05, 0.6)),
    "deadline": _m("story_wide", ["calendar_2027", "zero_tolerance_barrier", "weigh_bridge_scale", "calendar_day_1"], (1.9, 2.4, 0.0)),
    "versus": _m("rising_threat", ["versus_plinth_pro_k1", "versus_plinth_kontra_k1", "balance_scale_k1", "versus_question_k1"], (0.0, 1.9, 0.3)),
    "road_damage": _m("story_detail", ["potholes", "alligator_cracks", "wheel_ruts", "repair_patches"], (0.8, 0.05, -0.7)),
    "repair_cost": _m("reveal_detail", ["money_stack_41", "road_roller", "road_worker", "asphalt_patch_hot"], (-1.2, 1.7, -0.2)),
    "brake_fail": _m("fail_brake", ["brake_disc_glow", "skid_marks", "overloaded_truck", "car_ahead"], (1.6, 0.4, 1.4)),
    "accident_share": _m("reveal_detail", ["truck_icon_row", "red_truck_icon", "percent_10", "crash_star"], (1.08, 0.4, 0.0)),
    "driver_ticket": _m("fail_ticket", ["truck_driver", "traffic_officer", "ticket_paper", "owner_office"], (0.85, 1.05, 1.05)),
    "driver_wage": _m("story_detail", ["wage_coins", "wage_number_200", "driver_wallet", "fuel_receipts"], (-0.15, 1.35, 0.0)),
    "more_trucks": _m("rising_threat", ["half_load_truck_a", "half_load_truck_b", "fuel_pump", "truck_plus_sign"], (1.6, 2.0, 0.5)),
    "price_up": _m("fail_price", ["market_stall", "food_crates", "price_tags_up", "shopper"], (0.0, 1.6, 0.1)),
    "road_cut": _m("reveal_cutaway", ["asphalt_layer", "base_course", "subbase_layer", "subgrade_soil", "layer_markers"], (0.0, 1.62, 0.9)),
    "axle_press": _m("reveal_detail", ["axle_wheel_pair", "stress_bulb", "load_arrow_down", "base_course"], (0.0, 1.5, 0.9)),
    "power_law": _m("reveal_detail", ["load_weight_2x", "damage_bars_16", "damage_number_16", "damage_bar_1", "load_weight_1x"], (1.55, 1.25, 0.0)),
    "ten_percent": _m("reveal_detail", ["load_bar_110", "damage_bar_146", "number_plus_46", "compare_arrow"], (0.6, 1.5, 0.0)),
    "tridem": _m("fix_step", ["tridem_truck", "tridem_axles", "pressure_footprints", "tridem_check"], (-1.6, 0.4, 1.4)),
    "axle_not_driver": _m("reveal_detail", ["axle_spotlight", "axle_magnifier", "overloaded_truck", "truck_driver"], (-1.2, 0.4, 0.7)),
    "boundary": _m("boundary_check", ["test_loop_track", "old_test_trucks", "year_1958", "exponent_range"], (-0.5, 0.9, 0.0)),
    "poll": _m("ab_poll_stage", ["poll_plinth_zero_odol", "poll_plinth_tunda"], (0.0, 0.8, 0.0)),
    "cta": _CTA("k1"),
}
_BUILDERS["KT-K1"] = _build_k1


# =============================================================================
# KT-K2 — Sound horeg: desibel itu logaritmik
# =============================================================================
HOREG_S = 1.3
HOUSE_P = (0.6, 0.0, -2.4)
HOUSE_S = 1.7
TRUCK_P = (-0.2, 0.0, 0.9)
LED = ("#F472B6", "#22D3EE", "#A78BFA", "#FACC15")


def _speaker_tower(pos: Vec, s: float = HOREG_S, yaw: float = 0.0, t: float = 0.0, rows: int = 4) -> Mesh:
    """Speaker stack on the truck cargo bed (local truck frame), woofers facing +Z."""
    parts = []
    for i in range(4):
        cx = -0.95 + 0.38 * i
        for j in range(rows):
            cyy = 1.44 + 0.36 * j
            parts.append(bx(0.36, 0.34, 0.8, "#111827", pos=(cx, cyy, 0.0), bevel=0.012, rough=0.6))
            push = 0.025 * math.sin(t * 22.0 + i + j)
            parts.append(cy(0.135, 0.12, 0.03, "#374151", pos=(cx, cyy, 0.41 + push), rot=(PI / 2, 0, 0), seg=16))
            parts.append(sp(0.04, "#9CA3AF", (cx, cyy, 0.43 + push), sub=1))
    for j in range(rows + 1):
        parts.append(bx(1.54, 0.025, 0.82, LED[(j + int(t * 6)) % 4], pos=(-0.38, 1.27 + 0.36 * j, 0.0), emit=3.2, bevel=0.002))
    parts += [cy(0.05, 0.12, 0.16, "#E5E7EB", pos=(-0.95 + 0.38 * i, 1.35 + 0.36 * rows, 0.3), rot=(PI / 2, 0, 0), seg=12) for i in range(4)]
    return M(parts).transformed(pos=pos, rot=(0.0, yaw, 0.0), scale=s)


def _horeg(reg: SceneObjectRegistry, t: float, pos: Vec = TRUCK_P, spin: float = 0.0, rows: int = 4) -> None:
    reg.add("horeg_truck", _truck(pos, s=HOREG_S, cab="#7C3AED", box="#1F2937", spin=spin))
    reg.add("speaker_tower", _speaker_tower(pos, t=t, rows=rows))


def _roof_tiles(t: float, amp: float = 1.0, slip: float = 0.0, house_p: Vec = HOUSE_P, s: float = HOUSE_S) -> Mesh:
    x, y, z = house_p
    ang = 0.62
    c0 = (x, y + 1.22 * s, z + 0.34 * s)
    d = (0.0, -math.sin(ang), math.cos(ang))
    n = (0.0, math.cos(ang), math.sin(ang))
    parts = []
    for i in range(8):
        for j in range(4):
            a = -0.82 * s + 0.234 * s * i
            b = -0.32 * s + 0.21 * s * j
            jit = amp * 0.03 * math.sin(t * 25.0 + i * 1.3 + j * 2.1)
            off = 0.055 * s + jit
            if slip and i == 5 and j == 2:
                b += slip * 0.5
                off += slip * 0.05
            col = "#C2410C" if (i + j) % 2 else "#B45309"
            parts.append(bx(0.22 * s, 0.035 * s, 0.2 * s, col, pos=(c0[0] + a, c0[1] + b * d[1] + off * n[1], c0[2] + b * d[2] + off * n[2]),
                            rot=(ang + 0.1 * jit * 8, 0.0, 0.05 * jit * 8), bevel=0.006))
    return M(parts)


def _village(reg: SceneObjectRegistry, t: float, tiles: bool = True, amp: float = 1.0) -> None:
    reg.add("village_road", M(ground("#1C1917"), bx(26.0, 0.02, 3.4, "#3F3F46", pos=(0, 0.01, 0.9), rough=0.8)))
    reg.add("house_front", _house(HOUSE_P, "#FDE68A", "#9A3412", s=HOUSE_S, lit=1.0))
    reg.add("house_row", M(_house((-3.4, 0.0, -2.7), "#BFDBFE", "#7C2D12", s=1.5, lit=0.7), _house((4.4, 0.0, -2.7), "#FBCFE8", "#7C2D12", s=1.5, lit=0.5)))
    reg.add("bunting_flags", M(tb([(-6 + 0.5 * k, 3.6 - 0.25 * math.sin(PI * k / 24), 2.6) for k in range(25)], 0.01, "#E5E7EB"),
                               *[cy(0.09, 0.0, 0.2, "#DC2626" if k % 2 else "#F8FAFC", pos=(-5.75 + 0.5 * k, 3.45 - 0.25 * math.sin(PI * (k + 0.5) / 24), 2.6), rot=(PI, 0, 0), seg=3) for k in range(24)]))
    if tiles:
        reg.add("roof_tiles_shaking", _roof_tiles(t, amp))


def _gapura(pos: Vec = (2.6, 0.0, 0.9), crack: float = 0.0) -> Mesh:
    x, y, z = pos
    parts = []
    for dz in (-2.0, 2.0):
        for k in range(6):
            parts.append(bx(0.42, 0.5, 0.42, "#DC2626" if k % 2 else "#F8FAFC", pos=(x, y + 0.25 + 0.5 * k, z + dz), bevel=0.01))
        parts.append(cy(0.0, 0.28, 0.35, "#FACC15", pos=(x, y + 3.25, z + dz), rot=(PI, 0, 0), seg=4))
    parts.append(bx(0.5, 0.4, 4.6, "#B91C1C", pos=(x, y + 3.2, z)))
    parts.append(bx(0.52, 0.12, 4.7, "#FACC15", pos=(x, y + 3.45, z), emit=0.4))
    return M(parts)


def _ear(reg: SceneObjectRegistry, t: float, dmg: float = 0.0) -> None:
    reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 2.6, 0.03, "#F472B6", emit=1.0)))
    reg.add("outer_ear", M(tb([(-1.9, 1.0 + 0.75 * math.sin(a), 0.75 * math.cos(a) * 0.5) for a in [PI * (0.15 + 1.3 * k / 20) for k in range(21)]], 0.12, "#F2C7A5"),
                           sp(1.0, "#E7B08A", (0, 0, 0), sub=2).transformed(scale=(0.15, 0.3, 0.3), pos=(-1.75, 0.75, 0.0))))
    reg.add("ear_canal", cy(0.16, 0.13, 1.2, "#FDA4AF", pos=(-1.1, 1.0, 0.0), rot=(0, 0, PI / 2), seg=18, alpha=0.55))
    reg.add("eardrum", M(cy(0.2, 0.2, 0.02, "#FB7185", pos=(-0.48 + 0.03 * math.sin(t * 30), 1.0, 0.0), rot=(0, 0, PI / 2 + 0.2), seg=22, emit=0.6 + 1.5 * dmg),
                         *[sp(0.05, "#F8FAFC", (-0.3 + 0.13 * k, 1.05 + 0.04 * k, 0.0)) for k in range(3)]))
    pts = [(0.55 + (0.42 - 0.035 * k) * math.cos(k * 0.45), 1.0 + (0.42 - 0.035 * k) * math.sin(k * 0.45), 0.0) for k in range(11)]
    reg.add("cochlea_spiral", M(tb(pts, 0.07, "#F9A8D4", emit=0.4), tb([(0.2, 1.05, 0), (0.55, 1.42, 0)], 0.05, "#F9A8D4")))
    hair = []
    for k in range(12):
        bend = dmg * (0.6 if k % 3 else 1.0)
        bx0 = -0.35 + 0.08 * k
        hair.append(tb([(bx0, 0.2, 0.8), (bx0 + 0.08 * bend, 0.42, 0.8), (bx0 + 0.18 * bend, 0.55 - 0.15 * bend, 0.8)], 0.012, "#EF4444" if bend > 0.5 and k % 3 == 0 else "#86EFAC", emit=2.0))
    hair.append(bx(1.1, 0.06, 0.2, "#F472B6", pos=(0.1, 0.18, 0.8)))
    reg.add("hair_cells", M(hair))


def _db_dial(c: Vec, val: float, r: float = 0.9) -> Mesh:
    """Semi-circular dB meter 30..140 dB; val in dB."""
    x, y, z = c
    parts = [cy(r * 1.1, r * 1.1, 0.06, "#0F172A", pos=(x, y, z - 0.04), rot=(PI / 2, 0, 0), seg=32)]
    for k in range(22):
        db = 30 + 5 * k
        a = PI * (1 - (db - 30) / 110)
        col = "#22C55E" if db <= 85 else ("#FACC15" if db <= 100 else "#EF4444")
        parts.append(bx(0.13 * r, 0.05, 0.03, col, pos=(x + 0.9 * r * math.cos(a), y + 0.9 * r * math.sin(a), z), rot=(0, 0, a), emit=2.4))
    a = PI * (1 - (max(30.0, min(140.0, val)) - 30) / 110)
    parts.append(tb([(x, y, z + 0.04), (x + 0.8 * r * math.cos(a), y + 0.8 * r * math.sin(a), z + 0.04)], 0.025, "#F8FAFC", emit=2.0))
    parts.append(sp(0.06, "#F8FAFC", (x, y, z + 0.04), emit=1.0))
    return M(parts)


def _build_k2(scene: str, p: float, reg: SceneObjectRegistry) -> Cam:
    t = p * 2.0
    u = ease(p)
    if scene == "horeg_hook":
        _village(reg, t)
        _horeg(reg, t)
        reg.add("sound_wave_rings", M(_waves_xy((-0.6, 2.6, 1.6), t, 5, 0.3, 2.6, "#F472B6"), _waves_xy((0.4, 2.0, 1.6), t + 0.3, 4, 0.3, 2.0, "#22D3EE")))
        reg.add("dust_from_roof", M([sp(0.03, "#D6D3D1", (HOUSE_P[0] - 1.2 + 0.25 * k, 2.2 - 1.2 * ((t * 1.5 + k * 0.13) % 1.0), -1.1), alpha=0.8) for k in range(10)]))
        return (3.4, 0.5, 5.2), (0.2, 2.1, -0.6), 52.0

    if scene == "window_buzz":
        _village(reg, t)
        wx, wy, wz = HOUSE_P[0] + 0.55 * HOUSE_S, 0.6 * HOUSE_S, HOUSE_P[2] + 0.68 * HOUSE_S
        reg.add("window_glass_rattle", M(*[bx(0.2, 0.42, 0.015, "#7DD3FC", pos=(wx - 0.11 + 0.22 * k + 0.012 * math.sin(t * 40 + k), wy, wz + 0.02), alpha=0.6, emit=0.8) for k in range(2)],
                                         bx(0.5, 0.05, 0.05, "#78350F", pos=(wx, wy + 0.24, wz + 0.02)), bx(0.5, 0.05, 0.05, "#78350F", pos=(wx, wy - 0.24, wz + 0.02))))
        reg.add("vibration_lines", M(*[tb([(wx + sx * (0.3 + 0.06 * k), wy - 0.2 + 0.4 * j / 6 + 0.0, wz + 0.05 + 0.04 * math.sin(j * 2 + t * 30)) for j in range(7)], 0.008, "#F472B6", emit=3.0)
                                       for sx in (-1, 1) for k in range(3)]))
        reg.add("sound_wave_rings", _waves_xy((wx, wy, wz + 1.6), t, 5, 0.2, 1.4, "#F472B6"))
        return (wx + 0.3, wy + 0.1, wz + 1.9), (wx, wy, wz), 44.0

    if scene == "tower_tall":
        _village(reg, t, tiles=False)
        _horeg(reg, t)
        top = 2.7 * HOREG_S
        reg.add("height_compare_house", M(bx(0.06, top, 0.06, "#F472B6", pos=(1.6, top / 2, 1.6), emit=2.6), bx(0.06, 2.1 * HOUSE_S * 0.62, 0.06, "#22D3EE", pos=(1.9, 0.65 * HOUSE_S, 1.6), emit=2.6),
                                          tb([(1.45, top, 1.6), (1.75, top, 1.6)], 0.03, "#F472B6", emit=3.0)))
        reg.add("led_light_beams", M(*[tb([(-0.6 + 0.4 * k, top, 0.9), (-0.6 + 0.4 * k + 1.2 * math.sin(t * 2 + k), top + 3.0, 0.9 + 0.8 * math.cos(t * 2 + k))], 0.04, LED[k % 4], emit=3.0, alpha=0.55) for k in range(4)]))
        return (2.4, 0.4, 5.6), (-0.2, 2.2, 0.8), 52.0

    if scene == "versus":
        left = M(person((-0.15, 0.0, 0.0), 0.3, 0.6, role="civilian_m", jacket="#7C3AED", wave=1.0, t=t), person((0.2, 0.0, 0.1), -0.3, 0.55, role="civilian_f", jacket="#DB2777", wave=1.0, t=t + 0.4))
        right = M(person((0.0, 0.0, 0.0), 0.0, 0.62, role="civilian_f", jacket="#0EA5E9", startled=1.0, t=t), stop_ring((0.0, 1.15, 0.2), 0.16))
        return _versus(reg, p, "k2", left, right)

    if scene == "crowd_dance":
        _village(reg, t, tiles=False)
        _horeg(reg, t, pos=(-0.6, 0.0, -0.2))
        reg.add("dancing_crowd", M(*[person((-2.4 + 0.7 * (k % 7), 0.0, 1.5 + 0.6 * (k // 7)), PI * 0.9 + 0.3 * math.sin(k), 0.95, role="civilian_f" if k % 3 == 0 else "civilian_m",
                                            jacket=("#F59E0B", "#22C55E", "#0EA5E9", "#DB2777", "#EF4444")[k % 5], wave=0.5 + 0.5 * math.sin(t * 6 + k), t=t + k * 0.2) for k in range(12)]))
        reg.add("confetti", M([bx(0.05, 0.05, 0.005, LED[k % 4], pos=(-2.5 + 0.37 * (k % 14), 3.4 - 2.8 * ((t * 0.7 + k * 0.071) % 1.0), 1.2 + 0.4 * (k % 3)), rot=(k, t * 5 + k, 0), emit=2.0) for k in range(42)]))
        return (1.4, 1.6, 6.4), (-0.6, 1.3, 0.8), 52.0

    if scene == "economy":
        reg.add("village_road", M(ground("#1C1917"), bx(26.0, 0.02, 3.4, "#3F3F46", pos=(0, 0.01, 0.9), rough=0.8)))
        reg.add("food_carts", M(*[M(bx(1.0, 0.7, 0.6, c, pos=(x, 0.55, -0.6)), *[cy(0.2, 0.2, 0.05, "#111827", pos=(x + dx, 0.2, -0.28), rot=(PI / 2, 0, 0), seg=14) for dx in (-0.35, 0.35)],
                                    cy(0.7, 0.0, 0.3, "#F8FAFC" if k else "#FACC15", pos=(x, 1.9, -0.6), seg=12), cy(0.02, 0.02, 1.0, "#78350F", pos=(x, 1.35, -0.6), seg=6),
                                    smoke((x, 1.0, -0.6), 0.4, 4, "#E5E7EB", 0.5)) for k, (x, c) in enumerate(((-2.0, "#0EA5E9"), (0.0, "#16A34A")))]))
        reg.add("sound_crew", M(person((1.6, 0.0, 0.4), -0.6, 1.0, role="engineer", jacket="#111827", t=t), person((2.3, 0.0, 0.0), -1.2, 1.0, role="engineer", jacket="#111827", point=0.6, t=t)))
        reg.add("rental_amp_racks", M(*[bx(0.5, 0.18, 0.4, "#1F2937", pos=(2.0, 0.09 + 0.2 * k, -0.9), bevel=0.01) for k in range(5)],
                                      *[bx(0.4, 0.02, 0.01, LED[k % 4], pos=(2.0, 0.12 + 0.2 * k, -0.69), emit=3.0) for k in range(5)]))
        reg.add("cash_flow_arrows", M(*[arrow((-2.0 + 2.0 * k, 2.4, -0.3), (-1.0 + 2.0 * k, 2.7, -0.3), "#22C55E", 0.04, 2.6) for k in range(2)],
                                      *[_coins((-1.5 + 2.0 * k + 0.6 * u, 2.6, -0.3), 2, 0.09) for k in range(2)]))
        return (0.2, 1.8, 5.6), (0.1, 1.2, -0.3), 48.0

    if scene == "community":
        reg.add("village_road", M(ground("#1C1917"), bx(26.0, 0.02, 3.4, "#3F3F46", pos=(0, 0.01, 0.9), rough=0.8)))
        reg.add("community_group", M(*[person((-1.8 + 0.6 * k, 0.0, 0.6 + 0.35 * (k % 2)), 0.1 * math.sin(k), 0.98, role="civilian_m" if k % 3 else "civilian_f",
                                              jacket="#111827" if k % 2 else "#7C3AED", walk=t * 0.8, t=t + k * 0.3) for k in range(7)]))
        reg.add("protest_boards", M(*[M(cy(0.015, 0.015, 0.9, "#78350F", pos=(-1.6 + 1.2 * k, 1.75, 0.75), seg=6), bx(0.7, 0.42, 0.03, "#F8FAFC", pos=(-1.6 + 1.2 * k, 2.3, 0.75), emit=0.6),
                                        _xmark((-1.6 + 1.2 * k, 2.3, 0.78), 0.12) if k != 1 else check_mark((-1.6 + 1.2 * k, 2.3, 0.78), 0.14)) for k in range(3)]))
        reg.add("small_speaker_cart", M(bx(0.9, 0.5, 0.6, "#1F2937", pos=(2.4, 0.45, 0.2)), *[cy(0.14, 0.14, 0.03, "#374151", pos=(2.2 + 0.4 * k, 0.5, 0.52), rot=(PI / 2, 0, 0), seg=14) for k in range(2)],
                                        *[cy(0.12, 0.12, 0.06, "#111827", pos=(2.4 + dx, 0.12, 0.52), rot=(PI / 2, 0, 0), seg=12) for dx in (-0.3, 0.3)]))
        return (1.0, 1.2, 5.4), (0.2, 1.4, 0.4), 50.0

    if scene == "ear_cut":
        _ear(reg, t, 0.0)
        reg.add("ear_sound_waves", _sine(-3.2, -1.9, 1.0, 0.0, 0.15, 0.4, -t * 10, "#F472B6", 0.025))
        return (-0.4, 1.4, 3.6), (-0.6, 0.9, 0.0), 46.0

    if scene == "db_meter":
        reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 2.4, 0.03, "#22C55E", emit=1.0)))
        val = 85.0 + 50.0 * u
        reg.add("db_meter_dial", _db_dial((0.0, 1.3, 0.0), val))
        reg.add("number_85", M(_number((-1.25, 0.25, 0.3), "85", 0.36, "#22C55E"), bx(0.9, 0.5, 0.05, "#14532D", pos=(-1.25, 0.25, 0.22))))
        reg.add("clock_8h", _clock((1.35, 0.45, 0.3), 8 / 12, 0.36, "#22C55E"))
        reg.add("number_135", M(_number((0.0, 2.55, 0.0), "135", 0.4, "#EF4444"), sp(0.3, "#EF4444", (0.9, 2.55, -0.1), emit=1.5 * u, alpha=0.3)))
        return (0.0, 1.4, 4.8), (0.0, 1.3, 0.0), 44.0

    if scene == "gapura_hit":
        reg.add("village_road", M(ground("#1C1917"), bx(26.0, 0.02, 5.0, "#3F3F46", pos=(0, 0.01, 0.9), rough=0.8)))
        x = -1.8 + 1.2 * u
        reg.add("gapura_gate", _gapura((1.6, 0.0, 0.9)))
        _horeg(reg, t, pos=(x, 0.0, 0.9), spin=-t * 2)
        hit = (1.25, 3.25, 0.9)
        reg.add("gapura_impact", M(*[tb([hit, (hit[0] - 0.35 * math.cos(a) * u, hit[1] + 0.35 * math.sin(a) * u, hit[2] + 0.3 * math.cos(a * 2))], 0.02, "#FDE047", emit=4.0) for a in [k * 0.9 for k in range(7)]],
                                   *[tb([(1.35, 3.1, z), (1.38, 3.3, z + 0.1), (1.35, 3.42, z)], 0.012, "#0A0A0A") for z in (0.3, 0.9, 1.4)]))
        reg.add("memorial_flowers", M(*[_flower((2.2, 0.0, -1.6 + 0.25 * k), 1.0) for k in range(3)], bx(0.9, 0.04, 0.3, "#78716C", pos=(2.2, 0.02, -1.35))))
        reg.add("warning_cone_line", M(*[cy(0.12, 0.0, 0.35, "#F97316", pos=(0.4, 0.18, -1.2 + 0.7 * k), seg=10) for k in range(4)]))
        return (4.6, 1.0, 5.2), (0.6, 2.4, 0.6), 50.0

    if scene == "city_rules":
        reg.add("village_road", M(ground("#1C1917"), bx(26.0, 0.02, 3.4, "#3F3F46", pos=(0, 0.01, 0.9), rough=0.8)))
        reg.add("rule_board_ban", M(cy(0.04, 0.04, 2.0, "#94A3B8", pos=(-1.4, 1.0, 0.0), seg=8), cy(0.55, 0.55, 0.06, "#F8FAFC", pos=(-1.4, 2.3, 0.0), rot=(PI / 2, 0, 0), seg=28),
                                    stop_ring((-1.4, 2.3, 0.05), 0.42), _speaker_tower((-1.62, 1.95, 0.02), 0.22, rows=2)))
        reg.add("rule_board_limit_100", M(cy(0.04, 0.04, 2.0, "#94A3B8", pos=(1.4, 1.0, 0.0), seg=8), cy(0.55, 0.55, 0.06, "#F8FAFC", pos=(1.4, 2.3, 0.0), rot=(PI / 2, 0, 0), seg=28),
                                          ring_xy((1.4, 2.3, 0.05), 0.48, 0.05, "#F59E0B", emit=2.6), _number((1.4, 2.3, 0.06), "100", 0.26, "#0F172A")))
        reg.add("city_gate_pillars", M(*[bx(0.35, 1.4, 0.35, "#57534E", pos=(x, 0.7, -1.6)) for x in (-2.6, -0.4, 0.4, 2.6)],
                                       bx(2.6, 0.2, 0.3, "#0F766E", pos=(-1.5, 1.5, -1.6)), bx(2.6, 0.2, 0.3, "#1D4ED8", pos=(1.5, 1.5, -1.6))))
        reg.add("rule_divider", M(bx(0.04, 3.0, 0.04, "#FACC15", pos=(0.0, 1.5, 0.3), emit=2.0), question_mark((0.0, 3.0, 0.3), 0.3)))
        return (0.0, 1.8, 5.4), (0.0, 1.8, 0.0), 46.0

    if scene == "log_ruler":
        reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 2.6, 0.03, "#A78BFA", emit=1.0)))
        reg.add("linear_ruler", M(bx(4.0, 0.12, 0.2, "#334155", pos=(0.0, 1.9, 0.0)), *[bx(0.025, 0.2, 0.05, "#CBD5E1", pos=(-1.9 + 0.38 * k, 2.06, 0.08), emit=1.0) for k in range(11)]))
        reg.add("log_ruler", M(bx(4.0, 0.12, 0.2, "#4C1D95", pos=(0.0, 0.9, 0.0)), *[bx(0.025, 0.2, 0.05, "#C4B5FD", pos=(-1.9 + 3.8 * math.log10(1 + 9 * k / 10), 1.06, 0.08), emit=1.6) for k in range(11)]))
        reg.add("db_mini_meter", _db_dial((1.5, 2.7, 0.0), 85 + 50 * u, 0.4))
        reg.add("ruler_question", question_mark((-1.6, 2.5, 0.0), 0.36))
        return (0.0, 1.7, 5.0), (0.0, 1.6, 0.0), 44.0

    if scene == "energy_x10":
        reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 2.8, 0.03, "#A78BFA", emit=1.0)))
        steps = max(1, 1 + int(3 * u))
        reg.add("energy_cubes_x10", M(*[bx(0.12 * (10 ** (k / 3.0)), 0.12 * (10 ** (k / 3.0)), 0.12 * (10 ** (k / 3.0)), ("#22C55E", "#FACC15", "#F97316", "#EF4444")[k],
                                          pos=(-2.0 + 0.4 * k + 0.25 * k * k, 0.06 * (10 ** (k / 3.0)) + 0.06 * k, 0.0), emit=1.0) for k in range(steps)]))
        reg.add("db_step_stairs", M(*[bx(1.0, 0.1 + 0.15 * k, 0.6, "#334155", pos=(-2.0 + 1.0 * k, 0.05 + 0.075 * k, 1.0)) for k in range(4)],
                                    *[_plus((-2.2 + 1.0 * k, 0.5 + 0.15 * k, 1.32), 0.12, "#A78BFA") for k in range(4)]))
        reg.add("times_10_label", M(_times((0.2, 2.2, 0.0), 0.4), _number((0.65, 2.2, 0.0), "10", 0.4, "#FACC15")))
        return (0.0, 1.6, 5.6), (-0.2, 1.0, 0.3), 46.0

    if scene == "energy_100k":
        reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 3.0, 0.03, "#EF4444", emit=1.0)))
        g = 0.4 + 1.6 * u
        reg.add("energy_giant_block", M(bx(g, g, g, "#EF4444", pos=(0.9, g / 2, -0.4), emit=1.2, alpha=0.85), *[ring_xz((0.9, 0.03, -0.4), g * 0.75 + 0.15 * k, 0.02, "#F87171", emit=2.4) for k in range(3)]))
        reg.add("energy_tiny_cube", M(bx(0.06, 0.06, 0.06, "#22C55E", pos=(-1.2, 0.33, 0.4), emit=2.5), _plinth_mini((-1.2, 0.0, 0.4), "#14532D"), _number((-1.2, 0.75, 0.4), "85", 0.22, "#22C55E")))
        reg.add("number_100000", M(_number((0.3, 2.6 + 0.2 * u, 0.4), "100000", 0.34, "#FACC15"), _times((-0.9, 2.6 + 0.2 * u, 0.4), 0.34)))
        reg.add("number_135_tag", _number((0.9, g + 0.35, 0.3), "135", 0.26, "#F8FAFC"))
        return (0.0, 1.6, 6.2), (0.0, 1.3, 0.0), 46.0

    if scene == "halving":
        reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 2.6, 0.03, "#FACC15", emit=1.0)))
        reg.add("clock_pies_halving", M(_clock((-1.6, 1.3, 0.0), 8 / 12, 0.48, "#22C55E"), _clock((0.0, 1.3, 0.0), 4 / 12, 0.42, "#FACC15"), _clock((1.5, 1.3, 0.0), 2 / 12 * (1.0 if u > 0.4 else 2.0), 0.36, "#EF4444")))
        reg.add("plus3_arrows", M(*[M(arrow((-1.05 + 1.5 * k, 1.95, 0.0), (-0.55 + 1.5 * k, 1.95, 0.0), "#F472B6", 0.035, 2.8), _plus((-0.9 + 1.5 * k, 2.3, 0.0), 0.12, "#F472B6"),
                                      _number((-0.7 + 1.5 * k, 2.3, 0.0), "3", 0.2, "#F472B6")) for k in range(2)]))
        reg.add("hours_bars", M(_bar((-1.6, 0.0, 0.5), 0.6, "#22C55E", 0.25), _bar((0.0, 0.0, 0.5), 0.3, "#FACC15", 0.25), _bar((1.5, 0.0, 0.5), 0.15, "#EF4444", 0.25)))
        return (0.0, 1.4, 5.0), (0.0, 1.2, 0.0), 44.0

    if scene == "safe_15":
        reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 2.4, 0.03, "#EF4444", emit=1.0)))
        reg.add("clock_15_min", _clock((-0.6, 1.4, 0.0), 0.25 * (0.3 + 0.7 * u), 0.7, "#EF4444"))
        reg.add("number_100_db", M(_number((1.2, 1.9, 0.0), "100", 0.34, "#FACC15"), bx(1.3, 0.55, 0.05, "#1C1917", pos=(1.2, 1.9, -0.06))))
        reg.add("number_15", M(_number((1.2, 1.1, 0.0), "15", 0.34, "#EF4444"), bx(1.0, 0.55, 0.05, "#1C1917", pos=(1.2, 1.1, -0.06))))
        reg.add("ear_warning_icon", M(sp(1.0, "#F2C7A5", (0, 0, 0), sub=2).transformed(scale=(0.12, 0.25, 0.08), pos=(-0.6, 0.35, 0.3)),
                                      tb([(-0.9, 0.05, 0.3), (-0.3, 0.05, 0.3), (-0.6, 0.62, 0.3), (-0.9, 0.05, 0.3)], 0.025, "#FACC15", emit=2.8)))
        return (0.2, 1.3, 4.4), (0.2, 1.2, 0.0), 44.0

    if scene == "bass_wave":
        _village(reg, t, amp=0.6)
        _horeg(reg, t, pos=(-3.4, 0.0, 0.9))
        reg.add("bass_sine_wave", _sine(-2.4, 4.6, 1.8, 0.2, 0.35, 3.5, -t * 8, "#F472B6", 0.06))
        reg.add("wavelength_bracket", M(tb([(-0.5, 2.5, 0.2), (-0.5, 2.7, 0.2), (3.0, 2.7, 0.2), (3.0, 2.5, 0.2)], 0.025, "#FACC15", emit=3.0),
                                        _number((1.25, 3.1, 0.2), "7", 0.34, "#FACC15"), _number((0.75, 3.1, 0.2), "3", 0.34, "#FACC15"), _minus((1.0, 3.1, 0.2), 0.14, "#FACC15")))
        return (0.6, 1.6, 7.6), (0.4, 1.8, -0.4), 52.0

    if scene == "tile_resonance":
        _village(reg, t, tiles=False)
        reg.add("roof_tile_rows", _roof_tiles(t, 2.0, slip=u))
        reg.add("resonance_arcs", M(*[tb([(HOUSE_P[0] - 1.5 + 3.0 * j / 16, 2.3 + 0.12 * math.sin(j * 0.8 + t * 20) * (1 + k), -1.1 + 0.3 * k) for j in range(17)], 0.012, "#F472B6", emit=2.8, alpha=0.8) for k in range(3)]))
        reg.add("roof_battens", M(*[bx(3.3, 0.04, 0.04, "#78350F", pos=(HOUSE_P[0], 1.22 * HOUSE_S + 0.12 - 0.17 * k, HOUSE_P[2] + 0.34 * HOUSE_S + 0.24 * k)) for k in range(3)]))
        reg.add("tile_dust", M([sp(0.035, "#E7E5E4", (HOUSE_P[0] + 0.3 + 0.1 * math.sin(k), 2.0 - 1.9 * ((t + k * 0.11) % 1.0), -0.8 + 0.05 * k), alpha=0.8) for k in range(9)]))
        return (HOUSE_P[0] + 1.6, 2.8, 1.2), (HOUSE_P[0], 2.0, -1.6), 46.0

    if scene == "distance":
        reg.add("village_road", M(ground("#1C1917"), bx(26.0, 0.02, 3.4, "#3F3F46", pos=(0, 0.01, 0.9), rough=0.8)))
        _horeg(reg, t, pos=(-0.6, 0.0, 0.0))
        reg.add("distance_rings", M(*[ring_xz((0, 0.04, 0), r, 0.05, c, emit=2.6, n=48) for r, c in ((1.5, "#EF4444"), (3.2, "#F97316"), (5.0, "#22C55E"))]))
        reg.add("number_10m", M(_number((1.5, 0.5, 0.4), "10", 0.4, "#EF4444"), _number((1.5, 1.2, 0.4), "100", 0.3, "#F8FAFC")))
        reg.add("number_40m", M(_number((5.0, 0.5, 0.4), "40", 0.4, "#22C55E"), _number((5.0, 1.2, 0.4), "80", 0.3, "#F8FAFC")))
        reg.add("listeners_near_far", M(person((1.8, 0.0, -0.9), -1.4, 1.0, role="civilian_f", jacket="#DB2777", startled=0.8, t=t), person((5.3, 0.0, -0.6), -1.4, 1.0, role="civilian_m", jacket="#0EA5E9", t=t)))
        return (2.2, 7.5, 6.5), (2.2, 0.0, 0.0), 50.0

    if scene == "poll":
        left = M(stop_ring((0.0, 0.5, 0.15), 0.3), _speaker_tower((-0.2, -0.3, -0.1), 0.25, rows=2))
        right = _db_dial((0.0, 0.35, 0.0), 70 + 30 * p, 0.38)
        return poll_stage(reg, p, ("poll_plinth_larang", "poll_plinth_atur_db"), left, right)

    if scene == "cta":
        return cta_stage(reg, p, "k2")
    raise KeyError(scene)


SCENE_META["KT-K2"] = {
    "horeg_hook": _m("hook_danger", ["speaker_tower", "roof_tiles_shaking", "sound_wave_rings", "house_front"], (0.6, 2.6, -1.0)),
    "window_buzz": _m("story_detail", ["window_glass_rattle", "vibration_lines", "sound_wave_rings"], (HOUSE_P[0] + 0.55 * HOUSE_S, 0.6 * HOUSE_S, -1.2)),
    "tower_tall": _m("story_wide", ["speaker_tower", "horeg_truck", "height_compare_house", "house_front"], (-0.6, 3.0, 0.9)),
    "versus": _m("rising_threat", ["versus_plinth_pro_k2", "versus_plinth_kontra_k2", "balance_scale_k2", "versus_question_k2"], (0.0, 1.9, 0.3)),
    "crowd_dance": _m("story_wide", ["dancing_crowd", "confetti", "speaker_tower"], (-0.5, 1.4, 1.6)),
    "economy": _m("story_detail", ["food_carts", "sound_crew", "rental_amp_racks", "cash_flow_arrows"], (0.0, 2.5, -0.3)),
    "community": _m("story_detail", ["community_group", "protest_boards", "small_speaker_cart"], (-0.4, 2.3, 0.75)),
    "ear_cut": _m("reveal_cutaway", ["outer_ear", "ear_canal", "eardrum", "cochlea_spiral", "hair_cells"], (-0.48, 1.0, 0.0)),
    "db_meter": _m("reveal_detail", ["db_meter_dial", "number_85", "clock_8h", "number_135"], (0.0, 1.3, 0.0)),
    "gapura_hit": _m("fail_gapura", ["gapura_gate", "speaker_tower", "gapura_impact", "memorial_flowers"], (1.25, 3.25, 0.9)),
    "city_rules": _m("story_detail", ["rule_board_ban", "rule_board_limit_100", "city_gate_pillars", "rule_divider"], (1.4, 2.3, 0.0)),
    "log_ruler": _m("reveal_cutaway", ["linear_ruler", "log_ruler", "db_mini_meter", "ruler_question"], (0.0, 1.0, 0.1)),
    "energy_x10": _m("reveal_detail", ["energy_cubes_x10", "db_step_stairs", "times_10_label"], (0.5, 1.0, 0.0)),
    "energy_100k": _m("reveal_detail", ["energy_giant_block", "energy_tiny_cube", "number_100000"], (0.3, 2.6, 0.4)),
    "halving": _m("reveal_detail", ["clock_pies_halving", "plus3_arrows", "hours_bars"], (0.0, 1.3, 0.0)),
    "safe_15": _m("fail_safe_time", ["clock_15_min", "number_100_db", "number_15", "ear_warning_icon"], (-0.6, 1.4, 0.0)),
    "bass_wave": _m("reveal_detail", ["bass_sine_wave", "wavelength_bracket", "house_front", "speaker_tower"], (1.25, 2.7, 0.2)),
    "tile_resonance": _m("fail_resonance", ["roof_tile_rows", "resonance_arcs", "roof_battens", "tile_dust"], (HOUSE_P[0], 2.1, -1.4)),
    "distance": _m("boundary_check", ["distance_rings", "number_10m", "number_40m", "speaker_tower", "listeners_near_far"], (3.2, 0.5, 0.4)),
    "poll": _m("ab_poll_stage", ["poll_plinth_larang", "poll_plinth_atur_db"], (0.0, 0.8, 0.0)),
    "cta": _CTA("k2"),
}
_BUILDERS["KT-K2"] = _build_k2


# =============================================================================
# KT-K3 — PLTN di negeri gempa: yang gagal di Fukushima adalah pendinginnya
# =============================================================================
SEA_Z = -3.4


def _dome(pos: Vec, s: float = 1.0, col: str = "#E5E7EB", alpha: float = 1.0) -> Mesh:
    x, y, z = pos
    return M(cy(1.0 * s, 1.0 * s, 1.4 * s, col, pos=(x, y + 0.7 * s, z), seg=32, alpha=alpha, rough=0.4),
             sp(1.0, col, (0, 0, 0), sub=2, alpha=alpha).transformed(scale=(1.0 * s, 0.7 * s, 1.0 * s), pos=(x, y + 1.4 * s, z)),
             ring_xz((x, y + 1.1 * s, z), 1.01 * s, 0.025 * s, "#94A3B8"))


def _sea(reg: SceneObjectRegistry, t: float, oid: str = "coast_sea", y: float = 0.12) -> None:
    reg.add(oid, M(bx(30.0, 0.05, 12.0, "#0E7490", pos=(0, y, SEA_Z - 6.1), alpha=0.85, emit=0.2, rough=0.2),
                   *[tb([(-12 + 1.0 * j, y + 0.04 + 0.03 * math.sin(j + t * 3 + k), SEA_Z - 0.6 - 1.4 * k) for j in range(25)], 0.015, "#A5F3FC", emit=0.8, alpha=0.7) for k in range(4)]))


def _npp(reg: SceneObjectRegistry, t: float, steam: float = 1.0, gens: bool = True, pumps: bool = True) -> None:
    reg.add("site_ground", M(ground("#3F6212"), bx(9.0, 0.06, 5.2, "#A8A29E", pos=(0.4, 0.03, -0.6))))
    _sea(reg, t)
    reg.add("seawall", bx(14.0, 0.8, 0.3, "#78716C", pos=(0.0, 0.4, SEA_Z + 0.2)))
    reg.add("reactor_dome", _dome((0.0, 0.0, 0.0)))
    reg.add("turbine_hall", M(bx(2.4, 1.2, 1.5, "#CBD5E1", pos=(2.3, 0.6, 0.1)), bx(2.5, 0.12, 1.6, "#475569", pos=(2.3, 1.26, 0.1)),
                              *[bx(0.3, 0.4, 0.02, "#7DD3FC", pos=(1.5 + 0.55 * k, 0.8, 0.86), emit=0.6) for k in range(4)],
                              smoke((2.9, 1.5 + 0.2 * ((t * 1.5) % 1.0), 0.1), 0.6 * steam + 0.05, 5, "#F1F5F9", 0.6)))
    if gens:
        reg.add("diesel_generators", M(bx(1.4, 0.55, 0.9, "#FACC15", pos=(-2.1, 0.28, -2.2)), *[cy(0.06, 0.06, 0.6, "#475569", pos=(-2.5 + 0.4 * k, 0.85, -2.3), seg=10) for k in range(3)],
                                       bx(1.2, 0.12, 0.02, "#0F172A", pos=(-2.1, 0.35, -1.74), emit=0.4)))
    if pumps:
        reg.add("cooling_pumps", M(*[M(cy(0.18, 0.18, 0.4, "#2563EB", pos=(0.2 + 0.5 * k, 0.2, SEA_Z + 0.75), rot=(0, 0, PI / 2), seg=14),
                                       cy(0.08, 0.08, 0.4, "#1E40AF", pos=(0.45 + 0.5 * k, 0.45, SEA_Z + 0.75), seg=10)) for k in range(3)],
                                   tb([(0.2, 0.3, SEA_Z + 0.75), (0.2, 0.3, -1.0), (0.0, 0.3, -0.9)], 0.06, "#3B82F6"),
                                   tb([(1.2, 0.3, SEA_Z + 0.75), (1.2, 0.3, -0.8)], 0.06, "#3B82F6")))


def _map(reg: SceneObjectRegistry, t: float, babel_glow: float = 1.0) -> None:
    reg.add("map_sea_plane", M(ground("#0C4A6E"), bx(10.0, 0.02, 5.0, "#075985", pos=(0, 0.01, 0.2), emit=0.15)))

    def isl(cx, cz, sx, sz, yaw, col="#4D7C0F"):
        return sp(1.0, col, (0, 0, 0), sub=2).transformed(scale=(sx, 0.08, sz), rot=(0, yaw, 0), pos=(cx, 0.04, cz))
    reg.add("indonesia_islands", M(isl(-3.0, -0.25, 1.25, 0.28, -0.72), isl(-0.9, 1.1, 0.85, 0.18, -0.08), isl(-0.4, -0.6, 0.85, 0.75, 0.2),
                                   isl(1.4, -0.4, 0.5, 0.1, 1.2), isl(1.55, 0.1, 0.45, 0.1, -0.3), isl(1.75, -0.7, 0.45, 0.09, 0.1),
                                   isl(3.6, 0.2, 1.0, 0.42, -0.15), *[isl(0.35 + 0.4 * k, 1.38 + 0.03 * k, 0.17, 0.07, 0.0) for k in range(5)], isl(2.4, -0.3, 0.2, 0.25, 0.0)))
    reg.add("babel_island", M(isl(-1.95, 0.0, 0.26, 0.11, -0.4, "#65A30D"), isl(-1.5, 0.12, 0.13, 0.11, 0.0, "#65A30D"),
                              ring_xz((-1.75, 0.06, 0.05), 0.42 + 0.03 * math.sin(t * 4), 0.02, "#22D3EE", emit=2.6 * babel_glow)))


def _reactor_cut(reg: SceneObjectRegistry, t: float, ins: float = 0.0, heat: float = 0.3, water: float = 1.0, shell: bool = True) -> None:
    reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 2.6, 0.03, "#22D3EE", emit=1.0)))
    if shell:
        reg.add("containment_shell_cut", M(_dome((0.0, 0.0, 0.0), 1.55, "#CBD5E1", alpha=0.14), ring_xz((0, 0.03, 0), 1.55, 0.03, "#94A3B8", emit=1.0)))
    reg.add("reactor_vessel", M(cy(0.6, 0.6, 1.8, "#64748B", pos=(0, 1.2, 0), seg=28, alpha=0.32), sp(0.6, "#64748B", (0, 2.1, 0), alpha=0.3, sub=2),
                                cy(0.58, 0.58, 1.65 * water + 0.02, "#38BDF8", pos=(0, 0.35 + 0.825 * water, 0), seg=28, alpha=0.25, emit=0.5)))
    hot = ("#22D3EE", "#FACC15", "#F97316", "#EF4444")[min(3, int(heat * 3.99))]
    reg.add("fuel_rods", M(*[cy(0.035, 0.035, 0.9, hot, pos=(-0.32 + 0.16 * i, 0.95, -0.32 + 0.16 * j), seg=8, emit=1.5 + 2.5 * heat) for i in range(5) for j in range(5) if (i, j) not in ((0, 0), (4, 4), (0, 4), (4, 0))]))
    yb = 2.25 - 1.25 * ins
    reg.add("control_rods", M(*[M(cy(0.03, 0.03, 1.1, "#1F2937", pos=(-0.24 + 0.16 * k * 1.0, yb + 0.55, -0.08 + 0.16 * (k % 2)), seg=8),
                                  cy(0.05, 0.05, 0.06, "#94A3B8", pos=(-0.24 + 0.16 * k, yb + 1.12, -0.08 + 0.16 * (k % 2)), seg=8)) for k in range(4)]))
    reg.add("coolant_loops", M(tb([(0.6, 1.6, 0), (1.4, 1.6, 0), (1.6, 1.9, 0)], 0.07, "#EF4444", emit=1.2), cy(0.28, 0.28, 1.4, "#94A3B8", pos=(1.8, 1.4, 0), seg=20),
                               tb([(1.6, 0.8, 0), (1.3, 0.6, 0), (0.6, 0.6, 0)], 0.07, "#3B82F6", emit=1.2)))


def _tsunami(zf: float, h: float, t: float) -> Mesh:
    r = h / 2
    return M(cy(r, r, 16.0, "#0E7490", pos=(0.0, r, zf - r), rot=(0, 0, PI / 2), seg=20, alpha=0.92, rough=0.2),
             bx(16.0, h * 0.8, 4.0, "#155E75", pos=(0.0, h * 0.4, zf - r - 2.0), alpha=0.92),
             *[sp(0.12 + 0.04 * math.sin(k), "#ECFEFF", (-7.5 + 0.5 * k, h + 0.05 * math.sin(t * 6 + k), zf - r * 0.6), emit=0.8) for k in range(31)],
             *[sp(0.08, "#CFFAFE", (-7.5 + 0.5 * k + 0.25, h * 0.75, zf - 0.05), emit=0.6, alpha=0.8) for k in range(30)])


def _build_k3(scene: str, p: float, reg: SceneObjectRegistry) -> Cam:
    t = p * 2.0
    u = ease(p)
    if scene == "reactor_quake":
        _npp(reg, t)
        sh = 0.05 * math.sin(t * 40)
        reg.add("seismic_rings", M(*[ring_xz((-1.0, 0.07, 1.6), 0.4 + 2.6 * ((t * 0.6 + k * 0.2) % 1.0), 0.04, "#F97316", emit=3.0 * (1 - ((t * 0.6 + k * 0.2) % 1.0)) + 0.2, n=40) for k in range(5)]))
        reg.add("ground_crack_quake", M(tb([(-3.5 + 0.5 * k, 0.07, 1.8 + 0.25 * math.sin(k * 1.7) + sh) for k in range(14)], 0.04, "#1C1917"),
                                        *[tb([(-2.5 + 1.0 * k, 0.07, 1.8), (-2.3 + 1.0 * k, 0.07, 2.3)], 0.02, "#1C1917") for k in range(4)]))
        reg.add("warning_beacon", M(cy(0.04, 0.04, 0.8, "#94A3B8", pos=(-1.4, 0.4, 0.9), seg=8), sp(0.1, "#EF4444", (-1.4, 0.85, 0.9), emit=4.0 * (0.5 + 0.5 * math.sin(t * 14)))))
        return (2.4, 0.5, 5.6), (0.2, 1.3, 0.0), 52.0

    if scene == "plan_map":
        _map(reg, t)
        reg.add("site_markers", M(*[M(cy(0.03, 0.03, 0.6, "#F8FAFC", pos=(x, 0.32, z), seg=8), sp(0.1, "#22D3EE", (x, 0.66 + 0.04 * math.sin(t * 5), z), emit=3.0)) for x, z in ((-1.75, 0.05), (-1.1, -0.75))]))
        reg.add("year_2032", M(_number((0.6, 1.2, -1.4), "2032", 0.42, "#22D3EE"), bx(2.0, 0.6, 0.05, "#082F49", pos=(0.6, 1.2, -1.46))))
        reg.add("mini_smr_icon", _dome((-1.75, 0.08, 0.05), 0.12 + 0.06 * u))
        return (-0.4, 4.6, 3.6), (-0.6, 0.2, -0.2), 48.0

    if scene == "versus":
        left = M(_dome((0.0, 0.0, 0.0), 0.3), _bolt((0.45, 0.9, 0.1), (0.35, 0.45, 0.1), seed=1.0, jag=0.05, n=4, r=0.02), check_mark((0.0, 1.05, 0.2), 0.12))
        right = M(_dome((0.0, 0.0, 0.0), 0.3), tb([(-0.2, 0.6, 0.31), (0.0, 0.45, 0.31), (0.1, 0.3, 0.31)], 0.02, "#0A0A0A"), _hourglass((0.45, 0.0, 0.1), 0.35, 0.5))
        return _versus(reg, p, "k3", left, right)

    if scene == "coal_plant":
        reg.add("site_ground", ground("#44403C"))
        reg.add("coal_power_plant", M(bx(2.6, 1.4, 1.6, "#78716C", pos=(0.0, 0.7, -0.4)), *[cy(0.28, 0.2, 3.4, "#A8A29E", pos=(-0.8 + 1.6 * k, 1.7, -1.2), seg=18) for k in range(2)],
                                      *[ring_xz((-0.8 + 1.6 * k, 3.0, -1.2), 0.24, 0.04, "#DC2626") for k in range(2)]))
        reg.add("coal_smoke", M(*[smoke((-0.8 + 1.6 * k + 0.3 * u, 3.6 + 0.4 * ((t + k * 0.5) % 1.0), -1.2), 1.4, 7, "#57534E", 0.75) for k in range(2)]))
        reg.add("coal_pile", M(*[sp(1.0, "#1C1917", (0, 0, 0), sub=2).transformed(scale=(0.9 - 0.15 * k, 0.45 - 0.08 * k, 0.7), pos=(2.2 + 0.2 * k, 0.1, 0.8 - 0.3 * k)) for k in range(3)]))
        reg.add("coal_conveyor", M(tb([(2.0, 0.6, 0.6), (1.2, 1.3, 0.2)], 0.08, "#475569"), *[sp(0.06, "#0A0A0A", (2.0 - 0.8 * ((t + k * 0.2) % 1.0), 0.7 + 0.7 * ((t + k * 0.2) % 1.0), 0.6 - 0.4 * ((t + k * 0.2) % 1.0))) for k in range(5)]))
        return (1.6, 0.6, 6.0), (0.4, 1.8, -0.4), 50.0

    if scene == "zero_carbon":
        _npp(reg, t, gens=False, pumps=False)
        reg.add("clean_steam", M(*[sp(0.25 + 0.05 * k, "#F8FAFC", (2.9 + 0.1 * k, 1.8 + 0.35 * k + 0.2 * ((t * 1.2) % 1.0), 0.1), alpha=0.55) for k in range(5)]))
        c = (-1.6, 2.4, 1.0)
        reg.add("co2_molecule_crossed", M(sp(0.18, "#1F2937", c), sp(0.15, "#EF4444", (c[0] - 0.33, c[1], c[2])), sp(0.15, "#EF4444", (c[0] + 0.33, c[1], c[2])),
                                          stop_ring((c[0], c[1], c[2] + 0.25), 0.5)))
        reg.add("green_leaf_check", M(sp(1.0, "#22C55E", (0, 0, 0), emit=1.0).transformed(scale=(0.3, 0.05, 0.16), rot=(0.4, 0.5, 0.0), pos=(0.9, 2.6, 1.0)), check_mark((1.5, 2.6, 1.0), 0.2)))
        return (0.4, 1.2, 6.4), (0.2, 1.6, 0.0), 48.0

    if scene == "day_night":
        reg.add("site_ground", ground("#1E293B"))
        reg.add("solar_panel_row", M(*[M(bx(0.9, 0.04, 0.6, "#1E3A8A", pos=(-2.6 + 1.0 * k, 0.5, 0.6), rot=(0.5, 0, 0)), cy(0.025, 0.025, 0.45, "#94A3B8", pos=(-2.6 + 1.0 * k, 0.22, 0.6), seg=6)) for k in range(4)]))
        reg.add("moon_night", M(sp(0.35, "#F1F5F9", (-2.4, 3.1, -1.5), emit=1.4), *[sp(0.03, "#F8FAFC", (-3.5 + 0.6 * k, 3.3 + 0.3 * math.sin(k * 2), -1.8), emit=3.0) for k in range(8)]))
        reg.add("reactor_dome", _dome((1.6, 0.0, -0.4), 0.8))
        reg.add("power_bars_compare", M(_bar((-1.2, 0.0, 1.6), 0.2 + 0.1 * math.sin(t * 3), "#FACC15", 0.3), _bar((1.6, 0.0, 1.6), 1.3, "#22D3EE", 0.3, 2.4),
                                        _bolt((1.6, 1.9, 1.6), (1.6, 1.45, 1.6), seed=2.0, jag=0.05, n=4, r=0.025)))
        return (0.0, 1.4, 6.0), (-0.2, 1.2, 0.0), 48.0

    if scene == "fuel_pellet":
        reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 2.6, 0.03, "#22D3EE", emit=1.0)))
        reg.add("fingertip_hand", M(cy(0.11, 0.1, 0.7, "#F2C7A5", pos=(-1.3, 0.75, 0.3), rot=(0, 0, 0.3), seg=14), sp(0.105, "#F2C7A5", (-1.4, 1.08, 0.3), sub=2),
                                    bx(0.4, 0.4, 0.3, "#F2C7A5", pos=(-1.15, 0.3, 0.3))))
        reg.add("fuel_pellet", M(cy(0.05, 0.05, 0.08, "#475569", pos=(-1.42, 1.23, 0.3), seg=14, rough=0.3), ring_xz((-1.42, 1.27, 0.3), 0.12, 0.01, "#22D3EE", emit=3.0)))
        reg.add("equals_sign", M(bx(0.5, 0.07, 0.07, "#F8FAFC", pos=(-0.2, 1.05, 0.3), emit=2.0), bx(0.5, 0.07, 0.07, "#F8FAFC", pos=(-0.2, 0.85, 0.3), emit=2.0)))
        g = 0.4 + 0.6 * u
        reg.add("coal_ton_pile", M(*[sp(1.0, "#1C1917", (0, 0, 0), sub=2).transformed(scale=(0.9 * g, 0.6 * g, 0.8 * g), pos=(1.3 + 0.1 * k, 0.1 + 0.15 * k * g, 0.0 - 0.1 * k)) for k in range(3)],
                                   _number((1.3, 1.5, 0.3), "1", 0.4, "#FACC15")))
        return (0.0, 1.1, 4.0), (0.0, 0.9, 0.2), 44.0

    if scene == "ring_of_fire":
        _map(reg, t, babel_glow=0.0)
        pts = [(-4.1, 0.1, -0.9), (-2.6, 0.1, 0.8), (-0.9, 0.1, 1.65), (1.5, 0.1, 1.8), (2.8, 0.1, 1.35), (3.0, 0.1, 0.6), (2.3, 0.1, 0.45), (2.2, 0.1, -0.4), (2.0, 0.1, -1.5)]
        k = max(2, int(len(pts) * (0.4 + 0.6 * u)))
        reg.add("ring_of_fire_line", tb(pts[:k], 0.05, "#EF4444", emit=3.0))
        reg.add("volcano_cones", M(*[M(cy(0.12, 0.02, 0.22, "#7C2D12", pos=(x, 0.15, z), seg=10), sp(0.03, "#F97316", (x, 0.28, z), emit=3.0)) for x, z in
                                     ((-3.6, -0.5), (-3.0, 0.0), (-2.5, 0.4), (-1.5, 1.0), (-0.8, 1.15), (-0.2, 1.2), (0.6, 1.4), (1.4, 1.42), (2.4, -0.6))]))
        reg.add("quake_epicenters", M(*[ring_xz((x, 0.08, z), 0.1 + 0.4 * ((t + q * 0.3) % 1.0), 0.02, "#FACC15", emit=2.8) for q, (x, z) in enumerate(((-2.8, 0.7), (-0.4, 1.7), (2.7, 1.0), (2.3, -0.9)))]))
        return (0.0, 7.0, 3.0), (0.0, 0.0, 0.2), 50.0

    if scene == "tsunami":
        _npp(reg, t, steam=0.3)
        zf = SEA_Z - 5.0 + 4.6 * u
        reg.add("tsunami_wave", _tsunami(zf, 1.6 + 0.6 * u, t))
        reg.add("spray_over_wall", M(*[sp(0.1, "#E0F2FE", (-5 + 0.7 * k, 0.9 + 1.4 * u * ((k * 0.37) % 1.0), SEA_Z + 0.3 * u), emit=0.6, alpha=0.8) for k in range(15)]))
        return (1.6, 0.5, 6.4), (0.0, 1.3, -1.6), 52.0

    if scene == "waste_cask":
        reg.add("site_ground", ground("#334155"))
        reg.add("dry_casks", M(*[M(cy(0.32, 0.32, 1.3, "#94A3B8", pos=(-1.6 + 0.8 * k, 0.65, -0.3), seg=24, rough=0.3), cy(0.34, 0.34, 0.08, "#475569", pos=(-1.6 + 0.8 * k, 1.32, -0.3), seg=24))
                                 for k in range(5)]))
        tc = (0.0, 2.2, 0.4)
        reg.add("radiation_trefoil", M(cy(0.42, 0.42, 0.03, "#FACC15", pos=tc, rot=(PI / 2, 0, 0), seg=28, emit=1.2), sp(0.06, "#0A0A0A", (tc[0], tc[1], tc[2] + 0.03)),
                                       *[M(*[tb([(tc[0] + 0.1 * math.cos(a + d), tc[1] + 0.1 * math.sin(a + d), tc[2] + 0.03), (tc[0] + 0.36 * math.cos(a + d), tc[1] + 0.36 * math.sin(a + d), tc[2] + 0.03)], 0.03, "#0A0A0A")
                                             for d in (-0.4, -0.2, 0.0, 0.2, 0.4)]) for a in (PI / 2 + t * 0.5, PI / 2 + 2.094 + t * 0.5, PI / 2 + 4.189 + t * 0.5)]))
        reg.add("waste_timeline", M(bx(4.4 * (0.3 + 0.7 * u), 0.06, 0.06, "#A78BFA", pos=(-2.2 + 2.2 * (0.3 + 0.7 * u), 0.15, 1.2), emit=2.4),
                                    *[bx(0.03, 0.2, 0.03, "#C4B5FD", pos=(-2.2 + 0.44 * k, 0.2, 1.2), emit=2.0) for k in range(int(1 + 10 * u))]))
        reg.add("spent_fuel_pool", M(bx(1.6, 0.3, 1.0, "#1E293B", pos=(2.6, 0.15, -0.6)), bx(1.4, 0.05, 0.85, "#38BDF8", pos=(2.6, 0.3, -0.6), emit=1.6, alpha=0.7)))
        return (0.0, 1.6, 5.4), (0.2, 1.1, 0.0), 48.0

    if scene == "cost_delay":
        reg.add("site_ground", M(ground("#57534E"), bx(6.0, 0.04, 4.0, "#A8A29E", pos=(0, 0.02, -0.6))))
        reg.add("half_built_dome", M(cy(1.0, 1.0, 0.9 + 0.3 * u, "#D6D3D1", pos=(0.0, 0.45 + 0.15 * u, -1.0), seg=32), *[cy(0.02, 0.02, 2.0, "#F97316", pos=(math.cos(a), 1.0, -1.0 + math.sin(a)), seg=6) for a in [k * 0.785 for k in range(8)]]))
        reg.add("construction_crane", M(bx(0.15, 3.8, 0.15, "#FACC15", pos=(1.8, 1.9, -1.4)), bx(3.0, 0.12, 0.12, "#FACC15", pos=(1.0, 3.8, -1.4)), tb([(0.1, 3.75, -1.4), (0.1, 2.6, -1.4)], 0.01, "#1C1917"),
                                       bx(0.3, 0.2, 0.3, "#78716C", pos=(0.1, 2.5, -1.4))))
        reg.add("money_tower", M(*[_bills((-1.8, 0.0, 0.7 + 0.0 * k), 6 + int(18 * u)) for k in range(1)], *[_coins((-1.2 + 0.3 * k, 0.0, 1.0), 3 + 2 * k + int(3 * u)) for k in range(3)]))
        reg.add("calendar_pages", M(*[bx(0.35, 0.4, 0.01, "#F8FAFC", pos=(1.6 + 0.5 * math.sin(k * 1.3 + t), 0.6 + 2.0 * ((t * 0.6 + k * 0.17) % 1.0), 1.0 + 0.2 * k), rot=(0.4 * k, t + k, 0.2), emit=0.6) for k in range(6)],
                                    _calendar((1.4, 0.55, 1.2), "2032", 0.55)))
        return (0.2, 1.4, 6.0), (0.0, 1.4, -0.3), 48.0

    if scene == "reactor_cut":
        _reactor_cut(reg, t, ins=0.0, heat=0.4)
        reg.add("cut_plane_glow", M(ring_xy((0.0, 1.5, 1.56), 1.55, 0.02, "#22D3EE", emit=3.0 * (1 - u) + 0.5)))
        return (0.4, 1.8, 4.8), (0.3, 1.3, 0.0), 44.0

    if scene == "scram":
        _reactor_cut(reg, t, ins=u, heat=0.6 * (1 - u) + 0.1, shell=False)
        reg.add("scram_arrows", M(*[arrow((-0.6 - 0.3 * k, 3.4, 0.3), (-0.6 - 0.3 * k, 2.6 - 0.6 * u, 0.3), "#22C55E", 0.04, 2.8) for k in range(2)]))
        reg.add("seismic_sensor", M(bx(0.4, 0.3, 0.3, "#1F2937", pos=(-1.6, 0.15, 0.6)), _sine(-1.85, -1.35, 0.4, 0.76, 0.06, 0.12, t * 20, "#F97316", 0.012)))
        reg.add("scram_check", check_mark((0.9, 2.6, 0.3), 0.3 * (0.3 + 0.7 * u)))
        return (0.6, 1.6, 4.0), (0.0, 1.5, 0.0), 44.0

    if scene == "decay_heat":
        _reactor_cut(reg, t, ins=1.0, heat=0.45, shell=False)
        reg.add("decay_thermometer", M(cy(0.07, 0.07, 1.6, "#F8FAFC", pos=(-1.3, 1.2, 0.4), seg=12, alpha=0.6), sp(0.14, "#EF4444", (-1.3, 0.35, 0.4), emit=2.0),
                                       cy(0.045, 0.045, 0.6 + 0.6 * u, "#EF4444", pos=(-1.3, 0.4 + 0.3 + 0.3 * u, 0.4), seg=10, emit=2.0)))
        reg.add("heat_shimmer", M(*[tb([(-0.3 + 0.15 * k, 1.5 + 0.08 * j, 0.0 + 0.05 * math.sin(j + t * 8 + k)) for j in range(10)], 0.01, "#FB923C", emit=2.6, alpha=0.7) for k in range(5)]))
        return (0.6, 1.3, 3.8), (-0.2, 1.2, 0.0), 44.0

    if scene == "pumps":
        _npp(reg, t, steam=0.4)
        reg.add("power_cables", M(tb([(-2.1, 0.6, -1.75), (-1.2, 0.9, -2.2), (0.2, 0.6, SEA_Z + 0.75)], 0.03, "#111827"), tb([(-1.4, 0.56, -2.2), (-0.8, 0.8, -1.2), (-0.6, 0.6, -0.4)], 0.03, "#111827"),
                                  *[sp(0.04, "#FACC15", (-2.1 + 2.3 * f, 0.6 + 0.3 * math.sin(PI * f), -1.75 - 0.9 * f), emit=3.5) for f in [((t * 0.8 + q * 0.25) % 1.0) for q in range(4)]]))
        reg.add("coolant_flow_dots", M(*[sp(0.05, "#38BDF8", (0.2, 0.32, SEA_Z + 0.75 + (SEA_Z * -1 - 1.75) * ((t * 0.9 + q * 0.2) % 1.0)), emit=3.0) for q in range(5)]))
        return (-3.2, 2.6, 3.2), (-0.6, 0.5, -1.8), 48.0

    if scene == "gen_flood":
        _npp(reg, t, steam=0.1)
        wl = 0.15 + 0.85 * u
        reg.add("flood_water", bx(11.0, wl, 5.0, "#0E7490", pos=(-0.5, wl / 2, -1.5), alpha=0.7, emit=0.2, rough=0.15))
        reg.add("short_sparks", M(*[_bolt((-2.4 + 0.5 * k, 0.6, -1.7), (-2.3 + 0.5 * k, 0.9, -1.6), seed=k + int(t * 8), jag=0.06, n=4, r=0.015) for k in range(3)]))
        reg.add("pump_stop_sign", M(stop_ring((0.7, 1.4, SEA_Z + 0.9), 0.35), stop_ring((-2.1, 1.5, -1.6), 0.3)))
        reg.add("floating_debris", M(*[bx(0.3, 0.06, 0.15, "#78350F", pos=(-3.0 + 0.9 * k, wl + 0.03, -0.4 + 0.3 * math.sin(k)), rot=(0, k, 0)) for k in range(6)]))
        return (-3.6, 1.4, 2.6), (-1.0, 0.5, -1.8), 50.0

    if scene == "overheat":
        _reactor_cut(reg, t, ins=1.0, heat=0.5 + 0.5 * u, water=1.0 - 0.7 * u, shell=False)
        reg.add("steam_burst", M(*[sp(0.15 + 0.04 * k, "#F1F5F9", (0.1 * math.sin(k * 2.0), 1.9 + 0.12 * k + 0.2 * ((t * 2) % 1.0), 0.1 * math.cos(k * 2.0)), alpha=0.5) for k in range(8)]))
        reg.add("warning_light", M(cy(0.12, 0.12, 0.2, "#EF4444", pos=(-1.3, 2.6, 0.2), seg=14, emit=4.0 * (0.5 + 0.5 * math.sin(t * 16))), bx(0.3, 0.1, 0.3, "#1F2937", pos=(-1.3, 2.45, 0.2))))
        return (0.5, 1.5, 3.8), (0.0, 1.4, 0.0), 44.0

    if scene == "passive_cool":
        reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 2.6, 0.03, "#22C55E", emit=1.0)))
        reg.add("smr_module", M(cy(0.45, 0.45, 1.6, "#94A3B8", pos=(0.0, 0.8, 0.0), seg=24, alpha=0.5),
                                *[cy(0.03, 0.03, 0.7, "#22D3EE", pos=(-0.15 + 0.1 * i, 0.6, -0.1 + 0.1 * j), seg=6, emit=2.0) for i in range(4) for j in range(3)]))
        reg.add("passive_water_tank", M(bx(1.6, 0.7, 1.0, "#1E3A8A", pos=(0.0, 2.8, 0.0), alpha=0.6), bx(1.5, 0.55, 0.9, "#38BDF8", pos=(0.0, 2.75, 0.0), alpha=0.6, emit=0.6)))
        reg.add("gravity_arrows", M(*[arrow((x, 2.4, 0.6), (x, 1.5 - 0.2 * u, 0.6), "#38BDF8", 0.04, 2.8) for x in (-0.6, 0.6)]))
        f = (t * 0.6) % 1.0
        loop = [(0.6, 0.4, 0.5), (1.2, 0.6, 0.5), (1.2, 2.2, 0.5), (0.6, 2.4, 0.5)]
        reg.add("convection_loop", M(tb(loop, 0.03, "#F97316", emit=2.0), tb([(-0.6, 2.4, 0.5), (-1.2, 2.2, 0.5), (-1.2, 0.6, 0.5), (-0.6, 0.4, 0.5)], 0.03, "#38BDF8", emit=2.0),
                                     sp(0.06, "#FDE68A", (1.2, 0.6 + 1.6 * f, 0.5), emit=3.0), sp(0.06, "#BAE6FD", (-1.2, 2.2 - 1.6 * f, 0.5), emit=3.0)))
        reg.add("no_pump_icon", M(cy(0.18, 0.18, 0.35, "#475569", pos=(1.9, 0.18, 0.6), rot=(0, 0, PI / 2), seg=14), _xmark((1.9, 0.75, 0.6), 0.22)))
        return (0.4, 1.6, 4.8), (0.2, 1.5, 0.2), 46.0

    if scene == "babel_low":
        _map(reg, t)
        reg.add("low_seismic_rings", M(*[ring_xz((-1.75, 0.07, 0.05), 0.1 + 0.15 * ((t + k * 0.5) % 1.0), 0.015, "#22C55E", emit=2.6) for k in range(2)]))
        reg.add("java_quake_rings", M(*[ring_xz((-0.9, 0.07, 1.5), 0.2 + 0.7 * ((t * 0.8 + k * 0.33) % 1.0), 0.025, "#EF4444", emit=2.6) for k in range(3)]))
        reg.add("babel_check", check_mark((-1.75, 0.6, 0.05), 0.25))
        return (-1.4, 3.2, 3.0), (-1.4, 0.1, 0.3), 46.0

    if scene == "boundary":
        reg.add("desk_floor", ground("#1E293B"))
        reg.add("blueprint_sheet", M(bx(2.4, 0.04, 1.5, "#1D4ED8", pos=(0.0, 0.82, 0.0), emit=0.4), bx(2.6, 0.06, 1.7, "#78350F", pos=(0.0, 0.77, 0.0)),
                                     *[cy(0.05, 0.05, 0.76, "#78350F", pos=(x, 0.38, z), seg=8) for x in (-1.2, 1.2) for z in (-0.75, 0.75)],
                                     ring_xz((-0.5, 0.85, 0.0), 0.35, 0.012, "#E0F2FE", emit=2.0), *[tb([(0.1, 0.85, -0.5 + 0.2 * k), (1.0, 0.85, -0.5 + 0.2 * k)], 0.008, "#E0F2FE", emit=2.0) for k in range(6)]))
        reg.add("site_question", question_mark((-0.5, 1.2 + 0.05 * math.sin(t * 4), 0.0), 0.45))
        reg.add("regulation_folder", M(bx(0.6, 0.06, 0.8, "#F59E0B", pos=(0.7, 0.88, 0.1), rot=(0, 0.3, 0)), bx(0.5, 0.02, 0.7, "#F8FAFC", pos=(0.7, 0.92, 0.1), rot=(0, 0.3, 0))))
        reg.add("pending_hourglass", _hourglass((1.45, 0.8, -0.3), 0.45, u))
        return (0.4, 2.2, 3.0), (0.2, 0.9, 0.0), 46.0

    if scene == "poll":
        left = M(_dome((0.0, 0.0, 0.0), 0.28), check_mark((0.0, 0.85, 0.2), 0.16))
        right = M(_dome((0.0, 0.0, 0.0), 0.28), stop_ring((0.0, 0.85, 0.2), 0.16))
        return poll_stage(reg, p, ("poll_plinth_setuju", "poll_plinth_tolak"), left, right)

    if scene == "cta":
        return cta_stage(reg, p, "k3")
    raise KeyError(scene)


SCENE_META["KT-K3"] = {
    "reactor_quake": _m("hook_danger", ["reactor_dome", "seismic_rings", "ground_crack_quake", "turbine_hall"], (0.0, 2.0, 0.0)),
    "plan_map": _m("story_wide", ["indonesia_islands", "babel_island", "site_markers", "year_2032"], (-1.75, 0.7, 0.05)),
    "versus": _m("rising_threat", ["versus_plinth_pro_k3", "versus_plinth_kontra_k3", "balance_scale_k3", "versus_question_k3"], (0.0, 1.9, 0.3)),
    "coal_plant": _m("story_detail", ["coal_power_plant", "coal_smoke", "coal_pile", "coal_conveyor"], (0.0, 3.6, -1.2)),
    "zero_carbon": _m("reveal_detail", ["reactor_dome", "clean_steam", "co2_molecule_crossed", "green_leaf_check"], (-1.6, 2.4, 1.0)),
    "day_night": _m("story_detail", ["solar_panel_row", "moon_night", "reactor_dome", "power_bars_compare"], (1.6, 1.4, 1.6)),
    "fuel_pellet": _m("reveal_detail", ["fuel_pellet", "fingertip_hand", "equals_sign", "coal_ton_pile"], (-1.42, 1.25, 0.3)),
    "ring_of_fire": _m("rising_threat", ["ring_of_fire_line", "volcano_cones", "indonesia_islands", "quake_epicenters"], (-0.9, 0.1, 1.6)),
    "tsunami": _m("fail_tsunami", ["tsunami_wave", "seawall", "reactor_dome", "coast_sea"], (0.0, 1.8, SEA_Z - 0.5)),
    "waste_cask": _m("story_detail", ["dry_casks", "radiation_trefoil", "waste_timeline", "spent_fuel_pool"], (0.0, 2.2, 0.4)),
    "cost_delay": _m("fail_cost", ["half_built_dome", "construction_crane", "money_tower", "calendar_pages"], (-1.8, 0.8, 0.7)),
    "reactor_cut": _m("reveal_cutaway", ["containment_shell_cut", "reactor_vessel", "fuel_rods", "control_rods", "coolant_loops"], (0.0, 1.2, 0.0)),
    "scram": _m("reveal_detail", ["control_rods", "fuel_rods", "scram_arrows", "scram_check"], (0.0, 1.6, 0.0)),
    "decay_heat": _m("rising_threat", ["decay_thermometer", "heat_shimmer", "fuel_rods", "reactor_vessel"], (-1.3, 1.2, 0.4)),
    "pumps": _m("reveal_detail", ["cooling_pumps", "diesel_generators", "power_cables", "coolant_flow_dots"], (-2.1, 0.7, -2.2)),
    "gen_flood": _m("fail_flood", ["flood_water", "diesel_generators", "short_sparks", "pump_stop_sign"], (-2.1, 0.8, -2.0)),
    "overheat": _m("fail_overheat", ["fuel_rods", "steam_burst", "warning_light", "reactor_vessel"], (0.0, 1.0, 0.0)),
    "passive_cool": _m("fix_step", ["smr_module", "passive_water_tank", "gravity_arrows", "convection_loop", "no_pump_icon"], (0.0, 2.8, 0.5)),
    "babel_low": _m("fix_step", ["babel_island", "low_seismic_rings", "java_quake_rings", "babel_check"], (-1.75, 0.3, 0.05)),
    "boundary": _m("boundary_check", ["blueprint_sheet", "site_question", "regulation_folder", "pending_hourglass"], (-0.5, 1.3, 0.0)),
    "poll": _m("ab_poll_stage", ["poll_plinth_setuju", "poll_plinth_tolak"], (0.0, 0.8, 0.0)),
    "cta": _CTA("k3"),
}
_BUILDERS["KT-K3"] = _build_k3
