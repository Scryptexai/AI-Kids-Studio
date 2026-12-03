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
