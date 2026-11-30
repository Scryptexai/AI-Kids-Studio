"""
Obby Sains pilot — 3D scene builders (`src/obby_scenes.py`)

Bright "obby" (obstacle-course game) look on the V9 engine: floating blocks over a lava sea, a generic blocky
avatar (own design: green cap, orange shirt — no Roblox logo/UI/trade dress), coins, checkpoint flag.
Same contract as `src/knot_v9_scenes.py`: builder(scene, p, reg) -> (eye, target, fov); registers into the V9
SCENE_META / _BUILDERS tables so the V9 director, density QA and phone check work unchanged.

Episode OB-P01 "Lantai Lava: Besi atau Kayu?" (heat conduction).
"""

from __future__ import annotations

import math
from typing import Dict

from src.knot_v6_objects import SceneObjectRegistry
from src.knot_v8_scenes import PI, Cam, M, Vec, arrow, bx, check_mark, cta_stage, cy, ease, flame, question_mark, ring_xy, ring_xz, smoke, sp, stop_ring, tb
from src.knot_v9_scenes import _BUILDERS, SCENE_META, _m, ground
from src.renderer3d import FLAG_GROUND, Mesh, hex_rgb, make_flat_quad_xz

EP = "OB-P01"
START = (0.0, 0.0, 2.3)        # start block centre (top at y = 1.0)
METAL = (-1.5, 0.0, 0.0)       # metal platform centre (top at y = 0.86)
WOOD = (1.5, 0.0, 0.0)         # wood platform centre
TOP_START, TOP_PLAT = 1.0, 0.86
FINISH = (0.0, 0.0, -3.4)

_LAVA: Dict[str, Mesh] = {}


def _mix_hex(a: str, b: str, u: float) -> str:
    u = max(0.0, min(1.0, u))
    ca, cb = hex_rgb(a), hex_rgb(b)
    return "#" + "".join(f"{int(round(255 * (x + (y - x) * u))):02X}" for x, y in zip(ca, cb))


# =============================================================================
# Avatar (generic blocky kid, ~1.0 m tall, faces +z at yaw 0)
# =============================================================================
def _limb(w, h, d, hx, pivot: Vec, rx=0.0, rz=0.0, shoe: str = "") -> Mesh:
    m = bx(w, h, d, hx, bevel=0.03).transformed(pos=(0.0, -h / 2, 0.0))
    if shoe:
        m = M(m, bx(w + 0.02, 0.06, d + 0.06, shoe, pos=(0.0, -h + 0.03, 0.03), bevel=0.02))
    return m.transformed(rot=(rx, 0.0, rz), pos=pivot)


def avatar(pos: Vec, yaw=0.0, s=1.0, pose="stand", t=0.0, shirt="#F97316", pants="#1E3A8A", cap="#22C55E", skin="#F2C29B", blush=0.0) -> Mesh:
    la = ra = 0.08      # arm sideways (outward) angle
    lfx = rfx = 0.0     # arm forward swing
    llx = rlx = 0.0     # leg swing
    bob = 0.0
    if pose == "run":
        sw = 0.7 * math.sin(t * 10.0)
        llx, rlx, lfx, rfx = sw, -sw, -sw, sw
        bob = 0.03 * abs(math.sin(t * 10.0))
    elif pose == "jump":
        la = ra = 2.6
        llx, rlx = 0.55, -0.35
    elif pose == "hot":
        la = 2.2 + 0.45 * math.sin(t * 18.0)
        ra = 2.2 + 0.45 * math.sin(t * 18.0 + 1.6)
        llx = -1.3
        bob = 0.09 * abs(math.sin(t * 14.0))
    elif pose == "cheer":
        la = ra = 2.75
        bob = 0.07 * abs(math.sin(t * 8.0))
    elif pose == "think":
        rfx = -2.3
        ra = 0.35
    elif pose == "wave":
        ra = 2.5 + 0.35 * math.sin(t * 10.0)
    elif pose == "fall_back":
        la = ra = 1.6
        llx, rlx = -0.6, 0.4
    face_hx = _mix_hex(skin, "#F87171", blush)
    parts = [
        _limb(0.15, 0.42, 0.17, pants, (-0.09, 0.42, 0.0), rx=llx, shoe="#F8FAFC"),
        _limb(0.15, 0.42, 0.17, pants, (0.09, 0.42, 0.0), rx=rlx, shoe="#F8FAFC"),
        bx(0.38, 0.38, 0.22, shirt, pos=(0.0, 0.61, 0.0), bevel=0.03),
        bx(0.2, 0.08, 0.01, "#FEF3C7", pos=(0.0, 0.66, 0.112), emit=0.4),                       # shirt stripe
        _limb(0.13, 0.36, 0.14, shirt, (-0.255, 0.78, 0.0), rx=lfx, rz=-la),
        _limb(0.13, 0.36, 0.14, shirt, (0.255, 0.78, 0.0), rx=rfx, rz=ra),
        bx(0.28, 0.26, 0.26, face_hx, pos=(0.0, 0.935, 0.0), bevel=0.04),
        bx(0.045, 0.06, 0.012, "#111827", pos=(-0.06, 0.955, 0.131), bevel=0.005),
        bx(0.045, 0.06, 0.012, "#111827", pos=(0.06, 0.955, 0.131), bevel=0.005),
        bx(0.11, 0.024, 0.012, "#7F1D1D", pos=(0.0, 0.885, 0.131), bevel=0.005),
        bx(0.30, 0.07, 0.28, cap, pos=(0.0, 1.085, 0.0), bevel=0.02),
        bx(0.28, 0.025, 0.15, cap, pos=(0.0, 1.06, 0.19), bevel=0.01),
    ]
    return M(parts).transformed(rot=(0.0, yaw, 0.0), scale=s, pos=(pos[0], pos[1] + bob * s, pos[2]))


# =============================================================================
# Obby world
# =============================================================================
def _lava_ground() -> Mesh:
    if "lava" not in _LAVA:
        col = hex_rgb("#EA580C")
        parts = [make_flat_quad_xz(-25.0, -25.0, 25.0, 25.0, 0.0, col, emission=0.7, subdiv=100, flags=FLAG_GROUND)]
        for ix in range(-10, 10):
            for iz in range(-10, 10):
                x0, z0 = ix * 10.0 - 5.0, iz * 10.0 - 5.0
                if -25.0 <= x0 and x0 + 10.0 <= 25.0 and -25.0 <= z0 and z0 + 10.0 <= 25.0:
                    continue
                parts.append(make_flat_quad_xz(x0, z0, x0 + 10.0, z0 + 10.0, -0.002, col, emission=0.7, subdiv=1, flags=FLAG_GROUND))
        _LAVA["lava"] = Mesh.merge(parts)
    return _LAVA["lava"]


def _lava(reg: SceneObjectRegistry, t: float, oid="lava_sea") -> None:
    crust = [bx(0.6 + 0.35 * (k % 3), 0.02, 0.4 + 0.25 * (k % 2), "#431407", pos=(-5.0 + 0.67 * k, 0.012, -5.0 + 8.0 * ((k * 7) % 11) / 10.0), rot=(0, 0.7 * k, 0), bevel=0.005)
             for k in range(16)]
    crust += [cy(0.25 + 0.12 * (k % 3), 0.25 + 0.12 * (k % 3), 0.01, "#FDE047", pos=(-4.0 + 0.85 * k, 0.016, -3.5 + 6.0 * ((k * 5) % 7) / 6.0), seg=16, emit=2.2) for k in range(10)]
    reg.add(oid, M(_lava_ground(), *crust))
    reg.add("lava_bubbles", M([sp(0.05 + 0.04 * ((k * 3) % 4) * (0.5 + 0.5 * math.sin(t * 4.0 + k)), "#FDE047",
                                  (-2.6 + 0.62 * k, 0.03, -1.4 + 1.1 * ((k * 5) % 6) / 2.0), emit=2.6) for k in range(10)]))


def _start_block(reg: SceneObjectRegistry, oid="start_block") -> None:
    x, _, z = START
    tiles = [bx(0.38, 0.02, 0.38, "#F8FAFC" if (i + j) % 2 == 0 else "#475569", pos=(x - 0.6 + 0.4 * i, TOP_START + 0.01, z - 0.6 + 0.4 * j), bevel=0.004)
             for i in range(4) for j in range(4)]
    reg.add(oid, M(bx(1.6, 1.0, 1.6, "#CBD5E1", pos=(x, 0.5, z), bevel=0.05), *tiles))


def _metal_plate(reg: SceneObjectRegistry, heat: float = 0.0, oid="metal_plate_platform") -> None:
    x, _, z = METAL
    col = _mix_hex("#A8B4C4", "#EF4444", heat)
    rivets = [cy(0.04, 0.04, 0.03, _mix_hex("#E2E8F0", "#FDE047", heat), pos=(x + dx, TOP_PLAT + 0.015, z + dz), seg=10, emit=0.3 + 2.5 * heat)
              for dx in (-0.45, 0.45) for dz in (-0.45, 0.45)]
    reg.add(oid, M(cy(0.18, 0.24, 0.78, "#334155", pos=(x, 0.39, z), seg=14),
                   bx(1.2, 0.16, 1.2, col, pos=(x, TOP_PLAT - 0.08, z), bevel=0.03, rough=0.2, emit=0.15 + 2.4 * heat), *rivets))


def _wood_plat(reg: SceneObjectRegistry, oid="wood_plank_platform") -> None:
    x, _, z = WOOD
    planks = [bx(0.22, 0.12, 1.2, "#B45309" if k % 2 == 0 else "#92400E", pos=(x - 0.48 + 0.24 * k, TOP_PLAT - 0.06, z), bevel=0.02, rough=0.8) for k in range(5)]
    nails = [sp(0.018, "#E5E7EB", (x - 0.48 + 0.24 * k, TOP_PLAT + 0.002, z + dz)) for k in range(5) for dz in (-0.45, 0.45)]
    reg.add(oid, M(cy(0.18, 0.24, 0.72, "#334155", pos=(x, 0.36, z), seg=14),
                   bx(1.3, 0.06, 0.14, "#78350F", pos=(x, TOP_PLAT - 0.15, z - 0.4)), bx(1.3, 0.06, 0.14, "#78350F", pos=(x, TOP_PLAT - 0.15, z + 0.4)), *planks, *nails))


def _finish(reg: SceneObjectRegistry, t: float) -> None:
    x, _, z = FINISH
    flag = [bx(0.12, 0.12, 0.02, "#111827" if (i + j) % 2 else "#F8FAFC", pos=(x + 0.12 + 0.12 * i, 2.35 - 0.12 * j + 0.03 * math.sin(t * 5.0 + i), z), bevel=0.002)
            for i in range(6) for j in range(4)]
    reg.add("finish_tower", M(bx(1.4, 1.4, 1.4, "#A78BFA", pos=(x, 0.7, z), bevel=0.05), cy(0.03, 0.03, 1.3, "#F8FAFC", pos=(x, 2.05, z), seg=8), *flag))


def _clouds(reg: SceneObjectRegistry, t: float) -> None:
    cl = []
    for k, (cx, cyy, cz) in enumerate(((-6.0, 5.0, -9.0), (5.0, 6.0, -11.0), (0.5, 7.0, -14.0), (-9.0, 6.5, -6.0))):
        cx += 0.2 * math.sin(t * 0.5 + k)
        cl += [sp(0.7 + 0.25 * (j % 2), "#FFFFFF", (cx + 0.8 * j - 0.8, cyy + 0.2 * (j % 2), cz), emit=0.6) for j in range(3)]
    reg.add("sky_clouds", M(cl))


def _coins(reg: SceneObjectRegistry, t: float, base: Vec, n=5, oid="star_coins") -> None:
    reg.add(oid, M([cy(0.12, 0.12, 0.035, "#FACC15", pos=(base[0] + 0.35 * k, base[1] + 0.08 * math.sin(t * 4.0 + k), base[2]), rot=(PI / 2, t * 3.0 + k, 0), seg=18, emit=1.6)
                    for k in range(n)]))


def _markers(reg: SceneObjectRegistry, t: float) -> None:
    for oid, (x, _, z), hx in (("choice_marker_a", METAL, "#38BDF8"), ("choice_marker_b", WOOD, "#FB923C")):
        y = 1.7 + 0.08 * math.sin(t * 3.0 + x)
        reg.add(oid, M(bx(0.26, 0.26, 0.26, hx, pos=(0, 0, 0), emit=1.8).transformed(rot=(PI / 4, t * 1.5, PI / 4), pos=(x, y, z)),
                       ring_xz((x, TOP_PLAT + 0.02, z), 0.72, 0.025, hx, emit=2.4)))


def _world(reg: SceneObjectRegistry, t: float, heat: float = 0.0, markers: bool = False) -> None:
    _lava(reg, t)
    _start_block(reg)
    _metal_plate(reg, heat)
    _wood_plat(reg)
    _finish(reg, t)
    _clouds(reg, t)
    if markers:
        _markers(reg, t)


def _heat_waves(c: Vec, h: float, t: float, n: int = 4, spread: float = 0.5, hx="#FB923C") -> Mesh:
    out = []
    for k in range(n):
        x0 = c[0] - spread / 2 + spread * k / max(1, n - 1)
        pts = [(x0 + 0.05 * math.sin(t * 6.0 + j * 1.3 + k), c[1] + h * j / 7.0, c[2]) for j in range(8)]
        out.append(tb(pts, 0.014, hx, emit=2.8, alpha=0.85))
    return M(out)


def _arc(a: Vec, b: Vec, u: float, h: float = 1.0) -> Vec:
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + h * math.sin(PI * u), a[2] + (b[2] - a[2]) * u)


def _thermo(pos: Vec, level: float, hx="#EF4444", s=1.0) -> Mesh:
    x, y, z = pos
    return M(cy(0.05 * s, 0.05 * s, 0.7 * s, "#F8FAFC", pos=(x, y + 0.35 * s, z), seg=12, alpha=0.6),
             sp(0.09 * s, hx, (x, y, z), emit=1.6),
             cy(0.03 * s, 0.03 * s, 0.65 * s * level, hx, pos=(x, y + 0.325 * s * level, z), seg=10, emit=1.6),
             *[bx(0.06 * s, 0.008, 0.01, "#334155", pos=(x + 0.07 * s, y + 0.12 * s + 0.1 * s * k, z)) for k in range(6)])


def _lattice(reg: SceneObjectRegistry, t: float, front: float = -1.0, jitter: float = 0.0, hot_all: float = 0.0,
             oid="iron_atom_grid", bonds_id="atom_bonds", base_y=0.35) -> None:
    nx, ny, nz, d = 6, 4, 3, 0.3
    atoms, bonds = [], []
    for j in range(ny):
        hot = max(hot_all, 1.0 if j <= front * (ny - 1) + 1e-6 else 0.0)
        amp = jitter * (1.0 if hot > 0.5 else 0.25)
        col = _mix_hex("#9CA3AF", "#EF4444", hot)
        for i in range(nx):
            for k in range(nz):
                ph = i * 1.3 + j * 2.1 + k * 0.7
                c = (-0.75 + d * i + amp * math.sin(t * 32.0 + ph), base_y + d * j + amp * math.cos(t * 29.0 + ph), -0.3 + d * k)
                atoms.append(sp(0.1, col, c, emit=0.2 + 1.6 * hot))
                if i < nx - 1:
                    bonds.append(tb([(-0.75 + d * i, base_y + d * j, -0.3 + d * k), (-0.75 + d * (i + 1), base_y + d * j, -0.3 + d * k)], 0.012, "#CBD5E1", alpha=0.7))
                if j < ny - 1:
                    bonds.append(tb([(-0.75 + d * i, base_y + d * j, -0.3 + d * k), (-0.75 + d * i, base_y + d * (j + 1), -0.3 + d * k)], 0.012, "#CBD5E1", alpha=0.7))
    reg.add(oid, M(atoms))
    reg.add(bonds_id, M(bonds))


def _wood_cells(reg: SceneObjectRegistry, t: float, oid="wood_cell_tubes", air_id="air_pockets") -> None:
    walls, air = [], []
    for r in range(3):
        for c in range(4):
            x = -0.55 + 0.36 * c + (0.18 if r % 2 else 0.0)
            z = -0.3 + 0.31 * r
            walls.append(cy(0.16, 0.16, 1.0, "#B45309", pos=(x, 0.6, z), seg=6, alpha=0.5, rough=0.9))
            walls.append(ring_xz((x, 1.1, z), 0.16, 0.025, "#78350F"))
            for k in range(3):
                air.append(sp(0.07 + 0.015 * ((r + c + k) % 3), "#BAE6FD", (x, 0.3 + 0.3 * k + 0.03 * math.sin(t * 2.0 + k + c), z), emit=0.9, alpha=0.8))
    reg.add(oid, M(walls))
    reg.add(air_id, M(air))


def _snail(pos: Vec, t: float) -> Mesh:
    x, y, z = pos
    spiral = [(x + 0.02 + 0.13 * (1 - k / 14) * math.cos(k * 0.7), y + 0.2 + 0.13 * (1 - k / 14) * math.sin(k * 0.7), z + 0.105) for k in range(15)]
    return M(bx(0.42, 0.09, 0.14, "#A3E635", pos=(x, y + 0.045, z), bevel=0.04), sp(0.15, "#F59E0B", (x + 0.02, y + 0.2, z)),
             tb(spiral, 0.012, "#78350F"), tb([(x + 0.18, y + 0.08, z - 0.03), (x + 0.24, y + 0.24, z - 0.04)], 0.01, "#A3E635"),
             tb([(x + 0.18, y + 0.08, z + 0.03), (x + 0.24, y + 0.24, z + 0.04)], 0.01, "#A3E635"),
             sp(0.025, "#111827", (x + 0.24, y + 0.25, z - 0.04)), sp(0.025, "#111827", (x + 0.24, y + 0.25, z + 0.04)),
             sp(0.05, "#F97316", (x + 0.02, y + 0.38, z), emit=2.6))


def _confetti(t: float, n=40, h=2.4) -> Mesh:
    cols = ("#EF4444", "#FACC15", "#22C55E", "#38BDF8", "#A78BFA", "#F472B6")
    return M([bx(0.06, 0.06, 0.012, cols[k % 6], pos=(-1.3 + 2.6 * ((k * 37) % 40) / 40.0, h - ((t * 0.55 + k * 0.071) % 1.0) * h, -0.6 + 1.2 * ((k * 13) % 10) / 10.0),
                rot=(t * 5 + k, t * 3 + k * 0.5, 0), emit=1.2, bevel=0.002) for k in range(n)])


def _jump_pos(a: Vec, b: Vec, p: float, h: float = 0.9) -> Vec:
    return _arc(a, b, ease(p), h)


S_EDGE = (START[0], TOP_START, START[2] - 0.55)
M_TOP = (METAL[0], TOP_PLAT, METAL[2])
W_TOP = (WOOD[0], TOP_PLAT, WOOD[2])


def _build_p01(scene: str, p: float, reg: SceneObjectRegistry) -> Cam:
    t = p * 2.0
    if scene in ("lava_choice", "countdown"):
        _world(reg, t, markers=True)
        reg.add("avatar_kamu", avatar(S_EDGE, yaw=PI, pose="stand" if scene == "lava_choice" else "think", t=t))
        if scene == "countdown":
            ang = -2.0 * PI * ease(p)
            reg.add("countdown_timer_3d", M(cy(0.34, 0.34, 0.06, "#F8FAFC", pos=(0, 0, 0), rot=(PI / 2, 0, 0), seg=28, emit=0.6).transformed(pos=(0.0, 2.15, 0.0)),
                                            ring_xy((0.0, 2.15, 0.035), 0.36, 0.035, "#EF4444", emit=2.6),
                                            tb([(0.0, 2.15, 0.06), (0.26 * math.sin(ang), 2.15 + 0.26 * math.cos(ang), 0.06)], 0.022, "#111827"),
                                            sp(0.04, "#EF4444", (0.0, 2.15, 0.07), emit=2.0)))
        return (0.35, 2.05, 3.9), (0.0, 0.95, -0.1), 58.0

    if scene == "jump_metal":
        _world(reg, t)
        pos = _jump_pos(S_EDGE, M_TOP, p)
        reg.add("avatar_kamu", avatar(pos, yaw=PI + 0.6, pose="jump", t=t))
        reg.add("jump_arc_trail", M([sp(0.035, "#FFFFFF", _arc(S_EDGE, M_TOP, ease(p) * k / 10.0, 0.9), emit=2.0, alpha=0.8) for k in range(1, 10)]))
        return (-3.6, 1.9, 4.8), (-0.8, 1.3, 1.0), 46.0

    if scene == "metal_hot":
        heat = 0.35 + 0.65 * ease(p)
        _world(reg, t, heat=heat)
        reg.add("avatar_kamu", avatar(M_TOP, yaw=0.3, pose="hot", t=t, blush=heat))
        reg.add("heat_waves_up", _heat_waves((METAL[0], TOP_PLAT + 0.05, METAL[2] + 0.45), 0.9, t, n=5, spread=0.9))
        reg.add("exclamation_mark", M(bx(0.07, 0.24, 0.07, "#EF4444", pos=(METAL[0] + 0.35, 2.25, METAL[2]), emit=2.4), sp(0.045, "#EF4444", (METAL[0] + 0.35, 2.05, METAL[2]), emit=2.4)))
        return (-3.6, 1.7, 2.4), (METAL[0], 1.2, 0.0), 42.0

    if scene == "feet_steam":
        heat = 1.0
        reg.add("hot_plate_surface", M(ground("#7F1D1D"), bx(2.4, 0.12, 1.6, "#EF4444", pos=(0, 0.06, 0), emit=2.0, rough=0.25),
                                       *[cy(0.07, 0.07, 0.03, "#FDE047", pos=(x, 0.135, z), seg=12, emit=3.0) for x in (-0.9, 0.9) for z in (-0.6, 0.6)]))
        lift = 0.06 * abs(math.sin(t * 12.0))
        reg.add("sneaker_closeup", M(bx(0.9, 0.12, 0.4, "#F8FAFC", pos=(0.0, 0.18 + lift, 0.0), bevel=0.05),
                                     bx(0.8, 0.3, 0.36, "#2563EB", pos=(-0.05, 0.39 + lift, 0.0), bevel=0.08),
                                     bx(0.36, 0.22, 0.3, "#1E3A8A", pos=(-0.2, 0.62 + lift, 0.0), bevel=0.05),
                                     *[tb([(0.05 + 0.1 * k, 0.5 + lift, -0.19), (0.05 + 0.1 * k, 0.5 + lift, 0.19)], 0.012, "#F8FAFC") for k in range(3)]))
        reg.add("smoke_puffs", M(*[smoke((-0.3 + 0.3 * k, 0.35 + 0.35 * ((t * 0.8 + k * 0.3) % 1.0), 0.25), 0.55, n=3, hx="#E2E8F0", alpha=0.7) for k in range(3)]))
        reg.add("hot_thermometer", _thermo((0.95, 0.3, -0.35), 0.95 * heat, s=1.1))
        return (0.6, 1.0, 1.9), (0.0, 0.4, 0.0), 44.0

    if scene == "jump_back":
        _world(reg, t, heat=0.9)
        pos = _jump_pos(M_TOP, (S_EDGE[0], S_EDGE[1], S_EDGE[2] + 0.1), p, 1.0)
        reg.add("avatar_kamu", avatar(pos, yaw=-0.6, pose="jump", t=t, blush=0.6))
        reg.add("sweat_drops", M([sp(0.04, "#7DD3FC", (pos[0] + 0.25 * math.cos(k * 1.3), pos[1] + 1.1 + 0.1 * math.sin(t * 6 + k), pos[2] + 0.25 * math.sin(k * 1.3)), emit=1.4) for k in range(5)]))
        reg.add("heat_waves_up", _heat_waves((METAL[0], TOP_PLAT + 0.05, METAL[2] + 0.45), 0.8, t, n=4, spread=0.8))
        return (-2.6, 3.0, 5.6), (-0.6, 1.2, 1.2), 46.0

    if scene == "why_metal":
        _world(reg, t, heat=0.6)
        reg.add("avatar_kamu", avatar(S_EDGE, yaw=PI + 0.5, pose="think", t=t))
        reg.add("question_mark_big", question_mark((METAL[0], 1.55, METAL[2]), 0.75))
        reg.add("heat_waves_up", _heat_waves((METAL[0], TOP_PLAT + 0.05, METAL[2] + 0.45), 0.6, t, n=4, spread=0.8))
        return (1.2, 2.2, 5.2), (-0.8, 1.2, 0.8), 44.0

    if scene == "metal_zoom":
        reg.add("lab_floor", ground("#1E293B"))
        reg.add("metal_slice_block", M(bx(1.2, 0.5, 1.0, "#A8B4C4", pos=(-0.2, 0.25, 0.0), rough=0.2, bevel=0.02),
                                       bx(0.5, 0.5, 1.0, "#A8B4C4", pos=(0.75 + 0.35 * ease(p), 0.25 + 0.15 * ease(p), 0.0), rough=0.2, bevel=0.02)))
        reg.add("atom_grid_preview", M([sp(0.035, "#64748B", (0.41, 0.06 + 0.095 * j, -0.42 + 0.095 * i), emit=0.3) for i in range(10) for j in range(5)]))
        reg.add("magnifier_lens", M(ring_xy((0.0, 0.0, 0.0), 0.42, 0.045, "#FACC15", emit=1.2).transformed(rot=(0, PI / 2, 0), pos=(0.7, 0.7, 0.2)),
                                    cy(0.4, 0.4, 0.02, "#BAE6FD", pos=(0, 0, 0), rot=(0, 0, PI / 2), seg=24, alpha=0.3).transformed(pos=(0.7, 0.7, 0.2)),
                                    bx(0.07, 0.5, 0.07, "#7C2D12", pos=(0.7, 0.1, 0.55), rot=(0.6, 0, 0))))
        return (2.4, 1.2, 1.6), (0.3, 0.4, 0.0), 42.0

    if scene in ("atoms_rows", "heat_pass", "chain", "electrons"):
        reg.add("lab_floor", ground("#0F172A"))
        front = {"atoms_rows": -1.0, "heat_pass": 0.0, "chain": ease(p), "electrons": 0.0}[scene]
        jit = {"atoms_rows": 0.008, "heat_pass": 0.03, "chain": 0.03, "electrons": 0.02}[scene]
        _lattice(reg, t, front=front, jitter=jit)
        if scene == "atoms_rows":
            bxx = -0.3
            reg.add("measure_bracket", M(tb([(bxx, 0.35, 0.48), (bxx + 0.3, 0.35, 0.48)], 0.016, "#FACC15", emit=2.4),
                                         tb([(bxx, 0.28, 0.48), (bxx, 0.42, 0.48)], 0.016, "#FACC15", emit=2.4),
                                         tb([(bxx + 0.3, 0.28, 0.48), (bxx + 0.3, 0.42, 0.48)], 0.016, "#FACC15", emit=2.4)))
        if scene in ("heat_pass", "chain"):
            reg.add("lava_heat_source", M(bx(2.2, 0.08, 1.2, "#F97316", pos=(0.0, 0.1, 0.0), emit=2.2), _heat_waves((0.0, 0.15, 0.45), 0.14, t, n=6, spread=1.6)))
        if scene == "heat_pass":
            reg.add("vibration_marks", M([tb([(-0.75 + 0.3 * i + 0.13 * math.cos(a), 0.35 + 0.13 * math.sin(a), 0.42) for a in [-0.8 + 0.2 * q for q in range(9)]], 0.01, "#FDE047", emit=2.6)
                                          for i in range(6)]))
        if scene == "chain":
            row = min(2, int(ease(p) * 3.0))
            reg.add("bump_arrows", M([arrow((-0.75 + 0.3 * i, 0.47 + 0.3 * row, 0.42), (-0.75 + 0.3 * i, 0.6 + 0.3 * row, 0.42), "#FDE047", 0.02, 2.6) for i in range(0, 6, 2)]))
            reg.add("top_surface_glow", bx(1.8, 0.03, 0.9, "#FCA5A5", pos=(0.0, 1.38, 0.0), emit=0.4 + 2.0 * ease(p), alpha=0.6))
        if scene == "electrons":
            els, trails = [], []
            for k in range(12):
                row, zz = k % 3, -0.3 + 0.3 * (k % 3)
                y = 0.5 + 0.3 * (k % 3)
                x = -0.9 + ((t * 1.6 + k * 0.29) % 1.0) * 1.8
                els.append(sp(0.065, "#22D3EE", (x, y, zz + 0.15), emit=3.6))
                trails.append(tb([(x - 0.34, y, zz + 0.15), (x - 0.04, y, zz + 0.15)], 0.022, "#A5F3FC", emit=2.6, alpha=0.75))
            reg.add("free_electrons", M(els))
            reg.add("electron_trails", M(trails))
            reg.add("heat_arrow_up", arrow((1.15, 0.35, 0.0), (1.15, 1.35, 0.0), "#EF4444", 0.05, 2.6))
        return (1.5, 1.3, 2.6), (0.0, 0.8, 0.0), 40.0

    if scene == "wood_zoom":
        reg.add("lab_floor", ground("#1E293B"))
        u = ease(p)
        reg.add("wood_plank_slice", M(bx(1.2, 0.4, 0.9, "#B45309", pos=(-0.25, 0.2, 0.0), rough=0.85), bx(0.5, 0.4, 0.9, "#B45309", pos=(0.7 + 0.35 * u, 0.2 + 0.12 * u, 0.0), rough=0.85)))
        reg.add("wood_grain_rings", M([ring_xy((0.0, 0.0, 0.0), 0.05 + 0.07 * k, 0.012, "#78350F").transformed(rot=(0, PI / 2, 0), pos=(0.36, 0.2, 0.0)) for k in range(4)]))
        reg.add("magnifier_lens_wood", M(ring_xy((0.0, 0.0, 0.0), 0.4, 0.045, "#FACC15", emit=1.2).transformed(rot=(0, PI / 2, 0), pos=(0.7, 0.62, 0.2)),
                                         bx(0.07, 0.5, 0.07, "#7C2D12", pos=(0.7, 0.05, 0.53), rot=(0.6, 0, 0))))
        return (2.3, 1.1, 1.6), (0.3, 0.35, 0.0), 42.0

    if scene in ("wood_cells", "air_slow"):
        reg.add("lab_floor", ground("#0F172A"))
        _wood_cells(reg, t)
        if scene == "air_slow":
            reg.add("lava_heat_source_dim", bx(2.0, 0.06, 1.2, "#F97316", pos=(0.0, 0.06, 0.0), emit=1.6))
            reg.add("slow_heat_dots", M([sp(0.05, "#F97316", (-0.55 + 0.36 * c, 0.15 + 0.18 * ease(p) + 0.02 * (c % 2), -0.3 + 0.31 * r), emit=2.6) for r in range(3) for c in range(4)]))
            reg.add("snail_slowpoke", _snail((-0.5 + 0.35 * ease(p), 0.09, 0.62), t))
        return (1.4, 1.5, 2.3), (0.0, 0.6, 0.1), 42.0

    if scene in ("jump_wood", "checkpoint"):
        _world(reg, t, heat=0.5 if scene == "jump_wood" else 0.2)
        if scene == "jump_wood":
            pos = _jump_pos(S_EDGE, W_TOP, min(1.0, p * 1.6), 0.9)
            reg.add("avatar_kamu", avatar(pos, yaw=0.4 if p > 0.6 else PI - 0.6, pose="cheer" if p > 0.6 else "jump", t=t))
            reg.add("green_check_safe", check_mark((WOOD[0] + 0.55, 2.0, WOOD[2] + 0.2), 0.32))
            reg.add("sparkle_stars", M([sp(0.04, "#FDE047", (WOOD[0] + 0.7 * math.cos(k * 0.9 + t), TOP_PLAT + 0.4 + 0.25 * (k % 3), WOOD[2] + 0.7 * math.sin(k * 0.9 + t)), emit=3.0) for k in range(8)]))
            return (3.8, 1.8, 4.2), (1.2, 1.2, 0.6), 44.0
        reg.add("avatar_kamu", avatar(W_TOP, yaw=0.3, pose="cheer", t=t))
        reg.add("checkpoint_flag", M(cy(0.03, 0.03, 1.4, "#F8FAFC", pos=(WOOD[0] + 0.45, TOP_PLAT + 0.7, WOOD[2] - 0.4), seg=8),
                                     bx(0.5, 0.3, 0.02, "#22C55E", pos=(WOOD[0] + 0.71, TOP_PLAT + 1.25 + 0.03 * math.sin(t * 6), WOOD[2] - 0.4), emit=1.4),
                                     cy(0.5, 0.5, 0.03, "#22C55E", pos=(WOOD[0], TOP_PLAT + 0.012, WOOD[2]), seg=24, emit=1.2, alpha=0.8)))
        _coins(reg, t, (WOOD[0] - 0.7, 1.9, WOOD[2]))
        reg.add("next_platforms", M([bx(0.9, 0.3, 0.9, c, pos=(WOOD[0] + 0.3 - 0.9 * k, 0.9 + 0.25 * k, -1.6 - 1.2 * k), bevel=0.04) for k, c in enumerate(("#F472B6", "#38BDF8", "#A3E635"))]))
        return (4.2, 3.4, 4.6), (0.8, 1.3, -0.6), 46.0

    if scene == "pan_kitchen":
        reg.add("kitchen_floor", ground("#FDE68A"))
        reg.add("kitchen_counter", M(bx(2.6, 0.9, 1.0, "#F8FAFC", pos=(0, 0.45, 0)), bx(2.7, 0.05, 1.1, "#94A3B8", pos=(0, 0.92, 0)),
                                     *[bx(0.4, 0.4, 0.02, "#BAE6FD" if (i + j) % 2 else "#E0F2FE", pos=(-1.2 + 0.42 * i, 1.2 + 0.42 * j, -0.52)) for i in range(7) for j in range(3)]))
        reg.add("stove_burner", M(bx(1.0, 0.08, 0.7, "#1F2937", pos=(-0.2, 0.98, 0.0)), ring_xz((-0.2, 1.03, 0.0), 0.22, 0.03, "#334155"),
                                  *[cy(0.03, 0.0, 0.1 + 0.03 * math.sin(t * 9 + k), "#3B82F6", pos=(-0.2 + 0.2 * math.cos(k * 0.785), 1.07, 0.2 * math.sin(k * 0.785)), seg=6, emit=3.0) for k in range(8)]))
        glow = 0.4 + 0.6 * ease(p)
        reg.add("cooking_pot_metal", M(cy(0.3, 0.3, 0.34, _mix_hex("#A8B4C4", "#F87171", 0.5 * glow), pos=(-0.2, 1.26, 0.0), seg=24, rough=0.2, emit=0.6 * glow),
                                       ring_xz((-0.2, 1.43, 0.0), 0.3, 0.02, "#CBD5E1")))
        reg.add("pot_wood_handle", bx(0.55, 0.06, 0.08, "#92400E", pos=(0.33, 1.36, 0.0), rough=0.85))
        reg.add("steam_wisps", smoke((-0.2, 1.65 + 0.1 * math.sin(t), 0.0), 0.55, n=4, hx="#F8FAFC", alpha=0.55))
        reg.add("hand_on_handle", M(bx(0.16, 0.1, 0.14, "#F2C29B", pos=(0.52, 1.39, 0.0), bevel=0.04), bx(0.22, 0.12, 0.14, "#2563EB", pos=(0.7, 1.4, 0.0)), check_mark((0.55, 1.65, 0.1), 0.12)))
        return (1.4, 1.9, 2.2), (0.0, 1.3, 0.0), 42.0

    if scene == "spoon_soup":
        reg.add("table_top", ground("#FEF3C7"))
        reg.add("soup_bowl", M(cy(0.42, 0.28, 0.24, "#F8FAFC", pos=(0, 0.12, 0), seg=28), cy(0.39, 0.39, 0.01, "#F97316", pos=(0, 0.22, 0), seg=28, emit=0.4),
                               *[bx(0.06, 0.03, 0.06, ("#F59E0B", "#22C55E")[k % 2], pos=(-0.2 + 0.1 * k, 0.235, 0.12 * math.sin(k)), rot=(0, k, 0)) for k in range(5)],
                               smoke((0.0, 0.45, 0.0), 0.4, n=3, hx="#F8FAFC", alpha=0.45)))
        hot = 0.4 + 0.6 * ease(p)
        sp_rot = (0.95, 0, 0)
        reg.add("metal_spoon_hot", M(bx(0.1, 0.035, 0.8, "#A8B4C4", pos=(0, 0, 0), rough=0.15).transformed(rot=sp_rot, pos=(-0.2, 0.5, 0.05)),
                                     bx(0.11, 0.04, 0.3, _mix_hex("#A8B4C4", "#EF4444", hot), pos=(0, 0, 0.27), emit=2.4 * hot).transformed(rot=sp_rot, pos=(-0.2, 0.5, 0.05)),
                                     sp(0.11, "#A8B4C4", (0, 0, 0)).transformed(scale=(1.0, 0.35, 1.3), pos=(-0.2, 0.2, -0.17)),
                                     _heat_waves((-0.2, 0.86, 0.4), 0.3, t, n=3, spread=0.18)))
        reg.add("wooden_spoon_cool", M(bx(0.11, 0.045, 0.8, "#B45309", pos=(0, 0, 0), rough=0.9).transformed(rot=sp_rot, pos=(0.2, 0.5, 0.05)),
                                       sp(0.12, "#B45309", (0, 0, 0)).transformed(scale=(1.0, 0.35, 1.3), pos=(0.2, 0.2, -0.17)),
                                       ring_xy((0.2, 0.86, 0.4), 0.11, 0.016, "#38BDF8", emit=2.6)))
        reg.add("temp_icons", M(_thermo((-0.62, 0.15, 0.2), 0.9, "#EF4444", 0.7), _thermo((0.62, 0.15, 0.2), 0.25, "#38BDF8", 0.7)))
        return (0.0, 1.0, 1.7), (0.0, 0.4, 0.0), 42.0

    if scene == "real_lava":
        reg.add("basalt_ground", ground("#1C1917"))
        rivers = []
        for k in range(4):
            pts = [(-2.5 + 0.35 * j, 0.02, -1.2 + 0.8 * k + 0.2 * math.sin(j * 0.9 + k)) for j in range(15)]
            rivers.append(tb(pts, 0.09 + 0.03 * (k % 2), "#F97316", emit=3.0))
        reg.add("real_lava_flow", M(rivers, cy(0.6, 0.6, 0.02, "#FB923C", pos=(0.0, 0.01, 0.0), seg=24, emit=3.2)))
        char = ease(p)
        reg.add("burning_plank", M([bx(0.2, 0.08, 0.9, _mix_hex("#B45309", "#1C1917", char), pos=(-0.22 + 0.22 * k, 0.06, 0.0), rough=0.9) for k in range(3)]))
        reg.add("plank_flames", M(flame((-0.2, 0.1, 0.0), 0.6 + 0.4 * char, t), flame((0.22, 0.1, 0.05), 0.5 + 0.4 * char, t + 0.5)))
        reg.add("smoke_column", smoke((0.0, 0.9, 0.0), 0.9, n=6, hx="#57534E", alpha=0.75))
        return (0.6, 2.6, 1.6), (0.0, 0.3, 0.0), 44.0

    if scene == "safety":
        reg.add("grass_field", ground("#4ADE80"))
        reg.add("campfire", M(*[bx(0.9, 0.14, 0.14, "#78350F", pos=(0.0, 0.08, -1.3), rot=(0, k * 1.05, 0)) for k in range(3)], flame((0.0, 0.1, -1.3), 1.6, t),
                              cy(0.6, 0.6, 0.01, "#FB923C", pos=(0.0, 0.012, -1.3), seg=20, emit=1.6, alpha=0.7),
                              *[sp(0.12, "#78716C", (0.55 * math.cos(k * 0.9), 0.07, -1.3 + 0.55 * math.sin(k * 0.9))) for k in range(7)]))
        reg.add("safety_fence", M(*[cy(0.04, 0.04, 0.7, "#B45309", pos=(-1.4 + 0.47 * k, 0.35, -0.5), seg=8) for k in range(7)],
                                  bx(3.0, 0.06, 0.05, "#FACC15", pos=(0.0, 0.55, -0.5)), bx(3.0, 0.06, 0.05, "#FACC15", pos=(0.0, 0.3, -0.5))))
        reg.add("stop_sign_ring", stop_ring((0.0, 1.2, -0.48), 0.25))
        reg.add("avatar_kamu", avatar((1.15, 0.0, 0.9), yaw=-0.5, pose="wave", t=t))
        return (-1.7, 1.7, 3.4), (0.3, 0.6, -0.5), 44.0

    if scene == "applause":
        reg.add("stage_floor", ground("#1E1B4B"))
        reg.add("winner_podium", M(bx(0.7, 0.6, 0.7, "#FACC15", pos=(0, 0.3, 0), bevel=0.04), bx(0.7, 0.4, 0.7, "#CBD5E1", pos=(-0.72, 0.2, 0), bevel=0.04),
                                   bx(0.7, 0.25, 0.7, "#F59E0B", pos=(0.72, 0.125, 0), bevel=0.04), ring_xz((0, 0.62, 0), 0.4, 0.02, "#FFFFFF", emit=2.4)))
        reg.add("avatar_kamu", avatar((0.0, 0.6, 0.0), yaw=0.0, pose="cheer", t=t))
        reg.add("confetti_burst", _confetti(t))
        reg.add("mini_choice_pair", M(bx(0.36, 0.06, 0.36, "#A8B4C4", pos=(-0.72, 0.43, 0.0)), tb([(-0.86, 0.6, 0.2), (-0.58, 0.88, 0.2)], 0.025, "#EF4444", emit=2.6),
                                      tb([(-0.58, 0.6, 0.2), (-0.86, 0.88, 0.2)], 0.025, "#EF4444", emit=2.6),
                                      *[bx(0.08, 0.05, 0.36, "#B45309", pos=(0.6 + 0.09 * k, 0.28, 0.0)) for k in range(3)], check_mark((0.74, 0.55, 0.2), 0.16)))
        return (0.0, 1.4, 3.4), (0.0, 0.8, 0.0), 40.0

    if scene == "cta":
        return cta_stage(reg, p, "p01")
    raise KeyError(scene)


SCENE_META[EP] = {
    "lava_choice": _m("hook_danger", ["avatar_kamu", "metal_plate_platform", "wood_plank_platform", "choice_marker_a", "choice_marker_b"], (0.0, 1.0, 0.0), lock_cam=True),
    "countdown": _m("countdown_choice", ["countdown_timer_3d", "metal_plate_platform", "wood_plank_platform", "avatar_kamu"], (0.0, 2.15, 0.0), lock_cam=True),
    "jump_metal": _m("story_action", ["avatar_kamu", "jump_arc_trail", "metal_plate_platform"], (METAL[0], TOP_PLAT, METAL[2] + 0.4)),
    "metal_hot": _m("fail_burn", ["avatar_kamu", "metal_plate_platform", "heat_waves_up", "exclamation_mark"], (METAL[0] - 0.35, TOP_PLAT, METAL[2] + 0.45)),
    "feet_steam": _m("fail_detail", ["sneaker_closeup", "smoke_puffs", "hot_plate_surface", "hot_thermometer"], (0.0, 0.18, 0.2)),
    "jump_back": _m("story_action", ["avatar_kamu", "sweat_drops", "start_block"], (START[0], TOP_START, START[2])),
    "why_metal": _m("rising_question", ["question_mark_big", "metal_plate_platform", "avatar_kamu"], (METAL[0], TOP_PLAT, METAL[2])),
    "metal_zoom": _m("reveal_cutaway", ["metal_slice_block", "magnifier_lens", "atom_grid_preview"], (0.7, 0.7, 0.2)),
    "atoms_rows": _m("reveal_detail", ["iron_atom_grid", "atom_bonds", "measure_bracket"], (0.15, 0.95, 0.3)),
    "heat_pass": _m("reveal_detail", ["iron_atom_grid", "lava_heat_source", "vibration_marks"], (0.15, 0.35, 0.3)),
    "chain": _m("reveal_detail", ["iron_atom_grid", "bump_arrows", "top_surface_glow"], (-0.15, 0.95, 0.3)),
    "electrons": _m("reveal_detail", ["iron_atom_grid", "free_electrons", "electron_trails", "heat_arrow_up"], (0.0, 0.8, 0.45)),
    "wood_zoom": _m("reveal_cutaway", ["wood_plank_slice", "wood_grain_rings", "magnifier_lens_wood"], (0.36, 0.2, 0.0)),
    "wood_cells": _m("reveal_detail", ["wood_cell_tubes", "air_pockets"], (-0.19, 0.6, -0.3)),
    "air_slow": _m("reveal_detail", ["slow_heat_dots", "snail_slowpoke", "wood_cell_tubes", "lava_heat_source_dim"], (-0.3, 0.4, 0.62)),
    "jump_wood": _m("relief_safe", ["avatar_kamu", "wood_plank_platform", "green_check_safe", "sparkle_stars"], (WOOD[0], TOP_PLAT, WOOD[2] + 0.5)),
    "checkpoint": _m("relief_checkpoint", ["checkpoint_flag", "star_coins", "avatar_kamu", "next_platforms"], (WOOD[0] + 0.71, TOP_PLAT + 1.25, WOOD[2] - 0.4)),
    "pan_kitchen": _m("real_life", ["cooking_pot_metal", "pot_wood_handle", "stove_burner", "hand_on_handle"], (0.33, 1.36, 0.0)),
    "spoon_soup": _m("real_life", ["soup_bowl", "metal_spoon_hot", "wooden_spoon_cool", "temp_icons"], (-0.18, 0.62, 0.25)),
    "real_lava": _m("boundary_check", ["real_lava_flow", "burning_plank", "plank_flames", "smoke_column"], (0.0, 0.1, 0.0)),
    "safety": _m("boundary_check", ["campfire", "safety_fence", "stop_sign_ring", "avatar_kamu"], (0.0, 0.6, -1.3)),
    "applause": _m("applause_stage", ["winner_podium", "avatar_kamu", "confetti_burst", "mini_choice_pair"], (0.0, 1.2, 0.0)),
    "cta": _m("cta_white_stage", ["cta_pedestal_p01", "white_subscribe_3d_p01", "cursor_click_hand_p01"], (0.0, 0.6, 0.0)),
}
_BUILDERS[EP] = _build_p01
