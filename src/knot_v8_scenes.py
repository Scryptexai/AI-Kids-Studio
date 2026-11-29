"""
Knot Theory V8 — 3D scene builders for the HOT-topic Shorts (`src/knot_v8_scenes.py`)

One builder per (episode, scene). Every builder registers distinct, named, multi-part 3D objects in a
`SceneObjectRegistry` (re-used from V6) and returns a camera (eye, target, fov) that the V6 auto-framer
re-fits around the scene's hero objects. `p` in [0, 1] animates geometry (fire grows, water rises,
piston climbs ...). `SCENE_META[ep][scene]` lists the recipe (SFX / HUD behaviour), hero objects used for
framing + density QA, and the world-space anchor of the HUD pointer callout.

Episodes:
  KT-H01 kitchen grease fire (water -> steam explosion -> fireball; lid smothers)
  KT-H02 Bendungan Ciawi dry dam (empty basin swallows the flood peak through a small conduit)
  KT-H03 LPG leak (heavier-than-air gas pools on the floor; switch spark; ventilate low)
  KT-H04 Demak subsidence (school roof in the sea; clay compaction from deep wells; 575 km sea wall)
  KT-H05 car stalled in flood (intake swallows water; hydrolock bends the connecting rod)
"""

from __future__ import annotations

import math
from typing import Callable, Dict, List, Tuple

from src.knot_v3_uplevel import ArchBuilderV3, HumanRigV3, PrecisionMechV3
from src.knot_v4_models import V4HeroModels
from src.knot_v5_props import V5HeroProps, _circle_path_xy, _circle_path_xz
from src.knot_v6_objects import KitV6, SceneObjectRegistry, _ground_xz
from src.renderer3d import (
    FLAG_DEFAULT,
    FLAG_GROUND,
    Mesh,
    hex_rgb,
    make_beveled_box,
    make_cylinder,
    make_icosphere,
    make_flat_quad_xz,
    make_tube_along_path,
)

Vec = Tuple[float, float, float]
Cam = Tuple[Vec, Vec, float]
PI = math.pi


# =============================================================================
# Primitive helpers
# =============================================================================
def bx(w, h, d, hx, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), bevel=0.02, emit=0.0, alpha=1.0, rough=0.55, flags=FLAG_DEFAULT) -> Mesh:
    return make_beveled_box(w, h, d, hex_rgb(hx), bevel=bevel, alpha=alpha, emission=emit, roughness=rough, flags=flags).transformed(pos=pos, rot=rot)


def cy(rb, rt, h, hx, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), seg=16, emit=0.0, alpha=1.0, rough=0.5, capped=True) -> Mesh:
    return make_cylinder(rb, rt, h, hex_rgb(hx), segments=seg, capped=capped, alpha=alpha, emission=emit, roughness=rough).transformed(pos=pos, rot=rot)


def sp(r, hx, pos=(0.0, 0.0, 0.0), emit=0.0, alpha=1.0, sub=1, rough=0.55) -> Mesh:
    return make_icosphere(r, hex_rgb(hx), subdivisions=sub, alpha=alpha, emission=emit, roughness=rough).transformed(pos=pos)


def tb(pts, r, hx, emit=0.0, alpha=1.0, sides=8, closed=False) -> Mesh:
    return make_tube_along_path(pts, r, hex_rgb(hx), sides=sides, closed=closed, alpha=alpha, emission=emit)


def arrow(a: Vec, b: Vec, hx="#38BDF8", r=0.04, emit=1.8) -> Mesh:
    return KitV6.arrow_3d(a, b, hx, r, emit)


def ring_xz(c: Vec, r: float, t: float, hx: str, emit=0.0, alpha=1.0, n=28) -> Mesh:
    return tb(_circle_path_xz(c[0], c[1], c[2], r, n), t, hx, emit=emit, alpha=alpha, closed=True)


def ring_xy(c: Vec, r: float, t: float, hx: str, emit=0.0, alpha=1.0, n=28) -> Mesh:
    return tb(_circle_path_xy(c[0], c[1], c[2], r, n), t, hx, emit=emit, alpha=alpha, closed=True)


def M(*parts) -> Mesh:
    flat: List[Mesh] = []
    for x in parts:
        if isinstance(x, (list, tuple)):
            flat.extend(x)
        else:
            flat.append(x)
    return Mesh.merge(flat)


def ground(hx: str) -> Mesh:
    return _ground_xz(24.0, 24.0, hex_rgb(hx), flags=FLAG_GROUND)


def person(pos: Vec, yaw=0.0, scale=1.0, role="civilian_m", jacket="#2563EB", shirt="#F8FAFC", pants="#1E293B",
           point=0.0, startled=0.0, wave=0.0, walk=0.0, t=0.0) -> Mesh:
    return HumanRigV3.build(pos=pos, rot_y=yaw, scale=scale, role=role, jacket_hex=jacket, shirt_hex=shirt,
                            pants_hex=pants, walk_phase=walk * 6.0, walk_amp=1.0 if walk else 0.0,
                            point_arm=point, startled=startled, wave_cta=wave, time_s=t)


def flame(pos: Vec, s: float = 1.0, t: float = 0.0, n: int = 7) -> Mesh:
    """Stylised flickering flame cluster (emissive cones + embers), height ~0.55*s."""
    parts = []
    for k in range(n):
        a = k * 2.399
        rr = 0.10 * s * (0.3 + 0.7 * ((k * 37) % 10) / 10.0)
        fl = 0.75 + 0.25 * math.sin(t * 9.0 + k * 1.7)
        h = s * (0.30 + 0.28 * ((k * 53) % 10) / 10.0) * fl
        x, z = pos[0] + math.cos(a) * rr, pos[2] + math.sin(a) * rr
        col = ("#F97316", "#FB923C", "#FACC15", "#EF4444")[k % 4]
        parts.append(cy(0.07 * s, 0.0, h, col, pos=(x, pos[1] + h * 0.5, z), seg=8, emit=3.2, alpha=0.92))
    parts.append(cy(0.05 * s, 0.0, 0.62 * s, "#FEF08A", pos=(pos[0], pos[1] + 0.31 * s, pos[2]), seg=8, emit=4.0))
    return M(parts)


def smoke(c: Vec, s: float, n: int = 6, hx="#64748B", alpha=0.8) -> Mesh:
    return M([sp(0.18 * s * (0.7 + 0.1 * k), hx, (c[0] + 0.22 * s * math.cos(k * 2.1), c[1] + 0.12 * s * k, c[2] + 0.18 * s * math.sin(k * 2.1)), alpha=alpha) for k in range(n)])


def stop_ring(c: Vec, r: float = 0.22) -> Mesh:
    return M(ring_xy(c, r, 0.03, "#EF4444", emit=3.0), tb([(c[0] - r * 0.7, c[1] - r * 0.7, c[2]), (c[0] + r * 0.7, c[1] + r * 0.7, c[2])], 0.03, "#EF4444", emit=3.0))


def check_mark(c: Vec, s: float = 0.2) -> Mesh:
    return tb([(c[0] - s * 0.6, c[1], c[2]), (c[0] - s * 0.15, c[1] - s * 0.45, c[2]), (c[0] + s * 0.7, c[1] + s * 0.55, c[2])], 0.03 * s / 0.2, "#22C55E", emit=2.8)


def question_mark(c: Vec, s: float = 0.4, hx="#FACC15") -> Mesh:
    pts = [(c[0] + s * 0.5 * math.cos(a), c[1] + s * 0.55 + s * 0.45 * math.sin(a), c[2]) for a in [PI * (1.0 - k / 10.0) for k in range(0, 14)]]
    pts.append((c[0], c[1] + s * 0.05, c[2]))
    return M(tb(pts, 0.06 * s, hx, emit=2.6, sides=10), sp(0.08 * s, hx, (c[0], c[1] - s * 0.25, c[2]), emit=2.6))


def phone(pos: Vec, rot=(0.0, 0.0, 0.0), s=1.0) -> Mesh:
    return M(bx(0.09 * s, 0.17 * s, 0.015 * s, "#0F172A", pos=pos, rot=rot, bevel=0.01),
             bx(0.075 * s, 0.14 * s, 0.006 * s, "#38BDF8", pos=(pos[0], pos[1], pos[2] + 0.009 * s), rot=rot, bevel=0.003, emit=2.2))


def lerp(a, b, u):
    return a + (b - a) * u


def clamp01(u):
    return max(0.0, min(1.0, u))


def ease(u):
    u = clamp01(u)
    return u * u * (3 - 2 * u)


# =============================================================================
# Shared CTA stages (A/B poll + white subscribe button)
# =============================================================================
def poll_stage(reg: SceneObjectRegistry, p: float, ids: Tuple[str, str], left: Mesh, right: Mesh) -> Cam:
    reg.add(ids[0], M(ground("#0F172A"), cy(0.58, 0.64, 0.42, "#1E3A8A", pos=(-0.82, 0.21, 0.0), seg=24),
                      ring_xz((-0.82, 0.43, 0.0), 0.6, 0.03, "#38BDF8", emit=2.4), left.transformed(pos=(-0.82, 0.42, 0.0))))
    reg.add(ids[1], M(cy(0.58, 0.64, 0.42, "#7C2D12", pos=(0.82, 0.21, 0.0), seg=24),
                      ring_xz((0.82, 0.43, 0.0), 0.6, 0.03, "#FB923C", emit=2.4), right.transformed(pos=(0.82, 0.42, 0.0), rot=(0.0, p * 1.2, 0.0))))
    return (0.0, 1.38, 3.25 - 0.20 * p), (0.0, 0.62, 0.0), 38.0


def cta_stage(reg: SceneObjectRegistry, p: float, tag: str) -> Cam:
    return KitV6.cta_white_button_stage(p, reg, (f"cta_pedestal_{tag}", f"white_subscribe_3d_{tag}", f"cursor_click_hand_{tag}"))


# =============================================================================
# KT-H01 — KITCHEN GREASE FIRE
# =============================================================================
WOK = (0.0, 0.74, -0.75)


def _wok(pos: Vec = WOK, s: float = 1.0, oil_glow: float = 1.0) -> Mesh:
    x, y, z = pos
    return M(
        cy(0.10 * s, 0.30 * s, 0.13 * s, "#1F2937", pos=(x, y + 0.065 * s, z), seg=24, rough=0.35, capped=True),
        cy(0.27 * s, 0.27 * s, 0.012 * s, "#F59E0B", pos=(x, y + 0.11 * s, z), seg=24, emit=0.9 * oil_glow),
        tb([(x - 0.30 * s, y + 0.12 * s, z), (x - 0.52 * s, y + 0.16 * s, z)], 0.022 * s, "#78350F"),
        tb([(x + 0.29 * s, y + 0.12 * s, z), (x + 0.36 * s, y + 0.13 * s, z)], 0.018 * s, "#111827"),
    )


def _kitchen(reg: SceneObjectRegistry, fire: float = 1.0, t: float = 0.0, burner_on: float = 1.0) -> None:
    reg.add("kitchen_floor_walls", M(
        ground("#D6C7B0"),
        bx(5.2, 2.7, 0.10, "#F1E7D6", pos=(0.0, 1.35, -1.25)),
        bx(0.10, 2.7, 3.0, "#EADBC4", pos=(-2.6, 1.35, 0.25)),
        *[bx(5.2, 0.012, 0.11, "#CBB89C", pos=(0.0, 0.85 + k * 0.18, -1.19)) for k in range(5)],
    ))
    reg.add("kitchen_counter_tiled", M(
        bx(3.6, 0.66, 0.66, "#B45309", pos=(0.0, 0.33, -0.86)),
        bx(3.7, 0.05, 0.72, "#E7E5E4", pos=(0.0, 0.685, -0.86)),
        *[bx(0.02, 0.5, 0.01, "#78350F", pos=(-1.5 + k * 0.6, 0.32, -0.52)) for k in range(6)],
    ))
    reg.add("gas_stove_2_burner", M(
        bx(0.82, 0.07, 0.44, "#111827", pos=(0.0, 0.745, -0.80)),
        ring_xz((-0.20, 0.79, -0.80), 0.09, 0.012, "#475569"),
        ring_xz((0.20, 0.79, -0.80), 0.09, 0.012, "#475569"),
        *[cy(0.03, 0.03, 0.03, "#E5E7EB", pos=(sx, 0.745, -0.57), rot=(PI / 2, 0, 0), seg=10) for sx in (-0.2, 0.2)],
        *([ring_xz((0.20, 0.80, -0.80), 0.07, 0.014, "#3B82F6", emit=3.0)] if burner_on > 0.05 else []),
    ))
    reg.add("wok_hot_oil", _wok(oil_glow=0.6 + 0.6 * fire).transformed(pos=(0.2, 0.06, 0.05)))
    if fire > 0.02:
        reg.add("wok_flames", flame((WOK[0] + 0.2, WOK[1] + 0.20, WOK[2] + 0.05), 0.9 * fire + 0.15, t))
    reg.add("lpg_tank_melon_3kg", M(
        cy(0.14, 0.14, 0.34, "#16A34A", pos=(1.35, 0.20, -0.30), seg=18),
        sp(0.14, "#16A34A", (1.35, 0.37, -0.30)),
        cy(0.05, 0.05, 0.06, "#94A3B8", pos=(1.35, 0.52, -0.30), seg=10),
        tb([(1.35, 0.55, -0.30), (1.1, 0.7, -0.55), (0.45, 0.74, -0.75)], 0.012, "#111827"),
    ))
    reg.add("wall_cabinets", M(
        bx(1.6, 0.6, 0.36, "#92400E", pos=(-1.0, 1.85, -1.02)),
        *[bx(0.76, 0.54, 0.02, "#B45309", pos=(-1.4 + k * 0.8, 1.85, -0.83)) for k in range(2)],
        *[sp(0.022, "#FACC15", (-1.08 + k * 0.16, 1.85, -0.81)) for k in range(2)],
    ))
    reg.add("spice_rack_bottles", M(
        bx(0.7, 0.03, 0.14, "#78350F", pos=(1.25, 1.25, -1.13)),
        *[cy(0.035, 0.035, 0.14, c, pos=(0.98 + k * 0.13, 1.34, -1.13), seg=10) for k, c in enumerate(("#DC2626", "#F59E0B", "#16A34A", "#F8FAFC", "#7C3AED"))],
    ))
    reg.add("rice_cooker", M(cy(0.15, 0.14, 0.2, "#F8FAFC", pos=(-1.25, 0.81, -0.9), seg=18), cy(0.15, 0.10, 0.06, "#E11D48", pos=(-1.25, 0.94, -0.9), seg=18)))
    reg.add("cutting_board_veggies", M(
        bx(0.42, 0.03, 0.26, "#D97706", pos=(-0.72, 0.725, -0.78)),
        sp(0.05, "#DC2626", (-0.80, 0.77, -0.78)), sp(0.04, "#16A34A", (-0.66, 0.765, -0.74)), cy(0.02, 0.02, 0.18, "#F97316", pos=(-0.62, 0.75, -0.84), rot=(0, 0, PI / 2), seg=8),
    ))
    reg.add("kitchen_window_curtain", M(
        bx(0.9, 0.7, 0.04, "#7DD3FC", pos=(0.55, 1.75, -1.19), emit=0.6),
        bx(0.96, 0.05, 0.06, "#78350F", pos=(0.55, 2.12, -1.17)),
        bx(0.28, 0.72, 0.03, "#F472B6", pos=(0.20, 1.74, -1.15)), bx(0.28, 0.72, 0.03, "#F472B6", pos=(0.90, 1.74, -1.15)),
    ))


def _cook(pos: Vec, yaw=0.0, point=0.0, startled=0.0, t=0.0) -> Mesh:
    return person(pos, yaw, 1.18, role="civilian_f", jacket="#DB2777", shirt="#FDE68A", pants="#334155", point=point, startled=startled, t=t)


def _build_h01(scene: str, p: float, reg: SceneObjectRegistry) -> Cam:
    t = p * 2.0
    wok_c = (WOK[0] + 0.2, WOK[1] + 0.06, WOK[2] + 0.05)
    if scene == "wok_fire":
        _kitchen(reg, fire=1.7, t=t)
        reg.add("cook_protagonist", _cook((1.05, 0.0, -0.15), yaw=-1.1, point=0.9, t=t))
        tilt = 0.4 + 1.0 * ease(p)
        gx, gy, gz = 0.45, 1.25, -0.55
        reg.add("glass_of_water", M(
            cy(0.06, 0.07, 0.17, "#BAE6FD", pos=(gx, gy, gz), rot=(0.0, 0.0, tilt), seg=14, alpha=0.55),
            cy(0.055, 0.062, 0.10, "#38BDF8", pos=(gx - 0.02, gy - 0.02, gz), rot=(0.0, 0.0, tilt), seg=14, emit=0.6, alpha=0.8),
        ))
        reg.add("water_pour_stream", M([sp(0.028, "#38BDF8", (gx - 0.08 - 0.06 * k, gy - 0.05 - 0.09 * k * (0.4 + p), gz + 0.03 * k), emit=1.2) for k in range(1 + int(5 * p))]))
        return (1.55 - 0.3 * p, 1.55, 1.45 - 0.2 * p), (0.25, 0.95, -0.7), 40.0

    if scene == "fireball":
        _kitchen(reg, fire=1.0, t=t)
        g = 0.25 + 0.75 * ease(p)
        parts = []
        for k in range(26):
            a, h = k * 2.399, (k % 9) / 8.0
            r = (0.12 + 0.55 * h) * g
            parts.append(sp((0.16 + 0.10 * ((k * 7) % 5) / 5.0) * (0.5 + g), ("#F97316", "#FACC15", "#EF4444", "#FB923C")[k % 4],
                            (wok_c[0] + math.cos(a) * r, wok_c[1] + 0.25 + h * 1.75 * g, wok_c[2] + math.sin(a) * r * 0.7), emit=3.4, alpha=0.88))
        reg.add("fireball_plume", M(parts))
        reg.add("burning_oil_droplets", M([sp(0.025, "#FDBA74", (wok_c[0] + 0.9 * g * math.cos(k * 1.3), wok_c[1] + 0.3 + 1.2 * g * ((k * 13) % 7) / 7.0, wok_c[2] + 0.5 * g * math.sin(k * 1.3)), emit=3.0) for k in range(18)]))
        reg.add("ceiling_lamp_strip", M(bx(3.0, 0.08, 0.5, "#E7E5E4", pos=(0.0, 2.68, -1.0)), cy(0.12, 0.06, 0.1, "#FDE68A", pos=(0.2, 2.58, -0.9), emit=1.5)))
        reg.add("cook_protagonist", _cook((1.05 + 0.15 * p, 0.0, 0.25), yaw=-0.7, startled=1.0, t=t))
        reg.add("glass_of_water", cy(0.06, 0.07, 0.17, "#BAE6FD", pos=(0.7, 0.09, 0.45), rot=(PI / 2, 0, 0.4), seg=14, alpha=0.6))
        return (1.8, 1.25, 2.6 - 0.3 * p), (0.2, 1.35, -0.7), 42.0

    if scene == "kitchen_wide":
        _kitchen(reg, fire=0.8, t=t)
        reg.add("cook_protagonist", _cook((0.9, 0.0, 0.25), yaw=-0.5, startled=0.4, t=t))
        reg.add("question_mark_3d", question_mark((wok_c[0], 1.55 + 0.05 * math.sin(t * 3), wok_c[2] + 0.2), 0.45))
        reg.add("glass_of_water", M(cy(0.06, 0.07, 0.17, "#BAE6FD", pos=(0.62, 0.79, -0.62), seg=14, alpha=0.55), cy(0.055, 0.062, 0.10, "#38BDF8", pos=(0.62, 0.76, -0.62), seg=14, alpha=0.8)))
        return (-1.4 + 0.8 * p, 1.7, 2.6), (0.1, 1.0, -0.7), 42.0

    if scene == "wok_rewind":
        _kitchen(reg, fire=0.9, t=1.0 - t)
        cx, cyy, cz = -0.55, 1.35, -0.55
        ang = -p * PI * 3.0
        reg.add("rewind_clock", M(
            cy(0.26, 0.26, 0.05, "#F8FAFC", pos=(cx, cyy, cz), rot=(PI / 2, 0, 0), seg=28),
            ring_xy((cx, cyy, cz + 0.03), 0.26, 0.025, "#3B82F6", emit=1.6),
            tb([(cx, cyy, cz + 0.04), (cx + 0.18 * math.sin(ang), cyy + 0.18 * math.cos(ang), cz + 0.04)], 0.014, "#0F172A"),
            tb([(cx, cyy, cz + 0.045), (cx + 0.12 * math.sin(ang / 12), cyy + 0.12 * math.cos(ang / 12), cz + 0.045)], 0.018, "#0F172A"),
            arrow((cx + 0.33, cyy + 0.18, cz), (cx + 0.33, cyy - 0.18, cz), "#FACC15", 0.025, 2.4),
        ))
        return (0.65, 1.3, 1.25), (0.0, 1.0, -0.7), 40.0

    if scene == "oil_thermo":
        _kitchen(reg, fire=0.6, t=t)
        reg.add("cooking_thermometer", M(
            cy(0.012, 0.012, 0.55, "#CBD5E1", pos=(wok_c[0] + 0.05, wok_c[1] + 0.32, wok_c[2]), rot=(0, 0, 0.35), seg=8),
            cy(0.05, 0.05, 0.03, "#F8FAFC", pos=(wok_c[0] - 0.05, wok_c[1] + 0.6, wok_c[2]), rot=(PI / 2, 0, 0), seg=18),
            KitV6.thermometer_tower((wok_c[0] + 0.55, 0.78, wok_c[2] + 0.1), fill_frac=0.3 + 0.7 * ease(p), hot=True),
        ))
        reg.add("oil_heat_shimmer", M([tb([(wok_c[0] - 0.15 + 0.1 * k, wok_c[1] + 0.25 + 0.06 * j, wok_c[2]) for j in range(6)], 0.008, "#FDE68A", emit=1.4, alpha=0.6) for k in range(4)]))
        return (0.8, 1.25, 1.1), (wok_c[0] + 0.2, 0.95, wok_c[2]), 40.0

    if scene in ("wok_cutaway", "steam_column"):
        # Big cross-section of the wok (half-bowl extruded, oil layer, water sinking, steam)
        reg.add("lab_backdrop_dark", M(ground("#1C1917"), bx(6.0, 3.0, 0.1, "#292524", pos=(0, 1.5, -1.6))))
        segs = []
        for k in range(13):
            a0 = PI + PI * k / 13.0
            a1 = PI + PI * (k + 1) / 13.0
            x0, y0 = 1.2 * math.cos(a0), 0.9 + 0.75 * math.sin(a0)
            x1, y1 = 1.2 * math.cos(a1), 0.9 + 0.75 * math.sin(a1)
            L = math.hypot(x1 - x0, y1 - y0)
            segs.append(bx(L + 0.02, 0.07, 0.9, "#374151", pos=((x0 + x1) / 2, (y0 + y1) / 2, 0.0), rot=(0, 0, math.atan2(y1 - y0, x1 - x0)), bevel=0.01))
        reg.add("wok_section_giant", M(segs))
        reg.add("burner_flames_below", M([flame((-0.5 + 0.25 * k, 0.0, 0.0), 0.45, p * 3 + k) for k in range(5)]))
        reg.add("hot_oil_layer", M([bx(2.0 * math.sqrt(max(0.05, 1 - ((0.9 - y) / 0.75) ** 2)) * 1.15, 0.07, 0.86, "#F59E0B", pos=(0, y, 0), alpha=0.62, emit=0.9, bevel=0.005) for y in (0.36, 0.43, 0.50, 0.57, 0.64, 0.71, 0.78)]))
        reg.add("surface_fire", M([flame((-0.8 + 0.4 * k, 0.82, 0.0), 0.55, p * 2 + k * 0.7) for k in range(5)]))
        if scene == "wok_cutaway":
            sink = ease(min(1.0, p * 2.0))
            reg.add("water_droplets_sinking", M([sp(0.07, "#3B82F6", (-0.25 + 0.17 * k, 1.05 - 0.75 * sink - 0.03 * (k % 2), 0.1 * (k % 3) - 0.1), emit=1.0) for k in range(4)]))
            boil = ease(max(0.0, p * 2.0 - 1.0))
            reg.add("steam_bubbles", M([sp(0.03 + 0.11 * boil * (0.6 + 0.4 * ((k * 3) % 5) / 5), "#F8FAFC", (-0.35 + 0.1 * k, 0.32 + 0.35 * boil * ((k * 7) % 5) / 5.0, 0.12 * ((k % 3) - 1)), alpha=0.75, emit=0.6) for k in range(8)]))
            reg.add("density_arrow_down", arrow((0.75, 1.25, 0.3), (0.75, 0.55, 0.3), "#38BDF8", 0.035, 2.2))
            return (0.25, 1.35, 3.4), (0.0, 0.7, 0.0), 40.0
        rise = ease(p)
        reg.add("steam_column_burst", M([cy(0.25 + 0.15 * k * rise, 0.30 + 0.15 * k * rise, 0.35, "#E2E8F0", pos=(0.0, 0.7 + 0.35 * k * rise, 0.0), seg=16, alpha=0.45, emit=0.4) for k in range(1, 6)]))
        reg.add("oil_droplet_mist", M([sp(0.035, ("#F97316", "#FACC15")[k % 2], (0.6 * math.cos(k * 2.3) * (0.3 + rise), 0.9 + 1.6 * rise * ((k * 11) % 9) / 9.0, 0.3 * math.sin(k * 2.3)), emit=3.0) for k in range(10 + int(30 * p))]))
        reg.add("updraft_arrows", M(arrow((-0.9, 0.9, 0.4), (-0.9, 1.9 + 0.4 * rise, 0.4), "#F8FAFC", 0.03, 2.0), arrow((0.9, 0.9, 0.4), (0.9, 1.9 + 0.4 * rise, 0.4), "#F8FAFC", 0.03, 2.0)))
        return (0.6, 1.6, 4.0), (0.0, 1.3, 0.0), 42.0

    if scene == "steam_expand":
        reg.add("lab_backdrop_dark", M(ground("#1C1917"), bx(6.0, 3.0, 0.1, "#292524", pos=(0, 1.5, -1.6))))
        reg.add("glass_of_water", M(cy(0.07, 0.08, 0.2, "#BAE6FD", pos=(-1.15, 0.10, 0.3), seg=14, alpha=0.5), cy(0.065, 0.072, 0.13, "#38BDF8", pos=(-1.15, 0.075, 0.3), seg=14, emit=0.6, alpha=0.85)))
        reg.add("water_cube_1x", bx(0.1, 0.1, 0.1, "#2563EB", pos=(-0.8, 0.05, 0.3), emit=1.0, bevel=0.005))
        side = 0.1 + (1.19 - 0.1) * ease(p)
        reg.add("steam_cube_1700x", M(bx(side, side, side, "#F1F5F9", pos=(0.45, side / 2, 0.0), alpha=0.42, emit=0.5, bevel=0.01),
                                      *[tb(e, 0.012, "#38BDF8", emit=2.0) for e in (
                                          [(0.45 - side / 2, 0.0, side / 2), (0.45 - side / 2, side, side / 2), (0.45 + side / 2, side, side / 2), (0.45 + side / 2, 0.0, side / 2)],
                                      )]))
        reg.add("expand_arrow", arrow((-0.68, 0.18, 0.3), (-0.2, 0.35, 0.3), "#FACC15", 0.03, 2.4))
        reg.add("scale_ruler_bars", M([bx(0.04, 0.012, 0.04, "#FACC15", pos=(1.25, 0.1 * k, 0.6), emit=1.6) for k in range(13)], bx(0.02, 1.25, 0.02, "#E5E7EB", pos=(1.25, 0.62, 0.6))))
        return (0.1, 1.2, 3.1), (0.0, 0.5, 0.15), 40.0

    if scene == "stove_knob":
        _kitchen(reg, fire=1.0 - 0.6 * ease(p), t=t, burner_on=1.0 - ease(p))
        ang = -1.6 * ease(p)
        reg.add("stove_knob_closeup", M(
            cy(0.06, 0.06, 0.04, "#E5E7EB", pos=(0.2, 0.745, -0.555), rot=(PI / 2, 0, 0), seg=18),
            bx(0.016, 0.09, 0.02, "#DC2626", pos=(0.2 + 0.0 * math.sin(ang), 0.745, -0.53), rot=(0, 0, ang), emit=1.2),
            ring_xy((0.2, 0.745, -0.54), 0.085, 0.008, "#22C55E", emit=2.0),
        ))
        reg.add("cook_hand_turning", M(
            bx(0.07, 0.035, 0.11, "#F1C29B", pos=(0.2, 0.80, -0.48), rot=(0.2, 0, ang * 0.5), bevel=0.012),
            cy(0.035, 0.04, 0.32, "#DB2777", pos=(0.28, 0.86, -0.30), rot=(1.2, 0.3, 0), seg=10),
        ))
        return (0.55, 1.0, 0.25), (0.15, 0.76, -0.62), 38.0

    if scene == "lid_cover":
        on = ease(min(1.0, p / 0.6))
        fire = 1.0 if p < 0.6 else max(0.0, 1.0 - (p - 0.6) / 0.25)
        _kitchen(reg, fire=fire, t=t)
        lx = lerp(wok_c[0] + 0.7, wok_c[0], on)
        ly = lerp(1.25, wok_c[1] + 0.14, on)
        reg.add("pot_lid_steel", M(
            cy(0.31, 0.22, 0.06, "#CBD5E1", pos=(lx, ly, wok_c[2]), seg=24, rough=0.2),
            sp(0.04, "#111827", (lx, ly + 0.06, wok_c[2])),
        ))
        reg.add("cook_protagonist", _cook((0.85 - 0.15 * on, 0.0, 0.0), yaw=-0.6, point=0.9 * (1 - 0.4 * on), t=t))
        if p > 0.55:
            reg.add("oxygen_blocked_arrows", M(
                arrow((wok_c[0] - 0.7, 1.15, wok_c[2]), (wok_c[0] - 0.36, 0.98, wok_c[2]), "#38BDF8", 0.025, 2.0),
                arrow((wok_c[0] + 0.9, 1.15, wok_c[2]), (wok_c[0] + 0.45, 0.98, wok_c[2]), "#38BDF8", 0.025, 2.0),
                stop_ring((wok_c[0] - 0.55, 1.1, wok_c[2] + 0.05), 0.09), stop_ring((wok_c[0] + 0.7, 1.1, wok_c[2] + 0.05), 0.09),
            ))
        if p > 0.85:
            reg.add("safe_check_mark", check_mark((wok_c[0], 1.35, wok_c[2] + 0.1), 0.18))
        return (1.25 - 0.3 * p, 1.4, 1.5), (wok_c[0], 0.95, wok_c[2]), 40.0

    if scene == "cooldown":
        _kitchen(reg, fire=0.0, t=t, burner_on=0.0)
        reg.add("pot_lid_steel", M(cy(0.31, 0.22, 0.06, "#CBD5E1", pos=(wok_c[0], wok_c[1] + 0.14, wok_c[2]), seg=24, rough=0.2), sp(0.04, "#111827", (wok_c[0], wok_c[1] + 0.2, wok_c[2]))))
        ang = p * PI * 2
        reg.add("kitchen_timer_clock", M(cy(0.11, 0.11, 0.08, "#FACC15", pos=(-0.5, 0.78, -0.65), seg=20), tb([(-0.5, 0.83, -0.6), (-0.5 + 0.07 * math.sin(ang), 0.83 + 0.07 * math.cos(ang), -0.6)], 0.008, "#0F172A")))
        reg.add("cook_protagonist", HumanRigV3.build(pos=(-1.55, 0.0, -0.2), rot_y=0.6, scale=1.18, role="civilian_f", jacket_hex="#DB2777", shirt_hex="#FDE68A", startled=0.3, point_arm=0.6, time_s=t))
        reg.add("no_peek_sign", stop_ring((wok_c[0] + 0.05, 1.18, wok_c[2] + 0.15), 0.12))
        return (1.1, 1.45, 1.6), (0.15, 0.95, -0.6), 40.0

    if scene == "wall_fire":
        _kitchen(reg, fire=1.0, t=t)
        g = 0.5 + 0.5 * ease(p)
        reg.add("cabinet_fire_spread", M([flame((-1.6 + 0.3 * k, 1.55, -0.86), 0.6 * g, t + k) for k in range(6)]))
        reg.add("black_smoke_ceiling", smoke((-0.9, 2.2, -0.9), 1.2 * g, 8, "#334155", 0.85))
        reg.add("danger_triangle", M(tb([(-1.9, 2.0, -0.4), (-1.6, 2.5, -0.4), (-1.3, 2.0, -0.4)], 0.03, "#FACC15", emit=2.6, closed=True), sp(0.03, "#FACC15", (-1.6, 2.1, -0.38), emit=2.6)))
        return (0.9, 1.6, 2.2), (-0.8, 1.4, -0.8), 42.0

    if scene == "evacuate":
        reg.add("street_ground", M(ground("#57534E"), bx(8, 0.02, 1.4, "#334155", pos=(0, 0.01, 1.6))))
        reg.add("house_facade", M(
            bx(3.4, 2.4, 1.6, "#FDE68A", pos=(0.0, 1.2, -1.2)),
            bx(3.8, 0.12, 2.0, "#B91C1C", pos=(0.0, 2.46, -1.2), rot=(0.0, 0.0, 0.0)),
            bx(0.8, 1.4, 0.05, "#78350F", pos=(-0.6, 0.7, -0.38)),
            bx(0.8, 0.6, 0.05, "#7DD3FC", pos=(0.8, 1.35, -0.38), emit=0.5),
        ))
        reg.add("window_smoke_glow", M(smoke((0.8, 1.9, -0.3), 0.8, 6, "#475569", 0.8), bx(0.7, 0.5, 0.04, "#F97316", pos=(0.8, 1.35, -0.36), emit=2.2)))
        reg.add("cook_protagonist", _cook((-0.2, 0.0, 0.7), yaw=0.2, point=0.7, t=t))
        reg.add("emergency_phone", phone((-0.08, 1.38, 0.82), rot=(0.2, 0.2, 0.0), s=1.3))
        reg.add("fire_truck", M(
            V4HeroModels.heavy_truck(pos=(2.4 - 1.0 * ease(p), 0.0, 1.6), rot_y=PI, scale=1.2, cab_hex="#DC2626", box_hex="#DC2626"),
            bx(1.8, 0.06, 0.12, "#E5E7EB", pos=(2.3 - 1.0 * ease(p), 1.62, 1.6)),
            bx(0.3, 0.08, 0.4, "#3B82F6", pos=(1.45 - 1.0 * ease(p), 1.6, 1.6), emit=3.0 * (0.5 + 0.5 * math.sin(t * 12))),
        ))
        reg.add("neighbor_helper", person((0.9, 0.0, 0.9), yaw=-0.6, scale=1.18, jacket="#0EA5E9", point=0.5, t=t))
        return (-0.4, 1.6, 4.4), (0.4, 1.0, 0.5), 44.0

    if scene == "poll":
        left = M(cy(0.31, 0.22, 0.06, "#CBD5E1", pos=(0, 0.25, 0), seg=24), sp(0.05, "#111827", (0, 0.31, 0)), check_mark((0, 0.75, 0.1), 0.18))
        right = M(cy(0.12, 0.14, 0.34, "#BAE6FD", pos=(0, 0.2, 0), seg=16, alpha=0.6), cy(0.11, 0.13, 0.22, "#38BDF8", pos=(0, 0.14, 0), seg=16, emit=0.8, alpha=0.85), stop_ring((0, 0.78, 0.1), 0.16))
        return poll_stage(reg, p, ("poll_plinth_lid", "poll_plinth_water_glass"), left, right)
    return cta_stage(reg, p, "h01")


# =============================================================================
# KT-H02 — BENDUNGAN CIAWI (DRY DAM)
# =============================================================================
def _valley(reg: SceneObjectRegistry, level: float = 0.0, rain: float = 0.0, t: float = 0.0, cows: bool = True) -> None:
    """Dam axis along X at z=0; reservoir upstream (z<0); downstream z>0. level = water height above basin floor."""
    reg.add("valley_terrain_hills", M(
        ground("#4D7C0F"),
        cy(2.4, 0.9, 1.9, "#3F6212", pos=(-4.4, 0.95, -2.2), seg=14), cy(2.2, 0.8, 1.7, "#4D7C0F", pos=(4.4, 0.85, -2.0), seg=14),
    ))
    reg.add("dam_embankment_wall", M(
        bx(5.6, 0.55, 1.6, "#A8A29E", pos=(0, 0.275, 0)), bx(5.4, 0.55, 1.1, "#A8A29E", pos=(0, 0.82, 0)),
        bx(5.2, 0.5, 0.6, "#D6D3D1", pos=(0, 1.32, 0)),
        *[bx(5.5 - 0.2 * k, 0.04, 0.05, "#78716C", pos=(0, 0.3 + 0.35 * k, 0.55 - 0.18 * k)) for k in range(4)],
    ))
    reg.add("dam_crest_road_railing", M(
        bx(5.2, 0.05, 0.5, "#57534E", pos=(0, 1.6, 0)),
        *[cy(0.015, 0.015, 0.18, "#E5E7EB", pos=(-2.5 + 0.5 * k, 1.71, sz), seg=6) for k in range(11) for sz in (-0.23, 0.23)],
        bx(5.2, 0.025, 0.025, "#E5E7EB", pos=(0, 1.8, -0.23)), bx(5.2, 0.025, 0.025, "#E5E7EB", pos=(0, 1.8, 0.23)),
    ))
    reg.add("outlet_conduit_portal", M(bx(0.5, 0.42, 0.2, "#44403C", pos=(0.0, 0.21, -0.85)), bx(0.36, 0.3, 0.22, "#0C0A09", pos=(0.0, 0.17, -0.87))))
    reg.add("spillway_chute", M(bx(0.6, 0.06, 2.4, "#D6D3D1", pos=(2.9, 0.75, 0.6), rot=(-0.55, 0, 0)), bx(0.06, 0.25, 2.4, "#A8A29E", pos=(2.62, 0.85, 0.6), rot=(-0.55, 0, 0)), bx(0.06, 0.25, 2.4, "#A8A29E", pos=(3.18, 0.85, 0.6), rot=(-0.55, 0, 0))))
    reg.add("control_house", M(bx(0.5, 0.4, 0.4, "#F8FAFC", pos=(-2.2, 1.83, 0)), bx(0.6, 0.06, 0.5, "#1D4ED8", pos=(-2.2, 2.06, 0))))
    reg.add("reservoir_basin_grass", M(
        bx(5.0, 0.04, 3.4, "#65A30D", pos=(0, 0.02, -2.6), bevel=0.01),
        *[cy(0.05, 0.0, 0.12, ("#84CC16", "#4D7C0F", "#65A30D")[k % 3], pos=(-2.2 + (k * 0.71) % 4.4, 0.1, -1.2 - (k * 0.53) % 2.8), seg=5) for k in range(40)],
    ))
    reg.add("small_river_stream", tb([(-0.3, 0.06, -4.2), (0.4, 0.06, -3.4), (-0.3, 0.06, -2.4), (0.2, 0.06, -1.6), (0.0, 0.06, -0.95)], 0.08, "#38BDF8", emit=0.6))
    reg.add("ciliwung_downstream", tb([(0.0, 0.03, 0.9), (0.3, 0.03, 2.0), (-0.2, 0.03, 3.2), (0.4, 0.03, 4.5)], 0.14 + 0.1 * min(1.0, level), "#0EA5E9", emit=0.5))
    if cows:
        reg.add("grazing_cows", M([M(bx(0.26, 0.13, 0.11, "#F8FAFC", pos=(x, 0.17, z)), bx(0.08, 0.07, 0.07, "#78350F", pos=(x + 0.15, 0.2, z)),
                                     *[cy(0.015, 0.015, 0.1, "#1C1917", pos=(x + dx, 0.06, z + dz), seg=6) for dx in (-0.09, 0.09) for dz in (-0.04, 0.04)])
                                   for x, z in ((-1.2, -2.0), (-0.7, -2.6), (1.1, -2.2))]))
    reg.add("pine_tree_rows", M([KitV6.pine_tree((sx * (2.85 + 0.15 * (k % 2)), 0.0, -1.0 - 0.6 * k), 1.0) for k in range(6) for sx in (-1, 1)]))
    if level > 0.02:
        lv = min(1.45, level)
        reg.add("reservoir_flood_water", M(bx(5.0, lv, 3.4 + 0.2 * lv, "#0284C7", pos=(0, lv / 2 + 0.03, -2.6 + 0.1 * lv), alpha=0.72, emit=0.25, bevel=0.01)))
    if rain > 0.02:
        reg.add("rain_clouds_puncak", M([sp(0.5 + 0.1 * (k % 3), "#64748B", (-3 + 1.0 * k, 3.6 + 0.2 * (k % 2), -3.5), alpha=0.95) for k in range(7)]))
        reg.add("rain_streaks", M([cy(0.008, 0.008, 0.35, "#BAE6FD", pos=(-3 + (k * 0.37) % 6, 3.0 - ((t * 2.0 + k * 0.13) % 1.0) * 2.4, -3.8 + (k * 0.29) % 3), seg=4, emit=1.5) for k in range(int(70 * rain))]))


def _build_h02(scene: str, p: float, reg: SceneObjectRegistry) -> Cam:
    t = p * 2.0
    if scene in ("dry_basin", "dry_basin_close"):
        _valley(reg, 0.0, t=t)
        reg.add("dragonflies", M([M(bx(0.08, 0.01, 0.01, "#22D3EE", pos=(x + 0.1 * math.sin(t * 3 + x), 0.45, z), emit=1.0), bx(0.01, 0.005, 0.12, "#E0F2FE", pos=(x + 0.1 * math.sin(t * 3 + x), 0.46, z), alpha=0.6)) for x, z in ((-0.5, -1.5), (0.6, -1.9))]))
        reg.add("empty_capacity_outline", M([tb(e, 0.012, "#FACC15", emit=2.0) for e in (
            [(-2.5, 1.45, -0.9), (2.5, 1.45, -0.9), (2.5, 1.45, -4.3), (-2.5, 1.45, -4.3)],)], ) if scene == "dry_basin" else bx(0.2, 0.2, 0.2, "#65A30D", pos=(1.8, 0.1, -1.4)))
        if scene == "dry_basin":
            return (3.4 - 1.2 * p, 3.4, -6.4), (0.0, 0.5, -1.8), 44.0
        return (1.6, 0.9, -0.2 - 0.3 * p), (-0.6, 0.15, -2.2), 40.0

    if scene == "ciawi_sign":
        _valley(reg, 0.0, t=t)
        reg.add("ciawi_name_sign", M(
            cy(0.03, 0.03, 0.8, "#94A3B8", pos=(-0.55, 0.4, 1.45), seg=8), cy(0.03, 0.03, 0.8, "#94A3B8", pos=(0.55, 0.4, 1.45), seg=8),
            bx(1.3, 0.42, 0.05, "#1D4ED8", pos=(0, 0.85, 1.45)), bx(1.1, 0.09, 0.06, "#F8FAFC", pos=(0, 0.92, 1.46), emit=0.8), bx(0.8, 0.06, 0.06, "#FACC15", pos=(0, 0.78, 1.46), emit=0.8),
        ))
        reg.add("visitor_couple", M(person((-1.0, 0.0, 1.9), 2.6, 0.62, jacket="#F97316", point=0.6, t=t), person((-1.35, 0.0, 2.0), 2.8, 0.58, role="civilian_f", jacket="#A855F7", t=t)))
        return (-1.4 + 0.8 * p, 1.3, 4.0), (0.0, 0.9, 0.6), 42.0

    if scene == "mountain_clouds":
        reg.add("gede_pangrango_mountains", M(ground("#3F6212"), cy(3.0, 0.15, 3.0, "#365314", pos=(-1.4, 1.5, -2.0), seg=18), cy(2.6, 0.12, 2.6, "#4D7C0F", pos=(1.8, 1.3, -2.6), seg=18),
                                               cy(0.4, 0.05, 0.3, "#78716C", pos=(-1.4, 2.9, -2.0), seg=12)))
        reg.add("tea_plantation_rows", M([bx(4.5, 0.08, 0.12, "#22C55E", pos=(0.0, 0.05, 0.6 + 0.3 * k)) for k in range(6)]))
        reg.add("rain_clouds_puncak", M([sp(0.6 + 0.12 * (k % 3), "#475569", (-2.6 + 0.9 * k, 3.4 + 0.25 * (k % 2) - 0.2 * p, -1.0), alpha=0.95) for k in range(7)]))
        reg.add("rain_streaks", M([cy(0.01, 0.01, 0.4, "#BAE6FD", pos=(-2.8 + (k * 0.41) % 5.6, 3.0 - ((t * 2.0 + k * 0.17) % 1.0) * 2.8, -1.6 + (k * 0.31) % 2.6), seg=4, emit=1.6) for k in range(int(20 + 90 * p))]))
        if p > 0.45:
            reg.add("lightning_bolt", tb([(0.6, 3.1, -0.9), (0.4, 2.6, -0.9), (0.7, 2.3, -0.9), (0.45, 1.8, -0.9)], 0.03, "#FEF9C3", emit=4.5))
        reg.add("puncak_villas", M([ArchBuilderV3.shophouse_ruko(-3.6 + 0.9 * k, -0.6, w=0.7, d=0.6) for k in range(3)]))
        return (0.4, 1.6, 6.0 - 0.6 * p), (0.0, 1.8, -1.0), 44.0

    if scene in ("river_flood", "downstream_calm"):
        flood = scene == "river_flood"
        w = 1.2 if flood else 0.45
        reg.add("river_valley_banks", M(ground("#57534E" if flood else "#4D7C0F"), bx(8, 0.3, 0.6, "#78716C", pos=(0, 0.15, -w / 2 - 0.3)), bx(8, 0.3, 0.6, "#78716C", pos=(0, 0.15, w / 2 + 0.3))))
        reg.add("ciliwung_river_water", bx(8.0, 0.22 if flood else 0.1, w, "#7A5C3E" if flood else "#0EA5E9", pos=(0, 0.11 if flood else 0.05, 0), alpha=0.85, emit=0.25))
        n = 6 if flood else 2
        reg.add("flow_arrows_to_jakarta", M([arrow((-3.0 + 1.1 * k + (p * 1.1 if flood else p * 0.4), 0.35, 0.0), (-2.4 + 1.1 * k + (p * 1.1 if flood else p * 0.4), 0.35, 0.0), "#F97316" if flood else "#38BDF8", 0.05 if flood else 0.03, 2.4) for k in range(n)]))
        reg.add("jakarta_skyline_far", M([ArchBuilderV3.midrise_tower(7.5, -2.4 + 1.3 * k, w=0.5, d=0.5, floors=3 + (k % 3)) for k in range(4)]))
        reg.add("riverside_houses", M([ArchBuilderV3.shophouse_ruko(-2.5 + 1.4 * k, -w / 2 - 1.3, w=0.9, d=0.8) for k in range(4)]))
        reg.add("river_bridge", M(bx(0.5, 0.08, w + 1.4, "#94A3B8", pos=(-0.8, 0.42, 0)), bx(0.05, 0.25, w + 1.4, "#E5E7EB", pos=(-1.03, 0.55, 0)), bx(0.05, 0.25, w + 1.4, "#E5E7EB", pos=(-0.57, 0.55, 0))))
        if flood:
            reg.add("floating_debris", M([bx(0.2, 0.05, 0.08, "#78350F", pos=(-2.5 + 1.3 * k + p * 1.2, 0.25, 0.25 * math.sin(k)), rot=(0, k, 0)) for k in range(4)]))
            return (-3.4, 2.0, 3.0), (0.4, 0.4, 0.0), 44.0
        reg.add("residents_on_bridge", M(person((-0.8, 0.46, -0.3), 0.3, 0.5, jacket="#10B981", wave=0.6 * math.sin(t * 4), t=t), person((-0.8, 0.46, 0.3), 0.1, 0.46, role="civilian_f", jacket="#F43F5E", t=t)))
        return (-3.0 + 0.8 * p, 1.9, 2.8), (0.0, 0.4, 0.0), 42.0

    if scene == "full_dam":
        reg.add("conventional_dam_valley", M(ground("#3F6212"), cy(2.0, 0.7, 1.6, "#365314", pos=(-3.8, 0.8, -1.8), seg=12), cy(2.0, 0.7, 1.6, "#4D7C0F", pos=(3.8, 0.8, -1.8), seg=12)))
        reg.add("conventional_dam_wall", M(bx(5.0, 1.6, 0.9, "#CBD5E1", pos=(0, 0.8, 0)), bx(5.0, 0.08, 1.0, "#64748B", pos=(0, 1.64, 0))))
        reg.add("full_reservoir_water", bx(5.0, 1.58, 3.4, "#0369A1", pos=(0, 0.79, -2.15), alpha=0.85, emit=0.2))
        over = ease(max(0.0, (p - 0.35) / 0.65))
        reg.add("overflow_cascade", M([cy(0.04, 0.04, 1.2 * (0.3 + over), "#7DD3FC", pos=(-2.0 + 0.4 * k, 1.6 - 0.6 * (0.3 + over), 0.55), seg=6, emit=1.8, alpha=0.85) for k in range(11)],
                                      bx(5.0, 0.08, 1.5 * (0.2 + over), "#38BDF8", pos=(0, 0.04, 0.6 + 0.75 * (0.2 + over)), alpha=0.85, emit=0.6)))
        reg.add("brim_warning_marker", M(cy(0.025, 0.025, 1.9, "#F8FAFC", pos=(2.2, 0.95, -0.6), seg=8), *[bx(0.08, 0.15, 0.03, ("#22C55E", "#FACC15", "#EF4444")[k], pos=(2.25, 0.9 + 0.33 * k, -0.6), emit=1.2) for k in range(3)]))
        reg.add("rain_clouds_puncak", M([sp(0.45, "#64748B", (-2 + 0.8 * k, 3.2, -2.5), alpha=0.95) for k in range(6)]))
        return (3.4, 2.4, 3.6), (0.0, 0.9, -0.6), 44.0

    if scene in ("dam_cutaway", "conduit"):
        # Side cross-section (YZ plane, extruded along X): upstream at -Z
        reg.add("section_backdrop", M(ground("#292524"), bx(0.1, 3.2, 8.0, "#1C1917", pos=(-1.0, 1.6, 0))))
        prof = []
        for k in range(8):
            h = 0.25 * (k + 1)
            wdt = 3.2 - 0.38 * k
            prof.append(bx(1.2, 0.25, wdt, "#A8A29E" if k % 2 == 0 else "#D6D3D1", pos=(0, h - 0.125, 0)))
        reg.add("embankment_section", M(prof))
        reg.add("conduit_tunnel", M(bx(1.25, 0.06, 3.3, "#57534E", pos=(0, 0.06, 0)), bx(1.25, 0.06, 3.3, "#57534E", pos=(0, 0.42, 0)), bx(1.22, 0.3, 3.3, "#0C0A09", pos=(0, 0.24, 0), alpha=0.55)))
        reg.add("foundation_rock", bx(1.3, 0.35, 8.0, "#57534E", pos=(0, -0.175, 0)))
        if scene == "dam_cutaway":
            reg.add("empty_storage_volume", M(bx(1.0, 1.8, 3.0, "#FACC15", pos=(0, 0.95, -3.2), alpha=0.18, emit=0.6),
                                              *[tb(e, 0.015, "#FACC15", emit=2.2) for e in ([(0.5, 0.05, -1.7), (0.5, 1.85, -1.7), (0.5, 1.85, -4.7), (0.5, 0.05, -4.7)],)]))
            reg.add("flood_wave_incoming", M([sp(0.18, "#0EA5E9", (0.0, 0.25 + 0.1 * (k % 3), -6.0 + 1.2 * p + 0.35 * k), alpha=0.85) for k in range(6)], arrow((0.5, 0.9, -6.2), (0.5, 0.9, -5.0 + 0.8 * p), "#38BDF8", 0.05, 2.4)))
            return (5.5, 1.8, -1.4), (0.0, 0.9, -1.6), 44.0
        # conduit close-up: many particles queue at the inlet, few exit
        n_in = 18
        pk = []
        for k in range(n_in):
            zz = -3.0 + ((k * 0.37 + p * 1.2) % 1.6)
            jam = min(1.0, (zz + 3.0) / 1.6)
            pk.append(sp(0.07, "#0EA5E9", (0.3 * math.sin(k * 1.7), 0.24 + 0.55 * jam * ((k * 7) % 5) / 5.0, zz), alpha=0.9, emit=0.4))
        reg.add("flood_water_particles", M(pk))
        reg.add("inflow_arrows_big", M([arrow((0.55, 0.3 + 0.35 * k, -3.6), (0.55, 0.3 + 0.35 * k, -2.0), "#F97316", 0.06, 2.4) for k in range(3)]))
        reg.add("outflow_arrow_small", arrow((0.55, 0.24, 1.7), (0.55, 0.24, 1.7 + 0.5 + 0.2 * math.sin(t * 4)), "#38BDF8", 0.03, 2.2))
        reg.add("trickle_out_particles", M([sp(0.05, "#38BDF8", (0.0, 0.2, 1.7 + ((p * 1.5 + k * 0.4) % 1.2)), emit=0.6) for k in range(3)]))
        return (4.0, 1.2, -0.6), (0.0, 0.45, -0.8), 42.0

    if scene in ("basin_filling", "basin_drain"):
        level = (0.1 + 1.35 * ease(p)) if scene == "basin_filling" else (1.45 * (1.0 - ease(p)))
        _valley(reg, level, rain=1.0 if scene == "basin_filling" else 0.0, t=t, cows=False)
        reg.add("flood_gauge_post", M(cy(0.03, 0.03, 1.8, "#F8FAFC", pos=(1.6, 0.9, -1.2), seg=8), *[bx(0.08, 0.3, 0.03, ("#22C55E", "#FACC15", "#F97316", "#EF4444")[k], pos=(1.65, 0.2 + 0.4 * k, -1.2), emit=1.2) for k in range(4)],
                                      ring_xz((1.6, max(0.06, level), -1.2), 0.08, 0.015, "#F8FAFC", emit=2.2)))
        if scene == "basin_drain":
            reg.add("controlled_release_jet", M([sp(0.06, "#38BDF8", (0.0, 0.18, 0.85 + 0.25 * k), emit=0.8) for k in range(int(2 + 6 * (1 - p)))]))
            reg.add("sun_after_rain", M(sp(0.45, "#FDE047", (-2.5, 4.0, -4.0), emit=3.0), *[tb([(-2.5, 4.0, -4.0), (-2.5 + 0.9 * math.cos(a), 4.0 + 0.9 * math.sin(a), -4.0)], 0.02, "#FDE047", emit=2.5) for a in [k * PI / 4 for k in range(8)]]))
        return (3.6 - 0.8 * p, 3.6, -6.4), (0.0, 0.6, -1.8), 44.0

    if scene == "jakarta_city":
        reg.add("jakarta_ground_grid", M(ground("#57534E"), *[bx(7, 0.015, 0.12, "#1F2937", pos=(0, 0.01, -2.5 + 1.0 * k)) for k in range(6)]))
        reg.add("jakarta_towers_cluster", M([ArchBuilderV3.midrise_tower(-2.0 + 1.3 * (k % 4), -1.5 + 1.4 * (k // 4), w=0.8, d=0.7, floors=5 + 3 * ((k * 5) % 4)) for k in range(8)]))
        reg.add("kanal_banjir_canal", bx(7.5, 0.06, 0.45, "#0EA5E9", pos=(0, 0.04, 1.4), alpha=0.85, emit=0.4))
        reg.add("normalised_river", tb([(-3.5, 0.05, -2.6), (-1.0, 0.05, -2.2), (1.5, 0.05, -2.7), (3.5, 0.05, -2.3)], 0.12, "#38BDF8", emit=0.5))
        sh = ease(min(1.0, p * 1.5))
        tiles = []
        for k, (col, dx) in enumerate((("#FACC15", -1.3), ("#38BDF8", -0.45), ("#22C55E", 0.45), ("#A855F7", 1.3))):
            lift = 0.3 * (1 - sh) * (1 if k else 0)
            tiles.append(M(bx(0.78, 0.78, 0.12, col, pos=(dx, 1.0 + lift, 2.4), emit=1.4 if k == 0 else 0.7), cy(0.12, 0.12, 0.13, col, pos=(dx + 0.39, 1.0 + lift, 2.4), rot=(PI / 2, 0, 0), seg=12)))
        reg.add("flood_plan_puzzle_tiles", M(tiles))
        return (0.6, 2.4, 6.4 - 0.5 * p), (0.0, 1.0, 1.4), 44.0

    if scene == "poll":
        left = M(bx(0.9, 0.3, 0.35, "#A8A29E", pos=(0, 0.15, 0)), bx(0.8, 0.04, 0.6, "#65A30D", pos=(0, 0.02, -0.4)), check_mark((0, 0.7, 0.1), 0.15))
        right = M(cy(0.25, 0.25, 0.9, "#57534E", pos=(0, 0.3, 0), rot=(0, 0, PI / 2), seg=18), cy(0.18, 0.18, 0.92, "#0C0A09", pos=(0, 0.3, 0), rot=(0, 0, PI / 2), seg=18), arrow((-0.5, 0.75, 0), (0.5, 0.75, 0), "#38BDF8", 0.03, 2.0))
        return poll_stage(reg, p, ("poll_plinth_dry_dam", "poll_plinth_flood_tunnel"), left, right)
    return cta_stage(reg, p, "h02")


# =============================================================================
# KT-H03 — LPG LEAK
# =============================================================================
SWITCH = (1.9, 1.25, -0.6)


def _room(reg: SceneObjectRegistry, gas_h: float = 0.15, gas_extent: float = 1.0, dark: bool = True, door_open: float = 0.0, t: float = 0.0, gas_hex="#84CC16") -> None:
    reg.add("room_floor_walls", M(
        ground("#A8A29E"),
        bx(4.2, 2.6, 0.1, "#E7E5E4" if not dark else "#A8A29E", pos=(0.0, 1.3, -1.6)),
        bx(0.1, 2.6, 3.2, "#D6D3D1" if not dark else "#9CA3AF", pos=(2.1, 1.3, 0.0)),
        *[bx(4.2, 0.005, 0.02, "#78716C", pos=(0, 0.004, -1.4 + 0.4 * k), flags=FLAG_GROUND) for k in range(7)],
    ))
    reg.add("front_door", M(
        bx(0.9, 2.0, 0.08, "#44403C", pos=(-1.2, 1.0, -1.58)),
        bx(0.8, 1.9, 0.05, "#92400E", pos=(-1.2 - 0.4 + 0.4 * math.cos(door_open * 1.4), 0.97, -1.52 + 0.4 * math.sin(door_open * 1.4)), rot=(0, -door_open * 1.4, 0)),
        sp(0.03, "#FACC15", (-0.9 + 0.0 * door_open, 1.0, -1.48)),
    ))
    reg.add("light_switch_panel", M(bx(0.04, 0.16, 0.11, "#F8FAFC", pos=SWITCH), bx(0.02, 0.07, 0.04, "#E5E7EB", pos=(SWITCH[0] - 0.03, SWITCH[1] + 0.01, SWITCH[2]))))
    reg.add("ceiling_lamp_off", M(tb([(0.0, 2.6, -0.4), (0.0, 2.2, -0.4)], 0.008, "#111827"), sp(0.08, "#E5E7EB" if dark else "#FEF08A", (0.0, 2.15, -0.4), emit=0.0 if dark else 3.0)))
    reg.add("bed_with_kolong", M(bx(1.3, 0.12, 1.9, "#78350F", pos=(-1.3, 0.42, 0.5)), bx(1.25, 0.18, 1.85, "#F1F5F9", pos=(-1.3, 0.57, 0.5)),
                                  *[bx(0.06, 0.38, 0.06, "#451A03", pos=(-1.3 + sx * 0.6, 0.19, 0.5 + sz * 0.9)) for sx in (-1, 1) for sz in (-1, 1)],
                                  bx(0.5, 0.12, 0.3, "#FDE68A", pos=(-1.3, 0.72, -0.25))))
    reg.add("dining_table_chairs", M(bx(0.9, 0.05, 0.6, "#B45309", pos=(0.9, 0.72, 0.4)), *[bx(0.05, 0.7, 0.05, "#78350F", pos=(0.9 + sx * 0.4, 0.35, 0.4 + sz * 0.25)) for sx in (-1, 1) for sz in (-1, 1)],
                                      bx(0.35, 0.04, 0.35, "#92400E", pos=(0.9, 0.45, 0.95)), bx(0.35, 0.45, 0.04, "#92400E", pos=(0.9, 0.68, 1.12))))
    reg.add("kitchen_corner_stove", M(bx(0.9, 0.75, 0.5, "#57534E", pos=(1.5, 0.375, -1.3)), bx(0.6, 0.06, 0.36, "#111827", pos=(1.5, 0.78, -1.3))))
    reg.add("lpg_tank_melon", M(cy(0.15, 0.15, 0.34, "#16A34A", pos=(1.0, 0.2, -1.25), seg=18), sp(0.15, "#16A34A", (1.0, 0.37, -1.25)),
                                 cy(0.05, 0.05, 0.08, "#94A3B8", pos=(1.0, 0.55, -1.25), seg=10), tb([(1.0, 0.6, -1.25), (1.2, 0.7, -1.3), (1.4, 0.78, -1.3)], 0.012, "#111827")))
    reg.add("standing_fan", M(cy(0.18, 0.18, 0.03, "#334155", pos=(1.5, 0.015, 0.9), seg=16), cy(0.02, 0.02, 1.0, "#94A3B8", pos=(1.5, 0.5, 0.9), seg=8),
                               ring_xy((1.5, 1.1, 0.95), 0.22, 0.015, "#94A3B8"), *[bx(0.18, 0.06, 0.01, "#38BDF8", pos=(1.5 + 0.1 * math.cos(a + t * 6), 1.1 + 0.1 * math.sin(a + t * 6), 0.95), rot=(0, 0, a + t * 6)) for a in (0, 2.1, 4.2)]))
    reg.add("wall_socket_plug", M(bx(0.04, 0.12, 0.12, "#F8FAFC", pos=(2.04, 0.35, 0.6)), tb([(2.0, 0.35, 0.6), (1.8, 0.1, 0.75), (1.5, 0.02, 0.9)], 0.01, "#111827")))
    reg.add("wardrobe_lemari", M(bx(0.8, 1.9, 0.45, "#A16207", pos=(0.15, 0.95, -1.32)), bx(0.02, 1.8, 0.01, "#78350F", pos=(0.15, 0.95, -1.09))))
    if gas_h > 0.01:
        ext = max(0.2, gas_extent)
        cx = 1.0 - 1.6 * (ext - 0.2) / 0.8
        reg.add("lpg_gas_layer", M([bx(3.6 * ext, gas_h / 3, 2.8 * ext, gas_hex, pos=(cx * 0.5 + 0.2, gas_h * (k + 0.5) / 3, -0.3 * ext - 0.2), alpha=0.22 + 0.06 * k, emit=0.5, bevel=0.01) for k in range(3)],
                                   *[sp(0.07, gas_hex, (cx + 1.6 * ext * math.cos(k * 1.9 + t), 0.05 + 0.03 * (k % 3), -0.5 + 1.1 * ext * math.sin(k * 1.9 + t)), alpha=0.35, emit=0.6) for k in range(10)]))


def _joko(pos: Vec, yaw=0.0, point=0.0, startled=0.0, walk=0.0, t=0.0, wave=0.0) -> Mesh:
    return person(pos, yaw, 1.2, role="civilian_m", jacket="#92400E", shirt="#FDE68A", pants="#1E3A8A", point=point, startled=startled, walk=walk, wave=wave, t=t)


def _build_h03(scene: str, p: float, reg: SceneObjectRegistry) -> Cam:
    t = p * 2.0
    if scene == "switch_reach":
        _room(reg, gas_h=0.18, gas_extent=1.0, t=t)
        reg.add("pak_joko", _joko((1.25, 0.0, -0.45), yaw=PI / 2, point=0.4 + 0.6 * ease(p), t=t))
        reg.add("leak_hiss_wisps", M([sp(0.04 + 0.02 * k, "#84CC16", (1.0 + 0.08 * k, 0.6 - 0.07 * k, -1.2 + 0.05 * k), alpha=0.5, emit=0.8) for k in range(6)]))
        reg.add("danger_glow_switch", ring_xy((SWITCH[0] - 0.04, SWITCH[1], SWITCH[2]), 0.14 + 0.02 * math.sin(t * 9), 0.012, "#EF4444", emit=3.0).transformed())
        return (-0.4, 1.4, 1.6), (1.2, 0.9, -0.6), 42.0

    if scene == "door_enter":
        _room(reg, gas_h=0.16, gas_extent=0.8, door_open=1.0, t=t)
        reg.add("pak_joko", _joko((-1.2, 0.0, -1.1 + 0.5 * p), yaw=0.2, walk=p, startled=0.3 * p, t=t))
        reg.add("smell_wave_lines", M([tb([(-1.05 + 0.05 * j, 1.55 + 0.04 * math.sin(j * 1.5 + k), -0.75 + 0.5 * p - 0.08 * j) for j in range(6)], 0.01, "#84CC16", emit=2.0) for k in range(3)]))
        reg.add("work_bag", bx(0.3, 0.22, 0.1, "#1E293B", pos=(-1.45, 0.6, -0.95 + 0.5 * p)))
        return (-0.2, 1.6, 0.9), (-1.2, 1.0, -1.0), 42.0

    if scene == "switch_freeze":
        _room(reg, gas_h=0.18, gas_extent=1.0, t=t)
        reg.add("joko_hand_frozen", M(bx(0.11, 0.05, 0.08, "#F1C29B", pos=(SWITCH[0] - 0.2, SWITCH[1], SWITCH[2]), bevel=0.015), cy(0.04, 0.045, 0.45, "#92400E", pos=(SWITCH[0] - 0.45, SWITCH[1] - 0.05, SWITCH[2]), rot=(0, 0, PI / 2 + 0.1), seg=10)))
        reg.add("stop_sign_ring", stop_ring((SWITCH[0] - 0.12, SWITCH[1], SWITCH[2] + 0.02), 0.2).transformed(pos=(0.0, 0.0, 0.0)))
        reg.add("lpg_gas_floor_glow", bx(0.9, 0.02, 0.9, "#84CC16", pos=(1.5, 0.02, -0.5), alpha=0.4, emit=1.2))
        return (0.9, 1.4, 0.4), (SWITCH[0] - 0.15, SWITCH[1] - 0.1, SWITCH[2]), 38.0

    if scene == "molecules":
        reg.add("lab_backdrop", M(ground("#0F172A"), bx(6, 3, 0.1, "#1E293B", pos=(0, 1.5, -1.5))))

        def mol(n_c: int, x0: float, y0: float, spin: float) -> Mesh:
            parts = []
            cs = []
            for i in range(n_c):
                cx = x0 + (i - (n_c - 1) / 2) * 0.32
                cyy = y0 + (0.1 if i % 2 else -0.1)
                cs.append((cx, cyy, 0.0))
                parts.append(sp(0.11, "#1F2937", (cx, cyy, 0.0), sub=2, rough=0.3))
            for a, b in zip(cs, cs[1:]):
                parts.append(tb([a, b], 0.03, "#94A3B8"))
            for i, (cx, cyy, cz) in enumerate(cs):
                hs = [(0, 0.24 if i % 2 else -0.24)]
                hs += [(0.17, 0.0), (-0.17, 0.0)] if i in (0, n_c - 1) else [(0.0, 0.0)]
                for k, (dz, dy) in enumerate([(0.2, hs[0][1] * 0.6), (-0.2, hs[0][1] * 0.6)] + ([(0.0, -hs[0][1])] if i in (0, n_c - 1) else [])):
                    hx_ = cx + (-0.18 if i == 0 and k == 2 else (0.18 if i == n_c - 1 and k == 2 else 0.0))
                    hp = (hx_, cyy + dy, cz + dz)
                    parts.append(tb([(cx, cyy, cz), hp], 0.02, "#CBD5E1"))
                    parts.append(sp(0.065, "#F8FAFC", hp, sub=1))
            return M(parts).transformed(pos=(0, 0, 0), rot=(0, spin, 0))
        reg.add("propane_molecule_c3h8", mol(3, 0.0, 0.0, p * 1.2).transformed(pos=(-0.75, 1.0, 0.0)))
        reg.add("butane_molecule_c4h10", mol(4, 0.0, 0.0, -p * 1.2).transformed(pos=(0.8, 1.0, 0.0)))
        reg.add("lpg_tank_melon", M(cy(0.15, 0.15, 0.34, "#16A34A", pos=(0.0, 0.2, 0.4), seg=18), sp(0.15, "#16A34A", (0.0, 0.37, 0.4)), cy(0.05, 0.05, 0.08, "#94A3B8", pos=(0.0, 0.55, 0.4), seg=10)))
        return (0.2, 1.4, 3.0), (0.0, 0.85, 0.0), 40.0

    if scene == "balance":
        reg.add("lab_backdrop", M(ground("#0F172A"), bx(6, 3, 0.1, "#1E293B", pos=(0, 1.5, -1.5))))
        tilt = 0.28 * ease(p)
        lx, ly = -0.7 * math.cos(tilt), 1.15 - 0.7 * math.sin(tilt)
        rx, ry = 0.7 * math.cos(tilt), 1.15 + 0.7 * math.sin(tilt)
        reg.add("balance_scale", M(bx(0.5, 0.06, 0.3, "#475569", pos=(0, 0.03, 0)), cy(0.03, 0.03, 1.1, "#94A3B8", pos=(0, 0.6, 0), seg=10),
                                   tb([(lx, ly, 0), (rx, ry, 0)], 0.025, "#CBD5E1"), tb([(lx, ly, 0), (lx, ly - 0.35, 0)], 0.008, "#E5E7EB"), tb([(rx, ry, 0), (rx, ry - 0.35, 0)], 0.008, "#E5E7EB"),
                                   cy(0.22, 0.22, 0.02, "#64748B", pos=(lx, ly - 0.36, 0), seg=18), cy(0.22, 0.22, 0.02, "#64748B", pos=(rx, ry - 0.36, 0), seg=18)))
        reg.add("jar_lpg_heavy", M(cy(0.14, 0.14, 0.3, "#E5E7EB", pos=(lx, ly - 0.2, 0), seg=16, alpha=0.4), cy(0.13, 0.13, 0.28, "#84CC16", pos=(lx, ly - 0.21, 0), seg=16, alpha=0.6, emit=0.8)))
        reg.add("jar_air_light", M(cy(0.14, 0.14, 0.3, "#E5E7EB", pos=(rx, ry - 0.2, 0), seg=16, alpha=0.4), cy(0.13, 0.13, 0.28, "#BAE6FD", pos=(rx, ry - 0.21, 0), seg=16, alpha=0.3, emit=0.4)))
        reg.add("heavy_arrow_down", arrow((lx - 0.35, ly + 0.2, 0.1), (lx - 0.35, ly - 0.4, 0.1), "#84CC16", 0.035, 2.4))
        return (0.1, 1.3, 2.8), (0.0, 0.85, 0.0), 40.0

    if scene == "room_gas":
        _room(reg, gas_h=0.1 + 0.1 * ease(p), gas_extent=0.25 + 0.75 * ease(p), t=t)
        reg.add("gas_sinking_arrows", M([arrow((0.9 + 0.2 * k, 0.95, -1.15), (0.9 + 0.2 * k, 0.25, -1.15 + 0.2 * k), "#84CC16", 0.025, 2.4) for k in range(3)]))
        reg.add("roof_vent_blocked", M(bx(0.5, 0.06, 0.4, "#475569", pos=(0.0, 2.58, -1.3)), stop_ring((0.0, 2.35, -1.25), 0.12)))
        return (-1.6 + 0.6 * p, 2.0, 2.4), (0.4, 0.6, -0.6), 44.0

    if scene == "under_bed":
        _room(reg, gas_h=0.2, gas_extent=1.0, t=t)
        reg.add("pak_joko", _joko((0.3, 0.0, 0.2), yaw=-0.9, startled=0.2, t=t))
        reg.add("ankle_height_marker", M(bx(0.03, 0.22, 0.03, "#FACC15", pos=(-0.45, 0.11, 1.2), emit=1.8), bx(0.2, 0.015, 0.03, "#FACC15", pos=(-0.45, 0.2, 1.2), emit=1.8)))
        return (-2.8 + 0.3 * p, 0.6, 2.4), (-1.0, 0.2, 0.3), 40.0

    if scene == "switch_cutaway":
        reg.add("lab_backdrop", M(ground("#0F172A"), bx(6, 3, 0.1, "#1E293B", pos=(0, 1.5, -1.5))))
        sep = 0.08 * ease(p)
        reg.add("switch_housing_cutaway", M(bx(1.2, 1.6, 0.06, "#F8FAFC", pos=(0, 1.0, -0.35), alpha=0.35), bx(1.2, 0.06, 0.7, "#E5E7EB", pos=(0, 0.2, 0)), bx(1.2, 0.06, 0.7, "#E5E7EB", pos=(0, 1.8, 0)),
                                             bx(0.35, 0.6, 0.2, "#E5E7EB", pos=(0, 1.55, 0.25), rot=(0.3 - 0.6 * ease(p), 0, 0))))
        reg.add("copper_contacts", M(bx(0.5, 0.06, 0.12, "#D97706", pos=(-0.3, 1.0 + sep, 0), rough=0.2), bx(0.5, 0.06, 0.12, "#D97706", pos=(0.3, 1.0 - sep, 0), rough=0.2),
                                     tb([(-0.55, 1.0, 0), (-0.55, 0.3, 0)], 0.03, "#B45309"), tb([(0.55, 1.0, 0), (0.55, 0.3, 0)], 0.03, "#B45309")))
        s = 0.25 + 0.75 * abs(math.sin(p * PI * 3))
        reg.add("spark_flash", M(sp(0.06 * s + 0.03, "#FEF08A", (0, 1.0, 0.05), emit=5.0), *[tb([(0, 1.0, 0.05), (0.25 * s * math.cos(a), 1.0 + 0.25 * s * math.sin(a), 0.05)], 0.012, "#FACC15", emit=4.0) for a in [k * PI / 4 + 0.3 for k in range(8)]]))
        reg.add("gas_cloud_nearby", M([sp(0.12, "#84CC16", (-0.8 + 0.4 * k, 0.45 + 0.05 * (k % 2), 0.2), alpha=0.3, emit=0.5) for k in range(5)]))
        return (0.6, 1.3, 2.6), (0.0, 1.0, 0.0), 40.0

    if scene == "spark_sources":
        reg.add("lab_backdrop", M(ground("#0F172A"), bx(6, 3, 0.1, "#1E293B", pos=(0, 1.5, -1.5))))
        reg.add("wall_socket_plug_big", M(bx(0.5, 0.5, 0.08, "#F8FAFC", pos=(-0.8, 1.0, -0.4)), cy(0.06, 0.06, 0.1, "#111827", pos=(-0.9, 1.0, -0.33), rot=(PI / 2, 0, 0), seg=10), cy(0.06, 0.06, 0.1, "#111827", pos=(-0.7, 1.0, -0.33), rot=(PI / 2, 0, 0), seg=10),
                                           bx(0.3, 0.25, 0.25, "#111827", pos=(-0.8, 1.0, -0.05 + 0.1 * p)), tb([(-0.8, 1.0, 0.1), (-0.6, 0.5, 0.4), (-0.3, 0.1, 0.5)], 0.03, "#111827")))
        reg.add("standing_fan_big", M(cy(0.3, 0.3, 0.05, "#334155", pos=(0.8, 0.025, 0.0), seg=16), cy(0.03, 0.03, 1.3, "#94A3B8", pos=(0.8, 0.65, 0.0), seg=8), cy(0.12, 0.12, 0.2, "#475569", pos=(0.8, 1.35, -0.1), rot=(PI / 2, 0, 0), seg=14),
                                       ring_xy((0.8, 1.35, 0.05), 0.4, 0.02, "#94A3B8"), *[bx(0.34, 0.11, 0.01, "#38BDF8", pos=(0.8 + 0.18 * math.cos(a + t * 8), 1.35 + 0.18 * math.sin(a + t * 8), 0.04), rot=(0, 0, a + t * 8)) for a in (0, 2.1, 4.2)]))
        flick = abs(math.sin(t * 11))
        reg.add("spark_icons", M(sp(0.05 + 0.04 * flick, "#FEF08A", (-0.8, 1.0, -0.2), emit=5.0), sp(0.04 + 0.04 * (1 - flick), "#FEF08A", (0.8, 1.35, -0.22), emit=5.0),
                                 *[tb([(-0.8, 1.0, -0.2), (-0.8 + 0.18 * math.cos(a), 1.0 + 0.18 * math.sin(a), -0.2)], 0.01, "#FACC15", emit=4.0) for a in [k * PI / 3 for k in range(6)]]))
        return (0.1, 1.3, 3.0), (0.0, 0.9, 0.0), 40.0

    if scene == "room_flash":
        boom = ease(max(0.0, (p - 0.45) / 0.55))
        _room(reg, gas_h=0.2 * (1 - boom) + 0.03, gas_extent=1.0, t=t)
        reg.add("switch_spark", M(sp(0.05 + 0.08 * (1 - boom), "#FEF08A", (SWITCH[0] - 0.05, SWITCH[1], SWITCH[2]), emit=5.0)))
        if boom > 0.01:
            reg.add("flash_fire_volume", M([bx(3.6 * boom + 0.2, 0.25 + 0.6 * boom, 2.6 * boom + 0.2, c, pos=(0.3, 0.15 + 0.3 * k * boom, -0.4), alpha=0.35, emit=3.0, bevel=0.05) for k, c in enumerate(("#F97316", "#FACC15", "#EF4444"))]))
        return (-1.4, 1.9, 2.6), (0.5, 0.8, -0.5), 44.0

    if scene == "door_open":
        out = ease(p)
        _room(reg, gas_h=0.18 * (1 - 0.7 * out) + 0.02, gas_extent=1.0 - 0.5 * out, door_open=1.0, dark=False, t=t)
        reg.add("pak_joko", _joko((-0.6, 0.0, -1.0), yaw=-0.8, point=0.8, t=t))
        reg.add("window_open", M(bx(0.04, 0.8, 0.9, "#7DD3FC", pos=(2.05, 1.4, 0.6), alpha=0.5, emit=0.5), bx(0.04, 0.8, 0.45, "#E5E7EB", pos=(1.95, 1.4, 1.2), rot=(0, 1.2, 0))))
        reg.add("gas_flow_out_arrows", M([arrow((0.2 - 0.4 * k, 0.12, -0.6 - 0.2 * k), (-1.0 - 0.1 * k, 0.12, -1.75), "#84CC16", 0.03, 2.4) for k in range(3)], arrow((1.6, 0.9, 0.6), (2.4, 0.9, 0.6), "#38BDF8", 0.03, 2.0)))
        return (1.0, 1.8, 2.6), (-0.4, 0.7, -0.8), 44.0

    if scene == "regulator":
        reg.add("lab_backdrop", M(ground("#57534E"), bx(6, 3, 0.1, "#78716C", pos=(0, 1.5, -1.5))))
        lift = 0.45 * ease(min(1.0, p * 1.6))
        cap = ease(max(0.0, (p - 0.55) / 0.45))
        reg.add("lpg_tank_melon_big", M(cy(0.42, 0.42, 0.9, "#16A34A", pos=(0, 0.45, 0), seg=24), sp(0.42, "#16A34A", (0, 0.9, 0), sub=2), cy(0.14, 0.14, 0.18, "#94A3B8", pos=(0, 1.35, 0), seg=16),
                                        ring_xz((0, 1.25, 0), 0.32, 0.03, "#15803D"), cy(0.44, 0.44, 0.08, "#15803D", pos=(0, 0.04, 0), seg=24)))
        reg.add("gas_regulator", M(cy(0.11, 0.11, 0.16, "#CBD5E1", pos=(0.0, 1.5 + lift, 0.0), seg=16), cy(0.13, 0.13, 0.05, "#1E293B", pos=(0.0, 1.6 + lift, 0.0), seg=16), sp(0.05, "#16A34A", (0.0, 1.66 + lift, 0.0)),
                                   tb([(0.1, 1.5 + lift, 0), (0.5, 1.6 + lift, 0.2), (0.9, 1.3, 0.4)], 0.02, "#111827")))
        reg.add("safety_cap_seal", M(cy(0.15, 0.15, 0.1, "#FACC15", pos=(0.6 - 0.6 * cap, 1.48 + 0.4 * (1 - cap), 0.2 * (1 - cap)), seg=16, emit=0.8), ring_xz((0.6 - 0.6 * cap, 1.53 + 0.4 * (1 - cap), 0.2 * (1 - cap)), 0.15, 0.015, "#DC2626")))
        reg.add("joko_hand_frozen", M(bx(0.14, 0.06, 0.12, "#F1C29B", pos=(0.16, 1.72 + lift, 0.0), bevel=0.02), cy(0.05, 0.055, 0.5, "#92400E", pos=(0.45, 1.85 + lift, 0.1), rot=(0, 0, 1.2), seg=10)))
        if cap > 0.95:
            reg.add("safe_check_mark", check_mark((0.6, 1.9, 0.2), 0.18))
        return (1.4, 1.9, 2.2), (0.0, 1.3, 0.0), 40.0

    if scene in ("tank_outside", "call_outside"):
        reg.add("yard_ground_fence", M(ground("#65A30D"), bx(6, 0.02, 1.2, "#A8A29E", pos=(0, 0.01, 1.6)), *[bx(0.05, 0.7, 0.05, "#F8FAFC", pos=(-2.5 + 0.5 * k, 0.35, 2.4)) for k in range(11)], bx(5.2, 0.05, 0.04, "#F8FAFC", pos=(0, 0.6, 2.4))))
        reg.add("house_facade", M(bx(3.4, 2.3, 1.6, "#FDE68A", pos=(0.0, 1.15, -1.3)), bx(3.8, 0.12, 2.0, "#B91C1C", pos=(0.0, 2.36, -1.3)), bx(0.8, 1.4, 0.05, "#78350F", pos=(-0.6, 0.7, -0.48)), bx(0.8, 0.6, 0.05, "#7DD3FC", pos=(0.8, 1.35, -0.48), emit=0.5)))
        reg.add("yard_trees", M(KitV6.shade_tree((-2.3, 0.0, 0.4), 1.6), KitV6.shade_tree((2.4, 0.0, 0.2), 1.5)))
        if scene == "tank_outside":
            reg.add("pak_joko", _joko((-0.3 + 1.0 * ease(p), 0.0, 0.3 + 0.6 * ease(p)), yaw=1.2, walk=p, t=t))
            reg.add("lpg_tank_melon", M(cy(0.15, 0.15, 0.34, "#16A34A", pos=(0.1 + 1.0 * ease(p), 0.6, 0.45 + 0.6 * ease(p)), seg=18), sp(0.15, "#16A34A", (0.1 + 1.0 * ease(p), 0.77, 0.45 + 0.6 * ease(p))), cy(0.15, 0.15, 0.08, "#FACC15", pos=(0.1 + 1.0 * ease(p), 0.92, 0.45 + 0.6 * ease(p)), seg=14)))
            reg.add("open_air_arrows", M([arrow((1.4 + 0.3 * k, 0.5, 1.3), (1.4 + 0.3 * k, 1.4 + 0.2 * math.sin(t * 3 + k), 1.3), "#38BDF8", 0.025, 2.0) for k in range(3)]))
            return (2.6, 1.6, 3.4), (0.6, 0.8, 0.6), 42.0
        reg.add("pak_joko", _joko((0.2, 0.0, 1.2), yaw=0.3, point=0.75, t=t))
        reg.add("emergency_phone", phone((0.33, 1.65, 1.36), rot=(0.2, 0.3, 0.0), s=1.4))
        reg.add("neighbor_helper", person((1.0, 0.0, 1.5), -0.8, 1.15, jacket="#0EA5E9", wave=0.6, t=t))
        reg.add("open_window_vent", M(bx(0.8, 0.6, 0.05, "#7DD3FC", pos=(0.8, 1.35, -0.46), alpha=0.4), arrow((0.8, 1.35, -0.4), (0.8, 1.35, 0.3), "#84CC16", 0.03, 2.0)))
        return (-1.2, 1.6, 4.2), (0.3, 1.0, 0.6), 42.0

    if scene == "strong_smell":
        _room(reg, gas_h=0.55, gas_extent=1.0, t=t, gas_hex="#A3E635")
        reg.add("pak_joko", _joko((0.3, 0.0, 0.4), yaw=0.3, startled=0.9, t=t))
        reg.add("warning_triangle", M(tb([(-0.5, 1.9, 0.2), (-0.2, 2.4, 0.2), (0.1, 1.9, 0.2)], 0.035, "#FACC15", emit=2.8, closed=True), sp(0.035, "#FACC15", (-0.2, 2.0, 0.22), emit=2.8), cy(0.02, 0.02, 0.18, "#FACC15", pos=(-0.2, 2.17, 0.22), seg=6, emit=2.8)))
        reg.add("exit_arrow", arrow((0.0, 0.9, 0.6), (-1.0, 0.9, -1.2), "#22C55E", 0.04, 2.6))
        return (1.2, 1.6, 2.6), (-0.2, 1.0, -0.2), 42.0

    if scene == "poll":
        left = M(bx(0.6, 0.7, 0.45, "#A16207", pos=(0, 0.35, 0), alpha=0.55), cy(0.13, 0.13, 0.3, "#16A34A", pos=(0, 0.2, 0), seg=16), sp(0.13, "#16A34A", (0, 0.35, 0)), stop_ring((0, 0.95, 0.25), 0.15))
        right = M(cy(0.13, 0.13, 0.3, "#16A34A", pos=(0, 0.17, 0), seg=16), sp(0.13, "#16A34A", (0, 0.32, 0)), arrow((0.25, 0.3, 0), (0.25, 0.85, 0), "#38BDF8", 0.025, 2.0), check_mark((0, 0.95, 0.2), 0.15))
        return poll_stage(reg, p, ("poll_plinth_tank_cabinet", "poll_plinth_tank_open_air"), left, right)
    return cta_stage(reg, p, "h03")


# =============================================================================
# KT-H04 — DEMAK: SINKING LAND
# =============================================================================
def _school(pos: Vec, s: float = 1.0) -> Mesh:
    x, y, z = pos
    parts = [bx(3.2 * s, 1.3 * s, 1.1 * s, "#F8FAFC", pos=(x, y + 0.65 * s, z)),
             bx(3.2 * s, 0.25 * s, 1.12 * s, "#16A34A", pos=(x, y + 0.13 * s, z)),
             bx(3.5 * s, 0.07 * s, 0.8 * s, "#B91C1C", pos=(x, y + 1.5 * s, z - 0.32 * s), rot=(0.55, 0, 0)),
             bx(3.5 * s, 0.07 * s, 0.8 * s, "#DC2626", pos=(x, y + 1.5 * s, z + 0.32 * s), rot=(-0.55, 0, 0))]
    for k in range(5):
        parts.append(bx(0.38 * s, 0.45 * s, 0.03 * s, "#7DD3FC", pos=(x - 1.2 * s + 0.6 * k * s, y + 0.75 * s, z + 0.56 * s), emit=0.3))
    parts.append(bx(0.5 * s, 0.9 * s, 0.03 * s, "#78350F", pos=(x + 1.35 * s, y + 0.45 * s, z + 0.56 * s)))
    return M(parts)


def _sea(reg: SceneObjectRegistry, y: float, t: float = 0.0, oid: str = "sea_water_rob") -> None:
    reg.add(oid, M(make_flat_quad_xz(-9.0, -9.0, 9.0, 9.0, y, hex_rgb("#0E7490"), alpha=0.74, emission=0.25, flags=FLAG_DEFAULT, subdiv=36),
                   *[tb([(-6 + 0.5 * j, y + 0.03 + 0.02 * math.sin(j + t * 3 + k), -3 + 1.5 * k) for j in range(25)], 0.012, "#A5F3FC", emit=0.8, alpha=0.7) for k in range(5)]))


def _build_h04(scene: str, p: float, reg: SceneObjectRegistry) -> Cam:
    t = p * 2.0
    if scene in ("school_roof", "school_window", "boardwalk", "tide_flood"):
        reg.add("mudflat_seabed", ground("#6B5B3E"))
        lvl = {"school_roof": 1.32, "school_window": 0.62, "boardwalk": 0.7, "tide_flood": 0.25 + 0.55 * ease(p)}[scene]
        _sea(reg, lvl, t)
        reg.add("sunken_school", _school((0.0, 0.0, -0.6)))
        reg.add("flag_pole_merah_putih", M(cy(0.025, 0.025, 2.6, "#E5E7EB", pos=(1.9, 1.3, 0.3), seg=8), bx(0.45, 0.12, 0.01, "#DC2626", pos=(2.13, 2.45 + 0.02 * math.sin(t * 5), 0.3)), bx(0.45, 0.12, 0.01, "#F8FAFC", pos=(2.13, 2.33 + 0.02 * math.sin(t * 5), 0.3))))
        reg.add("stilt_houses", M([M(*[cy(0.03, 0.03, 1.6, "#78350F", pos=(x + dx, 0.8, z + dz), seg=6) for dx in (-0.4, 0.4) for dz in (-0.35, 0.35)],
                                     bx(1.0, 0.7, 0.9, "#FCD34D" if k % 2 else "#93C5FD", pos=(x, 1.95, z)), bx(1.2, 0.06, 1.1, "#7C2D12", pos=(x, 2.35, z))) for k, (x, z) in enumerate(((-3.0, -1.4), (3.4, -1.8), (-3.4, 1.4)))]))
        reg.add("wooden_boardwalk", M(bx(0.6, 0.05, 6.0, "#A16207", pos=(-1.9, 1.05 if scene != "boardwalk" else 1.0, 0.6)), *[cy(0.03, 0.03, 1.05, "#78350F", pos=(-1.9 + sx * 0.27, 0.52, -2.2 + 0.8 * k), seg=6) for k in range(8) for sx in (-1, 1)],
                                      *[bx(0.58, 0.012, 0.06, "#78350F", pos=(-1.9, 1.08, -2.3 + 0.25 * k)) for k in range(24)]))
        reg.add("fishing_boat", M(bx(1.1, 0.18, 0.38, "#1D4ED8", pos=(1.6 + 0.2 * math.sin(t), lvl + 0.08, 1.5)), bx(0.9, 0.05, 0.3, "#F8FAFC", pos=(1.6 + 0.2 * math.sin(t), lvl + 0.18, 1.5)), cy(0.02, 0.02, 0.6, "#78350F", pos=(1.7 + 0.2 * math.sin(t), lvl + 0.5, 1.5), seg=6)))
        reg.add("leaning_power_poles", M([M(cy(0.035, 0.035, 2.4, "#78716C", pos=(x, 1.2, 2.6), rot=(0, 0, 0.12 * (k - 1)), seg=6), bx(0.6, 0.04, 0.04, "#57534E", pos=(x + 0.14 * (k - 1), 2.3, 2.6))) for k, x in enumerate((-2.5, 0.0, 2.5))],
                                         tb([(-2.5, 2.33, 2.6), (0.0, 2.25, 2.6), (2.5, 2.33, 2.6)], 0.008, "#111827")))
        if scene == "school_roof":
            reg.add("fisherman_in_boat", person((1.4 + 0.2 * math.sin(t), lvl + 0.15, 1.5), -0.6, 0.55, jacket="#F97316", t=t))
            return (3.8 - 1.0 * p, 2.6, 4.2), (0.0, 1.35, -0.4), 42.0
        if scene == "school_window":
            reg.add("flooded_classroom_desks", M([M(bx(0.35, 0.03, 0.22, "#B45309", pos=(-1.0 + 0.55 * (k % 4), 0.42, -0.85 + 0.3 * (k // 4))), *[cy(0.012, 0.012, 0.4, "#475569", pos=(-1.0 + 0.55 * (k % 4) + sx * 0.15, 0.2, -0.85 + 0.3 * (k // 4)), seg=5) for sx in (-1, 1)]) for k in range(8)],
                                                 bx(1.2, 0.5, 0.03, "#14532D", pos=(0.0, 1.0, -1.12))))
            return (1.2, 1.1, 2.4 - 0.4 * p), (0.0, 0.75, -0.2), 40.0
        if scene == "boardwalk":
            reg.add("residents_walking", M(person((-1.9, 1.08, -0.6 + 0.8 * p), 0.0, 0.62, jacket="#0EA5E9", walk=p, t=t), person((-1.9, 1.08, 0.3 + 0.6 * p), 0.0, 0.58, role="civilian_f", jacket="#E11D48", walk=p, t=t)))
            reg.add("submerged_old_road", bx(1.2, 0.02, 7.0, "#44403C", pos=(-1.9, 0.3, 0.6)))
            return (0.6, 2.0, 3.6), (-1.6, 1.0, 0.2), 42.0
        reg.add("full_moon_tide", M(sp(0.5, "#FEF9C3", (-2.0, 4.2, -4.0), emit=3.5, sub=2)))
        reg.add("tide_up_arrow", arrow((2.8, 0.2, 0.8), (2.8, 0.2 + 1.0 * ease(p) + 0.3, 0.8), "#38BDF8", 0.05, 2.4))
        return (4.2, 2.8, 4.8), (0.0, 1.2, -0.4), 44.0

    if scene == "sea_rise":
        _sea(reg, 0.4, t)
        reg.add("beach_sand", M(ground("#D6C7A1")))
        reg.add("big_up_arrow_sea", arrow((0.0, 0.5, 0.0), (0.0, 1.9, 0.0), "#38BDF8", 0.09, 2.6))
        reg.add("residents_thinking", M(person((-1.2, 0.0, 1.4), 0.6, 1.0, jacket="#0EA5E9", startled=0.3, t=t), person((1.2, 0.0, 1.4), -0.6, 0.95, role="civilian_f", jacket="#E11D48", point=0.6, t=t)))
        reg.add("thought_question_marks", M(question_mark((-1.2, 1.9, 1.4), 0.3), question_mark((1.2, 1.85, 1.4), 0.3)))
        return (0.0, 1.8, 4.6 - 0.4 * p), (0.0, 1.1, 0.4), 42.0

    if scene == "ruler_mm":
        _sea(reg, 0.6, t)
        reg.add("mudflat_seabed", ground("#6B5B3E"))
        reg.add("tide_gauge_staff", M(bx(0.25, 2.4, 0.06, "#F8FAFC", pos=(0, 1.2, 0)), *[bx(0.12 if k % 5 else 0.22, 0.02, 0.07, "#DC2626" if k % 5 == 0 else "#111827", pos=(-0.06 if k % 5 else -0.01, 0.1 + 0.1 * k, 0.01)) for k in range(23)]))
        reg.add("mm_rise_marker", M(bx(0.32, 0.006 + 0.012 * ease(p), 0.09, "#38BDF8", pos=(0.0, 0.62, 0.04), emit=3.0), ring_xy((0.0, 0.62, 0.06), 0.12, 0.01, "#38BDF8", emit=2.6)))
        reg.add("magnifier_lens", M(ring_xy((0.45, 0.75, 0.15), 0.22, 0.025, "#FACC15", emit=1.8), cy(0.2, 0.2, 0.01, "#E0F2FE", pos=(0.45, 0.75, 0.15), rot=(PI / 2, 0, 0), alpha=0.3), tb([(0.6, 0.6, 0.15), (0.85, 0.35, 0.15)], 0.025, "#78350F")))
        return (0.9, 1.0, 1.8), (0.1, 0.75, 0.0), 38.0

    if scene in ("ground_drop", "wall_pump"):
        drop = (0.25 + 0.55 * ease(p)) if scene == "ground_drop" else 0.6 + 0.2 * ease(p)
        reg.add("section_backdrop", M(ground("#1C1917"), bx(8, 3.4, 0.1, "#292524", pos=(0, 1.7, -1.2))))
        reg.add("sea_level_line", M(bx(6.0, 0.03, 0.03, "#38BDF8", pos=(0.0, 1.4, 0.55), emit=2.4), bx(1.8, 1.4, 1.0, "#0E7490", pos=(2.2, 0.7, 0.0), alpha=0.6)))
        reg.add("land_block_sinking", M(bx(2.6, 1.0, 1.0, "#78350F", pos=(-0.6, 1.5 - drop, 0.0)), bx(2.6, 0.15, 1.0, "#65A30D", pos=(-0.6, 2.07 - drop, 0.0)),
                                        ArchBuilderV3.shophouse_ruko(-0.9, 0.0, w=0.8, d=0.6).transformed(pos=(0, 2.14 - drop, 0)), bx(2.6, 1.0 - 0.0, 1.0, "#57534E", pos=(-0.6, 0.5 - drop * 0.3, 0.0))))
        reg.add("reference_post_fixed", M(bx(0.06, 2.6, 0.06, "#FACC15", pos=(0.85, 1.3, 0.55), emit=1.4), *[bx(0.14, 0.015, 0.07, "#111827", pos=(0.85, 0.3 + 0.2 * k, 0.55)) for k in range(11)]))
        reg.add("down_arrow_red", arrow((-0.6, 2.9, 0.6), (-0.6, 2.3 - 0.3 * ease(p), 0.6), "#EF4444", 0.05, 2.6))
        if scene == "wall_pump":
            reg.add("sea_wall_section", M(bx(0.35, 2.0, 1.0, "#94A3B8", pos=(1.15, 1.0, 0.0)), bx(0.5, 0.1, 1.0, "#64748B", pos=(1.15, 2.05, 0.0))))
            pump_on = 0.5 + 0.5 * math.sin(t * 6)
            reg.add("well_pumps_still_running", M(bx(0.25, 0.2, 0.25, "#2563EB", pos=(-1.4, 2.25 - drop, 0.2)), tb([(-1.4, 2.15 - drop, 0.2), (-1.4, 0.2, 0.2)], 0.025, "#CBD5E1"),
                                                  *[sp(0.04, "#38BDF8", (-1.4, 0.3 + ((pump_on + k * 0.25) % 1.0) * 1.6, 0.25), emit=1.2) for k in range(4)]))
            return (1.6, 2.0, 4.6), (0.0, 1.3, 0.0), 42.0
        return (0.8, 1.9, 4.4), (-0.2, 1.3, 0.0), 42.0

    if scene in ("soil_section", "deep_wells"):
        reg.add("section_backdrop", M(ground("#1C1917"), bx(8, 3.4, 0.1, "#292524", pos=(0, 1.7, -1.2))))
        split = 0.0 if scene == "deep_wells" else 0.5 * ease(p)
        layers = M(bx(3.6, 0.3, 1.0, "#92400E", pos=(0, 2.25, 0)), bx(3.6, 1.0, 1.0, "#64748B", pos=(0, 1.6, 0)), bx(3.6, 0.5, 1.0, "#D6C7A1", pos=(0, 0.85, 0)), bx(3.6, 0.6, 1.0, "#475569", pos=(0, 0.3, 0)))
        reg.add("soil_layers_section", layers.transformed(pos=(0, 0, -split * 0.6)))
        reg.add("clay_pores_water", M([sp(0.05, "#38BDF8", (-1.6 + (k * 0.37) % 3.2, 1.2 + (k * 0.23) % 0.8, 0.52 - split * 0.6), emit=1.2) for k in range(26)]))
        reg.add("aquifer_water_band", bx(3.62, 0.2, 1.02, "#0EA5E9", pos=(0, 0.85, -split * 0.6), alpha=0.55, emit=0.4))
        reg.add("village_house_on_top", ArchBuilderV3.shophouse_ruko(-0.8, 0.0, w=0.9, d=0.7).transformed(pos=(0, 2.4, -split * 0.6)))
        if scene == "soil_section":
            reg.add("sponge_icon", M([bx(0.1, 0.1, 0.1, "#FDE047", pos=(1.3 + 0.12 * (k % 3), 2.9 + 0.12 * (k // 3), 0.3), emit=0.6) for k in range(6)]))
            return (1.2, 2.0, 4.0), (0.0, 1.5, 0.0), 42.0
        pump = (t * 1.5) % 1.0
        reg.add("factory_building", M(bx(1.0, 0.7, 0.8, "#94A3B8", pos=(1.1, 2.75, 0)), cy(0.08, 0.06, 0.8, "#78716C", pos=(1.45, 3.4, 0), seg=10), bx(1.05, 0.06, 0.85, "#475569", pos=(1.1, 3.12, 0))))
        reg.add("deep_well_pipes", M(tb([(1.0, 2.4, 0.4), (1.0, 0.8, 0.4)], 0.03, "#CBD5E1"), tb([(-0.8, 2.4, 0.4), (-0.8, 0.8, 0.4)], 0.03, "#CBD5E1"), tb([(0.2, 2.4, 0.4), (0.2, 0.8, 0.4)], 0.03, "#CBD5E1")))
        reg.add("well_pump_units", M([M(bx(0.2, 0.18, 0.2, "#2563EB", pos=(x, 2.5, 0.4)), cy(0.04, 0.04, 0.1, "#F8FAFC", pos=(x, 2.62, 0.4), seg=8)) for x in (1.0, -0.8, 0.2)]))
        reg.add("water_up_arrows", M([sp(0.05, "#38BDF8", (x, 0.85 + ((pump + k * 0.33) % 1.0) * 1.5, 0.45), emit=1.5) for x in (1.0, -0.8, 0.2) for k in range(3)],
                                     *[arrow((x + 0.15, 1.2, 0.45), (x + 0.15, 2.2, 0.45), "#38BDF8", 0.025, 2.2) for x in (1.0, -0.8, 0.2)]))
        return (1.4, 2.2, 4.4), (0.1, 1.6, 0.0), 42.0

    if scene == "compaction":
        reg.add("section_backdrop", M(ground("#1C1917"), bx(8, 3.4, 0.1, "#292524", pos=(0, 1.7, -1.2))))
        sq = ease(min(1.0, p / 0.6))
        gap = 0.22 * (1 - sq) + 0.05
        reg.add("clay_plate_grains", M([bx(0.55, 0.06, 0.4, ("#94A3B8", "#64748B", "#A8A29E")[k % 3], pos=(-0.6 + 0.6 * (k % 3) + 0.05 * ((k // 3) % 2), 0.2 + (k // 3) * gap, 0.0), rot=(0, 0.2 * k, 0.05 * ((k % 2) * 2 - 1))) for k in range(18)]))
        reg.add("water_escaping", M([sp(0.045, "#38BDF8", (-0.8 + 0.3 * (k % 6), 0.3 + (k // 6) * 0.3 + 1.2 * sq * ((k * 3) % 4) / 4.0, 0.25), emit=1.4) for k in range(18)]))
        reg.add("compression_arrows", M(arrow((-1.2, 2.2, 0.0), (-1.2, 1.4, 0.0), "#EF4444", 0.05, 2.4), arrow((1.2, 2.2, 0.0), (1.2, 1.4, 0.0), "#EF4444", 0.05, 2.4)))
        if p > 0.6:
            reg.add("permanent_lock", M(bx(0.32, 0.24, 0.1, "#FACC15", pos=(0.0, 0.2 + 6 * gap + 0.35, 0.3), emit=1.2), tb(_circle_path_xy(0.0, 0.2 + 6 * gap + 0.5, 0.3, 0.1, 12)[:7], 0.025, "#FACC15", emit=1.2)))
        return (0.4, 1.4, 3.0), (0.0, 0.7, 0.0), 40.0

    if scene == "house_raise":
        lv = 0.3 + 0.45 * ease(p)
        reg.add("mudflat_seabed", ground("#6B5B3E"))
        _sea(reg, lv, t)
        n = 1 + int(3 * min(1.0, p * 1.5))
        reg.add("raised_floor_layers", M([bx(2.2, 0.15, 1.8, ("#A8A29E", "#78716C", "#D6D3D1", "#A8A29E")[k], pos=(0, 0.075 + 0.15 * k, 0)) for k in range(n)]))
        base = 0.15 * n
        reg.add("raised_house_shrinking_door", M(bx(2.0, 1.5 - base * 0.6, 0.1, "#FDE68A", pos=(0, base + (1.5 - base * 0.6) / 2, -0.85)), bx(0.1, 1.5 - base * 0.6, 1.7, "#FCD34D", pos=(-1.0, base + (1.5 - base * 0.6) / 2, 0)),
                                                 bx(0.5, max(0.3, 1.0 - base * 0.6), 0.04, "#78350F", pos=(0.4, base + max(0.3, 1.0 - base * 0.6) / 2, -0.78)), bx(2.4, 0.08, 2.1, "#B91C1C", pos=(0, base + 1.55 - base * 0.6, 0))))
        reg.add("resident_family", M(person((-0.3, base, 0.2), 0.2, 0.75, jacket="#0EA5E9", t=t), person((0.3, base, 0.3), -0.3, 0.6, role="civilian_f", jacket="#E11D48", t=t)))
        return (2.8, 2.0, 3.2), (0.0, 0.8, 0.0), 42.0

    if scene in ("sea_wall", "java_map", "mangrove"):
        if scene == "java_map":
            reg.add("java_sea_plane", M(ground("#0E7490")))
            pts = [(-4.0, 0.12, 0.2), (-3.0, 0.12, -0.25), (-1.6, 0.12, -0.35), (0.0, 0.12, -0.15), (1.4, 0.12, -0.4), (2.8, 0.12, -0.2), (3.9, 0.12, -0.45)]
            isl = []
            for (x0, _, z0), (x1, _, z1) in zip(pts, pts[1:]):
                isl.append(bx(abs(x1 - x0) + 0.05, 0.2, 1.4, "#4D7C0F", pos=((x0 + x1) / 2, 0.0, (z0 + z1) / 2 + 0.7)))
            reg.add("java_island_tile", M(isl, *[cy(0.25, 0.05, 0.35, "#365314", pos=(-3.0 + 1.5 * k, 0.25, 0.9), seg=10) for k in range(5)]))
            grow = ease(p)
            n = max(2, int(2 + (len(pts) - 2) * grow))
            reg.add("north_coast_wall_line", M(tb(pts[:n], 0.06, "#FACC15", emit=3.0), sp(0.12, "#EF4444", pts[0], emit=2.6), sp(0.12, "#EF4444", pts[n - 1], emit=2.6)))
            reg.add("city_dots_pantura", M([sp(0.07, "#F8FAFC", (x, 0.18, z + 0.15), emit=2.0) for (x, _, z) in pts[1:-1]]))
            return (0.0, 5.0, 4.5), (0.0, 0.0, 0.3), 44.0
        reg.add("coastal_ground", ground("#6B5B3E"))
        _sea(reg, 0.35, t)
        reg.add("giant_sea_wall_segment", M(bx(7.0, 1.3, 0.6, "#94A3B8", pos=(0, 0.65, 0.0)), bx(7.0, 0.12, 0.9, "#64748B", pos=(0, 1.36, 0.0)), *[bx(0.04, 1.3, 0.62, "#64748B", pos=(-3.0 + 1.0 * k, 0.65, 0.0)) for k in range(7)]))
        reg.add("village_behind_wall", M([ArchBuilderV3.shophouse_ruko(-2.4 + 1.6 * k, 1.6, w=0.9, d=0.7) for k in range(4)]))
        crest = 0.55 if scene == "sea_wall" else 0.2
        reg.add("incoming_waves", M([tb([(-3.4 + 0.4 * j, 0.38 + crest * max(0.0, math.sin(j * 0.8 - t * 4 + k)), -1.0 - 0.8 * k) for j in range(18)], 0.06, "#E0F2FE", emit=0.6) for k in range(3)]))
        if scene == "mangrove":
            trees = []
            for k in range(9):
                x, z = -3.0 + 0.75 * k, -1.0 - 0.3 * (k % 2)
                trees.append(M(*[tb([(x, 0.9, z), (x + 0.25 * math.cos(a), 0.45, z + 0.25 * math.sin(a)), (x + 0.35 * math.cos(a), 0.0, z + 0.35 * math.sin(a))], 0.025, "#78350F") for a in (0, 1.6, 3.1, 4.7)],
                               sp(0.4, "#15803D", (x, 1.15, z)), sp(0.28, "#22C55E", (x + 0.2, 1.3, z + 0.1))))
            reg.add("mangrove_belt", M(trees))
            return (2.8, 2.4, -4.6), (0.0, 0.6, -0.8), 44.0
        reg.add("construction_crane", M(bx(0.15, 2.6, 0.15, "#FACC15", pos=(2.6, 1.3, 1.0)), bx(2.0, 0.12, 0.12, "#FACC15", pos=(2.0, 2.6, 1.0)), tb([(1.3, 2.55, 1.0), (1.3, 1.6, 1.0)], 0.01, "#111827")))
        return (-2.8 + 1.0 * p, 2.4, -4.4), (0.0, 0.7, 0.0), 44.0

    if scene == "poll":
        left = M(bx(1.0, 0.4, 0.3, "#94A3B8", pos=(0, 0.2, 0)), bx(1.0, 0.05, 0.4, "#64748B", pos=(0, 0.42, 0)), tb([(-0.5, 0.15, -0.3), (0.5, 0.2, -0.3)], 0.03, "#E0F2FE", emit=0.8))
        right = M(bx(0.25, 0.22, 0.25, "#2563EB", pos=(0, 0.11, 0)), tb([(0, 0.2, 0), (0, 0.6, 0)], 0.03, "#CBD5E1"), stop_ring((0, 0.8, 0.12), 0.16))
        return poll_stage(reg, p, ("poll_plinth_sea_wall", "poll_plinth_stop_pumping"), left, right)
    return cta_stage(reg, p, "h04")


# =============================================================================
# KT-H05 — CAR STALLED IN FLOOD: HYDROLOCK
# =============================================================================
def _flood_street(reg: SceneObjectRegistry, water_y: float = 0.32, t: float = 0.0, rain: float = 1.0) -> None:
    reg.add("flooded_street", M(ground("#3F3F46"), bx(10, 0.01, 0.08, "#F8FAFC", pos=(0, 0.01, 0), emit=0.4)))
    reg.add("brown_flood_water", M(make_flat_quad_xz(-8.0, -6.0, 8.0, 6.0, water_y, hex_rgb("#7A5C3E"), alpha=0.86, emission=0.04, flags=FLAG_DEFAULT, subdiv=28),
                                   *[tb([(-5 + 0.5 * j, water_y + 0.02 + 0.015 * math.sin(j + t * 3 + k), -1.5 + 0.9 * k) for j in range(21)], 0.01, "#FDE68A", alpha=0.6, emit=0.5) for k in range(4)]))
    reg.add("ruko_row_flooded", M([ArchBuilderV3.shophouse_ruko(-4.0 + 2.1 * k, -2.6, w=1.9, d=1.6) for k in range(4)]))
    reg.add("street_lamps", M([KitV6.cobra_streetlight((-3.0 + 3.0 * k, 0.0, 1.9), rot_y=PI, lit=1.6).transformed(scale=1.0) for k in range(3)]))
    if rain > 0.02:
        reg.add("rain_streaks", M([cy(0.008, 0.008, 0.3, "#BAE6FD", pos=(-4 + (k * 0.37) % 8, 2.8 - ((t * 2.0 + k * 0.13) % 1.0) * 2.4, -2 + (k * 0.29) % 4), seg=4, emit=1.4) for k in range(int(60 * rain))]))


def _car(pos: Vec, yaw=0.0, col="#DC2626", s=2.0, pitch=0.0) -> Mesh:
    return V5HeroProps.sedan_car(pos=pos, rot_y=yaw, pitch_x=pitch, scale=s, body_hex=col)


def _engine_block(pos: Vec, s: float = 1.0, head_lift: float = 0.0) -> Mesh:
    x, y, z = pos
    parts = [bx(1.0 * s, 0.6 * s, 0.5 * s, "#64748B", pos=(x, y + 0.3 * s, z)),
             bx(1.0 * s, 0.18 * s, 0.48 * s, "#94A3B8", pos=(x, y + 0.69 * s + head_lift, z)),
             bx(0.95 * s, 0.1 * s, 0.4 * s, "#DC2626", pos=(x, y + 0.83 * s + head_lift, z)),
             cy(0.16 * s, 0.16 * s, 0.06 * s, "#1F2937", pos=(x + 0.55 * s, y + 0.2 * s, z), rot=(0, 0, PI / 2), seg=16)]
    for k in range(4):
        parts.append(tb([(x - 0.36 * s + 0.24 * k * s, y + 0.62 * s, z + 0.25 * s), (x - 0.36 * s + 0.24 * k * s, y + 0.75 * s, z + 0.45 * s), (x - 0.2 * s, y + 0.8 * s, z + 0.55 * s)], 0.03 * s, "#A8A29E"))
    return M(parts)


def _build_h05(scene: str, p: float, reg: SceneObjectRegistry) -> Cam:
    t = p * 2.0
    if scene == "car_flood":
        _flood_street(reg, 0.34, t)
        reg.add("andi_sedan", _car((0.0, 0.0, 0.3), yaw=0.15, col="#DC2626"))
        reg.add("ripple_rings", M([ring_xz((0.0, 0.36, 0.3), 1.2 + 0.3 * k + 0.3 * ((t + k * 0.3) % 1.0), 0.012, "#FDE68A", emit=0.8, alpha=0.7, n=40) for k in range(3)]))
        reg.add("other_stuck_car", _car((-3.0, 0.0, -0.9), yaw=0.0, col="#F8FAFC", s=1.8))
        reg.add("half_submerged_motorbike", V5HeroProps.sport_motorcycle(pos=(2.6, 0.0, -0.8), rot=(0.0, 0.4, 0.0), scale=1.4) if hasattr(V5HeroProps, "sport_motorcycle") else bx(0.6, 0.4, 0.2, "#111827", pos=(2.6, 0.2, -0.8)))
        reg.add("andi_in_driver_seat", V4HeroModels.seated_human(pos=(-0.1, 0.42, 0.18), rot_y=PI / 2 + 0.15, scale=0.62, shirt_hex="#22C55E"))
        return (2.6 - 0.8 * p, 1.6, 3.6), (0.0, 0.6, 0.3), 42.0

    if scene == "key_turn":
        reg.add("car_cockpit_interior", M(ground("#0F172A"), bx(2.2, 0.55, 0.6, "#1E293B", pos=(0.0, 0.85, -0.45)), bx(2.0, 0.08, 0.5, "#334155", pos=(0, 1.15, -0.5))))
        reg.add("windshield_flood_view", M(bx(2.0, 0.85, 0.04, "#7DD3FC", pos=(0, 1.6, -0.8), rot=(-0.4, 0, 0), emit=0.6, alpha=0.8), bx(2.0, 0.25, 0.05, "#92400E", pos=(0, 1.3, -0.92), rot=(-0.4, 0, 0), emit=0.3)))
        reg.add("steering_wheel", M(cy(0.04, 0.04, 0.4, "#475569", pos=(-0.35, 1.05, -0.2), rot=(0.9, 0, 0), seg=10), ring_xy((0.0, 0.0, 0.0), 0.22, 0.03, "#111827").transformed(pos=(-0.35, 1.22, -0.05), rot=(-0.6, 0, 0))))
        ang = 1.4 * ease(p)
        reg.add("ignition_key", M(cy(0.05, 0.05, 0.03, "#94A3B8", pos=(0.05, 1.0, -0.12), rot=(PI / 2, 0, 0), seg=14), bx(0.12, 0.05, 0.015, "#CBD5E1", pos=(0.05, 1.0, -0.08), rot=(0, 0, ang), emit=0.6),
                                  bx(0.03, 0.02, 0.06, "#E5E7EB", pos=(0.05, 1.0, -0.04), rot=(0, 0, ang))))
        reg.add("dash_warning_lights", M([sp(0.025, c, (0.25 + 0.08 * k, 1.12, -0.2), emit=3.0 * (0.4 + 0.6 * abs(math.sin(t * 6 + k)))) for k, c in enumerate(("#EF4444", "#F59E0B", "#EF4444"))]))
        reg.add("andi_driver", V4HeroModels.seated_human(pos=(-0.35, 0.3, 0.55), rot_y=PI, scale=0.85, shirt_hex="#22C55E"))
        reg.add("andi_hand_on_key", bx(0.08, 0.05, 0.1, "#F1C29B", pos=(0.1, 1.0, 0.0), rot=(0, 0, ang), bevel=0.015))
        return (0.6, 1.35, 0.9), (0.0, 1.05, -0.2), 40.0

    if scene in ("engine_crack", "workshop"):
        if scene == "engine_crack":
            reg.add("dark_engine_backdrop", M(ground("#18181B"), bx(6, 3, 0.1, "#27272A", pos=(0, 1.5, -1.4))))
            reg.add("engine_block_inline4", _engine_block((0.0, 0.2, 0.0), 1.4))
            c = 0.12 + 0.88 * ease(p)
            pts = [(-0.4, 0.95, 0.36), (-0.2, 0.75, 0.36), (-0.3, 0.55, 0.36), (-0.05, 0.4, 0.36), (0.1, 0.25, 0.36)]
            n = max(2, int(2 + 3 * c))
            reg.add("crack_line_glow", tb(pts[:n], 0.02, "#EF4444", emit=3.6))
            reg.add("metal_shards_flying", M([bx(0.05, 0.02, 0.04, "#CBD5E1", pos=(-0.2 + 0.6 * c * math.cos(k * 1.7), 0.6 + 0.5 * c * math.sin(k * 1.3), 0.4 + 0.4 * c), rot=(k, k * 0.5, 0)) for k in range(8)]))
            reg.add("impact_burst", M([tb([(-0.15, 0.62, 0.4), (-0.15 + 0.3 * c * math.cos(a), 0.62 + 0.3 * c * math.sin(a), 0.4)], 0.012, "#FACC15", emit=3.5) for a in [k * PI / 4 for k in range(8)]]))
            return (0.9, 1.2, 2.4 - 0.3 * p), (0.0, 0.65, 0.0), 40.0
        reg.add("workshop_floor_walls", M(ground("#52525B"), bx(6, 2.8, 0.1, "#A1A1AA", pos=(0, 1.4, -1.6)), *[bx(0.6, 0.02, 0.6, "#FACC15", pos=(-2 + 1.0 * k, 0.005, 1.2), flags=FLAG_GROUND) for k in range(5)]))
        reg.add("engine_on_stand", M(_engine_block((0.0, 0.7, 0.0), 1.0, head_lift=0.3 * ease(p)), bx(0.1, 0.7, 0.1, "#DC2626", pos=(0, 0.35, 0)), bx(0.8, 0.06, 0.5, "#DC2626", pos=(0, 0.03, 0))))
        reg.add("chain_hoist", M(bx(0.1, 2.4, 0.1, "#F59E0B", pos=(-0.9, 1.2, -0.4)), bx(1.2, 0.1, 0.1, "#F59E0B", pos=(-0.35, 2.4, -0.4)), tb([(0.0, 2.35, -0.4), (0.0, 1.75 + 0.3 * ease(p), 0.0)], 0.012, "#111827")))
        reg.add("mechanic_with_wrench", M(person((0.9, 0.0, 0.4), -1.0, 1.0, role="engineer", jacket="#1D4ED8", point=0.6, t=t), bx(0.25, 0.03, 0.05, "#CBD5E1", pos=(0.65, 0.95, 0.55), rot=(0, 0.5, 0.4))))
        reg.add("parts_table_pistons", M(bx(1.0, 0.05, 0.5, "#78716C", pos=(-1.2, 0.75, 0.6)), *[bx(0.04, 0.72, 0.04, "#57534E", pos=(-1.2 + sx * 0.45, 0.37, 0.6 + sz * 0.2)) for sx in (-1, 1) for sz in (-1, 1)],
                                         *[cy(0.07, 0.07, 0.1, "#CBD5E1", pos=(-1.5 + 0.2 * k, 0.83, 0.6), seg=12) for k in range(4)], tb([(-0.8, 0.8, 0.55), (-0.85, 0.85, 0.7), (-0.75, 0.8, 0.8)], 0.015, "#A8A29E")))
        reg.add("red_toolbox", M(bx(0.6, 0.6, 0.4, "#DC2626", pos=(1.8, 0.3, -1.2)), *[bx(0.55, 0.01, 0.02, "#111827", pos=(1.8, 0.15 + 0.12 * k, -0.99)) for k in range(4)]))
        reg.add("cost_bill_paper", M(bx(0.22, 0.3, 0.005, "#F8FAFC", pos=(-1.0, 0.79, 0.45), rot=(-1.4, 0, 0.2)), bx(0.15, 0.02, 0.006, "#EF4444", pos=(-1.0, 0.8, 0.4), rot=(-1.4, 0, 0.2), emit=1.5)))
        return (1.2, 1.6, 2.8), (-0.2, 0.9, 0.0), 42.0

    if scene == "engine_bay":
        _flood_street(reg, 0.12, t, rain=0.4)
        reg.add("andi_sedan", _car((0.0, 0.0, 0.0), yaw=0.0, col="#DC2626"))
        reg.add("open_hood_panel", bx(1.0, 0.04, 0.9, "#B91C1C", pos=(1.35, 1.25, 0.0), rot=(0, 0, 1.0)))
        reg.add("engine_in_bay", _engine_block((1.2, 0.72, 0.0), 0.55))
        reg.add("andi_standing", person((1.6, 0.12, 1.1), -2.2, 1.05, jacket="#22C55E", startled=0.8, t=t))
        reg.add("steam_from_engine", smoke((1.25, 1.3, 0.0), 0.5, 5, "#E5E7EB", 0.6))
        return (3.2, 1.6, 2.6), (0.8, 0.8, 0.2), 42.0

    if scene == "intake":
        _flood_street(reg, 0.42, t, rain=0.0)
        body = _car((0.0, 0.0, 0.0), yaw=0.0, col="#DC2626")
        reg.add("car_body_xray", body.with_material(alpha=0.42))
        reg.add("air_intake_duct", M(tb([(1.85, 0.38, 0.25), (1.6, 0.45, 0.25), (1.2, 0.75, 0.2), (0.9, 0.95, 0.0)], 0.07, "#38BDF8", emit=0.8), bx(0.3, 0.2, 0.3, "#111827", pos=(1.25, 0.82, -0.25))))
        reg.add("engine_in_bay", _engine_block((0.75, 0.55, -0.1), 0.5))
        reg.add("intake_mouth_glow", ring_xy((0.0, 0.0, 0.0), 0.09, 0.015, "#FACC15", emit=3.0).transformed(pos=(1.88, 0.38, 0.25), rot=(0, PI / 2, 0)))
        if p > 0.45:
            u = (p - 0.45) / 0.55
            path = [(1.85, 0.38, 0.25), (1.6, 0.45, 0.25), (1.2, 0.75, 0.2), (0.9, 0.95, 0.0)]
            slugs = []
            for k in range(5):
                f = clamp01(u * 1.4 - k * 0.15)
                i = min(2, int(f * 3))
                w = f * 3 - i
                a, b = path[i], path[i + 1]
                slugs.append(sp(0.06, "#2563EB", (lerp(a[0], b[0], w), lerp(a[1], b[1], w), lerp(a[2], b[2], w)), emit=1.4))
            reg.add("water_slugs_sucked", M(slugs))
        reg.add("water_level_line", bx(4.0, 0.015, 0.02, "#FDE68A", pos=(0.0, 0.43, 0.6), emit=2.0))
        return (2.2, 1.1, 2.2), (1.2, 0.6, 0.1), 40.0

    if scene in ("cylinder", "compress_air"):
        reg.add("dark_engine_backdrop", M(ground("#18181B"), bx(6, 3, 0.1, "#27272A", pos=(0, 1.5, -1.4))))
        reg.add("cylinder_cutaway", M(cy(0.42, 0.42, 1.6, "#CBD5E1", pos=(0, 1.3, 0), seg=28, alpha=0.25, capped=False), bx(1.1, 0.25, 1.1, "#94A3B8", pos=(0, 2.22, 0)),
                                      tb([(0.15, 2.1, 0.2), (0.15, 1.95, 0.2)], 0.04, "#E5E7EB"), tb([(-0.15, 2.1, 0.2), (-0.15, 1.95, 0.2)], 0.04, "#E5E7EB")))
        reg.add("spark_plug_top", M(cy(0.05, 0.05, 0.3, "#F8FAFC", pos=(0, 2.45, 0), seg=10), cy(0.035, 0.035, 0.12, "#B45309", pos=(0, 2.25, 0), seg=10)))
        if scene == "cylinder":
            if p < 0.4:
                py = lerp(0.65, 0.9, p / 0.4)
            elif p < 0.8:
                py = lerp(0.9, 1.45, ease((p - 0.4) / 0.4))
            else:
                py = 1.45 + 0.015 * math.sin(p * 80)
            water_top = 2.08
            water_h = 0.45
            reg.add("water_slug_in_chamber", cy(0.4, 0.4, water_h, "#2563EB", pos=(0, water_top - water_h / 2, 0), seg=24, alpha=0.8, emit=0.6))
        else:
            py = lerp(0.7, 1.75, ease(min(1.0, p / 0.9)))
            hgt = max(0.12, 2.08 - (py + 0.18))
            reg.add("air_fuel_charge", M(cy(0.4, 0.4, hgt, "#FDE68A", pos=(0, 2.08 - hgt / 2, 0), seg=24, alpha=0.35, emit=0.6),
                                         *[sp(0.025, "#F59E0B", (0.25 * math.cos(k * 2.4), 2.08 - hgt * ((k * 7) % 10) / 10.0, 0.25 * math.sin(k * 2.4)), emit=1.5) for k in range(14)]))
        reg.add("piston_aluminium", M(cy(0.4, 0.4, 0.36, "#E5E7EB", pos=(0, py, 0), seg=28, rough=0.25), *[ring_xz((0, py + 0.1 - 0.06 * k, 0), 0.405, 0.01, "#475569") for k in range(3)]))
        crank_a = 0.0 if scene == "cylinder" and p > 0.8 else p * PI * 2
        cx_, cy_ = 0.22 * math.sin(crank_a), -0.1 + 0.22 * math.cos(crank_a)
        bend = 0.0
        reg.add("connecting_rod", tb([(0, py - 0.1, 0), (0.05 * bend, (py + cy_) / 2, 0.0), (cx_, cy_ + 0.12, 0)], 0.05, "#94A3B8"))
        reg.add("crankshaft", M(cy(0.08, 0.08, 1.2, "#475569", pos=(0, -0.1, 0), rot=(PI / 2, 0, 0), seg=14), cy(0.26, 0.26, 0.08, "#64748B", pos=(0, -0.1, 0.18), rot=(PI / 2, 0, 0), seg=18), cy(0.26, 0.26, 0.08, "#64748B", pos=(0, -0.1, -0.18), rot=(PI / 2, 0, 0), seg=18)))
        if scene == "cylinder" and p > 0.8:
            reg.add("impact_flash", M([tb([(0, py + 0.2, 0.42), (0.35 * math.cos(a), py + 0.2 + 0.35 * math.sin(a), 0.42)], 0.015, "#FACC15", emit=4.0) for a in [k * PI / 5 for k in range(10)]]))
        if scene == "compress_air":
            reg.add("compress_arrow_up", arrow((0.65, 0.8, 0.2), (0.65, 1.6, 0.2), "#22C55E", 0.04, 2.4))
        return (1.4, 1.5, 3.0), (0.0, 1.05, 0.0), 40.0

    if scene == "bent_rod":
        reg.add("dark_engine_backdrop", M(ground("#18181B"), bx(6, 3, 0.1, "#27272A", pos=(0, 1.5, -1.4))))
        b = 0.35 * ease(p)
        reg.add("piston_aluminium", M(cy(0.4, 0.4, 0.36, "#E5E7EB", pos=(0, 1.45, 0), seg=28), bx(0.9, 0.04, 0.9, "#2563EB", pos=(0, 1.66, 0), alpha=0.7)))
        reg.add("connecting_rod_bent", tb([(0, 1.35, 0), (0.12 * (1 - b) + b * 0.8 * 0.5, 0.9, 0), (b * 0.3, 0.45, 0), (0, 0.1, 0)], 0.06, "#94A3B8" if p < 0.5 else "#F97316", emit=0.0 if p < 0.5 else 1.4))
        reg.add("crankshaft", M(cy(0.08, 0.08, 1.2, "#475569", pos=(0, 0.0, 0), rot=(PI / 2, 0, 0), seg=14), cy(0.26, 0.26, 0.08, "#64748B", pos=(0, 0.0, 0.18), rot=(PI / 2, 0, 0), seg=18)))
        reg.add("starter_motor", M(cy(0.14, 0.14, 0.45, "#1F2937", pos=(0.9, 0.0, 0.0), rot=(0, 0, PI / 2), seg=16), cy(0.06, 0.06, 0.1, "#CBD5E1", pos=(0.62, 0.0, 0.0), rot=(0, 0, PI / 2), seg=10), tb([(1.1, 0.1, 0), (1.4, 0.6, 0)], 0.02, "#DC2626")))
        reg.add("force_arrows", M(arrow((0.7, 0.35, 0.2), (0.2, 0.75, 0.2), "#EF4444", 0.045, 2.6), arrow((-0.6, 1.9, 0.2), (-0.6, 1.6, 0.2), "#2563EB", 0.04, 2.4)))
        return (0.9, 1.1, 2.6), (0.1, 0.75, 0.0), 40.0

    if scene in ("push_car", "tow_truck", "u_turn"):
        wy = {"push_car": 0.15, "tow_truck": 0.0, "u_turn": 0.0}[scene]
        reg.add("dry_road_ground", M(ground("#3F3F46"), bx(12, 0.01, 0.08, "#F8FAFC", pos=(0, 0.01, 0), emit=0.4), bx(12, 0.12, 0.3, "#A8A29E", pos=(0, 0.06, 2.0))))
        reg.add("ruko_row_dry", M([ArchBuilderV3.shophouse_ruko(-4.0 + 2.1 * k, -2.6, w=1.9, d=1.6) for k in range(4)]))
        if wy > 0:
            reg.add("shallow_flood_edge", bx(5.0, wy, 5.0, "#92400E", pos=(-3.0, wy / 2, 0), alpha=0.75))
        if scene == "push_car":
            x = -1.5 + 1.6 * ease(p)
            reg.add("andi_sedan", _car((x, 0.0, 0.3), yaw=0.0))
            reg.add("pushers_andi_friend", M(person((x - 2.1, 0.0, 0.0), PI / 2, 1.05, jacket="#22C55E", point=0.8, walk=p, t=t), person((x - 2.1, 0.0, 0.6), PI / 2, 1.0, jacket="#F59E0B", point=0.8, walk=p + 0.3, t=t)))
            reg.add("push_arrows", M(arrow((x - 1.6, 0.7, 1.2), (x - 0.6, 0.7, 1.2), "#22C55E", 0.04, 2.4)))
            reg.add("dry_ground_sign", M(cy(0.03, 0.03, 1.0, "#94A3B8", pos=(2.6, 0.5, 1.4), seg=8), bx(0.5, 0.35, 0.04, "#22C55E", pos=(2.6, 1.1, 1.4), emit=0.8)))
            return (0.5, 1.8, 4.6), (0.0, 0.6, 0.3), 42.0
        if scene == "tow_truck":
            reg.add("andi_sedan", _car((-1.4, 0.0, 0.3), yaw=0.0))
            reg.add("tow_truck", M(V4HeroModels.heavy_truck(pos=(1.6, 0.0, 0.3), rot_y=0.0, scale=1.3, cab_hex="#F59E0B", box_hex="#334155"), tb([(0.4, 1.0, 0.3), (-0.2, 1.6, 0.3), (-0.4, 0.7, 0.3)], 0.03, "#111827"),
                                   bx(0.3, 0.08, 0.5, "#F59E0B", pos=(2.6, 1.7, 0.3), emit=2.5 * (0.5 + 0.5 * math.sin(t * 10)))))
            reg.add("mechanic_checking", person((0.0, 0.0, 1.3), -0.5, 1.0, role="engineer", jacket="#1D4ED8", point=0.7, t=t))
            reg.add("spark_plug_big", M(cy(0.04, 0.04, 0.18, "#F8FAFC", pos=(0.25, 1.15, 1.45), seg=10), cy(0.03, 0.03, 0.08, "#B45309", pos=(0.25, 1.02, 1.45), seg=10)))
            reg.add("air_filter_box", M(bx(0.32, 0.06, 0.22, "#F8FAFC", pos=(-0.5, 0.9, 1.5)), *[bx(0.3, 0.01, 0.008, "#D97706", pos=(-0.5, 0.94, 1.42 + 0.03 * k)) for k in range(6)]))
            return (0.4, 1.8, 4.6), (0.0, 0.8, 0.5), 42.0
        reg.add("flood_ahead_water", bx(6.0, 0.25, 4.0, "#92400E", pos=(4.0, 0.125, 0), alpha=0.78))
        ang = PI * ease(p)
        reg.add("andi_sedan", _car((1.2 - 0.9 * math.sin(ang), 0.0, 0.6 - 0.9 * (1 - math.cos(ang)) * 0.5), yaw=ang))
        reg.add("u_turn_sign", M(cy(0.03, 0.03, 1.4, "#94A3B8", pos=(1.5, 0.7, 1.8), seg=8), cy(0.3, 0.3, 0.04, "#1D4ED8", pos=(1.5, 1.5, 1.8), rot=(PI / 2, 0, 0), seg=20),
                                 tb([(1.62, 1.35, 1.83), (1.62, 1.6, 1.83), (1.38, 1.6, 1.83), (1.38, 1.4, 1.83)], 0.025, "#F8FAFC", emit=1.5)))
        reg.add("depth_marker_post", M(bx(0.06, 1.0, 0.06, "#F8FAFC", pos=(2.2, 0.5, -1.0)), *[bx(0.1, 0.1, 0.07, ("#22C55E", "#FACC15", "#EF4444")[k], pos=(2.2, 0.15 + 0.3 * k, -0.97), emit=1.0) for k in range(3)]))
        reg.add("half_wheel_line", bx(0.8, 0.02, 0.02, "#FACC15", pos=(2.2, 0.27, -0.92), emit=2.6))
        return (-0.6, 2.2, 4.6), (1.2, 0.5, 0.2), 42.0

    if scene == "wading_depth":
        reg.add("measuring_wall", M(ground("#3F3F46"), bx(6, 2.4, 0.1, "#E5E7EB", pos=(0, 1.2, -1.2)), *[bx(6, 0.01, 0.02, "#94A3B8", pos=(0, 0.2 * k, -1.14)) for k in range(12)]))
        reg.add("sedan_low_intake", _car((-2.1, 0.0, 0.0), yaw=0.0, col="#DC2626"))
        reg.add("suv_high_intake", M(_car((2.1, 0.2, 0.0), yaw=0.0, col="#0EA5E9", s=2.2), *[cy(0.26, 0.26, 0.2, "#111827", pos=(2.1 + dx, 0.26, dz), rot=(PI / 2, 0, 0), seg=16) for dx in (-1.1, 1.1) for dz in (-0.5, 0.5)],
                                     tb([(3.1, 0.9, 0.5), (3.1, 1.9, 0.5)], 0.04, "#111827")))
        reg.add("intake_height_markers", M(bx(1.6, 0.025, 0.03, "#FACC15", pos=(-2.1, 0.45, 0.6), emit=2.4), bx(1.6, 0.025, 0.03, "#22C55E", pos=(2.1, 1.9, 0.6), emit=2.4),
                                           ring_xy((0.0, 0.0, 0.0), 0.07, 0.012, "#FACC15", emit=2.6).transformed(pos=(-0.25, 0.45, 0.6)), ring_xy((0.0, 0.0, 0.0), 0.07, 0.012, "#22C55E", emit=2.6).transformed(pos=(3.1, 1.9, 0.6))))
        bk = ease(max(0.0, (p - 0.45) / 0.55))
        reg.add("owners_manual_book", M(bx(0.55 * (0.4 + 0.6 * bk), 0.04, 0.4, "#1D4ED8", pos=(0.2, 2.2 + 0.1 * math.sin(t * 2), 0.6), rot=(0.9, 0, 0)), bx(0.5 * (0.4 + 0.6 * bk), 0.045, 0.36, "#F8FAFC", pos=(0.2, 2.21 + 0.1 * math.sin(t * 2), 0.62), rot=(0.9, 0, 0))))
        return (0.2, 1.4, 4.6), (0.2, 1.0, 0.0), 42.0

    if scene == "poll":
        left = M(_car((0, 0, 0), s=0.55, col="#22C55E"), check_mark((0, 0.75, 0.2), 0.15))
        right = M(_car((0, 0, 0), s=0.55, col="#DC2626"), bx(1.1, 0.18, 0.7, "#92400E", pos=(0, 0.09, 0), alpha=0.75), stop_ring((0, 0.8, 0.2), 0.15))
        return poll_stage(reg, p, ("poll_plinth_safe_crossing", "poll_plinth_stalled_car"), left, right)
    return cta_stage(reg, p, "h05")


# =============================================================================
# Dispatcher, scene metadata & helpers
# =============================================================================
_BUILDERS: Dict[str, Callable[[str, float, SceneObjectRegistry], Cam]] = {
    "KT-H01": _build_h01, "KT-H02": _build_h02, "KT-H03": _build_h03, "KT-H04": _build_h04, "KT-H05": _build_h05,
}


def _m(recipe: str, hero: List[str], ptr: Vec) -> dict:
    return {"recipe": recipe, "hero": hero, "ptr": ptr}


_CTA = lambda tag: _m("cta_white_stage", [f"cta_pedestal_{tag}", f"white_subscribe_3d_{tag}", f"cursor_click_hand_{tag}"], (0.0, 0.6, 0.0))  # noqa: E731
_W = (WOK[0] + 0.2, WOK[1] + 0.06, WOK[2] + 0.05)

SCENE_META: Dict[str, Dict[str, dict]] = {
    "KT-H01": {
        "wok_fire": _m("hook_danger", ["wok_hot_oil", "wok_flames", "glass_of_water", "water_pour_stream"], (0.45, 1.25, -0.55)),
        "fireball": _m("fail_fireball", ["fireball_plume", "wok_hot_oil", "cook_protagonist", "gas_stove_2_burner"], (_W[0], 1.6, _W[2])),
        "kitchen_wide": _m("story_wide", ["kitchen_counter_tiled", "wok_hot_oil", "cook_protagonist", "question_mark_3d", "lpg_tank_melon_3kg"], (_W[0], 1.0, _W[2])),
        "wok_rewind": _m("story_rewind", ["wok_hot_oil", "wok_flames", "rewind_clock", "gas_stove_2_burner"], (_W[0], 1.0, _W[2])),
        "oil_thermo": _m("story_detail", ["wok_hot_oil", "cooking_thermometer", "oil_heat_shimmer"], (_W[0], _W[1] + 0.06, _W[2])),
        "wok_cutaway": _m("reveal_cutaway", ["wok_section_giant", "hot_oil_layer", "water_droplets_sinking", "steam_bubbles"], (0.0, 0.4, 0.1)),
        "steam_expand": _m("reveal_scale", ["glass_of_water", "water_cube_1x", "steam_cube_1700x", "expand_arrow"], (0.45, 0.6, 0.0)),
        "steam_column": _m("fail_steam", ["wok_section_giant", "steam_column_burst", "oil_droplet_mist"], (0.0, 1.6, 0.0)),
        "stove_knob": _m("fix_step", ["stove_knob_closeup", "cook_hand_turning", "gas_stove_2_burner"], (0.2, 0.745, -0.53)),
        "lid_cover": _m("fix_step", ["pot_lid_steel", "wok_hot_oil", "gas_stove_2_burner", "cook_protagonist"], (_W[0], _W[1] + 0.2, _W[2])),
        "cooldown": _m("fix_step", ["pot_lid_steel", "wok_hot_oil", "kitchen_timer_clock", "no_peek_sign"], (_W[0], _W[1] + 0.2, _W[2])),
        "wall_fire": _m("fail_spread", ["cabinet_fire_spread", "wall_cabinets", "black_smoke_ceiling"], (-1.0, 1.7, -0.86)),
        "evacuate": _m("boundary_exit", ["cook_protagonist", "emergency_phone", "house_facade", "fire_truck"], (-0.08, 1.38, 0.82)),
        "poll": _m("ab_poll_stage", ["poll_plinth_lid", "poll_plinth_water_glass"], (0.0, 0.8, 0.0)),
        "cta": _CTA("h01"),
    },
    "KT-H02": {
        "dry_basin": _m("hook_danger", ["dam_embankment_wall", "reservoir_basin_grass", "small_river_stream", "grazing_cows"], (0.0, 0.2, -2.2)),
        "dry_basin_close": _m("story_detail", ["reservoir_basin_grass", "small_river_stream", "grazing_cows", "dragonflies"], (-0.7, 0.2, -2.4)),
        "ciawi_sign": _m("story_wide", ["ciawi_name_sign", "visitor_couple", "dam_crest_road_railing"], (0.0, 0.9, 1.45)),
        "mountain_clouds": _m("rising_threat", ["gede_pangrango_mountains", "rain_clouds_puncak", "rain_streaks"], (-1.4, 2.8, -2.0)),
        "river_flood": _m("rising_threat", ["ciliwung_river_water", "flow_arrows_to_jakarta", "riverside_houses", "floating_debris"], (2.0, 0.4, 0.0)),
        "full_dam": _m("fail_overflow", ["conventional_dam_wall", "full_reservoir_water", "overflow_cascade"], (0.0, 1.5, 0.6)),
        "dam_cutaway": _m("reveal_cutaway", ["embankment_section", "conduit_tunnel", "empty_storage_volume"], (0.0, 1.0, -3.2)),
        "conduit": _m("reveal_cutaway", ["conduit_tunnel", "flood_water_particles", "inflow_arrows_big", "outflow_arrow_small"], (0.0, 0.24, 1.6)),
        "basin_filling": _m("climax_fill", ["reservoir_flood_water", "dam_embankment_wall", "flood_gauge_post"], (0.0, 1.0, -2.4)),
        "downstream_calm": _m("relief", ["ciliwung_river_water", "flow_arrows_to_jakarta", "riverside_houses", "residents_on_bridge"], (0.6, 0.3, 0.0)),
        "basin_drain": _m("relief", ["dam_embankment_wall", "flood_gauge_post", "controlled_release_jet"], (0.0, 0.3, 1.0)),
        "jakarta_city": _m("boundary_city", ["flood_plan_puzzle_tiles", "kanal_banjir_canal"], (-1.3, 1.0, 2.45)),
        "poll": _m("ab_poll_stage", ["poll_plinth_dry_dam", "poll_plinth_flood_tunnel"], (0.0, 0.8, 0.0)),
        "cta": _CTA("h02"),
    },
    "KT-H03": {
        "switch_reach": _m("hook_danger", ["pak_joko", "light_switch_panel", "danger_glow_switch", "leak_hiss_wisps"], SWITCH),
        "door_enter": _m("story_wide", ["front_door", "pak_joko", "smell_wave_lines"], (-1.0, 1.55, -0.7)),
        "switch_freeze": _m("fail_stop", ["light_switch_panel", "joko_hand_frozen", "stop_sign_ring"], SWITCH),
        "molecules": _m("reveal_detail", ["propane_molecule_c3h8", "butane_molecule_c4h10", "lpg_tank_melon"], (-0.75, 1.0, 0.0)),
        "balance": _m("reveal_detail", ["balance_scale", "jar_lpg_heavy", "jar_air_light"], (-0.7, 0.8, 0.0)),
        "room_gas": _m("rising_threat", ["lpg_tank_melon", "lpg_gas_layer", "gas_sinking_arrows", "bed_with_kolong"], (0.4, 0.1, -0.4)),
        "under_bed": _m("rising_threat", ["bed_with_kolong", "ankle_height_marker"], (-1.3, 0.12, 0.5)),
        "switch_cutaway": _m("reveal_cutaway", ["switch_housing_cutaway", "copper_contacts", "spark_flash"], (0.0, 1.0, 0.05)),
        "spark_sources": _m("reveal_detail", ["wall_socket_plug_big", "standing_fan_big", "spark_icons"], (-0.8, 1.0, -0.2)),
        "room_flash": _m("fail_flash", ["light_switch_panel", "lpg_gas_layer", "bed_with_kolong", "dining_table_chairs"], (0.3, 0.5, -0.4)),
        "door_open": _m("fix_step", ["front_door", "window_open", "gas_flow_out_arrows", "pak_joko"], (-1.0, 0.15, -1.6)),
        "regulator": _m("fix_step", ["lpg_tank_melon_big", "gas_regulator", "safety_cap_seal"], (0.0, 1.5, 0.0)),
        "tank_outside": _m("fix_step", ["pak_joko", "lpg_tank_melon", "open_air_arrows"], (1.1, 0.8, 1.05)),
        "strong_smell": _m("boundary_warn", ["pak_joko", "warning_triangle", "lpg_gas_layer", "exit_arrow"], (-0.2, 2.1, 0.2)),
        "call_outside": _m("boundary_exit", ["pak_joko", "emergency_phone", "house_facade", "neighbor_helper"], (0.33, 1.65, 1.36)),
        "poll": _m("ab_poll_stage", ["poll_plinth_tank_cabinet", "poll_plinth_tank_open_air"], (0.0, 0.8, 0.0)),
        "cta": _CTA("h03"),
    },
    "KT-H04": {
        "school_roof": _m("hook_danger", ["sunken_school", "flag_pole_merah_putih", "fishing_boat", "fisherman_in_boat"], (0.0, 1.55, -0.6)),
        "school_window": _m("story_detail", ["sunken_school", "flooded_classroom_desks"], (-0.6, 0.75, -0.05)),
        "boardwalk": _m("story_wide", ["wooden_boardwalk", "residents_walking", "submerged_old_road"], (-1.9, 1.1, 0.6)),
        "sea_rise": _m("story_myth", ["big_up_arrow_sea", "residents_thinking", "thought_question_marks"], (0.0, 1.9, 0.0)),
        "ruler_mm": _m("reveal_detail", ["tide_gauge_staff", "mm_rise_marker", "magnifier_lens"], (0.0, 0.62, 0.05)),
        "ground_drop": _m("reveal_twist", ["land_block_sinking", "reference_post_fixed", "down_arrow_red", "sea_level_line"], (-0.6, 1.6, 0.5)),
        "soil_section": _m("reveal_cutaway", ["soil_layers_section", "clay_pores_water", "aquifer_water_band", "village_house_on_top"], (0.0, 1.6, 0.5)),
        "deep_wells": _m("reveal_cutaway", ["factory_building", "deep_well_pipes", "well_pump_units", "water_up_arrows", "soil_layers_section"], (1.0, 2.5, 0.4)),
        "compaction": _m("reveal_detail", ["clay_plate_grains", "water_escaping", "compression_arrows"], (0.0, 0.5, 0.2)),
        "tide_flood": _m("rising_threat", ["sunken_school", "sea_water_rob", "stilt_houses", "tide_up_arrow"], (0.0, 0.8, 0.0)),
        "house_raise": _m("fail_cycle", ["raised_floor_layers", "raised_house_shrinking_door", "resident_family"], (0.4, 0.6, -0.78)),
        "sea_wall": _m("solution_big", ["giant_sea_wall_segment", "incoming_waves", "construction_crane"], (0.0, 1.4, 0.0)),
        "java_map": _m("solution_big", ["java_island_tile", "north_coast_wall_line", "city_dots_pantura"], (0.0, 0.2, -0.15)),
        "mangrove": _m("solution_big", ["mangrove_belt", "giant_sea_wall_segment", "incoming_waves"], (0.0, 1.2, -1.0)),
        "wall_pump": _m("boundary_twist", ["sea_wall_section", "land_block_sinking", "well_pumps_still_running", "down_arrow_red"], (-1.4, 1.6, 0.25)),
        "poll": _m("ab_poll_stage", ["poll_plinth_sea_wall", "poll_plinth_stop_pumping"], (0.0, 0.8, 0.0)),
        "cta": _CTA("h04"),
    },
    "KT-H05": {
        "car_flood": _m("hook_danger", ["andi_sedan", "andi_in_driver_seat"], (1.6, 0.4, 0.5)),
        "key_turn": _m("story_detail", ["ignition_key", "steering_wheel", "andi_driver", "dash_warning_lights"], (0.05, 1.0, -0.08)),
        "engine_crack": _m("fail_crack", ["engine_block_inline4", "crack_line_glow", "metal_shards_flying"], (-0.2, 0.7, 0.36)),
        "engine_bay": _m("story_wide", ["andi_sedan", "engine_in_bay", "andi_standing", "open_hood_panel"], (1.2, 1.0, 0.0)),
        "intake": _m("reveal_cutaway", ["air_intake_duct", "engine_in_bay", "intake_mouth_glow"], (1.85, 0.4, 0.25)),
        "cylinder": _m("reveal_cutaway", ["cylinder_cutaway", "piston_aluminium", "water_slug_in_chamber", "connecting_rod", "crankshaft"], (0.0, 1.85, 0.4)),
        "compress_air": _m("reveal_cutaway", ["cylinder_cutaway", "piston_aluminium", "air_fuel_charge", "spark_plug_top"], (0.0, 1.9, 0.4)),
        "bent_rod": _m("fail_bend", ["connecting_rod_bent", "piston_aluminium", "starter_motor", "force_arrows"], (0.15, 0.75, 0.0)),
        "workshop": _m("story_wide", ["engine_on_stand", "mechanic_with_wrench", "parts_table_pistons", "chain_hoist"], (0.0, 1.3, 0.0)),
        "push_car": _m("fix_step", ["andi_sedan", "pushers_andi_friend", "push_arrows"], (0.0, 0.8, 1.2)),
        "tow_truck": _m("fix_step", ["andi_sedan", "tow_truck", "mechanic_checking", "spark_plug_big", "air_filter_box"], (0.25, 1.15, 1.45)),
        "wading_depth": _m("boundary_compare", ["sedan_low_intake", "suv_high_intake", "intake_height_markers", "owners_manual_book"], (-0.25, 0.45, 0.6)),
        "u_turn": _m("closing_real", ["andi_sedan", "u_turn_sign", "depth_marker_post", "flood_ahead_water"], (2.2, 0.27, -0.92)),
        "poll": _m("ab_poll_stage", ["poll_plinth_safe_crossing", "poll_plinth_stalled_car"], (0.0, 0.8, 0.0)),
        "cta": _CTA("h05"),
    },
}


def build_v8_scene(ep_id: str, scene: str, p: float):
    reg = SceneObjectRegistry()
    eye, tgt, fov = _BUILDERS[ep_id](scene, float(p), reg)
    meta = SCENE_META[ep_id][scene]
    missing = [o for o in meta["hero"] if o not in reg.ids]
    assert not missing, f"{ep_id}/{scene} @p={p:.2f} missing hero objects: {missing}"
    return reg.merged(), eye, tgt, fov, reg


def episode_object_ids(ep_id: str, ps=(0.0, 0.5, 1.0)) -> set:
    ids: set = set()
    for scene in SCENE_META[ep_id]:
        for p in ps:
            reg = SceneObjectRegistry()
            _BUILDERS[ep_id](scene, p, reg)
            ids |= reg.ids
    return ids
