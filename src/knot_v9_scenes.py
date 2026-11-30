"""
Knot Theory V9 — 3D scene builders for the camera-grammar Shorts (`src/knot_v9_scenes.py`)

Same contract as `src/knot_v8_scenes.py`: one builder per (episode, scene) registering named multi-part
objects in a `SceneObjectRegistry` and returning a builder camera (eye, target, fov); `p` in [0, 1] animates
geometry. The V9 director then re-frames every shot with its camera-grammar move.

Episodes:
  KT-H06 longsor (slope crack; pore-water pressure kills grain friction; slip plane; 4 warning signs; evacuate)
  KT-H07 HP dicas di bawah bantal (trapped heat; Li-ion layers; separator shrink; thermal runaway; fixes)
  KT-H08 mobil tercebur (laminated windshield holds; tempered side glass shatters at a corner; S-W-C-O)
"""

from __future__ import annotations

import math
from typing import Callable, Dict, List

from src.knot_v3_uplevel import PrecisionMechV3
from src.knot_v4_models import V4HeroModels
from src.knot_v5_props import V5HeroProps
from src.knot_v6_objects import KitV6, SceneObjectRegistry
from src.knot_v8_scenes import (
    PI, Cam, M, Vec, _car, arrow, bx, check_mark, clamp01, cta_stage, cy, ease, flame, lerp, person, poll_stage,
    question_mark, ring_xy, ring_xz, smoke, sp, stop_ring, tb,
)
from src.renderer3d import FLAG_DEFAULT, FLAG_GROUND, Mesh, hex_rgb, make_flat_quad_xz


_V9_GROUND: Dict[str, Mesh] = {}


def ground(hx: str) -> Mesh:
    """
    V9 ground. The rasterizer drops triangles with a vertex behind the near plane, and V9's hero_low / pov
    moves park the camera 0.3 m above the floor up to ~20 m from the subject, so the floor needs fine cells
    (0.5 m) out to +-25 m, then 10 m cells to +-95 m.
    """
    if hx not in _V9_GROUND:
        col = hex_rgb(hx)
        parts = [make_flat_quad_xz(-25.0, -25.0, 25.0, 25.0, 0.0, col, subdiv=100, flags=FLAG_GROUND)]
        for ix in range(-10, 10):
            for iz in range(-10, 10):
                x0, z0 = ix * 10.0 - 5.0, iz * 10.0 - 5.0
                if -25.0 <= x0 and x0 + 10.0 <= 25.0 and -25.0 <= z0 and z0 + 10.0 <= 25.0:
                    continue
                parts.append(make_flat_quad_xz(x0, z0, x0 + 10.0, z0 + 10.0, -0.002, col, subdiv=1, flags=FLAG_GROUND))
        _V9_GROUND[hx] = Mesh.merge(parts)
    return _V9_GROUND[hx]


# =============================================================================
# KT-H06 — LONGSOR
# =============================================================================
SLOPE_A = 0.5                      # slope angle (rad) ~28.6 deg
SA, CA = math.sin(SLOPE_A), math.cos(SLOPE_A)
FOOT_Z = -0.8                      # slope foot line (z), slope rises toward -z
CRACK_S = 2.6                      # distance up-slope of the crack


def slope_pt(x: float, s: float, off: float = 0.0) -> Vec:
    """Point on the hillside surface at lateral x, up-slope distance s, offset `off` along the surface normal."""
    return (x, s * SA + off * CA, FOOT_Z - s * CA + off * SA)


def on_slope(w: float, h: float, d: float, hx: str, x: float, s: float, off: float = 0.0, **kw) -> Mesh:
    """Box lying on the slope (local y = surface normal, local z = down-slope)."""
    return bx(w, h, d, hx, pos=slope_pt(x, s, off + h * 0.5), rot=(SLOPE_A, 0.0, 0.0), **kw)


def _house(pos: Vec, wall="#FDE68A", roof="#B91C1C", s=1.0, lit=0.0, door_skew=0.0) -> Mesh:
    x, y, z = pos
    parts = [bx(1.6 * s, 1.0 * s, 1.3 * s, wall, pos=(x, y + 0.5 * s, z)),
             bx(1.66 * s, 0.12 * s, 1.36 * s, "#A8A29E", pos=(x, y + 0.06 * s, z)),
             bx(1.9 * s, 0.07 * s, 0.86 * s, roof, pos=(x, y + 1.22 * s, z - 0.34 * s), rot=(-0.62, 0, 0)),
             bx(1.9 * s, 0.07 * s, 0.86 * s, roof, pos=(x, y + 1.22 * s, z + 0.34 * s), rot=(0.62, 0, 0)),
             bx(0.34 * s, 0.62 * s, 0.03 * s, "#78350F", pos=(x - 0.35 * s, y + 0.33 * s, z + 0.66 * s), rot=(0, 0, door_skew))]
    for dx in (0.2, 0.55):
        parts.append(bx(0.26 * s, 0.26 * s, 0.03 * s, "#FEF08A" if lit else "#7DD3FC", pos=(x + dx * s, y + 0.6 * s, z + 0.66 * s), emit=2.2 * lit + 0.25))
    return M(parts)


def _family(pos: Vec, yaw=0.0, walk=0.0, t=0.0, startled=0.0, s=1.0, point=0.0) -> Mesh:
    x, y, z = pos
    return M(person((x, y, z), yaw, 1.05 * s, role="civilian_m", jacket="#1D4ED8", startled=startled, walk=walk, t=t, point=point),
             person((x + 0.45 * s, y, z + 0.1 * s), yaw, 0.98 * s, role="civilian_f", jacket="#DB2777", startled=startled, walk=walk, t=t + 0.3),
             person((x + 0.85 * s, y, z + 0.05 * s), yaw, 0.62 * s, role="civilian_m", jacket="#F59E0B", startled=startled, walk=walk, t=t + 0.6))


def _rain(reg: SceneObjectRegistry, t: float, amt: float = 1.0, box=(-4.0, 4.0, -5.0, 3.0), top=4.2, oid="rain_streaks") -> None:
    x0, x1, z0, z1 = box
    n = int(90 * amt)
    if n < 2:
        return
    reg.add(oid, M([cy(0.008, 0.008, 0.34, "#BAE6FD", pos=(x0 + (k * 0.37) % (x1 - x0), top - ((t * 2.2 + k * 0.13) % 1.0) * top,
                                                        z0 + (k * 0.53) % (z1 - z0)), seg=4, emit=1.4, alpha=0.8) for k in range(n)]))


def _crack_strip(width: float, x0=-3.0, x1=3.0, s=CRACK_S, step=0.0, glow=1.0, edge=0.014) -> Mesh:
    n = 14
    gap, edge_a, edge_b = [], [], []
    for k in range(n + 1):
        x = lerp(x0, x1, k / n)
        ds = 0.07 * math.sin(k * 1.9) + 0.04 * math.sin(k * 4.1)
        edge_a.append(slope_pt(x, s + ds + width * 0.5, 0.025))
        edge_b.append(slope_pt(x, s + ds - width * 0.5, 0.025 - step))
        gap.append(slope_pt(x, s + ds, 0.012 - step * 0.5))
    return M(tb(gap, max(0.012, width * 0.5), "#1C1917", sides=6),
             tb(edge_a, edge, "#F59E0B", emit=1.6 * glow, sides=5), tb(edge_b, edge, "#F59E0B", emit=1.6 * glow, sides=5))


def _hillside(reg: SceneObjectRegistry, t: float = 0.0, crack: float = 0.0, rain: float = 0.0, night: bool = False,
              houses: bool = True, tilt: float = 0.0, family_pos=None, pole: bool = True, gap: bool = False,
              crack_s: float = CRACK_S, bold: bool = False, family_yaw: float = 0.0) -> None:
    grass = "#3F6212" if night else ("#4D7C0F" if rain > 0 else "#65A30D")
    reg.add("valley_ground", ground("#3F3F46" if night else ("#3F6212" if rain > 0 else "#4D7C0F")))
    reg.add("slope_hillside", M(on_slope(10.0, 1.2, 7.4, grass, 0.0, 3.7, -1.2),
                                *[on_slope(10.0, 0.02, 0.05, "#365314", 0.0, 0.8 + 0.9 * k, 0.0) for k in range(7)],
                                bx(10.0, 3.4, 0.3, "#57534E", pos=(0.0, 1.7, FOOT_Z - 7.4 * CA - 0.1))))
    reg.add("hillside_trees", M([KitV6.shade_tree(slope_pt(x, s), sc) for x, s, sc in ((-3.2, 4.4, 1.3), (-1.2, 5.6, 1.1), (1.6, 5.1, 1.2), (3.4, 4.0, 1.25), (-2.4, 1.6, 0.9))],
                                *[KitV6.pine_tree(slope_pt(x, s), 1.2) for x, s in ((0.3, 6.4), (2.6, 6.2), (-3.8, 6.0))]))
    pole_p = slope_pt(2.1, 1.3)
    if pole:
      reg.add("utility_pole_slope", M(cy(0.05, 0.04, 2.8, "#78716C", pos=(pole_p[0], pole_p[1] + 1.4, pole_p[2]), rot=(0, 0, tilt), seg=8),
                                    bx(0.8, 0.06, 0.06, "#57534E", pos=(pole_p[0] + 1.35 * math.sin(-tilt), pole_p[1] + 2.7, pole_p[2]), rot=(0, 0, tilt)),
                                    tb([(pole_p[0] - 0.35, pole_p[1] + 2.7, pole_p[2]), (0.4, 1.9, 0.4 - 0.1 * tilt), (-0.2, 1.5, 0.6)], 0.008, "#111827"),
                                    tb([(pole_p[0] + 0.35, pole_p[1] + 2.7, pole_p[2]), (2.9, 1.8, 0.2), (2.6, 1.5, 0.6)], 0.008, "#111827")))
    if houses:
        hs = [_house((-2.7, 0.0, 0.6), "#FDE68A", "#B91C1C", lit=1.0 if night else 0.0),
              _house((2.7, 0.0, 0.6), "#FBCFE8", "#7C2D12", lit=1.0 if night else 0.0)]
        if not gap:
            hs.append(_house((0.0, 0.0, 0.7), "#BFDBFE", "#9A3412", lit=1.0 if night else 0.0))
        reg.add("village_house_row", M(hs))
        reg.add("house_fence_yard", M(*[bx(0.04, 0.42, 0.04, "#A16207", pos=(-4.0 + 0.4 * k, 0.21, 1.85)) for k in range(21)],
                                      bx(8.2, 0.04, 0.03, "#A16207", pos=(0.0, 0.36, 1.85))))
    if crack > 0.0:
        if bold:
            reg.add("slope_crack_line", M(_crack_strip(0.14 + 0.22 * crack, x0=-1.7, x1=1.9, s=crack_s, step=0.14 * crack, glow=1.8, edge=0.04),
                                          tb([slope_pt(lerp(-1.7, 1.9, k / 10), crack_s + 0.07 * math.sin(k * 1.9 * 1.4), 0.09) for k in range(11)], 0.06, "#7C2D12")))
        else:
            reg.add("slope_crack_line", _crack_strip(0.03 + 0.16 * crack, s=crack_s, step=0.06 * crack))
    if rain > 0.0:
        _rain(reg, t, rain)
        reg.add("dark_rain_clouds", M([sp(0.9 + 0.2 * (k % 3), "#475569" if not night else "#1E293B", (-4.5 + 1.3 * k, 4.7 + 0.25 * math.sin(k * 1.3), -6.5 + 0.4 * (k % 2)), alpha=0.95) for k in range(8)]))
    if family_pos is not None:
        reg.add("family_kamu", _family(family_pos, family_yaw, t=t, point=0.9 if family_yaw else 0.0, startled=0.4 if family_yaw else 0.0))


def _section(reg: SceneObjectRegistry, water: float = 0.0, slip: float = 0.0, slide: float = 0.0, t: float = 0.0) -> None:
    """Side cutaway of the hillside (viewed from +x): soil layers parallel to the slope surface."""
    d_down = (0.0, -SA * slide, CA * slide)

    def layer(depth: float, thick: float, hx: str, moving: bool, oid: str, alpha=1.0, emit=0.0) -> None:
        o = d_down if moving else (0.0, 0.0, 0.0)
        c = slope_pt(0.0, 2.7, -depth - thick * 0.5)
        reg.add(oid, bx(1.6, thick, 5.0, hx, pos=(c[0] + o[0], c[1] + o[1], c[2] + o[2]), rot=(SLOPE_A, 0.0, 0.0), alpha=alpha, emit=emit, bevel=0.01))

    layer(0.0, 0.22, "#65A30D", True, "topsoil_grass_layer")
    layer(0.22, 0.62, "#B45309", True, "clay_soil_layer")
    layer(0.84, 0.55, "#78716C", False, "weathered_rock_layer")
    layer(1.39, 1.4, "#44403C", False, "bedrock_layer")
    reg.add("section_flat_ground", M(ground("#1C1917").transformed(pos=(0.0, -3.0, 0.0)), bx(1.6, 3.0, 2.6, "#78716C", pos=(0.0, -1.5, FOOT_Z + 1.3)),
                                     bx(1.62, 0.12, 2.6, "#4D7C0F", pos=(0.0, -0.06, FOOT_Z + 1.3)), bx(1.6, 1.6, 1.0, "#57534E", pos=(0.0, -2.2, FOOT_Z - 0.4))))
    reg.add("section_house_foot", _house((0.0, 0.0, 1.0), "#BFDBFE", "#9A3412", s=0.8))
    o = d_down
    reg.add("section_trees_on_block", M([KitV6.shade_tree((p_[0] + o[0], p_[1] + o[1], p_[2] + o[2]), 0.9) for p_ in (slope_pt(0.2, 1.6, 0.22), slope_pt(-0.2, 3.6, 0.22))]))
    if water > 0.0:
        c = slope_pt(0.0, 2.7, -0.84 + 0.31 * water)
        reg.add("pore_water_in_soil", bx(1.62, 0.62 * water, 5.02, "#38BDF8", pos=(c[0] + o[0], c[1] + o[1], c[2] + o[2]), rot=(SLOPE_A, 0, 0), alpha=0.45, emit=0.5, bevel=0.005))
        reg.add("infiltration_arrows", M([arrow(slope_pt(0.85, s, 0.9), slope_pt(0.85, s, 0.05 - 0.3 * water), "#38BDF8", 0.03, 2.2) for s in (1.0, 2.2, 3.4, 4.4)]))
    if slip > 0.0:
        c = slope_pt(0.0, 2.7, -0.84)
        reg.add("slip_plane_glow", bx(1.64, 0.03, 5.04, "#EF4444", pos=c, rot=(SLOPE_A, 0, 0), emit=2.5 * slip, alpha=0.9))
        reg.add("slide_direction_arrows", M([arrow(slope_pt(0.9, s, -0.7), slope_pt(0.9, s - 1.0, -0.7), "#FACC15", 0.035, 2.6) for s in (1.6, 2.9, 4.2)]))


def _grains(reg: SceneObjectRegistry, spread: float = 1.0, wet_bridges: float = 0.0, fill: float = 0.0, contacts: float = 1.0, t: float = 0.0) -> None:
    reg.add("macro_backdrop", M(ground("#1C1917"), bx(6, 4, 0.1, "#292524", pos=(0, 2, -0.6))))
    cols = ("#B45309", "#92400E", "#A16207", "#78350F", "#C2410C")
    pts = []
    for r in range(5):
        for c in range(7):
            x = (-1.5 + 0.5 * c + (0.25 if r % 2 else 0.0)) * spread
            y = (0.35 + 0.43 * r) * spread
            jit = 0.035 * math.sin(r * 3.1 + c * 1.7)
            pts.append((x + jit, y - 0.02 * math.cos(c * 2.3), 0.0))
    reg.add("soil_grains_cluster", M([sp(0.22 + 0.03 * math.sin(k * 1.3), cols[k % 5], p_, sub=2, rough=0.8) for k, p_ in enumerate(pts)]))
    if contacts > 0.02:
        cps = []
        for i, a in enumerate(pts):
            for b in pts[i + 1:]:
                d = math.dist(a, b)
                if d < 0.52 * spread:
                    cps.append(sp(0.035, "#FACC15", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.22), emit=2.6 * contacts))
        reg.add("grain_contact_points", M(cps))
    if wet_bridges > 0.02:
        br = []
        for i, a in enumerate(pts):
            for b in pts[i + 1:]:
                if math.dist(a, b) < 0.52 * spread:
                    br.append(tb([(a[0], a[1], 0.12), (b[0], b[1], 0.12)], 0.05 * wet_bridges, "#7DD3FC", alpha=0.7, emit=0.8))
        reg.add("water_bridges_menisci", M(br))
    if fill > 0.02:
        top = 0.1 + 2.0 * spread * fill
        reg.add("pore_water_fill", bx(3.8 * spread, top, 0.3, "#38BDF8", pos=(0.0, top * 0.5, -0.05), alpha=0.42, emit=0.6, bevel=0.01))
        reg.add("water_level_line", bx(3.9 * spread, 0.02, 0.32, "#E0F2FE", pos=(0.0, top, -0.05), emit=2.4))


def _build_h06(scene: str, p: float, reg: SceneObjectRegistry) -> Cam:
    t = p * 2.0
    if scene == "slope_crack":
        _hillside(reg, t, crack=0.55 + 0.45 * ease(p), rain=0.7, family_pos=(-1.75, 0.0, 1.3), gap=True, bold=True, crack_s=3.0, family_yaw=PI)
        reg.add("crack_warning_glow", M([ring_xy((0.0, 0.0, 0.0), 0.42 + 0.05 * math.sin(t * 8), 0.035, "#EF4444", emit=3.2).transformed(rot=(PI / 2 - SLOPE_A, 0, 0), pos=slope_pt(x, 3.0, 0.12)) for x in (-0.6, 1.2)]))
        g = 0.6 + 0.4 * ease(p)
        path = [(0.25 + 0.22 * math.sin(k * 1.7) + 0.06 * math.sin(k * 3.9), 0.012, 1.95 + 0.42 * k) for k in range(12)]
        reg.add("yard_ground_crack", M(*[tb(path[k:k + 2], (0.02 + 0.005 * k) * g, "#0C0A09", sides=6) for k in range(11)],
                                       *[tb([(x - (0.024 + 0.005 * k) * g, 0.02, z) for x, _, z in path[k:k + 2]], 0.008, "#F59E0B", emit=1.3, sides=4) for k in range(11)],
                                       *[tb([(x + (0.024 + 0.005 * k) * g, 0.02, z) for x, _, z in path[k:k + 2]], 0.008, "#F59E0B", emit=1.3, sides=4) for k in range(11)],
                                       *[bx(0.12 + 0.03 * (k % 3), 0.05, 0.1, "#57534E", pos=(path[k][0] + (0.18 if k % 2 else -0.2), 0.03, path[k][2]), rot=(0, k * 0.7, 0.2)) for k in range(1, 11, 2)]))
        reg.add("rain_puddles_yard", M([M(make_flat_quad_xz(px - r, pz - r * 0.7, px + r, pz + r * 0.7, 0.008, hex_rgb("#1E3A5F"), alpha=0.55, emission=0.25, flags=FLAG_DEFAULT, subdiv=2),
                                          *[ring_xz((px, 0.015, pz), r * (0.25 + 0.6 * (((t * 1.6) + q * 0.5) % 1.0)), 0.006, "#CBD5E1", alpha=0.7, n=20) for q in range(2)])
                                        for px, pz, r in ((-1.1, 3.6, 0.35), (1.3, 4.6, 0.4), (-0.7, 5.5, 0.28), (1.0, 2.6, 0.25))]))
        return (0.4, 0.9, 5.4), slope_pt(0.0, 2.0, 0.0), 46.0

    if scene == "crack_close":
        _hillside(reg, t, crack=0.6 + 0.4 * ease(p), rain=0.3, houses=False, pole=False)
        w = 0.1 + 0.12 * ease(p)
        reg.add("crack_widening_close", M(_crack_strip(w, -0.9, 0.9, step=0.05 + 0.06 * p, glow=1.4),
                                          *[on_slope(0.03, 0.12, 0.03, "#4D7C0F", -0.8 + 0.12 * k, CRACK_S + 0.25 + 0.05 * math.sin(k), 0.0) for k in range(14)]))
        reg.add("crack_ruler_stick", M(on_slope(0.06, 0.02, 0.5, "#FACC15", 0.25, CRACK_S, 0.03), *[on_slope(0.065, 0.025, 0.008, "#111827", 0.25, CRACK_S - 0.22 + 0.05 * k, 0.03) for k in range(10)]))
        reg.add("loose_pebbles", M([sp(0.035 + 0.01 * (k % 3), "#A8A29E", slope_pt(-0.6 + 0.14 * k, CRACK_S - 0.05 + 0.03 * math.sin(k * 2), 0.0 - 0.06 * p)) for k in range(10)]))
        return (0.6, slope_pt(0, CRACK_S)[1] + 1.0, slope_pt(0, CRACK_S)[2] + 1.6), slope_pt(0.0, CRACK_S, 0.0), 34.0

    if scene == "slope_calm":
        _hillside(reg, t, crack=0.0, rain=0.0)
        reg.add("sunny_sun_disc", M(sp(0.55, "#FDE047", (-3.0, 5.6, -7.0), emit=3.5), ring_xy((-3.0, 5.6, -6.9), 0.8, 0.03, "#FEF08A", emit=2.0)))
        reg.add("kids_flying_kite", M(person((1.0, 0.0, 2.0), PI * 0.9, 0.62, role="civilian_m", jacket="#22C55E", point=0.9, t=t),
                                      bx(0.4, 0.4, 0.01, "#EF4444", pos=(0.4 + 0.1 * math.sin(t * 2), 3.0, -1.2), rot=(0.3, 0, 0.78)),
                                      tb([(0.95, 1.0, 1.9), (0.7, 2.0, 0.4), (0.4, 2.85, -1.15)], 0.006, "#F8FAFC")))
        reg.add("grazing_goat", M(bx(0.45, 0.25, 0.2, "#F5F5F4", pos=slope_pt(-1.5, 1.2, 0.35)), sp(0.1, "#F5F5F4", slope_pt(-1.75, 1.2, 0.45)),
                                  *[cy(0.025, 0.025, 0.25, "#57534E", pos=slope_pt(-1.5 + dx, 1.2 + dz, 0.12), seg=6) for dx in (-0.15, 0.15) for dz in (-0.07, 0.07)]))
        return (-1.5, 2.2, 5.6), (0.0, 1.4, -2.0), 44.0

    if scene == "rain_night":
        _hillside(reg, t, crack=0.15, rain=1.0, night=True)
        reg.add("lightning_bolt", tb([(-2.4, 5.4, -6.0), (-2.1, 4.6, -5.8), (-2.5, 4.0, -5.6), (-2.0, 3.1, -5.4), (-2.3, 2.4, -5.2)], 0.05, "#FEF9C3", emit=4.5 * (0.4 + 0.6 * (math.sin(t * 13) > 0.2))))
        reg.add("runoff_streams", M([tb([slope_pt(x, s, 0.03) for s in (5.5, 4.2, 3.0, 1.6, 0.3)], 0.03, "#7DD3FC", alpha=0.8, emit=0.9) for x in (-2.0, -0.6, 1.0, 2.4)]))
        return (2.0, 1.4, 4.8), (0.0, 1.3, -1.5), 44.0

    if scene == "soil_cut":
        _section(reg, t=t)
        reg.add("section_cut_frame", M(tb([slope_pt(0.82, 0.0, 0.05), slope_pt(0.82, 5.2, 0.05)], 0.02, "#F8FAFC", emit=2.0),
                                       tb([slope_pt(0.82, 5.2, 0.05), slope_pt(0.82, 5.2, -2.8)], 0.02, "#F8FAFC", emit=2.0)))
        reg.add("layer_depth_markers", M([sp(0.06, c, slope_pt(0.85, 4.8, -d), emit=2.4) for c, d in (("#22C55E", 0.1), ("#F97316", 0.5), ("#A8A29E", 1.1), ("#57534E", 2.0))]))
        return (6.4, 2.2, -1.6), (0.0, 1.1, -3.0), 44.0

    if scene == "grains":
        _grains(reg, spread=1.0, wet_bridges=clamp01((p - 0.5) * 2.5), contacts=1.0 - 0.3 * clamp01((p - 0.5) * 2.0), t=t)
        reg.add("friction_lock_arrows", M(arrow((-2.4, 1.2, 0.3), (-1.75, 1.2, 0.3), "#FACC15", 0.035, 2.4), arrow((2.4, 1.2, 0.3), (1.75, 1.2, 0.3), "#FACC15", 0.035, 2.4)))
        reg.add("magnifier_ring", ring_xy((0.0, 1.2, 0.35), 1.95, 0.04, "#E2E8F0", emit=0.6))
        return (0.0, 1.3, 4.2), (0.0, 1.2, 0.0), 40.0

    if scene == "pores_fill":
        _grains(reg, spread=1.0, wet_bridges=0.4, fill=0.15 + 0.8 * ease(p), contacts=0.6, t=t)
        reg.add("rain_drops_infiltrating", M([sp(0.06, "#38BDF8", (-1.5 + 0.5 * k, 2.6 - ((t * 1.5 + k * 0.3) % 1.0) * 0.6, 0.1), emit=1.5) for k in range(7)]))
        return (0.4, 1.4, 4.0), (0.0, 1.1, 0.0), 40.0

    if scene == "grains_push":
        sprd = 1.0 + 0.22 * ease(p)
        _grains(reg, spread=sprd, fill=0.95, contacts=1.0 - ease(p), t=t)
        reg.add("pore_pressure_arrows", M([arrow((x, y, 0.3), (x + 0.28 * math.cos(a), y + 0.28 * math.sin(a), 0.3), "#38BDF8", 0.03, 2.6)
                                           for x, y in ((-0.75, 0.75), (0.25, 0.75), (-0.25, 1.6), (0.75, 1.6)) for a in (0.0, PI / 2, PI, -PI / 2)]))
        g = PrecisionMechV3.pressure_gauge(0.3, 0.3 + 0.6 * ease(p), danger=p > 0.5)
        reg.add("pore_pressure_gauge", g.transformed(pos=(1.55, 2.75, 0.35), scale=1.2))
        return (0.0, 1.5, 4.4), (0.2, 1.3, 0.0), 40.0

    if scene == "weight_scale":
        reg.add("lab_table_floor", M(ground("#292524"), bx(4.0, 0.08, 1.4, "#78716C", pos=(0, 0.7, 0)), *[bx(0.08, 0.7, 0.08, "#57534E", pos=(sx * 1.8, 0.35, sz * 0.6)) for sx in (-1, 1) for sz in (-1, 1)]))
        tilt = 0.28 * ease(p)
        reg.add("balance_scale_beam", M(cy(0.05, 0.05, 1.0, "#94A3B8", pos=(0, 1.25, 0), seg=10), bx(2.2, 0.06, 0.08, "#CBD5E1", pos=(0, 1.75, 0), rot=(0, 0, -tilt))))
        lx, ly = -1.0 * math.cos(tilt), 1.75 + 1.0 * math.sin(tilt)
        rx, ry = 1.0 * math.cos(tilt), 1.75 - 1.0 * math.sin(tilt)
        reg.add("dry_soil_pan", M(tb([(lx, ly, 0), (lx, ly - 0.4, 0)], 0.008, "#E2E8F0"), cy(0.48, 0.42, 0.07, "#94A3B8", pos=(lx, ly - 0.42, 0), seg=18), cy(0.4, 0.06, 0.3, "#D97706", pos=(lx, ly - 0.28, 0), seg=14)))
        reg.add("wet_soil_pan", M(tb([(rx, ry, 0), (rx, ry - 0.4, 0)], 0.008, "#E2E8F0"), cy(0.48, 0.42, 0.07, "#94A3B8", pos=(rx, ry - 0.42, 0), seg=18), cy(0.42, 0.06, 0.36, "#78350F", pos=(rx, ry - 0.26, 0), seg=14),
                                  *[sp(0.04, "#38BDF8", (rx - 0.15 + 0.1 * k, ry - 0.12 - 0.04 * (k % 2), 0.12), emit=1.6) for k in range(4)]))
        fr = 1.0 - 0.75 * ease(p)
        reg.add("friction_meter_bar", M(bx(0.16, 1.2, 0.1, "#1E293B", pos=(1.6, 1.55, -0.6)), bx(0.12, 1.1 * fr, 0.11, "#22C55E" if fr > 0.5 else "#EF4444", pos=(1.6, 1.0 + 0.55 * fr, -0.28), emit=1.8)))
        return (0.3, 1.7, 3.8), (0.2, 1.35, 0.0), 42.0

    if scene == "slip_plane":
        _section(reg, water=1.0, slip=0.4 + 0.6 * ease(p), t=t)
        return (6.6, 2.6, -2.0), (0.0, 1.0, -3.2), 44.0

    if scene == "slide":
        _section(reg, water=1.0, slip=1.0, slide=1.7 * ease(p), t=t)
        reg.add("debris_mud_flow", M([sp(0.1 + 0.05 * (k % 3), ("#78350F", "#92400E", "#57534E")[k % 3], (-0.6 + 0.12 * (k % 11), 0.1 + 0.05 * (k % 4), FOOT_Z + 0.1 + 0.9 * ease(p) * (k % 7) / 6.0)) for k in range(26)]))
        reg.add("dust_cloud", smoke((0.0, 0.6, FOOT_Z - 0.6), 1.2 * ease(p) + 0.2, 7, "#D6D3D1", 0.55))
        return (6.8, 2.2, -1.2), (0.0, 0.9, -2.4), 46.0

    if scene in ("signs_intro", "evac_route"):
        _hillside(reg, t, crack=0.6, rain=0.4 if scene == "signs_intro" else 0.0, tilt=0.18, family_pos=None)
        if scene == "signs_intro":
            beacons = [slope_pt(-1.0, CRACK_S, 0.1), (1.2, 0.05, FOOT_Z + 0.3), slope_pt(2.1, 1.3, 0.1), (-0.35, 0.05, 1.45)]
            reg.add("four_sign_beacons", M([M(cy(0.12, 0.12, 2.2, c, pos=(b[0], b[1] + 1.1, b[2]), seg=12, alpha=0.35, emit=2.2), ring_xz(b, 0.35, 0.03, c, emit=3.0))
                                            for b, c in zip(beacons, ("#F59E0B", "#38BDF8", "#EF4444", "#A855F7"))]))
            reg.add("muddy_spring_small", M(cy(0.5, 0.5, 0.02, "#78350F", pos=(1.2, 0.02, FOOT_Z + 0.4), seg=20, alpha=0.9)))
            return (0.5, 6.0, 4.0), (0.0, 0.8, -1.2), 44.0
        reg.add("danger_zone_red", make_flat_quad_xz(-1.6, FOOT_Z - 0.2, 1.6, 2.2, 0.04, hex_rgb("#EF4444"), alpha=0.38, emission=0.9, flags=FLAG_DEFAULT, subdiv=4))
        path = [(-0.2, 0.06, 2.6), (-2.0, 0.06, 2.9), (-4.0, 0.06, 2.6), (-5.2, 0.06, 1.6)]
        reg.add("evac_path_arrows", M(tb(path, 0.05, "#22C55E", emit=1.6), *[arrow(path[i], path[i + 1], "#4ADE80", 0.06, 2.4) for i in range(3)]))
        u = ease(p)
        reg.add("family_walking_group", _family((lerp(-0.6, -3.6, u), 0.0, lerp(2.6, 2.7, u)), -PI / 2, walk=p, t=t, s=0.9))
        reg.add("assembly_point_sign", M(cy(0.04, 0.04, 1.6, "#E5E7EB", pos=(-5.4, 0.8, 1.3), seg=8), bx(0.9, 0.5, 0.05, "#16A34A", pos=(-5.4, 1.65, 1.3), emit=0.6),
                                         bx(0.5, 0.1, 0.06, "#F8FAFC", pos=(-5.4, 1.7, 1.33), emit=1.4), cy(1.1, 1.1, 0.02, "#86EFAC", pos=(-5.3, 0.02, 1.4), seg=24, alpha=0.6, emit=0.5)))
        return (-1.6, 7.0, 4.2), (-1.8, 0.4, 0.6), 46.0

    if scene == "sign_crack":
        reg.add("yard_ground", ground("#78716C"))
        reg.add("house_wall_closeup", M(bx(3.2, 2.4, 0.2, "#FDE68A", pos=(0.0, 1.2, -0.3)), bx(3.3, 0.18, 0.24, "#A8A29E", pos=(0.0, 0.09, -0.3)), bx(0.8, 0.8, 0.05, "#7DD3FC", pos=(0.9, 1.4, -0.18), emit=0.3)))
        g = ease(p)
        reg.add("wall_crack_zigzag", tb([(-0.9, 2.3, -0.18), (-0.7, 1.95, -0.18), (-0.85, 1.6, -0.18), (-0.55, 1.2, -0.18), (-0.7, 0.8, -0.18), (-0.45, 0.35 - 0.2 * g, -0.18)], 0.018 + 0.012 * g, "#7C2D12", emit=0.4))
        reg.add("ground_crack_strip", M(tb([(-0.45, 0.02, -0.15), (-0.3, 0.02, 0.3), (-0.55, 0.02, 0.7), (-0.35, 0.02, 1.2)], 0.03 + 0.02 * g, "#1C1917"),
                                        tb([(-0.42, 0.03, -0.15), (-0.27, 0.03, 0.3), (-0.52, 0.03, 0.7)], 0.01, "#F59E0B", emit=1.8)))
        reg.add("crack_marker_tape", M(bx(0.3, 0.04, 0.01, "#FACC15", pos=(-0.7, 1.95, -0.17), rot=(0, 0, 0.3), emit=0.8), bx(0.3, 0.04, 0.01, "#FACC15", pos=(-0.6, 1.2, -0.17), rot=(0, 0, -0.2), emit=0.8)))
        return (0.4, 1.3, 2.6), (-0.5, 1.1, -0.2), 40.0

    if scene == "sign_spring":
        _hillside(reg, t, crack=0.3, rain=0.3, houses=False)
        seep = [slope_pt(x, 0.6, 0.03) for x in (-0.3, 0.1, 0.5)]
        reg.add("muddy_spring_seep", M([tb([(sx, sy, sz), (sx + 0.05, sy * 0.5, sz + 0.25), (sx + 0.08, 0.03, FOOT_Z + 0.5)], 0.04, "#92400E", alpha=0.95, emit=0.3) for sx, sy, sz in seep]))
        reg.add("muddy_puddle", M(cy(0.8, 0.8, 0.02, "#78350F", pos=(0.1, 0.02, FOOT_Z + 0.7), seg=24, alpha=0.92, emit=0.15),
                                  *[ring_xz((0.1, 0.035, FOOT_Z + 0.7), 0.2 + 0.25 * (((t * 1.5) + k * 0.33) % 1.0), 0.01, "#D6D3D1", alpha=0.7, n=24) for k in range(3)]))
        reg.add("toe_rocks", M([sp(0.08 + 0.04 * (k % 3), "#78716C", (-0.9 + 0.25 * k, 0.06, FOOT_Z + 0.2 + 0.1 * math.sin(k)), rough=0.9) for k in range(9)]))
        reg.add("clear_water_glass_compare", M(cy(0.08, 0.07, 0.24, "#E0F2FE", pos=(1.2, 0.12, FOOT_Z + 1.1), alpha=0.5), cy(0.075, 0.065, 0.16, "#92400E", pos=(1.2, 0.09, FOOT_Z + 1.1), alpha=0.8)))
        return (0.6, 0.5, 2.4), (0.1, 0.4, FOOT_Z + 0.2), 44.0

    if scene == "sign_tilt":
        _hillside(reg, t, crack=0.5, rain=0.4, tilt=0.12 + 0.12 * ease(p))
        lean = 0.15 + 0.15 * ease(p)
        base = slope_pt(-0.8, 1.0)
        reg.add("tilted_coconut_tree", M(tb([base, (base[0] + 0.5 * math.sin(lean), base[1] + 1.4, base[2] + 0.4 * lean), (base[0] + 1.2 * math.sin(lean), base[1] + 2.6, base[2] + 0.9 * lean)], 0.07, "#92400E"),
                                         *[bx(0.9, 0.04, 0.2, "#16A34A", pos=(base[0] + 1.2 * math.sin(lean) + 0.35 * math.cos(a), base[1] + 2.6, base[2] + 0.9 * lean + 0.35 * math.sin(a)), rot=(0, -a, -0.4)) for a in (0, 1.6, 3.2, 4.7)]))
        reg.add("sagging_wires", M([tb([slope_pt(2.1, 1.3, 2.7), (0.6, 1.4 - 0.3 * lean, 0.2), (-0.6, 1.5, 0.6)], 0.01, "#111827") for _ in range(1)]))
        reg.add("bent_fence_posts", M([bx(0.05, 0.6, 0.05, "#A16207", pos=(-2.0 + 0.4 * k, 0.3, FOOT_Z + 0.4), rot=(0.25 * lean * (k % 3), 0, 0.3 * lean)) for k in range(9)]))
        return (1.6, 1.0, 4.0), (0.4, 1.4, -1.0), 44.0

    if scene == "sign_door":
        reg.add("house_interior_floor", M(ground("#D6D3D1"), bx(4.0, 2.6, 0.12, "#FEF3C7", pos=(0, 1.3, -1.0))))
        sk = 0.08 * ease(p)
        reg.add("skewed_door_frame", M(bx(0.08, 2.0, 0.14, "#78350F", pos=(-0.5, 1.0, -0.92), rot=(0, 0, sk)), bx(0.08, 2.0, 0.14, "#78350F", pos=(0.5, 1.0, -0.92), rot=(0, 0, sk)),
                                       bx(1.1, 0.08, 0.14, "#78350F", pos=(0.08 * sk * 10, 2.0, -0.92), rot=(0, 0, -sk * 0.5))))
        reg.add("stuck_door", M(bx(0.9, 1.9, 0.05, "#B45309", pos=(0.0, 0.97, -0.88), rot=(0, 0, sk * 0.4)), sp(0.035, "#FACC15", (0.33, 1.0, -0.84))))
        reg.add("door_gap_highlight", tb([(0.46, 0.1, -0.84), (0.46 + 0.16 * sk * 10, 1.95, -0.84)], 0.012, "#EF4444", emit=2.6))
        reg.add("window_jammed", M(bx(0.8, 0.7, 0.06, "#78350F", pos=(1.4, 1.4, -0.92), rot=(0, 0, -sk * 0.6)), bx(0.7, 0.6, 0.02, "#7DD3FC", pos=(1.4, 1.4, -0.88), rot=(0, 0, -sk * 0.6), emit=0.3)))
        reg.add("family_father", person((-0.1, 0.0, 0.25), PI, 1.05, role="civilian_m", jacket="#1D4ED8", point=0.8, t=t))
        return (1.4, 1.5, 2.6), (0.0, 1.1, -0.9), 42.0

    if scene == "evac_start":
        reg.add("house_interior_floor", M(ground("#D6D3D1"), bx(4.0, 2.6, 0.12, "#FEF3C7", pos=(-2.55, 1.3, -1.0)), bx(4.0, 2.6, 0.12, "#FEF3C7", pos=(2.55, 1.3, -1.0)),
                                            bx(1.1, 0.5, 0.12, "#FEF3C7", pos=(0.0, 2.35, -1.0)), bx(8.0, 5.0, 0.1, "#1E293B", pos=(0.0, 2.0, -6.0)), ground("#27272A").transformed(pos=(0.0, -0.01, -9.0))))
        reg.add("open_doorway_view", M(bx(0.1, 2.1, 0.16, "#78350F", pos=(0.55, 1.05, -1.0)), bx(0.1, 2.1, 0.16, "#78350F", pos=(-0.55, 1.05, -1.0)), bx(1.2, 0.1, 0.16, "#78350F", pos=(0, 2.1, -1.0)),
                                       on_slope(3.0, 0.4, 3.0, "#3F6212", 0.0, 3.0, -0.4)))
        _rain(reg, t, 0.8, box=(-1.5, 1.5, -4.0, -1.2), top=3.0)
        reg.add("family_mother_child", M(person((0.0, 0.0, -0.3), PI, 0.98, role="civilian_f", jacket="#DB2777", walk=p, t=t),
                                         person((0.45, 0.0, -0.2), PI, 0.62, role="civilian_m", jacket="#F59E0B", walk=p, t=t + 0.4)))
        reg.add("go_bag_backpack", M(bx(0.32, 0.42, 0.18, "#DC2626", pos=(-0.1, 1.15, -0.1)), bx(0.26, 0.12, 0.05, "#991B1B", pos=(-0.1, 1.0, 0.0))))
        reg.add("flashlight_beam", M(cy(0.03, 0.03, 0.2, "#111827", pos=(0.7, 1.0, 0.2), rot=(PI / 2, 0, 0), seg=10), cy(0.6, 0.6, 0.01, "#FEF9C3", pos=(0.2, 0.015, -0.9), alpha=0.35, emit=1.4, seg=20)))
        reg.add("exit_arrow_green", arrow((0.0, 0.08, 0.8), (0.0, 0.08, -1.4), "#22C55E", 0.07, 2.4))
        return (0.0, 1.5, 2.2), (0.0, 1.1, -1.5), 60.0

    if scene == "bpbd_check":
        _hillside(reg, t, crack=0.7, rain=0.0)
        a, b = slope_pt(-0.6, CRACK_S + 0.6, 0.0), slope_pt(0.6, CRACK_S - 0.6, 0.0)
        reg.add("bpbd_officer_pair", M(person((a[0] - 0.4, a[1], a[2]), 0.6, 1.0, role="engineer", jacket="#F97316", point=0.6, t=t),
                                       person((b[0] + 0.5, b[1], b[2]), PI + 0.5, 1.0, role="engineer", jacket="#F97316", t=t)))
        reg.add("measuring_tape_across_crack", M(tb([slope_pt(-0.2, CRACK_S + 0.45, 0.05), slope_pt(-0.2, CRACK_S - 0.45, 0.05)], 0.012, "#FACC15", emit=1.4),
                                                 bx(0.12, 0.12, 0.06, "#FACC15", pos=slope_pt(-0.2, CRACK_S + 0.5, 0.06))))
        reg.add("crack_stakes_string", M(*[on_slope(0.03, 0.35, 0.03, "#F8FAFC", x, CRACK_S + sgn * 0.35, 0.0) for x in (-1.4, -0.2, 1.0) for sgn in (-1, 1)],
                                         tb([slope_pt(-1.4, CRACK_S + 0.35, 0.3), slope_pt(1.0, CRACK_S + 0.35, 0.3)], 0.006, "#EF4444", emit=1.6)))
        reg.add("bpbd_pickup_truck", V5HeroProps.sedan_car(pos=(4.9, 0.0, 1.9), rot_y=-0.5, scale=1.3, body_hex="#EA580C"))
        reg.add("clipboard_tablet", bx(0.25, 0.32, 0.02, "#F8FAFC", pos=(b[0] + 0.3, b[1] + 1.05, b[2] + 0.2), rot=(-0.6, 0.3, 0), emit=0.6))
        return (1.8, 2.6, 2.0), slope_pt(0.0, CRACK_S, 0.3), 44.0

    if scene == "poll":
        left = M(on_slope(1.1, 0.3, 1.2, "#65A30D", 0.0, 0.6, -0.3).transformed(scale=0.45, pos=(0.0, 0.0, -0.1)), _house((0.0, 0.0, 0.15), s=0.3), _crack_strip(0.05, -0.4, 0.4, s=1.0).transformed(scale=0.45))
        right = M(cy(0.45, 0.45, 0.04, "#65A30D", pos=(0, 0.02, 0), seg=20), _house((0.0, 0.04, 0.0), "#BFDBFE", "#9A3412", s=0.32))
        return poll_stage(reg, p, ("poll_plinth_slope_house", "poll_plinth_flat_house"), left, right)

    if scene == "cta":
        return cta_stage(reg, p, "h06")
    raise KeyError(scene)


def _m(recipe: str, hero: List[str], ptr: Vec, lock_cam: bool = False) -> dict:
    """lock_cam: keep the builder's hand-placed eye/target (interiors where auto-framing would push through walls)."""
    return {"recipe": recipe, "hero": hero, "ptr": ptr, "lock_cam": lock_cam}


_CTA = lambda tag: _m("cta_white_stage", [f"cta_pedestal_{tag}", f"white_subscribe_3d_{tag}", f"cursor_click_hand_{tag}"], (0.0, 0.6, 0.0))  # noqa: E731
_CR = slope_pt(0.0, CRACK_S, 0.05)

SCENE_META: Dict[str, Dict[str, dict]] = {
    "KT-H06": {
        "slope_crack": _m("hook_danger", ["slope_crack_line", "crack_warning_glow", "family_kamu"], slope_pt(0.3, 3.0, 0.1)),
        "crack_close": _m("story_detail", ["crack_widening_close", "crack_ruler_stick", "loose_pebbles"], slope_pt(0.25, CRACK_S, 0.05)),
        "slope_calm": _m("story_wide", ["hillside_trees", "village_house_row", "kids_flying_kite", "grazing_goat"], slope_pt(-1.5, 1.2, 0.4)),
        "rain_night": _m("rising_threat", ["village_house_row", "lightning_bolt", "runoff_streams", "hillside_trees"], slope_pt(-0.6, 3.0, 0.05)),
        "soil_cut": _m("reveal_cutaway", ["topsoil_grass_layer", "clay_soil_layer", "weathered_rock_layer", "layer_depth_markers"], slope_pt(0.85, 4.8, -0.5)),
        "grains": _m("reveal_detail", ["soil_grains_cluster", "grain_contact_points", "magnifier_ring"], (0.25, 1.2, 0.25)),
        "pores_fill": _m("rising_threat", ["soil_grains_cluster", "pore_water_fill", "rain_drops_infiltrating"], (0.0, 1.2, 0.2)),
        "grains_push": _m("reveal_detail", ["soil_grains_cluster", "pore_pressure_arrows", "pore_pressure_gauge"], (0.25, 1.6, 0.3)),
        "weight_scale": _m("reveal_detail", ["balance_scale_beam", "dry_soil_pan", "wet_soil_pan", "friction_meter_bar"], (1.6, 1.5, -0.55)),
        "slip_plane": _m("reveal_cutaway", ["slip_plane_glow", "clay_soil_layer", "pore_water_in_soil", "slide_direction_arrows"], slope_pt(0.85, 2.7, -0.84)),
        "slide": _m("fail_slide", ["topsoil_grass_layer", "clay_soil_layer", "debris_mud_flow", "dust_cloud", "section_house_foot"], slope_pt(0.8, 2.0, 0.0)),
        "signs_intro": _m("story_wide", ["four_sign_beacons", "village_house_row", "slope_crack_line"], slope_pt(-1.0, CRACK_S, 0.3)),
        "sign_crack": _m("fix_step", ["house_wall_closeup", "wall_crack_zigzag", "ground_crack_strip", "crack_marker_tape"], (-0.7, 1.6, -0.17)),
        "sign_spring": _m("fix_step", ["muddy_spring_seep", "muddy_puddle", "toe_rocks", "clear_water_glass_compare"], (0.1, 0.05, FOOT_Z + 0.7)),
        "sign_tilt": _m("fix_step", ["tilted_coconut_tree", "utility_pole_slope", "sagging_wires", "bent_fence_posts"], slope_pt(2.1, 1.3, 1.6)),
        "sign_door": _m("fix_step", ["skewed_door_frame", "stuck_door", "door_gap_highlight", "window_jammed"], (0.46, 1.2, -0.84)),
        "evac_start": _m("fix_step", ["open_doorway_view", "family_mother_child", "go_bag_backpack", "exit_arrow_green"], (0.0, 1.4, -1.0)),
        "evac_route": _m("fix_step", ["evac_path_arrows", "family_walking_group", "danger_zone_red", "assembly_point_sign"], (-5.4, 1.7, 1.3)),
        "bpbd_check": _m("boundary_check", ["bpbd_officer_pair", "measuring_tape_across_crack", "crack_stakes_string", "slope_crack_line"], slope_pt(-0.2, CRACK_S, 0.1)),
        "poll": _m("ab_poll_stage", ["poll_plinth_slope_house", "poll_plinth_flat_house"], (0.0, 0.8, 0.0)),
        "cta": _CTA("h06"),
    },
}


_BUILDERS: Dict[str, Callable] = {"KT-H06": _build_h06}


def build_v9_scene(ep_id: str, scene: str, p: float):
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


# =============================================================================
# KT-H07 — HP DICAS DI BAWAH BANTAL (person scale: 1.4 m tall)
# =============================================================================
PILLOW = (0.0, 0.58, -0.78)
PHONE_P = (0.31, 0.515, -0.74)
LAB_BG = "#0B1120"


def _phone_flat(pos: Vec, s: float = 1.3, yaw: float = 0.0, screen_on: float = 1.0, hot: float = 0.0) -> Mesh:
    body = "#0F172A" if hot < 0.5 else "#7F1D1D"
    return M(bx(0.09 * s, 0.015 * s, 0.17 * s, body, pos=pos, rot=(0, yaw, 0), bevel=0.008),
             bx(0.075 * s, 0.006 * s, 0.14 * s, "#38BDF8" if hot < 0.5 else "#F97316", pos=(pos[0], pos[1] + 0.009 * s, pos[2]), rot=(0, yaw, 0), bevel=0.003, emit=2.0 * screen_on + 0.2))


def _cable(a: Vec, b: Vec, sag: float = 0.0, hx="#F8FAFC", r=0.008) -> Mesh:
    mid = ((a[0] + b[0]) * 0.5, min(a[1], b[1]) - sag, (a[2] + b[2]) * 0.5)
    return tb([a, ((a[0] + mid[0]) * 0.5, (a[1] + mid[1]) * 0.5 - sag * 0.4, (a[2] + mid[2]) * 0.5), mid,
               ((b[0] + mid[0]) * 0.5, (b[1] + mid[1]) * 0.5 - sag * 0.4, (b[2] + mid[2]) * 0.5), b], r, hx, sides=6)


def _heat_halo(c: Vec, heat: float, t: float, r0: float = 0.12) -> Mesh:
    return M([sp(r0 * (1.0 + 0.8 * k) * (0.6 + 0.6 * heat) * (1.0 + 0.05 * math.sin(t * 6 + k)), ("#FDE047", "#F97316", "#EF4444")[k], c,
                 alpha=0.30 - 0.07 * k, emit=1.6 * heat + 0.3, sub=2) for k in range(3)])


def _heat_waves(c: Vec, h: float, t: float, n: int = 4, spread: float = 0.25, hx="#F97316") -> Mesh:
    out = []
    for k in range(n):
        x0 = c[0] + spread * (k - (n - 1) / 2) / max(1, n - 1) * 2
        out.append(tb([(x0 + 0.04 * math.sin(t * 5 + j * 1.3 + k), c[1] + h * j / 8.0, c[2]) for j in range(9)], 0.01, hx, emit=2.2, alpha=0.85, sides=5))
    return M(out)


def _bedroom(reg: SceneObjectRegistry, t: float = 0.0, heat: float = 0.0, phone_under: bool = True, night: bool = True, smoke_amt: float = 0.0,
             sleeper: bool = True, table_phone: bool = False) -> None:
    reg.add("bedroom_floor_walls", M(ground("#57381F" if night else "#A16207"), bx(5.0, 2.8, 0.1, "#334155" if night else "#E2E8F0", pos=(0.0, 1.4, -1.35)),
                                     bx(0.1, 2.8, 4.0, "#1E293B" if night else "#CBD5E1", pos=(-2.3, 1.4, 0.6)), bx(5.0, 0.1, 0.12, "#78350F", pos=(0.0, 0.05, -1.28))))
    reg.add("bed_frame_mattress", M(bx(1.32, 0.26, 1.9, "#7C2D12", pos=(0.0, 0.2, 0.0)), bx(1.4, 0.95, 0.08, "#7C2D12", pos=(0.0, 0.48, -0.98), bevel=0.04),
                                    bx(1.22, 0.18, 1.78, "#E2E8F0", pos=(0.0, 0.42, 0.0), bevel=0.05)))
    reg.add("pillow_soft", bx(0.72, 0.16, 0.42, "#F8FAFC", pos=PILLOW, bevel=0.07))
    reg.add("blanket_cover", bx(1.28, 0.34, 1.32, "#4F46E5", pos=(0.0, 0.66, 0.24), bevel=0.12))
    if sleeper:
        reg.add("sleeping_kamu", person((0.0, 0.0, 0.0), 0.0, 1.0, role="civilian_m", jacket="#0EA5E9").transformed(rot=(-PI / 2, 0, 0), pos=(-0.02, 0.8, 0.57)))
    reg.add("nightstand_lamp", M(bx(0.44, 0.5, 0.4, "#92400E", pos=(1.0, 0.25, -0.88)), bx(0.36, 0.02, 0.02, "#FCD34D", pos=(1.0, 0.36, -0.67)),
                                 cy(0.05, 0.05, 0.28, "#A8A29E", pos=(1.1, 0.64, -0.95), seg=10), cy(0.15, 0.09, 0.16, "#FDE68A", pos=(1.1, 0.84, -0.95), seg=14, emit=1.2 if night else 0.3)))
    reg.add("alarm_clock_0200", M(bx(0.17, 0.1, 0.07, "#111827", pos=(0.9, 0.55, -0.82), bevel=0.02), bx(0.14, 0.06, 0.01, "#EF4444", pos=(0.9, 0.555, -0.785), emit=2.6),
                                  *[bx(0.012, 0.035, 0.004, "#FEE2E2", pos=(0.85 + 0.03 * k, 0.555, -0.778), emit=3.0) for k in range(4)]))
    reg.add("window_moon", M(bx(0.9, 0.8, 0.06, "#78350F", pos=(-1.2, 1.65, -1.29)), bx(0.8, 0.7, 0.02, "#0F172A" if night else "#7DD3FC", pos=(-1.2, 1.65, -1.26), emit=0.3),
                             sp(0.09, "#FEF9C3", (-1.0, 1.8, -1.24), emit=3.0 if night else 0.4), bx(0.03, 0.7, 0.03, "#78350F", pos=(-1.2, 1.65, -1.25))))
    reg.add("wardrobe_rug", M(bx(0.6, 1.9, 0.9, "#A16207", pos=(-1.95, 0.95, -0.55)), sp(0.03, "#FACC15", (-1.64, 1.0, -0.4)),
                              cy(0.75, 0.75, 0.015, "#BE185D", pos=(-1.2, 0.01, 0.9), seg=28)))
    sock = (0.72, 0.32, -1.29)
    reg.add("wall_socket_charger", M(bx(0.14, 0.14, 0.03, "#F8FAFC", pos=sock), bx(0.07, 0.09, 0.06, "#E5E7EB", pos=(sock[0], sock[1], sock[2] + 0.04))))
    if phone_under:
        reg.add("charging_cable", M(_cable((sock[0], sock[1] - 0.04, sock[2] + 0.07), (0.62, 0.36, -0.95), sag=0.25), _cable((0.62, 0.36, -0.95), (PHONE_P[0] + 0.02, PHONE_P[1], PHONE_P[2] - 0.1), sag=-0.08)))
        reg.add("phone_under_pillow", _phone_flat(PHONE_P, hot=heat))
        if heat > 0.02:
            reg.add("heat_halo_pillow", _heat_halo((PHONE_P[0] - 0.1, PHONE_P[1] + 0.05, PHONE_P[2]), heat, t, 0.16))
    if table_phone:
        reg.add("phone_on_nightstand", M(_phone_flat((1.0, 0.515, -0.95), yaw=0.3), _cable((sock[0], sock[1] - 0.04, sock[2] + 0.07), (0.98, 0.51, -1.05), sag=0.05)))
    if smoke_amt > 0.02:
        reg.add("smoke_from_pillow", smoke((PHONE_P[0], 0.75, PHONE_P[2]), 0.6 + 1.2 * smoke_amt, 8, "#475569", 0.7))
        reg.add("smoke_detector_ceiling", M(cy(0.12, 0.12, 0.05, "#F8FAFC", pos=(0.4, 2.5, -0.5), seg=18), sp(0.025, "#EF4444", (0.4, 2.47, -0.5), emit=3.0 * (math.sin(t * 9) > 0))))


def _cell_stack(reg: SceneObjectRegistry, t: float, sep_w: float = 1.0, glow: float = 0.0, liquid: float = 0.0, spark: float = 0.0, n: int = 3) -> None:
    """Enlarged Li-ion layer stack (lab diorama): anode | separator | cathode repeated, 2.0 m wide."""
    reg.add("lab_stage_floor", M(ground(LAB_BG), cy(1.9, 2.0, 0.08, "#1E293B", pos=(0, 0.04, 0), seg=40), ring_xz((0, 0.09, 0), 1.95, 0.02, "#38BDF8", emit=1.6)))
    an, ca, se, cu, al = [], [], [], [], []
    for k in range(n):
        z = -0.6 + 0.6 * k
        an.append(bx(2.0, 1.2, 0.08, "#1F2937", pos=(0, 0.75, z - 0.1), rough=0.9))
        cu.append(bx(2.04, 1.24, 0.02, "#B45309", pos=(0, 0.75, z - 0.16), emit=0.2))
        ca.append(bx(2.0, 1.2, 0.08, "#475569", pos=(0, 0.75, z + 0.1), rough=0.7))
        al.append(bx(2.04, 1.24, 0.02, "#CBD5E1", pos=(0, 0.75, z + 0.16)))
        se.append(bx(2.06 * sep_w, 1.26 * (0.6 + 0.4 * sep_w), 0.025, "#F8FAFC", pos=(0, 0.75, z), alpha=0.9, emit=0.3 + 1.8 * glow))
    reg.add("anode_graphite_sheets", M(an))
    reg.add("cathode_oxide_sheets", M(ca))
    reg.add("separator_films", M(se))
    reg.add("copper_aluminum_foils", M(cu + al))
    reg.add("lithium_ions_flow", M([sp(0.035, "#A3E635", (-0.9 + ((t * 0.4 + k * 0.137) % 1.8), 0.3 + 0.9 * ((k * 0.31) % 1.0), -0.6 + 0.6 * (k % n)), emit=2.2) for k in range(18)]))
    if liquid > 0.02:
        reg.add("electrolyte_liquid", bx(2.3, 1.45 * liquid, 1.9, "#FDE047", pos=(0, 0.1 + 0.725 * liquid, 0), alpha=0.28, emit=0.5, bevel=0.03))
    if glow > 0.02:
        reg.add("heat_glow_layers", M([bx(2.1, 0.04, 1.6, "#EF4444", pos=(0, 0.13 + 0.004 * k, 0), emit=2.0 * glow, alpha=0.5) for k in range(1)],
                                      _heat_waves((0.0, 1.45, 0.0), 0.6, t, 6, 0.9, "#F97316")))
    if spark > 0.02:
        c = (1.16, 0.75, -0.6)
        reg.add("short_circuit_spark", M([tb([c, (c[0] + 0.25 * spark * (1 + math.cos(a)), c[1] + 0.55 * spark * math.sin(a), c[2] + 0.4 * spark * math.cos(a * 1.7))], 0.022, "#FEF08A", emit=4.5)
                                          for a in [k * 0.785 + t * 2 for k in range(8)]], sp(0.12 * spark + 0.04, "#FFFFFF", c, emit=5.0), _heat_halo(c, spark, t, 0.12)))


def _build_h07(scene: str, p: float, reg: SceneObjectRegistry) -> Cam:
    t = p * 2.0
    if scene == "pillow_phone":
        _bedroom(reg, t, heat=0.75 + 0.25 * ease(p))
        reg.add("heat_waves_pillow", _heat_waves((PHONE_P[0] - 0.05, 0.68, PHONE_P[2]), 0.45, t, 4, 0.18))
        reg.add("battery_warning_icon", M(bx(0.16, 0.08, 0.01, "#EF4444", pos=(PHONE_P[0] + 0.05, 1.12, PHONE_P[2]), emit=2.6), bx(0.02, 0.04, 0.01, "#EF4444", pos=(PHONE_P[0] + 0.14, 1.12, PHONE_P[2]), emit=2.6),
                                          bx(0.09, 0.05, 0.012, "#FDE047", pos=(PHONE_P[0] + 0.025, 1.12, PHONE_P[2] + 0.002), emit=3.0)))
        return (0.9, 1.0, 0.4), (0.15, 0.6, -0.75), 40.0

    if scene == "pillow_heat":
        _bedroom(reg, t, heat=0.3 + 0.5 * ease(p))
        reg.add("heat_map_rings", M([ring_xz((PHONE_P[0] - 0.1, 0.68, PHONE_P[2]), 0.12 + 0.12 * k + 0.1 * ease(p), 0.012, ("#FDE047", "#F97316", "#EF4444")[k % 3], emit=2.2, alpha=0.8) for k in range(4)]))
        return (0.2, 3.0, 0.4), (0.1, 0.5, -0.5), 44.0

    if scene in ("phone_desk", "heat_escape"):
        reg.add("study_desk_room", M(ground("#57381F"), bx(1.6, 0.05, 0.8, "#A16207", pos=(0, 0.72, 0)), *[bx(0.05, 0.72, 0.05, "#78350F", pos=(sx * 0.74, 0.36, sz * 0.34)) for sx in (-1, 1) for sz in (-1, 1)],
                                     bx(3.5, 2.6, 0.1, "#334155", pos=(0, 1.3, -0.6))))
        reg.add("desk_lamp_books", M(cy(0.08, 0.08, 0.02, "#111827", pos=(-0.6, 0.755, -0.2), seg=12), tb([(-0.6, 0.76, -0.2), (-0.55, 1.05, -0.25), (-0.4, 1.12, -0.12)], 0.012, "#111827"),
                                     cy(0.07, 0.03, 0.08, "#FDE68A", pos=(-0.38, 1.08, -0.1), seg=12, emit=1.2), *[bx(0.24, 0.04, 0.17, c, pos=(0.55, 0.77 + 0.04 * k, -0.2)) for k, c in enumerate(("#DC2626", "#2563EB", "#16A34A"))]))
        ph = (0.0, 0.76, 0.05)
        reg.add("phone_charging_desk", M(_phone_flat(ph, s=2.0), bx(0.06, 0.02, 0.1, "#22C55E", pos=(0, 0.79, 0.05), emit=2.5)))
        reg.add("charger_brick_cable", M(bx(0.1, 0.1, 0.06, "#F8FAFC", pos=(0.45, 0.8, 0.15)), _cable((0.45, 0.76, 0.12), (0.0, 0.765, -0.13), sag=-0.0)))
        if scene == "phone_desk":
            reg.add("current_flow_dots", M([sp(0.018, "#FACC15", (lerp(0.45, 0.0, ((t * 0.8 + k * 0.125) % 1.0)), 0.77, lerp(0.12, -0.13, ((t * 0.8 + k * 0.125) % 1.0))), emit=3.0) for k in range(8)]))
            reg.add("battery_heat_icon", M(_heat_halo((0.0, 0.8, 0.05), 0.4, t, 0.08), _heat_waves((0.0, 0.82, 0.05), 0.3, t, 3, 0.07)))
            return (0.6, 1.25, 0.9), (0.0, 0.78, 0.0), 40.0
        reg.add("heat_rising_arrows", M([arrow((x, 0.82, 0.05), (x + 0.05 * math.sin(t + x * 9), 1.25 + 0.3 * ease(p), 0.05), "#F97316", 0.016, 2.4) for x in (-0.12, 0.0, 0.12)]))
        reg.add("air_flow_swirls", M([tb([(0.35 * math.cos(a + t), 1.2 + 0.35 * j / 12 + 0.1 * k, 0.05 + 0.35 * math.sin(a + t)) for j, a in enumerate([q * 0.5 for q in range(13)])], 0.008, "#7DD3FC", emit=1.6, alpha=0.8) for k in range(2)]))
        return (0.4, 1.4, 1.1), (0.0, 1.0, 0.0), 42.0

    if scene == "pillow_trap":
        reg.add("lab_stage_floor", M(ground(LAB_BG), bx(3, 2.4, 0.1, "#0F172A", pos=(0, 1.2, -0.8))))
        reg.add("pillow_cutaway_foam", M(bx(1.8, 0.6, 0.6, "#F1F5F9", pos=(0, 0.6, 0), alpha=0.45, bevel=0.15),
                                         *[sp(0.07 + 0.02 * (k % 3), "#E2E8F0", (-0.8 + 0.16 * (k % 11), 0.36 + 0.11 * (k // 11), 0.27), sub=1) for k in range(44)]))
        reg.add("mattress_slice", bx(2.2, 0.3, 0.7, "#CBD5E1", pos=(0, 0.15, 0), bevel=0.04))
        reg.add("phone_in_pillow_cavity", M(_phone_flat((0.0, 0.33, 0.0), s=5.0, hot=ease(p)), _heat_halo((0.0, 0.38, 0.0), 0.5 + 0.5 * ease(p), t, 0.25)))
        reg.add("trapped_heat_arrows", M([M(arrow((x, 0.42, 0.25), (x + 0.1, 0.78, 0.25), "#F97316", 0.022, 2.6), arrow((x + 0.1, 0.8, 0.25), (x + 0.2, 0.48, 0.25), "#EF4444", 0.022, 2.6)) for x in (-0.55, -0.15, 0.25)],
                                         *[stop_ring((x + 0.1, 0.86, 0.3), 0.06) for x in (-0.55, -0.15, 0.25)]))
        return (0.0, 0.8, 2.4), (0.0, 0.55, 0.0), 40.0

    if scene == "thermo_rise":
        _bedroom(reg, t, heat=0.6 + 0.4 * ease(p), sleeper=True)
        reg.add("thermometer_tower_big", KitV6.thermometer_tower((0.0, 0.0, 0.0), 0.3 + 0.7 * ease(p), hot=True).transformed(scale=0.9, pos=(0.62, 0.66, -0.7)))
        reg.add("temp_scale_marks", M([bx(0.1, 0.012, 0.012, ("#22C55E", "#FACC15", "#F97316", "#EF4444")[k], pos=(0.5, 0.95 + 0.25 * k, -0.64), emit=2.4) for k in range(4)]))
        return (0.9, 0.7, 0.3), (0.45, 1.0, -0.7), 44.0

    if scene == "battery_cut":
        reg.add("lab_stage_floor", M(ground(LAB_BG), cy(1.4, 1.5, 0.08, "#1E293B", pos=(0, 0.04, 0), seg=36), ring_xz((0, 0.09, 0), 1.45, 0.02, "#38BDF8", emit=1.6)))
        u = ease(p)
        reg.add("phone_exploded_back", M(bx(0.9, 0.08, 1.7, "#0F172A", pos=(0, 0.2, 0), bevel=0.06), bx(0.8, 0.02, 1.5, "#38BDF8", pos=(0, 0.15, 0), emit=0.6),
                                         bx(0.9, 0.04, 1.7, "#334155", pos=(0, 0.35 + 0.8 * u, -0.1 * u), rot=(-0.25 * u, 0, 0), bevel=0.05)))
        reg.add("battery_pouch_cut", M(bx(0.7, 0.1, 1.1, "#94A3B8", pos=(0, 0.3 + 0.35 * u, 0.1)), bx(0.7, 0.1, 0.55, "#CBD5E1", pos=(0.0, 0.42 + 0.45 * u, 0.1 - 0.3 * u), rot=(0.4 * u, 0, 0))))
        reg.add("jelly_roll_layers", M([bx(0.66, 0.012, 1.06, ("#1F2937", "#F8FAFC", "#475569", "#F8FAFC")[k % 4], pos=(0, 0.26 + 0.35 * u + 0.016 * k, 0.1), emit=0.2) for k in range(6)]))
        reg.add("logic_board_camera", M(bx(0.6, 0.03, 0.3, "#166534", pos=(0, 0.27 + 0.2 * u, -0.6)), *[bx(0.08, 0.03, 0.08, "#111827", pos=(-0.2 + 0.13 * k, 0.3 + 0.2 * u, -0.6)) for k in range(4)],
                                        cy(0.07, 0.07, 0.05, "#111827", pos=(0.25, 0.3 + 0.2 * u, -0.72), seg=14)))
        return (1.4, 1.6, 1.6), (0.0, 0.5, 0.0), 40.0

    if scene == "layers":
        _cell_stack(reg, t)
        return (2.2, 1.3, 2.0), (0.0, 0.75, 0.0), 42.0

    if scene == "separator":
        reg.add("lab_stage_floor", M(ground(LAB_BG), bx(3, 2.4, 0.1, "#0F172A", pos=(0, 1.2, -0.9))))
        reg.add("separator_film_macro", M(bx(1.6, 1.1, 0.02, "#F8FAFC", pos=(0, 0.8, 0), alpha=0.85, emit=0.4),
                                          *[cy(0.018, 0.018, 0.025, "#64748B", pos=(-0.65 + 0.13 * (k % 11), 0.35 + 0.13 * (k // 11), 0.0), rot=(PI / 2, 0, 0), seg=6) for k in range(77)]))
        reg.add("human_hair_strand", tb([(-1.0, 1.3, 0.15), (0.0, 1.28, 0.18), (1.0, 1.25, 0.2)], 0.09, "#3F2A14", sides=12))
        reg.add("thickness_compare_bars", M(bx(0.04, 0.18, 0.04, "#F59E0B", pos=(0.72, 1.4, 0.25), emit=2.2), bx(0.04, 0.02, 0.04, "#38BDF8", pos=(0.72, 1.0, 0.1), emit=2.6)))
        return (0.4, 1.0, 2.2), (0.0, 0.95, 0.05), 38.0

    if scene == "electrolyte":
        _cell_stack(reg, t, liquid=0.5 + 0.5 * ease(p))
        reg.add("flammable_warning_icon", M(tb([(-0.25, 1.9, 0.0), (0.25, 1.9, 0.0), (0.0, 2.33, 0.0), (-0.25, 1.9, 0.0)], 0.03, "#F97316", emit=2.6), flame((0.0, 1.95, 0.02), 0.45, t, 5)))
        reg.add("bubbles_rising", M([sp(0.03, "#FEF9C3", (-1.0 + 0.2 * k, 0.2 + ((t * 0.6 + k * 0.17) % 1.0) * 1.2, 0.8), alpha=0.7, emit=0.8) for k in range(11)]))
        return (2.3, 1.6, 2.2), (0.0, 1.0, 0.0), 44.0

    if scene == "separator_shrink":
        u = ease(p)
        _cell_stack(reg, t, sep_w=1.0 - 0.25 * u, glow=0.4 + 0.6 * u)
        reg.add("exposed_edges_gap", M([bx(0.04, 1.2, 0.2, "#EF4444", pos=(sx * (1.0 - 0.12 * u), 0.75, -0.6 + 0.6 * k), emit=2.0 * u, alpha=0.8) for sx in (-1, 1) for k in range(3)]))
        return (1.9, 1.1, 1.3), (0.8, 0.75, -0.3), 40.0

    if scene == "short_spark":
        _cell_stack(reg, t, sep_w=0.72, glow=1.0, spark=0.4 + 0.6 * ease(p))
        reg.add("touching_electrodes", M(bx(0.26, 1.2, 0.06, "#1F2937", pos=(1.1, 0.75, -0.66), rot=(0, -0.45, 0)), bx(0.26, 1.2, 0.06, "#64748B", pos=(1.1, 0.75, -0.54), rot=(0, 0.45, 0))))
        return (2.4, 1.0, 0.6), (1.1, 0.75, -0.6), 38.0

    if scene == "runaway_chain":
        reg.add("lab_stage_floor", M(ground(LAB_BG), bx(5.0, 0.06, 0.9, "#1E293B", pos=(0, 0.03, 0))))
        u = ease(p)
        cells = []
        hot_n = 1 + int(5 * u)
        for k in range(6):
            x = -1.75 + 0.7 * k
            hot = k < hot_n
            cells.append(M(bx(0.5, 0.9, 0.18, "#7F1D1D" if hot else "#334155", pos=(x, 0.5, 0), bevel=0.04, emit=1.4 if hot else 0.0),
                           bx(0.12, 0.06, 0.1, "#94A3B8", pos=(x, 0.98, 0))))
        reg.add("runaway_cell_chain", M(cells))
        reg.add("chain_heat_arrows", M([arrow((-1.5 + 0.7 * k, 0.9, 0.15), (-1.2 + 0.7 * k, 0.9, 0.15), "#F97316", 0.03, 2.8) for k in range(hot_n if hot_n < 6 else 5)]))
        reg.add("chain_flames", M([flame((-1.75 + 0.7 * k, 1.02, 0.0), 0.5, t + k, 5) for k in range(max(0, hot_n - 1))]) if hot_n > 1 else bx(0.01, 0.01, 0.01, "#111827", pos=(0, -1, 0)))
        reg.add("temp_number_bars", M([bx(0.08, 0.2 + 0.3 * k, 0.04, "#EF4444" if k < hot_n else "#475569", pos=(-1.75 + 0.7 * k, 1.55 + 0.15 * k, -0.3), emit=1.8 if k < hot_n else 0.0) for k in range(6)]))
        return (0.6, 1.4, 3.4), (0.0, 0.8, 0.0), 44.0

    if scene in ("swell", "vent_fire"):
        reg.add("lab_stage_floor", M(ground(LAB_BG), bx(3, 2.4, 0.1, "#0F172A", pos=(0, 1.2, -1.0))))
        reg.add("pillow_soft", bx(1.6, 0.35, 0.9, "#F8FAFC", pos=(0, 0.17, -0.2), bevel=0.15))
        sw = 1.0 if scene == "vent_fire" else ease(p)
        reg.add("phone_bulging_case", M(bx(0.6, 0.06, 1.1, "#7F1D1D", pos=(0, 0.4, 0.35), bevel=0.04), bx(0.52, 0.02, 0.96, "#F97316", pos=(0, 0.37, 0.35), emit=0.8),
                                        bx(0.6, 0.05, 1.1, "#334155", pos=(0, 0.48 + 0.18 * sw, 0.35), rot=(0.12 * sw, 0, 0), bevel=0.04)))
        reg.add("swollen_battery_pouch", M(sp(0.36, "#94A3B8", (0.0, 0.0, 0.0), sub=2).transformed(scale=(0.75, 0.15 + 0.4 * sw, 1.4), pos=(0.0, 0.47 + 0.06 * sw, 0.35))))
        if scene == "swell":
            reg.add("pressure_arrows_out", M([arrow((0, 0.5 + 0.1 * sw, 0.35), (0.5 * math.cos(a), 0.5 + 0.35 * math.sin(a) * 0.5 + 0.15, 0.35 + 0.6 * math.sin(a) * 0.4), "#FACC15", 0.02, 2.4) for a in (0.3, 1.2, 1.9, 2.8)]))
            reg.add("heat_halo_phone", _heat_waves((0.0, 0.75, 0.35), 0.5, t, 5, 0.3))
            return (0.9, 0.4, 1.8), (0.0, 0.5, 0.3), 42.0
        reg.add("vent_gas_jet", M([cy(0.04, 0.22 + 0.1 * k, 0.9, "#CBD5E1", pos=(0.55 + 0.3 * k, 0.55 + 0.05 * k, 0.4), rot=(0, 0, -PI / 2 + 0.25), seg=12, alpha=0.45 - 0.1 * k, emit=0.4) for k in range(2)]))
        reg.add("phone_fire_flames", M(flame((0.0, 0.62, 0.35), 1.9 + 0.5 * ease(p), t, 11), flame((0.3, 0.55, 0.6), 1.1, t + 1, 7), flame((-0.25, 0.55, 0.15), 0.9, t + 2, 6)))
        reg.add("flying_sparks", M([sp(0.022, "#FDE047", (0.2 * math.cos(k * 2.3) * (1 + ((t + k * 0.2) % 1.0) * 3), 0.7 + ((t * 1.3 + k * 0.17) % 1.0) * 1.2, 0.35 + 0.2 * math.sin(k * 2.3) * (1 + ((t + k * 0.2) % 1.0) * 3)), emit=4.0) for k in range(16)]))
        return (1.4, 0.7, 2.0), (0.2, 0.8, 0.3), 46.0

    if scene == "bed_smoke":
        _bedroom(reg, t, heat=1.0, smoke_amt=0.4 + 0.6 * ease(p))
        reg.add("pillow_flames_small", flame((PHONE_P[0] - 0.05, 0.62, PHONE_P[2]), 0.45 + 0.25 * ease(p), t, 6))
        return (0.6, 2.4, 0.6), (0.0, 0.8, -0.7), 44.0

    if scene in ("fix_table", "fix_clear"):
        _bedroom(reg, t, heat=0.0, phone_under=False, table_phone=True, night=scene == "fix_table")
        reg.add("hard_surface_glow", M(bx(0.46, 0.012, 0.42, "#22C55E", pos=(1.0, 0.505, -0.88), emit=1.2, alpha=0.6)))
        reg.add("check_mark_green", check_mark((1.0, 0.95, -0.85), 0.16))
        reg.add("cool_air_arrows", M([arrow((1.0 + dx, 0.56, -0.95), (1.0 + dx * 2.5, 0.75, -0.95), "#38BDF8", 0.012, 2.0) for dx in (-0.12, 0.12)]))
        if scene == "fix_clear":
            reg.add("no_phone_zone_bed", M(stop_ring((0.0, 0.0, 0.0), 0.32).transformed(rot=(-PI / 2, 0, 0), pos=(0.0, 0.69, -0.78)),
                                           ring_xz((0.0, 0.85, 0.2), 0.75, 0.02, "#EF4444", emit=1.8, alpha=0.8)))
            reg.add("clear_zone_ring", ring_xz((1.0, 0.52, -0.88), 0.32, 0.018, "#22C55E", emit=2.6))
            return (0.3, 3.2, 0.5), (0.3, 0.5, -0.4), 44.0
        return (1.8, 1.2, 0.6), (0.95, 0.6, -0.85), 42.0

    if scene in ("fix_charger", "risk_factors"):
        reg.add("lab_stage_floor", M(ground(LAB_BG), bx(3.2, 0.06, 1.4, "#1E293B", pos=(0, 0.03, 0)), bx(3.2, 2.4, 0.1, "#0F172A", pos=(0, 1.2, -0.75))))
        if scene == "fix_charger":
            reg.add("certified_charger_brick", M(bx(0.5, 0.5, 0.36, "#F8FAFC", pos=(-0.45, 0.31, 0), bevel=0.05), *[cy(0.025, 0.025, 0.25, "#CBD5E1", pos=(-0.45 + dx, 0.31, -0.3), rot=(PI / 2, 0, 0), seg=8) for dx in (-0.09, 0.09)]))
            reg.add("sni_label_badge", M(bx(0.26, 0.14, 0.01, "#1D4ED8", pos=(-0.45, 0.4, 0.185), emit=0.8), check_mark((-0.45, 0.2, 0.2), 0.1)))
            reg.add("quality_cable", tb([(-0.45, 0.2, 0.18), (-0.2, 0.1, 0.4), (0.3, 0.1, 0.35), (0.6, 0.15, 0.1)], 0.03, "#E5E7EB"))
            reg.add("usb_c_plug", M(bx(0.1, 0.06, 0.18, "#E5E7EB", pos=(0.66, 0.16, 0.0), bevel=0.02), bx(0.06, 0.025, 0.08, "#94A3B8", pos=(0.66, 0.16, -0.12))))
            return (0.3, 0.8, 1.6), (0.05, 0.3, 0.05), 36.0
        reg.add("knockoff_charger", M(bx(0.42, 0.42, 0.3, "#E7E5E4", pos=(-0.9, 0.27, 0), bevel=0.02), bx(0.2, 0.06, 0.01, "#A8A29E", pos=(-0.9, 0.35, 0.155))))
        reg.add("frayed_cable", M(tb([(-0.9, 0.12, 0.15), (-0.5, 0.08, 0.35), (-0.25, 0.08, 0.3)], 0.025, "#E5E7EB"),
                                  *[tb([(-0.25, 0.08, 0.3), (-0.12 + 0.03 * k, 0.1 + 0.04 * math.sin(k * 2), 0.32 + 0.03 * k)], 0.006, ("#DC2626", "#16A34A", "#B45309")[k % 3], sides=4) for k in range(5)],
                                  sp(0.04, "#FDE047", (-0.1, 0.12, 0.36), emit=3.0 * (math.sin(t * 11) > 0.3))))
        reg.add("swollen_battery_sample", M(sp(0.3, "#94A3B8", (0, 0, 0), sub=2).transformed(scale=(1.0, 0.45, 1.4), pos=(0.5, 0.2, 0.0)), bx(0.5, 0.02, 0.7, "#64748B", pos=(0.5, 0.07, 0.0))))
        reg.add("warning_triangle", M(tb([(0.95, 0.75, -0.1), (1.35, 0.75, -0.1), (1.15, 1.1, -0.1), (0.95, 0.75, -0.1)], 0.025, "#FACC15", emit=2.6), bx(0.03, 0.14, 0.02, "#FACC15", pos=(1.15, 0.9, -0.1), emit=2.6)))
        return (0.2, 1.0, 2.4), (0.15, 0.4, 0.0), 42.0

    if scene == "protect_chip":
        reg.add("lab_stage_floor", M(ground(LAB_BG), cy(1.4, 1.5, 0.08, "#1E293B", pos=(0, 0.04, 0), seg=36)))
        reg.add("battery_pack_open", M(bx(1.2, 0.12, 1.8, "#94A3B8", pos=(0, 0.16, 0.1), bevel=0.04), bx(1.2, 0.02, 0.25, "#166534", pos=(0, 0.24, -0.9))))
        reg.add("bms_protection_chip", M(bx(0.26, 0.06, 0.18, "#111827", pos=(0, 0.28, -0.9)), *[bx(0.02, 0.02, 0.05, "#CBD5E1", pos=(-0.11 + 0.044 * k, 0.26, -1.0)) for k in range(6)]))
        reg.add("shield_icon", M(tb([(-0.3, 1.25, -0.9), (0.3, 1.25, -0.9), (0.28, 0.9, -0.9), (0.0, 0.62, -0.9), (-0.28, 0.9, -0.9), (-0.3, 1.25, -0.9)], 0.03, "#22C55E", emit=2.6),
                                 check_mark((0.0, 0.98, -0.88), 0.14)))
        reg.add("temp_sensor_probe", M(tb([(0.4, 0.27, -0.9), (0.45, 0.25, -0.4), (0.3, 0.24, 0.1)], 0.012, "#F59E0B", emit=1.4), sp(0.04, "#38BDF8", (0.3, 0.25, 0.1), emit=2.4)))
        reg.add("charging_paused_screen", M(bx(0.7, 0.04, 1.3, "#0F172A", pos=(-1.25, 0.12, 0.2), rot=(0, 0.3, 0)), bx(0.3, 0.012, 0.1, "#FACC15", pos=(-1.25, 0.15, 0.2), rot=(0, 0.3, 0), emit=2.6)))
        return (0.8, 1.6, 1.6), (0.0, 0.6, -0.4), 42.0

    if scene == "poll":
        left = M(bx(0.6, 0.14, 0.4, "#F8FAFC", pos=(0, 0.07, 0), bevel=0.06), _phone_flat((0.2, 0.02, 0.1), s=1.6, hot=1.0))
        right = M(bx(0.5, 0.36, 0.4, "#92400E", pos=(0, 0.18, 0)), _phone_flat((0.0, 0.37, 0.0), s=1.6))
        return poll_stage(reg, p, ("poll_plinth_pillow", "poll_plinth_table"), left, right)

    if scene == "cta":
        return cta_stage(reg, p, "h07")
    raise KeyError(scene)


_PH = PHONE_P
SCENE_META["KT-H07"] = {
    "pillow_phone": _m("hook_danger", ["phone_under_pillow", "pillow_soft", "heat_halo_pillow", "heat_waves_pillow", "battery_warning_icon"], (_PH[0], 0.62, _PH[2])),
    "pillow_heat": _m("story_wide", ["bed_frame_mattress", "pillow_soft", "alarm_clock_0200", "heat_map_rings", "sleeping_kamu"], (0.9, 0.58, -0.79)),
    "phone_desk": _m("story_detail", ["phone_charging_desk", "charger_brick_cable", "current_flow_dots", "battery_heat_icon"], (0.0, 0.8, 0.05)),
    "heat_escape": _m("story_detail", ["phone_charging_desk", "heat_rising_arrows", "air_flow_swirls"], (0.0, 1.25, 0.05)),
    "pillow_trap": _m("reveal_cutaway", ["pillow_cutaway_foam", "phone_in_pillow_cavity", "trapped_heat_arrows"], (-0.05, 0.86, 0.3)),
    "thermo_rise": _m("rising_threat", ["thermometer_tower_big", "temp_scale_marks", "pillow_soft"], (0.62, 1.5, -0.64)),
    "battery_cut": _m("reveal_cutaway", ["phone_exploded_back", "battery_pouch_cut", "jelly_roll_layers"], (0.0, 0.7, 0.1)),
    "layers": _m("reveal_detail", ["anode_graphite_sheets", "cathode_oxide_sheets", "separator_films", "copper_aluminum_foils"], (1.0, 1.0, -0.5)),
    "separator": _m("reveal_detail", ["separator_film_macro", "human_hair_strand", "thickness_compare_bars"], (0.72, 1.0, 0.1)),
    "electrolyte": _m("reveal_detail", ["electrolyte_liquid", "flammable_warning_icon", "separator_films"], (0.0, 2.1, 0.0)),
    "separator_shrink": _m("rising_threat", ["separator_films", "heat_glow_layers", "exposed_edges_gap"], (0.9, 0.75, -0.6)),
    "short_spark": _m("fail_spark", ["short_circuit_spark", "touching_electrodes"], (1.16, 0.75, -0.6)),
    "runaway_chain": _m("fail_chain", ["runaway_cell_chain", "chain_heat_arrows", "temp_number_bars"], (0.35, 1.0, 0.0)),
    "swell": _m("fail_swell", ["swollen_battery_pouch", "phone_bulging_case", "pressure_arrows_out"], (0.0, 0.7, 0.35)),
    "vent_fire": _m("fail_fire", ["vent_gas_jet", "phone_fire_flames", "flying_sparks", "phone_bulging_case"], (0.0, 1.0, 0.35)),
    "bed_smoke": _m("fail_wide", ["smoke_from_pillow", "sleeping_kamu", "pillow_flames_small", "smoke_detector_ceiling"], (0.0, 0.75, -0.72)),
    "fix_table": _m("fix_step", ["phone_on_nightstand", "nightstand_lamp", "check_mark_green", "cool_air_arrows"], (1.0, 0.52, -0.95)),
    "fix_clear": _m("fix_step", ["no_phone_zone_bed", "clear_zone_ring", "pillow_soft", "phone_on_nightstand"], (0.0, 0.69, -0.78)),
    "fix_charger": _m("fix_step", ["certified_charger_brick", "sni_label_badge", "quality_cable", "usb_c_plug"], (-0.45, 0.4, 0.19)),
    "protect_chip": _m("boundary_check", ["bms_protection_chip", "shield_icon", "temp_sensor_probe", "charging_paused_screen"], (0.0, 0.3, -0.9)),
    "risk_factors": _m("boundary_check", ["knockoff_charger", "frayed_cable", "swollen_battery_sample", "warning_triangle"], (-0.1, 0.12, 0.36)),
    "poll": _m("ab_poll_stage", ["poll_plinth_pillow", "poll_plinth_table"], (0.0, 0.8, 0.0)),
    "cta": _CTA("h07"),
}
_BUILDERS["KT-H07"] = _build_h07


# =============================================================================
# KT-H08 — MOBIL TERCEBUR (exterior car scale 2.0, nose +x; interior cabin faces -z)
# =============================================================================
WATER_Y = 1.3
DRIVER = (-0.36, 0.2, 0.28)


def _river(reg: SceneObjectRegistry, t: float, level: float = WATER_Y, rain: float = 0.0, bed: float = 0.0, bank_top: float = 2.2) -> None:
    reg.add("riverbed_mud", M(ground("#3F2E1E").transformed(pos=(0.0, bed, 0.0)), *[sp(0.2 + 0.08 * (k % 3), "#57534E", (-3.0 + 0.9 * k, bed + 0.08, -1.6 + 0.5 * math.sin(k * 1.7)), rough=0.9) for k in range(8)]))
    reg.add("river_water_surface", M(make_flat_quad_xz(-14.0, -10.0, 14.0, 10.0, level, hex_rgb("#155E75"), alpha=0.55, emission=0.12, flags=FLAG_DEFAULT, subdiv=30),
                                     *[tb([(-6 + 0.6 * j, level + 0.02 + 0.03 * math.sin(j + t * 3 + k), -3 + 1.5 * k) for j in range(21)], 0.012, "#A5F3FC", alpha=0.6, emit=0.6) for k in range(4)]))
    bh = bank_top - bed
    reg.add("river_bank_road", M(bx(10.0, bh, 3.0, "#57534E", pos=(-6.5, bed + bh * 0.5, 0.0)), bx(10.0, 0.05, 2.6, "#334155", pos=(-6.5, bank_top + 0.02, 0.0)),
                                 bx(10.0, 0.02, 0.08, "#F8FAFC", pos=(-6.5, bank_top + 0.05, 0.0), emit=0.5)))
    reg.add("broken_guardrail", M(*[cy(0.05, 0.05, 0.7, "#94A3B8", pos=(-5.2, bank_top + 0.35, -1.2 + 0.8 * k), seg=8) for k in range(4)],
                                  bx(0.06, 0.18, 1.4, "#CBD5E1", pos=(-5.1, bank_top + 0.55, -0.8)), bx(0.06, 0.18, 0.9, "#CBD5E1", pos=(-4.9, bank_top + 0.35, 1.0), rot=(0.0, 0.7, -0.4))))
    if rain > 0:
        _rain(reg, t, rain, box=(-5, 5, -4, 3), top=5.0)


def _cabin(reg: SceneObjectRegistry, t: float, water: float = 0.3, crack: float = 0.0, outside_water: bool = True, driver_pose: str = "sit",
           kids: bool = True, side_open: float = 0.0, belt_on: float = 1.0, roof: bool = True, driver_back: bool = True) -> None:
    """Car interior. Floor y=0.2, roof y=1.42, windshield rakes from (y .86, z -.78) to (y 1.38, z -.22)."""
    reg.add("car_cabin_shell", M(bx(1.6, 0.06, 2.3, "#1F2937", pos=(0.0, 0.17, 0.25)), bx(1.6, 0.06, 1.5, "#334155", pos=(0.0, 1.45 if roof else -5.0, 0.45)),
                                 bx(0.08, 0.62, 2.3, "#B91C1C", pos=(-0.8, 0.5, 0.25)), bx(0.08, 0.62, 2.3, "#B91C1C", pos=(0.8, 0.5, 0.25)),
                                 *[bx(0.08, 0.6, 0.08, "#111827", pos=(sx * 0.78, 1.12, z)) for sx in (-1, 1) for z in (-0.5, 0.42, 1.2)]))
    reg.add("dashboard_steering", M(bx(1.5, 0.3, 0.4, "#111827", pos=(0.0, 0.72, -0.62), bevel=0.05), bx(0.4, 0.12, 0.02, "#38BDF8", pos=(0.25, 0.84, -0.41), emit=1.2 * (1.0 - water)),
                                    ring_xy((0.0, 0.0, 0.0), 0.17, 0.025, "#0F172A").transformed(rot=(-0.4, 0, 0), pos=(DRIVER[0], 0.86, -0.3)),
                                    cy(0.03, 0.03, 0.3, "#0F172A", pos=(DRIVER[0], 0.8, -0.42), rot=(1.1, 0, 0), seg=8)))
    a, b = (0.0, 0.86, -0.78), (0.0, 1.38, -0.22)
    c = ((a[1] + b[1]) * 0.5, (a[2] + b[2]) * 0.5)
    rx = math.atan2(b[2] - a[2], b[1] - a[1])
    L = math.hypot(b[2] - a[2], b[1] - a[1])
    reg.add("windshield_laminated", bx(1.46, L, 0.025, "#BAE6FD", pos=(0.0, c[0], c[1]), rot=(rx, 0, 0), alpha=0.35, emit=0.15, bevel=0.005))
    if crack > 0.02:
        hit = (DRIVER[0] + 0.05, 1.12, -0.5)
        lines = []
        for k in range(10):
            ang = k * 0.628 + 0.2
            rr = 0.32 * crack * (0.7 + 0.3 * math.sin(k * 3.1))
            pts = [(hit[0] + rr * f * math.cos(ang), hit[1] + rr * f * math.sin(ang) * 0.8, hit[2] + rr * f * math.sin(ang) * 0.62 + 0.012) for f in (0.0, 0.35, 0.7, 1.0)]
            lines.append(tb(pts, 0.006, "#F8FAFC", emit=1.6, sides=4))
        for q in (0.12, 0.22):
            lines.append(tb([(hit[0] + q * crack * math.cos(u_), hit[1] + q * crack * math.sin(u_) * 0.8, hit[2] + q * crack * math.sin(u_) * 0.62 + 0.012) for u_ in [i * 0.42 for i in range(16)]], 0.005, "#E2E8F0", emit=1.3, sides=4))
        reg.add("windshield_spider_crack", M(lines))
    sw_h = 0.42 * (1.0 - side_open)
    reg.add("side_window_tempered", bx(0.02, max(0.02, sw_h), 0.78, "#BAE6FD", pos=(-0.79, 0.85 + max(0.02, sw_h) * 0.5, 0.0), alpha=0.32, emit=0.12, bevel=0.004))
    reg.add("passenger_window", bx(0.02, 0.4, 0.7, "#BAE6FD", pos=(0.79, 1.06, 0.0), alpha=0.3, emit=0.1, bevel=0.004))
    reg.add("front_seats", M([M(bx(0.5, 0.14, 0.5, "#374151", pos=(x, 0.38, 0.32)),
                                *([bx(0.5, 0.7, 0.12, "#374151", pos=(x, 0.78, 0.6), rot=(-0.12, 0, 0)), bx(0.3, 0.16, 0.1, "#4B5563", pos=(x, 1.2, 0.65))] if (driver_back or x > 0) else []))
                              for x in (DRIVER[0], 0.36)]))
    pose_t = t
    reg.add("driver_kamu", V4HeroModels.seated_human(pos=DRIVER, rot_y=PI, scale=0.8, jacket_hex="#2563EB", role="civilian_m", time_s=pose_t))
    if belt_on > 0.02:
        reg.add("seat_belt_strap", M(tb([(DRIVER[0] - 0.22, 1.12, 0.52), (DRIVER[0] - 0.02, 0.85, 0.2), (DRIVER[0] + 0.2, 0.48, 0.32)], 0.025, "#111827"),
                                     bx(0.08, 0.05, 0.1, "#9CA3AF", pos=(DRIVER[0] + 0.24, 0.47, 0.34))))
    if kids:
        reg.add("rear_seat_child", M(bx(1.4, 0.14, 0.55, "#374151", pos=(0.0, 0.38, 1.15)), bx(1.4, 0.65, 0.12, "#374151", pos=(0.0, 0.75, 1.45)),
                                     V4HeroModels.seated_human(pos=(0.25, 0.25, 1.15), rot_y=PI, scale=0.55, jacket_hex="#F59E0B", role="civilian_m", time_s=t + 0.5)))
    if water > 0.02:
        wh = 0.05 + 1.1 * water
        reg.add("cabin_water_rising", bx(1.52, wh, 2.2, "#0891B2", pos=(0.0, 0.2 + wh * 0.5, 0.25), alpha=0.42, emit=0.15, bevel=0.01))
        reg.add("water_surface_ripples", M([ring_xz((x, 0.215 + wh, z), 0.08 + 0.15 * (((t * 1.2) + k * 0.33) % 1.0), 0.008, "#E0F2FE", alpha=0.8, emit=0.6, n=18)
                                            for k, (x, z) in enumerate(((-0.42, -0.25), (-0.2, -0.1), (-0.5, 0.05)))]))
    if outside_water:
        reg.add("outside_water_murky", M(bx(5.0, 4.0, 0.1, "#0E4F5C", pos=(0.0, 1.6, -2.2), emit=0.25), bx(0.1, 4.0, 5.0, "#0E4F5C", pos=(-2.2, 1.6, 0.3), emit=0.2),
                                         *[sp(0.03 + 0.01 * (k % 3), "#A5F3FC", (-1.4 + 0.3 * k, 0.6 + ((t * 0.7 + k * 0.23) % 1.0) * 1.6, -1.6), alpha=0.7, emit=1.0) for k in range(10)]))


def _glass_stage(reg: SceneObjectRegistry) -> None:
    reg.add("lab_stage_floor", M(ground(LAB_BG), cy(1.6, 1.7, 0.08, "#1E293B", pos=(0, 0.04, 0), seg=40), ring_xz((0, 0.09, 0), 1.65, 0.02, "#38BDF8", emit=1.6)))


def _laminate(reg: SceneObjectRegistry, gap: float = 0.0, cracked: float = 0.0, t: float = 0.0, w: float = 1.8, h: float = 1.0) -> None:
    y = 0.15 + h * 0.5
    reg.add("outer_glass_ply", bx(w, h, 0.06, "#BAE6FD", pos=(0, y, -0.06 - gap), alpha=0.45, emit=0.2))
    reg.add("pvb_interlayer", bx(w, h, 0.03, "#FDE68A", pos=(0, y, 0.0), alpha=0.75, emit=0.6))
    reg.add("inner_glass_ply", bx(w, h, 0.06, "#BAE6FD", pos=(0, y, 0.06 + gap), alpha=0.45, emit=0.2))
    if cracked > 0.02:
        lines = [tb([(0.2 + r * math.cos(k * 0.7), y + r * math.sin(k * 0.7), z) for r in (0.0, 0.2 * cracked, 0.45 * cracked)], 0.007, "#F8FAFC", emit=1.8, sides=4) for k in range(9) for z in (-0.1 - gap, 0.1 + gap)]
        reg.add("laminate_cracks", M(lines))


def _build_h08(scene: str, p: float, reg: SceneObjectRegistry) -> Cam:
    t = p * 2.0
    if scene == "car_plunge":
        _river(reg, t, level=0.0, rain=0.5, bed=-2.6, bank_top=1.0)
        sink = 0.3 + 0.5 * ease(p)
        cy0 = -0.5 - 0.35 * sink
        reg.add("sinking_car", _car((0.0, 0.0, 0.0), col="#DC2626", s=2.0).transformed(rot=(0.0, 0.0, -0.42), pos=(0.2, cy0, 0.0)))
        reg.add("headlights_underwater", M([cy(0.12, 0.5, 1.4, "#FEF9C3", pos=(2.3, cy0 - 0.45, z), rot=(0, 0, -PI / 2 - 0.42), seg=12, alpha=0.18, emit=1.6) for z in (-0.55, 0.55)]))
        reg.add("splash_ring_bubbles", M(*[ring_xz((1.4, 0.03, 0.0), 0.6 + 1.0 * (((t * 0.9) + k * 0.33) % 1.0), 0.02, "#E0F2FE", alpha=0.8, emit=0.8, n=32) for k in range(3)],
                                         *[sp(0.05 + 0.02 * (k % 2), "#E0F2FE", (0.9 + 0.25 * k, 0.05 + 0.25 * ((t * 1.7 + k * 0.3) % 1.0), -0.6 + 0.2 * k), alpha=0.85, emit=0.6) for k in range(7)]))
        reg.add("windshield_stop_mark", stop_ring((1.45, 0.55, 0.9), 0.3))
        reg.add("side_window_go_arrow", M(arrow((0.35, 0.75, 1.9), (0.35, 0.65, 1.15), "#22C55E", 0.05, 2.6), check_mark((0.35, 1.15, 1.5), 0.14)))
        return (3.6, 0.6, 4.6), (0.7, 0.3, 0.3), 46.0

    if scene == "cabin_water":
        _cabin(reg, t, water=0.15 + 0.25 * ease(p))
        reg.add("driver_feet_pedals", M(bx(0.1, 0.03, 0.18, "#111827", pos=(DRIVER[0] - 0.1, 0.3, -0.5), rot=(-0.6, 0, 0)), bx(0.08, 0.03, 0.16, "#111827", pos=(DRIVER[0] + 0.12, 0.3, -0.5), rot=(-0.6, 0, 0))))
        return (DRIVER[0] + 0.02, 1.1, 0.22), (DRIVER[0] + 0.05, 0.45, -0.55), 64.0

    if scene == "door_pressure":
        _river(reg, t, level=3.0)
        reg.add("submerged_car_side", _car((0.0, 0.0, 0.0), col="#DC2626", s=2.0).transformed(pos=(0.0, 0.0, 0.0)))
        reg.add("water_pressure_arrows", M([arrow((x, y, 1.8), (x, y, 1.05), "#38BDF8", 0.035, 2.6) for x in (-0.6, 0.0, 0.6) for y in (0.5, 0.9)]))
        reg.add("door_handle_pull", M(bx(0.14, 0.04, 0.03, "#CBD5E1", pos=(0.1, 0.95, 0.97)), stop_ring((0.1, 1.25, 1.02), 0.15)))
        reg.add("pressure_gauge_door", PrecisionMechV3.pressure_gauge(0.22, 0.85, danger=True).transformed(pos=(1.5, 1.6, 1.4)))
        return (1.6, 1.1, 4.0), (0.1, 0.9, 0.9), 44.0

    if scene in ("hit_windshield", "windshield_crack"):
        _cabin(reg, t, water=0.35, crack=(0.25 + 0.75 * ease(p)) if scene == "windshield_crack" else 0.3 * ease(p), driver_back=False,
               outside_water=scene != "windshield_crack")
        reg.add("fist_impact_burst", M(sp(0.06, "#F2C29B", (DRIVER[0] + 0.05, 1.08, -0.42)), *[tb([(DRIVER[0] + 0.05, 1.12, -0.48), (DRIVER[0] + 0.05 + 0.16 * math.cos(a), 1.12 + 0.16 * math.sin(a), -0.5)], 0.008, "#FACC15", emit=3.0) for a in [k * 1.05 for k in range(6)]]))
        if scene == "windshield_crack":
            reg.add("intact_glass_check", M(check_mark((DRIVER[0] + 0.45, 1.3, -0.35), 0.1), ring_xy((DRIVER[0] + 0.05, 1.12, -0.47), 0.36, 0.01, "#F59E0B", emit=2.0)))
            reg.add("outside_water_murky", M([sp(0.03 + 0.01 * (k % 3), "#A5F3FC", (-1.2 + 0.25 * k, 0.6 + ((t * 0.7 + k * 0.23) % 1.0) * 1.4, -1.3), alpha=0.7, emit=1.0) for k in range(10)]))
            return (DRIVER[0] + 0.35, 1.3, -1.7), (DRIVER[0] + 0.05, 1.1, -0.5), 40.0
        return (DRIVER[0] - 0.2, 1.3, 0.9), (DRIVER[0], 1.1, -0.5), 46.0

    if scene == "windshield_cut":
        _glass_stage(reg)
        reg.add("windshield_on_frame", M(bx(2.2, 0.08, 1.0, "#B91C1C", pos=(0, 0.3, 0)), bx(2.0, 0.03, 0.9, "#BAE6FD", pos=(0, 0.95, -0.1), rot=(0.7, 0, 0), alpha=0.4, emit=0.2)))
        reg.add("cut_slice_lifted", M(bx(0.5, 0.06, 0.9, "#BAE6FD", pos=(0.95, 1.25 + 0.4 * ease(p), -0.1), rot=(0.7, 0, 0.3 * ease(p)), alpha=0.6, emit=0.3),
                                      bx(0.5, 0.02, 0.9, "#FDE68A", pos=(0.95, 1.25 + 0.4 * ease(p), -0.08), rot=(0.7, 0, 0.3 * ease(p)), emit=0.8, alpha=0.8)))
        reg.add("cut_saw_line", tb([(0.7, 0.62, 0.35), (0.7, 1.28, -0.5)], 0.012, "#EF4444", emit=2.6))
        reg.add("question_mark_glass", question_mark((-0.6, 1.5, 0.0), 0.5))
        return (2.0, 1.8, 2.4), (0.3, 1.0, 0.0), 42.0

    if scene in ("laminated_layers", "laminated_explode", "pvb_hold"):
        _glass_stage(reg)
        gap = 0.35 * ease(p) if scene == "laminated_explode" else 0.0
        _laminate(reg, gap=gap, cracked=1.0 if scene == "pvb_hold" else 0.0, t=t)
        reg.add("layer_tag_pins", M([sp(0.04, c, (1.0, 0.65, z), emit=2.6) for c, z in (("#38BDF8", -0.06 - gap), ("#FACC15", 0.0), ("#38BDF8", 0.06 + gap))]))
        if scene == "pvb_hold":
            reg.add("shards_stuck_to_pvb", M([bx(0.08 + 0.03 * (k % 3), 0.06 + 0.02 * (k % 2), 0.02, "#E0F2FE", pos=(-0.2 + 0.11 * (k % 7), 0.45 + 0.12 * (k // 7), -0.11), rot=(0, 0, k * 0.9), alpha=0.7, emit=0.4) for k in range(28)]))
            reg.add("impact_ball", sp(0.12, "#64748B", (0.2, 0.65, -0.3 - 0.2 * (1 - ease(p))), sub=2))
            return (0.5, 0.8, -2.0), (0.1, 0.65, 0.0), 40.0
        if scene == "laminated_explode":
            reg.add("pvb_sticky_strands", M([tb([(x, 0.4 + 0.1 * k, -gap * 0.8), (x, 0.42 + 0.1 * k, 0.0), (x, 0.4 + 0.1 * k, gap * 0.8)], 0.006, "#FDE68A", emit=1.4, alpha=0.8) for x in (-0.8, 0.8) for k in range(5)]))
            return (2.2, 0.9, 1.0), (0.0, 0.65, 0.0), 38.0
        reg.add("car_front_mini", _car((0.0, 0.0, 0.0), col="#DC2626", s=0.5).transformed(pos=(-1.1, 0.12, 0.8)))
        return (1.8, 1.2, 1.8), (0.0, 0.7, 0.0), 42.0

    if scene == "crash_contrast":
        _glass_stage(reg)
        reg.add("crash_test_dummy", M(person((-0.75, 0.12, 0.3), PI * 0.75, 0.8, role="civilian_m", jacket="#FACC15", startled=0.8, t=t)))
        reg.add("windshield_holds_crash", M(bx(0.9, 0.7, 0.03, "#BAE6FD", pos=(-0.9, 0.7, -0.3), rot=(0.4, 0.3, 0), alpha=0.45, emit=0.2), check_mark((-0.9, 1.35, -0.3), 0.15)))
        reg.add("escape_blocked_x", M(bx(0.9, 0.7, 0.03, "#BAE6FD", pos=(0.9, 0.7, -0.3), rot=(0.4, -0.3, 0), alpha=0.45, emit=0.2), stop_ring((0.9, 1.35, -0.25), 0.18),
                                      person((0.85, 0.12, 0.25), -PI * 0.8, 0.8, role="civilian_m", jacket="#2563EB", point=0.8, t=t)))
        reg.add("contrast_divider", bx(0.04, 1.5, 0.04, "#F8FAFC", pos=(0, 0.85, 0), emit=1.6))
        return (0.0, 1.4, 3.2), (0.0, 0.8, 0.0), 44.0

    if scene in ("side_glass", "corner_hit", "laminated_side", "glass_label"):
        _glass_stage(reg)
        if scene in ("side_glass", "laminated_side"):
            reg.add("car_side_view", _car((0.0, 0.0, 0.0), col="#DC2626" if scene == "side_glass" else "#0EA5E9", s=1.4).transformed(pos=(0.0, 0.1, 0.0)))
            hl = "#22C55E" if scene == "side_glass" else "#FACC15"
            reg.add("side_window_highlight", M(bx(0.7, 0.3, 0.02, hl, pos=(-0.15, 0.95, 0.56), alpha=0.5, emit=1.8), ring_xy((-0.15, 0.95, 0.6), 0.45, 0.015, hl, emit=2.4)))
            if scene == "side_glass":
                reg.add("tempered_tag_label", M(bx(0.5, 0.16, 0.02, "#166534", pos=(-0.15, 1.5, 0.6), emit=0.8), arrow((-0.15, 1.4, 0.6), (-0.15, 1.12, 0.6), "#22C55E", 0.02, 2.2)))
                reg.add("windshield_compare_tag", M(bx(0.36, 0.12, 0.02, "#B45309", pos=(0.7, 1.35, 0.3), emit=0.8), arrow((0.62, 1.28, 0.3), (0.52, 1.0, 0.1), "#F59E0B", 0.018, 2.0)))
                return (0.3, 1.6, 3.0), (0.0, 0.8, 0.2), 42.0
            reg.add("new_car_sparkle", M([sp(0.03, "#FEF9C3", (-1.0 + 0.4 * k, 1.3 + 0.1 * math.sin(k + t * 4), 0.5), emit=3.0) for k in range(6)]))
            reg.add("laminated_side_cut", M(bx(0.5, 0.35, 0.04, "#BAE6FD", pos=(-0.15, 1.75, 0.65), alpha=0.5), bx(0.5, 0.35, 0.015, "#FDE68A", pos=(-0.15, 1.75, 0.65), emit=0.8, alpha=0.8),
                                            tb([(-0.15, 1.55, 0.65), (-0.15, 1.12, 0.6)], 0.012, "#FACC15", emit=2.0)))
            reg.add("caution_note", question_mark((0.8, 1.6, 0.4), 0.3, "#F59E0B"))
            return (0.4, 1.4, 3.2), (0.0, 1.0, 0.3), 44.0
        if scene == "corner_hit":
            u = 0.08 + 0.92 * ease(p)
            reg.add("tempered_pane", M(bx(1.6, 1.0, 0.04, "#BAE6FD", pos=(0, 0.75, 0), alpha=0.4 if u < 0.6 else 0.15, emit=0.2)))
            reg.add("glass_breaker_tool", M(cy(0.04, 0.04, 0.45, "#DC2626", pos=(0.92 - 0.1 * u, 1.35 - 0.1 * u, 0.25), rot=(0, 0, 0.7), seg=10),
                                            cy(0.012, 0.0, 0.05, "#CBD5E1", pos=(0.74 - 0.1 * u, 1.18 - 0.1 * u, 0.08), rot=(PI / 2, 0, 0), seg=8)))
            reg.add("corner_target_ring", ring_xy((0.72, 1.17, 0.03), 0.08 + 0.04 * math.sin(t * 8), 0.012, "#EF4444", emit=3.0))
            reg.add("crack_web_spread", M([tb([(0.72, 1.17, 0.03), (0.72 - 1.4 * u * math.cos(a) ** 2 * (1 if a < PI else 0.3), 1.17 - 0.9 * u * abs(math.sin(a)), 0.03)], 0.006, "#F8FAFC", emit=2.0, sides=4) for a in [0.15 + k * 0.3 for k in range(10)]]))
            return (0.6, 1.0, 2.2), (0.55, 1.0, 0.0), 40.0
        reg.add("glass_corner_closeup", M(bx(1.6, 1.0, 0.03, "#BAE6FD", pos=(0, 0.8, 0), alpha=0.35, emit=0.15), bx(1.66, 0.06, 0.06, "#111827", pos=(0, 0.28, 0)), bx(0.06, 1.0, 0.06, "#111827", pos=(-0.82, 0.8, 0))))
        reg.add("etched_label_text", M(bx(0.5, 0.24, 0.006, "#E2E8F0", pos=(-0.5, 0.45, 0.02), alpha=0.6, emit=0.9),
                                       *[bx(0.36 - 0.06 * k, 0.025, 0.004, "#F8FAFC", pos=(-0.52, 0.52 - 0.05 * k, 0.025), emit=1.6) for k in range(4)]))
        reg.add("magnifier_glass", M(ring_xy((-0.5, 0.45, 0.35), 0.24, 0.025, "#94A3B8"), cy(0.022, 0.022, 0.35, "#78350F", pos=(-0.2, 0.15, 0.35), rot=(0, 0, 0.8), seg=8)))
        reg.add("tempered_vs_laminated_tags", M(bx(0.32, 0.1, 0.02, "#166534", pos=(0.3, 0.6, 0.05), emit=0.9), bx(0.32, 0.1, 0.02, "#B45309", pos=(0.3, 0.45, 0.05), emit=0.9)))
        return (-0.3, 0.6, 1.4), (-0.4, 0.5, 0.0), 36.0

    if scene == "stress_layers":
        _glass_stage(reg)
        reg.add("tempered_cross_section", M(bx(2.0, 0.12, 0.6, "#7DD3FC", pos=(0, 0.66, 0), alpha=0.7, emit=0.4), bx(2.0, 0.12, 0.6, "#7DD3FC", pos=(0, 1.14, 0), alpha=0.7, emit=0.4),
                                            bx(2.0, 0.36, 0.6, "#FCA5A5", pos=(0, 0.9, 0), alpha=0.55, emit=0.4)))
        reg.add("compression_arrows_in", M([arrow((sx * 1.4, y, 0.32), (sx * 1.05, y, 0.32), "#38BDF8", 0.03, 2.6) for sx in (-1, 1) for y in (0.66, 1.14)]))
        reg.add("tension_arrows_out", M([arrow((sx * 0.3, 0.9, 0.32), (sx * 0.8, 0.9, 0.32), "#EF4444", 0.03, 2.6) for sx in (-1, 1)]))
        reg.add("spring_energy_coil", tb([(-0.25 + 0.5 * j / 30, 0.9 + 0.07 * math.sin(j * 1.2), 0.32 + 0.07 * math.cos(j * 1.2)) for j in range(31)], 0.01, "#FACC15", emit=2.2))
        return (0.3, 1.1, 2.6), (0.0, 0.9, 0.0), 38.0

    if scene == "granules":
        _glass_stage(reg)
        reg.add("glass_granules_pile", M([bx(0.06, 0.05, 0.06, "#BAE6FD", pos=(0.5 * math.cos(k * 2.399) * math.sqrt(k / 90.0) * 1.6, 0.12 + 0.03 * ((k * 7) % 3), 0.5 * math.sin(k * 2.399) * math.sqrt(k / 90.0) * 1.6), rot=(k * 0.3, k * 0.7, 0), alpha=0.75, emit=0.5) for k in range(90)]))
        reg.add("sharp_shard_compare", M(bx(0.5, 0.02, 0.12, "#E0F2FE", pos=(1.2, 0.14, -0.6), rot=(0, 0.4, 0), alpha=0.7), stop_ring((0, 0, 0), 0.25).transformed(rot=(-PI / 2, 0, 0), pos=(1.2, 0.2, -0.6))))
        reg.add("safe_hand_touch", M(sp(0.12, "#F2C29B", (-0.9, 0.2, 0.5)), *[cy(0.025, 0.02, 0.12, "#F2C29B", pos=(-0.82 + 0.04 * k, 0.2, 0.42), rot=(PI / 2, 0, 0), seg=6) for k in range(4)], check_mark((-0.9, 0.5, 0.5), 0.12)))
        return (0.0, 2.4, 1.2), (0.0, 0.1, 0.0), 44.0

    if scene in ("step_belt", "step_window", "step_kids"):
        _cabin(reg, t, water=0.5 + 0.15 * ease(p), belt_on=(1.0 - ease(p)) if scene == "step_belt" else 0.0,
               side_open=ease(p) if scene == "step_window" else (1.0 if scene == "step_kids" else 0.0),
               roof=scene != "step_belt", driver_back=scene == "step_belt", outside_water=scene != "step_kids")
        if scene == "step_belt":
            reg.add("belt_buckle_release", M(bx(0.1, 0.06, 0.14, "#DC2626", pos=(DRIVER[0] + 0.24, 0.5, 0.34), emit=1.4), sp(0.05, "#F2C29B", (DRIVER[0] + 0.24, 0.56 + 0.04 * ease(p), 0.34)),
                                             arrow((DRIVER[0] + 0.24, 0.62, 0.34), (DRIVER[0] + 0.24, 0.82, 0.34), "#22C55E", 0.015, 2.2)))
            reg.add("step_number_1", M(ring_xy((DRIVER[0] + 0.3, 0.78, 0.3), 0.07, 0.012, "#FACC15", emit=2.4), bx(0.014, 0.08, 0.01, "#FACC15", pos=(DRIVER[0] + 0.3, 0.78, 0.3), emit=2.6)))
            return (DRIVER[0] + 0.55, 1.25, -0.15), (DRIVER[0] + 0.2, 0.55, 0.32), 46.0
        if scene == "step_window":
            reg.add("window_crank_breaker", M(cy(0.03, 0.03, 0.18, "#DC2626", pos=(-0.7, 1.0, -0.25), rot=(0, 0, 1.2), seg=10), ring_xy((-0.79, 1.06, 0.0), 0.45, 0.012, "#22C55E", emit=2.4)))
            reg.add("escape_arrow_side", arrow((-0.4, 1.1, 0.0), (-1.3, 1.25, 0.0), "#22C55E", 0.04, 2.6))
            return (0.4, 1.3, 0.8), (-0.6, 1.05, 0.0), 50.0
        reg.add("child_out_first", M(person((0.0, 0.0, 0.0), -PI / 2, 0.6, role="civilian_m", jacket="#F59E0B", t=t).transformed(rot=(0, 0, 0.9), pos=(-1.0 - 0.3 * ease(p), 0.95, 0.0)),
                                     arrow((-0.9, 1.6, 0.0), (-1.2, 2.2, 0.0), "#22C55E", 0.04, 2.6)))
        reg.add("step_order_badges", M(*[M(ring_xy((-0.3 + 0.3 * k, 1.75, -0.2), 0.08, 0.014, ("#FACC15", "#22C55E", "#38BDF8")[k], emit=2.4)) for k in range(3)]))
        reg.add("river_backdrop", M(bx(0.1, 4.0, 6.0, "#0E4F5C", pos=(-4.5, 1.6, 0.0), emit=0.25), *[sp(0.04, "#A5F3FC", (-2.0 + 0.2 * (k % 4), 0.6 + ((t * 0.7 + k * 0.23) % 1.0) * 1.8, -1.0 + 0.3 * k), alpha=0.7, emit=1.0) for k in range(8)]))
        return (-2.6, 0.55, 1.2), (-0.9, 1.2, 0.0), 50.0

    if scene == "glass_hammer":
        _cabin(reg, t, water=0.0, crack=0.0, outside_water=False, kids=False, roof=False)
        reg.add("safety_hammer_holder", M(bx(0.07, 0.24, 0.06, "#DC2626", pos=(DRIVER[0] + 0.33, 0.55, -0.05), emit=0.6), cy(0.015, 0.0, 0.05, "#CBD5E1", pos=(DRIVER[0] + 0.33, 0.69, -0.05), seg=8),
                                          bx(0.03, 0.06, 0.08, "#111827", pos=(DRIVER[0] + 0.33, 0.45, -0.05))))
        reg.add("belt_cutter_blade", M(bx(0.05, 0.05, 0.02, "#F59E0B", pos=(DRIVER[0] + 0.33, 0.42, -0.02), emit=1.4), ring_xy((DRIVER[0] + 0.33, 0.55, 0.0), 0.2, 0.01, "#22C55E", emit=2.2)))
        reg.add("reach_arm_arrow", arrow((DRIVER[0] + 0.05, 0.85, 0.15), (DRIVER[0] + 0.28, 0.62, -0.02), "#22C55E", 0.015, 2.2))
        return (DRIVER[0] + 0.8, 1.0, 0.6), (DRIVER[0] + 0.3, 0.6, 0.0), 42.0

    if scene == "escape_side":
        _river(reg, t, level=WATER_Y + 0.6)
        reg.add("submerged_car_side", _car((0.0, 0.0, 0.0), col="#DC2626", s=2.0))
        u = ease(p)
        reg.add("family_swim_up", M(person((0.0, 0.0, 0.0), 0.0, 0.85, role="civilian_m", jacket="#2563EB", point=0.9, t=t).transformed(pos=(-0.1, 1.2 + 0.9 * u, 1.3)),
                                    person((0.0, 0.0, 0.0), 0.0, 0.55, role="civilian_m", jacket="#F59E0B", point=0.9, t=t).transformed(pos=(0.45, 1.6 + 0.8 * u, 1.4))))
        reg.add("up_arrow_surface", arrow((0.2, 1.3, 1.8), (0.2, WATER_Y + 1.1, 1.8), "#22C55E", 0.05, 2.6))
        reg.add("open_side_window_glow", ring_xy((-0.15, 1.15, 0.98), 0.4, 0.02, "#22C55E", emit=2.6))
        return (1.4, 1.8, 4.6), (0.1, 1.5, 0.8), 46.0

    if scene == "poll":
        left = M(bx(0.5, 0.36, 0.03, "#BAE6FD", pos=(0, 0.2, 0), alpha=0.5), bx(0.5, 0.36, 0.012, "#FDE68A", pos=(0, 0.2, 0), emit=0.6))
        right = M(bx(0.5, 0.36, 0.03, "#BAE6FD", pos=(0, 0.2, 0), alpha=0.5), *[bx(0.04, 0.04, 0.04, "#E0F2FE", pos=(-0.2 + 0.08 * (k % 6), 0.03, -0.15 + 0.08 * (k // 6)), alpha=0.8) for k in range(18)])
        return poll_stage(reg, p, ("poll_plinth_laminated", "poll_plinth_tempered"), left, right)

    if scene == "cta":
        return cta_stage(reg, p, "h08")
    raise KeyError(scene)


SCENE_META["KT-H08"] = {
    "car_plunge": _m("hook_danger", ["sinking_car", "windshield_stop_mark", "splash_ring_bubbles", "side_window_go_arrow"], (1.45, 0.55, 0.9)),
    "cabin_water": _m("story_pov", ["water_surface_ripples", "dashboard_steering", "driver_feet_pedals", "windshield_laminated"], (DRIVER[0], 0.45, -0.4), lock_cam=True),
    "door_pressure": _m("rising_threat", ["submerged_car_side", "water_pressure_arrows", "door_handle_pull", "pressure_gauge_door"], (0.1, 0.95, 1.0)),
    "hit_windshield": _m("story_action", ["windshield_laminated", "fist_impact_burst", "dashboard_steering"], (DRIVER[0] + 0.05, 1.12, -0.5)),
    "windshield_crack": _m("story_detail", ["windshield_spider_crack", "intact_glass_check"], (DRIVER[0] + 0.05, 1.12, -0.5), lock_cam=True),
    "windshield_cut": _m("reveal_cutaway", ["windshield_on_frame", "cut_slice_lifted", "cut_saw_line", "question_mark_glass"], (0.95, 1.4, -0.1)),
    "laminated_layers": _m("reveal_detail", ["outer_glass_ply", "pvb_interlayer", "inner_glass_ply", "car_front_mini"], (1.0, 0.65, 0.0)),
    "laminated_explode": _m("reveal_detail", ["outer_glass_ply", "pvb_interlayer", "inner_glass_ply", "pvb_sticky_strands"], (0.8, 0.6, 0.0)),
    "pvb_hold": _m("reveal_detail", ["shards_stuck_to_pvb", "pvb_interlayer", "impact_ball"], (0.1, 0.6, -0.11)),
    "crash_contrast": _m("contrast", ["crash_test_dummy", "windshield_holds_crash", "escape_blocked_x", "contrast_divider"], (0.9, 1.35, -0.25)),
    "side_glass": _m("reveal_detail", ["car_side_view", "side_window_highlight", "tempered_tag_label", "windshield_compare_tag"], (-0.15, 0.95, 0.6)),
    "stress_layers": _m("reveal_cutaway", ["tempered_cross_section", "compression_arrows_in", "tension_arrows_out", "spring_energy_coil"], (0.0, 0.9, 0.32)),
    "corner_hit": _m("fail_break", ["tempered_pane", "glass_breaker_tool", "corner_target_ring", "crack_web_spread"], (0.72, 1.17, 0.03)),
    "granules": _m("reveal_detail", ["glass_granules_pile", "sharp_shard_compare", "safe_hand_touch"], (0.0, 0.15, 0.0)),
    "step_belt": _m("fix_step", ["belt_buckle_release", "step_number_1"], (DRIVER[0] + 0.24, 0.5, 0.34), lock_cam=True),
    "step_window": _m("fix_step", ["side_window_tempered", "window_crank_breaker", "escape_arrow_side"], (-0.79, 1.06, 0.0)),
    "step_kids": _m("fix_step", ["child_out_first", "step_order_badges", "side_window_tempered"], (-1.0, 1.1, 0.0), lock_cam=True),
    "glass_hammer": _m("fix_step", ["safety_hammer_holder", "belt_cutter_blade", "reach_arm_arrow"], (DRIVER[0] + 0.33, 0.6, -0.05), lock_cam=True),
    "laminated_side": _m("boundary_check", ["car_side_view", "side_window_highlight", "laminated_side_cut", "caution_note"], (-0.15, 1.75, 0.65)),
    "glass_label": _m("boundary_check", ["glass_corner_closeup", "etched_label_text", "magnifier_glass", "tempered_vs_laminated_tags"], (-0.5, 0.48, 0.03)),
    "escape_side": _m("fix_step", ["submerged_car_side", "family_swim_up", "up_arrow_surface", "open_side_window_glow"], (0.2, 2.2, 1.6)),
    "poll": _m("ab_poll_stage", ["poll_plinth_laminated", "poll_plinth_tempered"], (0.0, 0.8, 0.0)),
    "cta": _CTA("h08"),
}
_BUILDERS["KT-H08"] = _build_h08
