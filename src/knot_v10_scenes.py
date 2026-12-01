"""
Knot Theory V10 — 3D scene builders for Set B "Cuaca ekstrem" (`src/knot_v10_scenes.py`)

Same contract as `src/knot_v9_scenes.py` (one builder per (episode, scene), named objects in a
`SceneObjectRegistry`, builder camera (eye, target, fov), p in [0, 1] animates). Registers into the V9
`SCENE_META` / `_BUILDERS` tables so the V9 director, camera grammar and QA run unchanged.

Scale: HumanRigV3 person = 1.4 units tall (1 unit ~ 1.2 m).
  KT-W1 petir & pohon   KT-W2 genangan + kabel putus   KT-W3 pohon roboh
"""

from __future__ import annotations

import math
from typing import Dict

from src.knot_v6_objects import KitV6, SceneObjectRegistry
from src.knot_v8_scenes import (
    PI, Cam, M, Vec, _car, arrow, bx, check_mark, cta_stage, cy, ease, lerp, person, poll_stage,
    question_mark, ring_xy, ring_xz, smoke, sp, stop_ring, tb,
)
from src.knot_v9_scenes import _BUILDERS, _CTA, SCENE_META, _house, _m, _rain, ground
from src.renderer3d import Mesh

KAMU = "#0EA5E9"          # protagonist jacket colour, all V10 episodes
LAB = "#0B1120"


# =============================================================================
# Shared helpers
# =============================================================================
def _plus(c: Vec, s: float = 0.14, hx: str = "#F87171", emit: float = 2.8) -> Mesh:
    return M(bx(s, s * 0.28, s * 0.28, hx, pos=c, emit=emit, bevel=0.004), bx(s * 0.28, s, s * 0.28, hx, pos=c, emit=emit, bevel=0.004))


def _minus(c: Vec, s: float = 0.14, hx: str = "#60A5FA", emit: float = 2.8) -> Mesh:
    return bx(s, s * 0.28, s * 0.28, hx, pos=c, emit=emit, bevel=0.004)


_SEG = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abfgcd"}


def _digit(c: Vec, d: int, s: float = 0.3, hx: str = "#FACC15", emit: float = 2.8, yaw: float = 0.0) -> Mesh:
    """Seven-segment digit standing in the xy plane (optionally yawed), height s."""
    w, h, th = s * 0.55, s, s * 0.13
    seg = {"a": ((0, h / 2), (w, th)), "g": ((0, 0), (w, th)), "d": ((0, -h / 2), (w, th)),
           "f": ((-w / 2, h / 4), (th, h / 2)), "b": ((w / 2, h / 4), (th, h / 2)),
           "e": ((-w / 2, -h / 4), (th, h / 2)), "c": ((w / 2, -h / 4), (th, h / 2))}
    parts = [bx(sz[0], sz[1], th * 0.7, hx, pos=(o[0], o[1], 0.0), emit=emit, bevel=0.003) for o, sz in (seg[k] for k in _SEG[d])]
    return M(parts).transformed(rot=(0.0, yaw, 0.0), pos=c)


def _number(c: Vec, n: str, s: float = 0.3, hx: str = "#FACC15", yaw: float = 0.0) -> Mesh:
    gap = s * 0.8
    x0 = -gap * (len(n) - 1) / 2
    return M([_digit((c[0] + (x0 + gap * k) * math.cos(yaw), c[1], c[2] - (x0 + gap * k) * math.sin(yaw)), int(ch), s, hx, yaw=yaw)
              for k, ch in enumerate(n)])


def _bolt(a: Vec, b: Vec, seed: float = 0.0, jag: float = 0.28, n: int = 10, r: float = 0.035, prog: float = 1.0,
          core: str = "#FFFFFF", glow: str = "#C4B5FD", branches: int = 0) -> Mesh:
    """Zig-zag lightning channel from a to b, drawn up to `prog` of its length (with optional side branches)."""
    pts = []
    m_seg = max(1, int(round(n * max(0.05, min(1.0, prog)))))
    for k in range(m_seg + 1):
        u = k / n
        j = 0.0 if k in (0, n) else jag * math.sin(seed * 3.1 + k * 2.7)
        jz = 0.0 if k in (0, n) else jag * 0.6 * math.cos(seed * 1.7 + k * 3.3)
        pts.append((lerp(a[0], b[0], u) + j, lerp(a[1], b[1], u), lerp(a[2], b[2], u) + jz))
    parts = [tb(pts, r, core, emit=6.0, sides=6), tb(pts, r * 2.6, glow, emit=3.0, alpha=0.35, sides=6)]
    for bi in range(branches):
        idx = 2 + bi * 2
        if idx < len(pts) - 1:
            p0 = pts[idx]
            d = 1.0 if bi % 2 == 0 else -1.0
            p1 = (p0[0] + d * 0.45, p0[1] - 0.5, p0[2] + 0.15)
            p2 = (p1[0] + d * 0.25, p1[1] - 0.4, p1[2] - 0.1)
            parts.append(tb([p0, p1, p2], r * 0.6, core, emit=5.0, sides=5))
    return M(parts)


def _tip(a: Vec, b: Vec, prog: float) -> Vec:
    return (lerp(a[0], b[0], prog), lerp(a[1], b[1], prog), lerp(a[2], b[2], prog))


_CROWN = ((0.0, 0.0, 0.0, 1.25), (0.78, -0.18, 0.2, 0.85), (-0.72, -0.12, -0.15, 0.9), (0.1, 0.48, -0.3, 0.85),
          (-0.22, -0.22, 0.62, 0.8), (0.32, 0.12, -0.72, 0.8), (-0.5, 0.35, 0.35, 0.7))


def _tree_parts(h: float = 4.2, crown: float = 1.0, leaf: str = "#166534", bark: str = "#5B3A1E", roots_up: float = 0.0,
                hollow: float = 0.0, fungus: float = 0.0, dead: float = 0.0, thin: float = 1.0) -> Dict[str, Mesh]:
    """Big tree built at the origin (trunk along +y). Returns {'trunk', 'crown', 'roots'} meshes."""
    r0 = 0.3 * thin
    trunk = [cy(r0, r0 * 0.62, h * 0.62, bark, pos=(0, h * 0.31, 0), seg=14, rough=0.9)]
    for k in range(5):
        a = k * 1.256 + 0.3
        trunk.append(tb([(0, h * 0.48, 0), (0.55 * math.cos(a), h * 0.62, 0.55 * math.sin(a)), (0.95 * math.cos(a), h * 0.72, 0.95 * math.sin(a))], 0.06 * thin, bark, sides=6))
    if hollow > 0:
        trunk.append(cy(0.15 * hollow, 0.11 * hollow, 0.7, "#140C05", pos=(0, 0.55, r0 * 0.86), rot=(0.0, 0.0, 0.0), seg=10))
    if fungus > 0:
        for k in range(4):
            trunk.append(cy(0.13 * fungus, 0.1 * fungus, 0.035, ("#F59E0B", "#FDE68A", "#D97706", "#FBBF24")[k], pos=(r0 * 0.9 * math.cos(0.9 + k * 0.35), 0.45 + 0.18 * k, r0 * 0.9 * math.sin(0.9 + k * 0.35)), seg=12))
    cy0 = h * 0.8
    crown_parts = []
    for k, (dx, dy, dz, r) in enumerate(_CROWN):
        crown_parts.append(sp(r * crown, leaf if k % 2 == 0 else "#14532D", (dx * crown, cy0 + dy * crown, dz * crown), sub=2, rough=0.9))
    if dead > 0:
        for k in range(3):
            a = 2.2 + k * 0.6
            crown_parts.append(tb([(0.4 * math.cos(a), cy0 + 0.2, 0.4 * math.sin(a)), (1.4 * math.cos(a), cy0 + 0.9 + 0.2 * k, 1.4 * math.sin(a)),
                                   (1.9 * math.cos(a + 0.2), cy0 + 1.25 + 0.2 * k, 1.9 * math.sin(a + 0.2))], 0.045, "#A8A29E", sides=5))
    roots = []
    for k in range(7):
        a = k * 0.898
        roots.append(tb([(0.2 * math.cos(a), 0.32, 0.2 * math.sin(a)), (0.6 * math.cos(a), 0.06 + 0.3 * roots_up, 0.6 * math.sin(a)),
                         (1.05 * math.cos(a), -0.02 + 0.18 * roots_up, 1.05 * math.sin(a))], 0.075 * thin, bark, sides=6))
    return {"trunk": M(trunk), "crown": M(crown_parts), "roots": M(roots)}


def _tree(reg: SceneObjectRegistry, prefix: str, pos: Vec = (0.0, 0.0, 0.0), tilt: float = 0.0, yaw: float = 0.0, **kw) -> None:
    """Add <prefix>_trunk / _crown / _roots; tilt rotates about the base toward +x (positive = falls to +x)."""
    for key, mesh in _tree_parts(**kw).items():
        reg.add(f"{prefix}_{key}", mesh.transformed(rot=(0.0, yaw, -tilt), pos=pos))


def _tree_pt(local: Vec, pos: Vec = (0.0, 0.0, 0.0), tilt: float = 0.0) -> Vec:
    """World position of a tree-local point after tilting toward +x."""
    x, y, z = local
    c, s = math.cos(-tilt), math.sin(-tilt)
    return (pos[0] + x * c - y * s, pos[1] + x * s + y * c, pos[2] + z)


def _crouch(pos: Vec, yaw: float = 0.0, jacket: str = KAMU, s: float = 1.0) -> Mesh:
    """Lightning-crouch figure: feet together, knees up, head down, hands over the ears (faces +z)."""
    skin, pants = "#F2C7A5", "#1E293B"
    P = lambda x, y, z: (x * s, y * s, z * s)  # noqa: E731
    parts = []
    for sx in (-1, 1):
        parts += [bx(0.1 * s, 0.06 * s, 0.2 * s, "#111827", pos=P(0.06 * sx, 0.03, 0.04)),
                  tb([P(0.06 * sx, 0.06, 0.0), P(0.08 * sx, 0.42, 0.16)], 0.055 * s, pants),
                  tb([P(0.08 * sx, 0.42, 0.16), P(0.1 * sx, 0.44, -0.16)], 0.065 * s, pants),
                  tb([P(0.17 * sx, 0.78, 0.0), P(0.16 * sx, 0.8, 0.14), P(0.1 * sx, 0.9, 0.14)], 0.04 * s, jacket),
                  sp(0.045 * s, skin, P(0.1 * sx, 0.9, 0.14))]
    parts += [tb([P(0.0, 0.46, -0.14), P(0.0, 0.8, 0.02)], 0.15 * s, jacket, sides=10),
              sp(0.11 * s, skin, P(0.0, 0.9, 0.12), sub=2), sp(0.112 * s, "#3F2A14", P(0.0, 0.93, 0.08), sub=2)]
    return M(parts).transformed(rot=(0.0, yaw, 0.0), pos=pos)


def _xray_body(pos: Vec, stance: float = 0.32, hx: str = "#67E8F9") -> Mesh:
    """Translucent standing body, legs apart along x (stance = half distance between feet)."""
    a = 0.3
    parts = [sp(0.13, hx, (0.0, 1.27, 0.0), alpha=a, emit=0.6, sub=2), cy(0.18, 0.21, 0.5, hx, pos=(0.0, 0.92, 0.0), seg=12, alpha=a, emit=0.5),
             cy(0.15, 0.17, 0.14, hx, pos=(0.0, 0.62, 0.0), seg=12, alpha=a, emit=0.5)]
    for sx in (-1, 1):
        parts += [tb([(0.1 * sx, 0.6, 0.0), (stance * sx, 0.04, 0.0)], 0.065, hx, alpha=a, emit=0.5),
                  tb([(0.22 * sx, 1.12, 0.0), (0.3 * sx, 0.72, 0.05)], 0.045, hx, alpha=a, emit=0.5)]
    return M(parts).transformed(pos=pos)


def _clouds(c: Vec, n: int = 6, spread: float = 3.0, hx: str = "#334155", r: float = 1.0, emit: float = 0.0) -> Mesh:
    return M([sp(r * (0.9 + 0.25 * (k % 3)), hx, (c[0] - spread + 2 * spread * k / max(1, n - 1), c[1] + 0.25 * math.sin(k * 1.7), c[2] + 0.5 * math.cos(k * 2.3)),
                 sub=2, emit=emit, rough=0.95) for k in range(n)])


def _grass_tufts(n: int = 60, r0: float = 1.6, r1: float = 6.0, hx: str = "#4D7C0F", seed: float = 0.0) -> Mesh:
    out = []
    for k in range(n):
        a = k * 2.399 + seed
        rr = r0 + (r1 - r0) * ((k * 0.618) % 1.0)
        out.append(cy(0.035, 0.0, 0.2, hx, pos=(rr * math.cos(a), 0.1, rr * math.sin(a)), seg=5))
    return M(out)


def _motorbike(pos: Vec, yaw: float = 0.0, col: str = "#DC2626") -> Mesh:
    parts = [cy(0.26, 0.26, 0.09, "#111827", pos=(-0.5, 0.26, 0.0), rot=(PI / 2, 0, 0), seg=18),
             cy(0.26, 0.26, 0.09, "#111827", pos=(0.55, 0.26, 0.0), rot=(PI / 2, 0, 0), seg=18),
             cy(0.12, 0.12, 0.1, "#9CA3AF", pos=(-0.5, 0.26, 0.0), rot=(PI / 2, 0, 0), seg=12),
             cy(0.12, 0.12, 0.1, "#9CA3AF", pos=(0.55, 0.26, 0.0), rot=(PI / 2, 0, 0), seg=12),
             bx(0.75, 0.24, 0.26, col, pos=(0.0, 0.5, 0.0), bevel=0.06), bx(0.5, 0.08, 0.24, "#111827", pos=(-0.18, 0.66, 0.0), bevel=0.03),
             tb([(0.4, 0.5, 0.0), (0.55, 0.26, 0.0)], 0.03, "#6B7280"), tb([(0.38, 0.55, 0.0), (0.42, 0.85, 0.0)], 0.028, "#6B7280"),
             tb([(0.42, 0.85, -0.25), (0.42, 0.85, 0.25)], 0.022, "#111827"), sp(0.07, "#FEF3C7", (0.52, 0.72, 0.0), emit=1.5)]
    return M(parts).transformed(rot=(0.0, yaw, 0.0), pos=pos)


# =============================================================================
# KT-W1 — PETIR: berteduh di bawah pohon
# =============================================================================
KAMU_W1 = (0.62, 0.0, 0.48)
TREE_TOP = (0.0, 4.55, 0.0)
CLOUD_P = (-0.4, 6.4, -0.3)


def _w1_field(reg: SceneObjectRegistry, t: float, rain: float = 1.0, flash: float = 0.0, kamu: bool = True, tree: bool = True,
              startled: float = 0.0, tree_h: float = 4.2) -> None:
    reg.add("field_ground", ground("#2B4416"))
    reg.add("distant_hills", M([sp(1.0, "#1F3A24", (0, 0, 0), sub=2).transformed(scale=(7.0 + k, 2.4, 4.0), pos=(-16 + 10 * k, -0.6, -24 - 3 * (k % 2))) for k in range(4)]))
    reg.add("field_fence", M(*[bx(0.06, 0.6, 0.06, "#78350F", pos=(-7 + 0.7 * k, 0.3, -6.0)) for k in range(21)], bx(14.0, 0.05, 0.04, "#78350F", pos=(0, 0.5, -6.0))))
    reg.add("storm_clouds", M(_clouds((0.0, 7.4, -2.5), 9, 7.5, "#2E3646", 1.5, emit=0.6 * flash),
                              _clouds((0.0, 8.2, -5.5), 7, 9.0, "#1E2533", 1.8, emit=0.4 * flash)))
    _rain(reg, t, rain, box=(-5.0, 5.0, -4.0, 4.0), top=6.0)
    if tree:
        _tree(reg, "lone_tree", h=tree_h)
    if kamu:
        reg.add("kamu_sheltering", person(KAMU_W1, 0.35, 1.0, role="civilian_m", jacket=KAMU, startled=startled, t=t))


def _ground_rings(c: Vec, t: float, n: int = 6, r_max: float = 3.4, oid_mesh: bool = True) -> Mesh:
    cols = ("#FEF08A", "#FDE047", "#FACC15", "#F59E0B", "#F97316", "#EA580C")
    out = []
    for k in range(n):
        rr = (0.35 + r_max * ((k / n + t * 0.35) % 1.0))
        out.append(ring_xz((c[0], 0.03, c[2]), rr, 0.035, cols[k % len(cols)], emit=3.0 * (1.0 - rr / (r_max + 0.4)) + 0.4, alpha=0.9))
    return M(out)


def _build_w1(scene: str, p: float, reg: SceneObjectRegistry) -> Cam:
    t = p * 2.0
    u = ease(p)
    if scene == "tree_shelter":
        fl = 1.0 if (t * 3.0) % 1.0 > 0.55 else 0.3
        _w1_field(reg, t, 1.0, flash=fl)
        reg.add("lightning_bolt_far", _bolt((-1.4, 7.0, -1.6), (-1.9, 0.0, -2.0), seed=1.3, jag=0.4, prog=0.55 + 0.45 * fl, r=0.08, branches=3))
        return (2.4, 0.7, 4.2), (0.1, 1.9, 0.0), 50.0

    if scene == "leaves_dry":
        _w1_field(reg, t, 1.0)
        reg.add("dry_ground_patch", cy(1.55, 1.55, 0.012, "#7C4A1E", pos=(0, 0.007, 0), seg=36))
        reg.add("rain_curtain_edge", M([cy(0.007, 0.007, 0.55, "#BAE6FD", pos=(1.75 * math.cos(a), 0.3 + ((t * 2.2 + k * 0.37) % 1.0) * 2.8, 1.75 * math.sin(a)), seg=4, emit=1.8, alpha=0.85)
                                        for k, a in enumerate([q * 0.262 for q in range(24)])]))
        reg.add("raindrops_on_leaves", M([sp(0.04, "#E0F2FE", (1.05 * math.cos(k * 0.9), 2.95 + 0.1 * math.sin(k), 1.05 * math.sin(k * 0.9)), emit=1.6, alpha=0.9) for k in range(14)]))
        return (1.1, 1.1, 1.5), (0.0, 2.4, -0.4), 52.0

    if scene == "field_wide":
        _w1_field(reg, t, 0.8)
        reg.add("height_compare_bars", M(bx(0.09, 4.5 * (0.4 + 0.6 * u), 0.09, "#FACC15", pos=(-1.05, 2.25 * (0.4 + 0.6 * u), 0.6), emit=2.6),
                                         bx(0.09, 1.4, 0.09, "#38BDF8", pos=(1.25, 0.7, 1.0), emit=2.4), bx(0.09, 0.62, 0.09, "#38BDF8", pos=(2.75, 0.31, 0.5), emit=2.4)))
        reg.add("small_bushes", M(sp(0.42, "#3F6212", (2.75, 0.3, 0.2), sub=2), sp(0.36, "#365314", (-2.5, 0.28, 1.1), sub=2), sp(0.3, "#4D7C0F", (3.3, 0.22, -1.4), sub=2)))
        reg.add("field_grass_tufts", _grass_tufts(70, 1.7, 5.5))
        return (0.6, 5.0, 8.0), (0.0, 1.6, 0.0), 46.0

    if scene == "cloud_charge":
        fl = 0.5 + 0.5 * math.sin(t * 13.0)
        _w1_field(reg, t, 0.6, flash=fl * 0.5)
        tower = [sp(1.0, "#3B4252", (0, 0, 0), sub=2).transformed(scale=(1.6 - 0.12 * k, 0.9, 1.3), pos=(-1.0 + 0.15 * math.sin(k), 5.0 + 0.85 * k, -2.0)) for k in range(6)]
        tower.append(sp(1.0, "#4B5563", (0, 0, 0), sub=2).transformed(scale=(3.4, 0.45, 2.0), pos=(-0.6, 10.2, -2.0)))
        reg.add("storm_cloud_tower", M(tower))
        reg.add("charge_glow_flicker", M([sp(0.45, "#A78BFA", (-1.0 + 0.6 * math.cos(k * 2.1), 6.2 + 0.8 * k, -1.2), emit=2.0 + 2.5 * fl, alpha=0.55) for k in range(4)]))
        reg.add("intra_cloud_flash", _bolt((-2.4, 7.6, -1.0), (0.6, 7.0, -1.0), seed=2.2, jag=0.3, prog=0.4 + 0.6 * fl, r=0.04))
        return (3.2, 1.2, 6.0), (-0.5, 5.0, -1.0), 50.0

    if scene == "cloud_cut":
        reg.add("sky_lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 2.4, 0.03, "#A78BFA", emit=1.6)))
        reg.add("cloud_cutaway_shell", M(sp(1.0, "#94A3B8", (0, 0, 0), alpha=0.22, sub=2).transformed(scale=(2.3, 2.0, 1.6), pos=(0, 2.4, 0)),
                                         ring_xy((0, 2.4, 0.0), 2.0, 0.025, "#E2E8F0", emit=1.2)))
        reg.add("updraft_arrows", M([arrow((x, 0.7, 0.4), (x, 1.7 + 1.6 * u, 0.4), "#F97316", 0.04, 2.6) for x in (-0.9, 0.0, 0.9)]))
        reg.add("ice_crystals_small", M([cy(0.07, 0.07, 0.015, "#E0F2FE", pos=(-1.3 + 0.37 * (k % 8), 3.4 + 0.3 * (k // 8) + 0.1 * math.sin(t * 3 + k), 0.5), rot=(PI / 2, 0, 0), seg=6, emit=2.2) for k in range(16)]))
        reg.add("graupel_pellets", M([sp(0.1, "#CBD5E1", (-1.2 + 0.4 * (k % 7), 2.2 + 0.35 * (k // 7) - 0.4 * ((t + k * 0.1) % 1.0), 0.5), emit=0.6) for k in range(14)]))
        return (0.4, 2.5, 6.2), (0.0, 2.4, 0.0), 42.0

    if scene == "ice_collide":
        reg.add("sky_lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 1.6, 0.03, "#A78BFA", emit=1.4)))
        d = 0.9 - 0.85 * u
        reg.add("graupel_pellets_big", M(sp(0.42, "#CBD5E1", (-0.44 - d, 1.25 - 0.2 * u, 0.0), sub=2), sp(0.22, "#E0F2FE", (0.24 + d, 1.45 + 0.4 * u, 0.0), sub=2, emit=0.8)))
        reg.add("ice_crystals_small", M([cy(0.06, 0.06, 0.015, "#E0F2FE", pos=(-1.1 + 0.3 * k, 2.25 + 0.1 * math.sin(t * 4 + k), -0.3), rot=(PI / 2, 0, 0), seg=6, emit=2.2) for k in range(8)]))
        reg.add("collision_sparks", M([tb([(0.0, 1.35, 0.0), (0.32 * math.cos(a) * (0.3 + u), 1.35 + 0.32 * math.sin(a) * (0.3 + u), 0.1)], 0.014, "#FEF08A", emit=4.5) for a in [k * 0.785 for k in range(8)]]))
        reg.add("charge_signs", M(_plus((0.24 + d, 1.95 + 0.4 * u, 0.25), 0.18), _plus((0.24 + d + 0.25, 1.8 + 0.4 * u, 0.25), 0.14),
                                  _minus((-0.44 - d, 0.7 - 0.2 * u, 0.3), 0.2), _minus((-0.44 - d - 0.3, 0.85 - 0.2 * u, 0.3), 0.16)))
        return (0.3, 1.4, 3.2), (0.0, 1.4, 0.0), 36.0

    if scene == "charge_layers":
        reg.add("sky_lab_floor", ground("#14210F"))
        reg.add("cloud_negative_base", M(sp(1.0, "#334155", (0, 0, 0), sub=2).transformed(scale=(3.2, 0.6, 1.8), pos=(0, 4.6, 0)),
                                         *[_minus((-2.4 + 0.6 * k, 3.85, 0.9), 0.22) for k in range(9)]))
        reg.add("ground_positive_layer", M(bx(6.0, 0.05, 3.0, "#7F1D1D", pos=(0, 0.03, 0), emit=0.8, alpha=0.6),
                                           *[_plus((-2.4 + 0.6 * k, 0.25, 1.0), 0.22) for k in range(9)]))
        reg.add("electric_field_lines", M([tb([(x, 3.7 - 3.3 * j / 10.0, 1.2) for j in range(11)][: 2 + int(9 * u)], 0.012, "#C4B5FD", emit=2.2, alpha=0.8) for x in (-2.1, -0.9, 0.9, 2.1)]))
        _tree(reg, "lone_tree", h=3.0, crown=0.75)
        return (4.0, 2.4, 5.2), (0.0, 2.3, 0.0), 46.0

    if scene in ("leader_step", "streamer_tree", "strike"):
        fl = 1.0 if scene == "strike" else 0.25
        _w1_field(reg, t, 0.7, flash=fl, startled=1.0 if scene == "strike" else 0.0)
        reg.add("cloud_base_close", _clouds((-0.4, 6.6, -0.3), 4, 1.3, "#2E3646", 0.85, emit=0.8 * fl))
        a, b = CLOUD_P, (TREE_TOP[0], TREE_TOP[1] + 0.25, TREE_TOP[2])
        if scene == "leader_step":
            pr = 0.25 + 0.5 * u
            reg.add("stepped_leader", _bolt(a, b, seed=0.7, jag=0.3, prog=pr, branches=3, r=0.03))
            reg.add("leader_glow_tips", M([sp(0.09 + 0.03 * k, "#DDD6FE", _tip(a, b, pr), emit=3.5, alpha=0.6 - 0.2 * k) for k in range(2)]))
            return (2.6, 1.0, 5.6), (0.0, 3.6, 0.0), 46.0
        if scene == "streamer_tree":
            reg.add("stepped_leader", _bolt(a, b, seed=0.7, jag=0.3, prog=0.8, branches=3, r=0.03))
            reg.add("upward_streamer", M(_bolt(TREE_TOP, (0.05, TREE_TOP[1] + 0.25 + 0.55 * u, -0.05), seed=4.0, jag=0.06, n=4, r=0.022),
                                         _bolt((0.6, 4.0, 0.5), (0.65, 4.2 + 0.25 * u, 0.5), seed=5.0, jag=0.05, n=3, r=0.012, prog=u)))
            reg.add("tree_top_glow", sp(0.3 + 0.1 * math.sin(t * 10), "#C4B5FD", TREE_TOP, emit=3.0, alpha=0.45))
            return (2.0, 3.2, 3.6), (0.0, 4.4, 0.0), 42.0
        reg.add("main_strike_bolt", _bolt(a, TREE_TOP, seed=0.7, jag=0.3, r=0.06, branches=3))
        reg.add("strike_flash_sphere", sp(0.7 + 0.3 * math.sin(t * 20), "#FFFFFF", TREE_TOP, emit=5.0, alpha=0.35, sub=2))
        reg.add("bark_sparks", M([sp(0.035, "#FDE047", (0.4 * math.cos(k * 2.3) * (0.4 + ((t + k * 0.13) % 1.0)), 3.6 - 1.2 * ((t * 1.3 + k * 0.17) % 1.0), 0.4 * math.sin(k * 2.3) * (0.4 + ((t + k * 0.13) % 1.0))), emit=4.0) for k in range(16)]))
        return (2.4, 1.2, 4.6), (0.0, 3.0, 0.0), 46.0

    if scene == "trunk_current":
        reg.add("sky_lab_floor", ground("#1A2410"))
        reg.add("trunk_cutaway_wet", M(cy(0.62, 0.6, 2.4, "#5B3A1E", pos=(0, 1.2, 0), seg=24, rough=0.95),
                                       *[ring_xz((0, 2.41, 0), 0.12 + 0.11 * k, 0.012, "#A16207", emit=0.3) for k in range(5)],
                                       cy(0.58, 0.58, 0.01, "#D6A266", pos=(0, 2.402, 0), seg=24)))
        reg.add("water_film_bark", M([tb([(0.63 * math.cos(a), 2.35 - 2.3 * j / 8, 0.63 * math.sin(a) + 0.01 * math.sin(j * 1.7)) for j in range(9)], 0.018, "#7DD3FC", emit=1.4, alpha=0.75) for a in [-1.0 + 0.25 * q for q in range(9)]]))
        reg.add("current_dots_trunk", M([sp(0.045, "#FDE047", (0.67 * math.cos(a), 2.3 - 2.2 * ((t * 0.9 + k * 0.083) % 1.0), 0.67 * math.sin(a)), emit=4.0)
                                         for k, a in enumerate([-0.6 + 0.12 * q for q in range(12)])]))
        return (1.4, 1.7, 2.4), (0.0, 1.3, 0.0), 36.0

    if scene == "side_flash":
        _w1_field(reg, t, 0.8, flash=1.0, startled=1.0)
        reg.add("side_flash_arc", _bolt((0.16, 1.7, 0.12), (KAMU_W1[0] - 0.05, 1.25, KAMU_W1[2]), seed=2.0 + int(t * 6), jag=0.08, n=6, r=0.05))
        reg.add("flash_glow_body", M([ring_xz((KAMU_W1[0], 0.1 + 0.3 * k, KAMU_W1[2]), 0.32, 0.018, "#FDE047", emit=3.0, alpha=0.8) for k in range(4)]))
        reg.add("trunk_current_glow", tb([(0.0, 4.0, 0.0), (0.0, 2.6, 0.12), (0.12, 1.7, 0.14)], 0.05, "#FEF08A", emit=4.0, alpha=0.8))
        return (2.4, 0.7, 2.6), (0.3, 1.2, 0.2), 44.0

    if scene == "ground_ripple":
        _w1_field(reg, t, 0.5, flash=0.6, startled=1.0)
        reg.add("ground_current_rings", _ground_rings((0, 0, 0), t, 7, 3.6))
        reg.add("grass_scorch", M([tb([(0.3 * math.cos(a), 0.02, 0.3 * math.sin(a)), (1.2 * math.cos(a + 0.15), 0.02, 1.2 * math.sin(a + 0.15)), (2.0 * math.cos(a - 0.1), 0.02, 2.0 * math.sin(a - 0.1))], 0.04, "#1C1917", sides=4)
                                   for a in [k * 0.785 + 0.2 for k in range(8)]]))
        return (0.4, 7.5, 2.6), (0.2, 0.0, 0.2), 46.0

    if scene == "step_voltage":
        _w1_field(reg, t, 0.4, kamu=False, flash=0.4)
        kp = (1.15, 0.0, 0.2)
        reg.add("kamu_wide_stance", person(kp, PI / 2, 1.0, role="civilian_m", jacket=KAMU, walk=0.26, startled=0.8))
        reg.add("ground_current_rings", _ground_rings((0, 0, 0), t, 5, 1.7))
        fa, fb_ = (kp[0] - 0.24, 0.0, kp[2]), (kp[0] + 0.24, 0.0, kp[2])
        reg.add("foot_markers", M(ring_xz((fa[0], 0.04, fa[2]), 0.14, 0.02, "#EF4444", emit=3.0), ring_xz((fb_[0], 0.04, fb_[2]), 0.14, 0.02, "#38BDF8", emit=3.0)))
        reg.add("voltage_diff_bars", M(bx(0.08, 1.1 * (0.3 + 0.7 * u), 0.08, "#EF4444", pos=(fa[0] - 0.05, 0.55 * (0.3 + 0.7 * u), fa[2] + 0.5), emit=2.6),
                                       bx(0.08, 0.45 * (0.3 + 0.7 * u), 0.08, "#38BDF8", pos=(fb_[0] + 0.05, 0.225 * (0.3 + 0.7 * u), fb_[2] + 0.5), emit=2.6)))
        return (2.6, 1.2, 2.6), (1.0, 0.6, 0.0), 42.0

    if scene == "heart_path":
        reg.add("sky_lab_floor", M(ground(LAB), *[ring_xz((-1.5, 0.02, 0), 0.6 + 0.5 * k, 0.02, "#F59E0B", emit=1.6 - 0.25 * k) for k in range(5)]))
        reg.add("body_xray_outline", _xray_body((0.0, 0.0, 0.0), 0.32))
        path = [(-0.32, 0.04, 0.0), (-0.2, 0.35, 0.02), (-0.1, 0.62, 0.04), (0.04, 0.98, 0.08), (0.1, 0.62, 0.04), (0.2, 0.35, 0.02), (0.32, 0.04, 0.0)]
        dots = []
        for k in range(10):
            q = ((t * 0.7 + k * 0.1) % 1.0) * (len(path) - 1)
            i = min(len(path) - 2, int(q))
            f = q - i
            dots.append(sp(0.035, "#FEF08A", _tip(path[i], path[i + 1], f), emit=4.0))
        reg.add("current_path_line", M(tb(path, 0.025, "#FACC15", emit=3.2), *dots))
        beat = 1.0 + 0.12 * math.sin(t * 14.0)
        reg.add("heart_icon", M(sp(0.055 * beat, "#EF4444", (0.0, 1.02, 0.1), emit=2.6), sp(0.055 * beat, "#EF4444", (0.07, 1.02, 0.1), emit=2.6),
                                cy(0.085 * beat, 0.0, 0.11, "#EF4444", pos=(0.035, 0.95, 0.1), rot=(PI, 0, 0), seg=10, emit=2.6)))
        reg.add("ground_rings_under", M([ring_xz((0, 0.02, 0), 0.2 + 0.18 * k, 0.015, "#FDE047", emit=2.0) for k in range(3)]))
        return (0.5, 1.0, 3.2), (0.0, 0.75, 0.0), 40.0

    if scene == "fix_building":
        _w1_field(reg, t, 0.9, kamu=False, tree=False)
        hp = (0.0, 0.0, -3.4)
        reg.add("shelter_building", _house(hp, "#E2E8F0", "#1E3A8A", s=1.7, lit=1.0))
        reg.add("open_door_light", M(bx(0.5, 0.95, 0.02, "#FEF3C7", pos=(hp[0] - 0.6, 0.55, hp[2] + 1.13), emit=3.0), bx(0.9, 0.01, 1.2, "#FDE68A", pos=(hp[0] - 0.6, 0.012, hp[2] + 1.8), emit=1.2, alpha=0.5)))
        kz = -0.2 - 1.3 * u
        reg.add("kamu_running", person((-0.35, 0.0, kz), PI, 1.0, role="civilian_m", jacket=KAMU, walk=t * 1.6, t=t))
        reg.add("green_arrow_go", arrow((-0.45, 0.06, kz - 0.4), (-0.6, 0.06, hp[2] + 1.6), "#22C55E", 0.05, 2.8))
        return (0.7, 1.5, 2.0), (-0.3, 0.9, -2.6), 52.0

    if scene in ("car_cage", "tire_myth"):
        _w1_field(reg, t, 0.8, kamu=False, tree=False, flash=1.0 if scene == "car_cage" else 0.3)
        reg.add("wet_road_strip", bx(12.0, 0.02, 2.6, "#27272A", pos=(0, 0.01, 0), rough=0.3))
        if scene == "car_cage":
            reg.add("car_metal_body", _car((0.0, 0.0, 0.0), 0.0, "#1D4ED8", s=1.7))
            shell = [(0.1, 1.33, 0.0), (0.55, 1.28, 0.0), (0.95, 1.0, 0.0), (1.35, 0.72, 0.0), (1.58, 0.45, 0.0), (1.62, 0.12, 0.0), (1.7, 0.03, 0.0)]
            shell2 = [(0.1, 1.33, 0.0), (-0.45, 1.28, 0.0), (-0.95, 1.0, 0.0), (-1.4, 0.72, 0.0), (-1.55, 0.3, 0.0), (-1.62, 0.03, 0.0)]
            dots = [sp(0.04, "#FEF08A", _tip(shell[min(5, int(q))], shell[min(6, int(q) + 1)], q - int(q)), emit=4.0) for q in [((t * 0.9 + k * 0.17) % 1.0) * 6 for k in range(6)]]
            reg.add("current_on_shell", M(tb([(x, y, z + 0.84) for x, y, z in shell], 0.03, "#FACC15", emit=3.4), tb([(x, y, z + 0.84) for x, y, z in shell2], 0.03, "#FACC15", emit=3.4),
                                          *[d.transformed(pos=(0, 0, 0.84)) for d in dots]))
            reg.add("strike_on_roof", _bolt((0.3, 6.0, -0.2), (0.1, 1.34, 0.0), seed=3.3, jag=0.3, r=0.05, branches=2))
            reg.add("passengers_safe", M(sp(0.12, "#F2C7A5", (-0.25, 0.98, 0.25), sub=2), sp(0.12, "#F2C7A5", (0.35, 0.98, 0.25), sub=2), check_mark((0.05, 1.8, 0.9), 0.22)))
            return (2.6, 1.6, 4.0), (0.0, 1.0, 0.2), 44.0
        reg.add("car_tire_closeup", M(cy(0.62, 0.62, 0.38, "#111827", pos=(0, 0.62, 0), rot=(PI / 2, 0, 0), seg=28, rough=0.9),
                                      cy(0.36, 0.36, 0.4, "#9CA3AF", pos=(0, 0.62, 0), rot=(PI / 2, 0, 0), seg=20),
                                      *[bx(0.06, 0.04, 0.4, "#1F2937", pos=(0.63 * math.cos(a), 0.62 + 0.63 * math.sin(a), 0), rot=(0, 0, a)) for a in [k * 0.393 for k in range(16)]]))
        reg.add("myth_cross_mark", M(tb([(-0.3, 1.65, 0.3), (0.3, 2.25, 0.3)], 0.05, "#EF4444", emit=3.0), tb([(-0.3, 2.25, 0.3), (0.3, 1.65, 0.3)], 0.05, "#EF4444", emit=3.0)))
        reg.add("spark_gap_ground", _bolt((0.3, 0.62, 0.25), (0.75, 0.02, 0.3), seed=1.0 + int(t * 5), jag=0.08, n=5, r=0.025))
        reg.add("road_wet_patch", cy(0.9, 0.9, 0.012, "#38BDF8", pos=(0.4, 0.02, 0.4), seg=24, alpha=0.4, emit=0.3))
        return (0.6, 0.9, 2.5), (0.05, 0.9, 0.0), 36.0

    if scene == "open_field":
        _w1_field(reg, t, 0.8, kamu=False)
        kp = (2.6 + 1.2 * u, 0.0, 2.0 + 0.5 * u)
        reg.add("kamu_moving_away", person(kp, 1.0, 1.0, role="civilian_m", jacket=KAMU, walk=t * 1.6, t=t))
        reg.add("distance_arrow", arrow((0.8, 0.05, 0.6), (kp[0] - 0.3, 0.05, kp[2] - 0.2), "#22C55E", 0.05, 2.6))
        reg.add("low_ground_spot", M(sp(1.0, "#1A3A12", (0, 0, 0), sub=2).transformed(scale=(1.1, 0.04, 0.8), pos=(kp[0] + 0.6, 0.0, kp[2] + 0.7)),
                                     check_mark((kp[0] + 0.6, 0.6, kp[2] + 0.7), 0.2)))
        return (6.0, 4.4, 7.5), (1.6, 1.0, 1.0), 46.0

    if scene == "crouch":
        _w1_field(reg, t, 0.8, kamu=False, tree=False)
        reg.add("far_tree_bg", M(*_tree_parts(h=4.2).values()).transformed(pos=(-4.5, 0.0, -6.0)))
        reg.add("kamu_crouch", _crouch((0.0, 0.0, 0.0), 0.3))
        reg.add("feet_together_marker", M(ring_xz((0.0, 0.03, 0.0), 0.22, 0.02, "#22C55E", emit=3.0), check_mark((0.42, 0.25, 0.15), 0.12)))
        reg.add("hands_on_ears_icon", M([tb([(0.24 + 0.06 * k, 0.9 + 0.12 * math.sin(a), 0.1 + 0.12 * math.cos(a)) for a in [-0.9 + 0.3 * q for q in range(7)]], 0.012, "#E0F2FE", emit=2.4) for k in range(3)],
                                        stop_ring((0.5, 0.95, 0.15), 0.1)))
        if p > 0.5:
            reg.add("risk_warning_triangle", M(tb([(-0.55, 1.2, 0.0), (-0.15, 1.2, 0.0), (-0.35, 1.55, 0.0), (-0.55, 1.2, 0.0)], 0.025, "#FACC15", emit=2.8),
                                               bx(0.03, 0.14, 0.02, "#FACC15", pos=(-0.35, 1.36, 0.0), emit=2.8)))
        return (1.6, 0.8, 2.3), (0.0, 0.55, 0.0), 42.0

    if scene == "wait_30":
        reg.add("field_ground", ground("#2B4416"))
        reg.add("kamu_indoor_window", M(_house((-1.05, 0.0, -0.5), "#E2E8F0", "#1E3A8A", s=0.95, lit=1.0), sp(0.09, "#F2C7A5", (-0.85, 0.6, 0.15), sub=2)))
        hand = -2 * PI * u
        reg.add("clock_30_min", M(cy(0.62, 0.62, 0.06, "#F8FAFC", pos=(0.4, 1.7, 0.0), rot=(PI / 2, 0, 0), seg=32),
                                  ring_xy((0.4, 1.7, 0.035), 0.62, 0.03, "#1E293B"),
                                  *[bx(0.025, 0.08, 0.02, "#1E293B", pos=(0.4 + 0.52 * math.sin(k * PI / 6), 1.7 + 0.52 * math.cos(k * PI / 6), 0.04), rot=(0, 0, -k * PI / 6)) for k in range(12)],
                                  tb([(0.4, 1.7, 0.05), (0.4 + 0.45 * math.sin(-hand), 1.7 + 0.45 * math.cos(-hand), 0.05)], 0.022, "#EF4444", emit=1.5),
                                  *[sp(0.03, "#22C55E", (0.4 + 0.58 * math.sin(a), 1.7 + 0.58 * math.cos(a), 0.05), emit=2.6) for a in [PI * q / 12 for q in range(1 + int(12 * u))]],
                                  _number((0.4, 1.45, 0.06), "30", 0.18, "#0F172A")))
        cx = 1.25 + 0.5 * u
        reg.add("storm_moving_away", M(_clouds((cx, 2.9, -1.4), 4, 0.9, "#334155", 0.55), _bolt((cx, 2.6, -1.3), (cx + 0.2, 1.0, -1.3), seed=1.0, jag=0.15, n=6, r=0.02, prog=0.6)))
        reg.add("thunder_wave_rings", M([ring_xy((cx - 0.4, 2.4, -1.0), 0.3 + 0.35 * k + 0.2 * ((t * 2) % 1.0), 0.015, "#C4B5FD", emit=2.0, alpha=0.7 - 0.15 * k) for k in range(3)]))
        return (0.2, 1.5, 4.8), (0.2, 1.4, 0.0), 44.0

    if scene == "poll":
        tp = _tree_parts(h=4.2)
        left = M(M(*tp.values()).transformed(scale=0.14), _bolt((0.05, 1.05, 0.0), (0.0, 0.62, 0.0), seed=1.0, jag=0.05, n=4, r=0.012))
        right = _house((0.0, 0.0, 0.0), "#E2E8F0", "#1E3A8A", s=0.32, lit=1.0)
        return poll_stage(reg, p, ("poll_plinth_tree", "poll_plinth_house"), left, right)

    if scene == "cta":
        return cta_stage(reg, p, "w1")
    raise KeyError(scene)


_TC = (0.0, 3.4, 0.0)
SCENE_META["KT-W1"] = {
    "tree_shelter": _m("hook_danger", ["kamu_sheltering", "lone_tree_crown", "lone_tree_trunk", "lightning_bolt_far"], (KAMU_W1[0], 1.0, KAMU_W1[2])),
    "leaves_dry": _m("story_detail", ["lone_tree_crown", "dry_ground_patch", "rain_curtain_edge", "raindrops_on_leaves"], (0.0, 3.0, 0.4)),
    "field_wide": _m("story_wide", ["lone_tree_crown", "height_compare_bars", "small_bushes", "kamu_sheltering"], (0.0, 4.4, 0.0)),
    "cloud_charge": _m("rising_threat", ["storm_cloud_tower", "charge_glow_flicker", "intra_cloud_flash", "lone_tree_crown"], (-1.0, 6.6, -1.2)),
    "cloud_cut": _m("reveal_cutaway", ["cloud_cutaway_shell", "updraft_arrows", "ice_crystals_small", "graupel_pellets"], (0.0, 2.6, 0.5)),
    "ice_collide": _m("reveal_detail", ["graupel_pellets_big", "collision_sparks", "charge_signs", "ice_crystals_small"], (0.0, 1.35, 0.0)),
    "charge_layers": _m("reveal_detail", ["cloud_negative_base", "ground_positive_layer", "electric_field_lines", "lone_tree_crown"], (0.0, 3.9, 0.9)),
    "leader_step": _m("rising_threat", ["stepped_leader", "leader_glow_tips", "cloud_base_close", "lone_tree_crown"], (-0.2, 5.6, -0.2)),
    "streamer_tree": _m("rising_threat", ["upward_streamer", "stepped_leader", "tree_top_glow", "lone_tree_crown"], (0.0, 4.9, 0.0)),
    "strike": _m("fail_strike", ["main_strike_bolt", "strike_flash_sphere", "bark_sparks", "lone_tree_trunk"], TREE_TOP),
    "trunk_current": _m("reveal_detail", ["trunk_cutaway_wet", "water_film_bark", "current_dots_trunk"], (0.66, 1.4, 0.2)),
    "side_flash": _m("fail_sideflash", ["side_flash_arc", "kamu_sheltering", "flash_glow_body", "lone_tree_trunk"], (0.4, 1.45, 0.3)),
    "ground_ripple": _m("reveal_detail", ["ground_current_rings", "grass_scorch", "lone_tree_roots", "kamu_sheltering"], (1.6, 0.05, 0.6)),
    "step_voltage": _m("reveal_detail", ["kamu_wide_stance", "foot_markers", "voltage_diff_bars"], (1.15, 0.08, 0.2)),
    "heart_path": _m("fail_body", ["body_xray_outline", "current_path_line", "heart_icon", "ground_rings_under"], (0.035, 1.0, 0.1)),
    "fix_building": _m("fix_step", ["shelter_building", "open_door_light", "kamu_running", "green_arrow_go"], (-0.6, 0.6, -2.3)),
    "car_cage": _m("fix_step", ["car_metal_body", "current_on_shell", "strike_on_roof", "passengers_safe"], (0.55, 1.28, 0.84)),
    "tire_myth": _m("fix_step", ["car_tire_closeup", "myth_cross_mark", "spark_gap_ground", "road_wet_patch"], (0.0, 0.95, 0.2)),
    "open_field": _m("fix_step", ["kamu_moving_away", "distance_arrow", "low_ground_spot", "lone_tree_crown"], (3.2, 1.0, 2.25)),
    "crouch": _m("fix_step", ["kamu_crouch", "feet_together_marker", "hands_on_ears_icon"], (0.0, 0.06, 0.05)),
    "wait_30": _m("boundary_check", ["clock_30_min", "storm_moving_away", "thunder_wave_rings", "kamu_indoor_window"], (0.4, 1.7, 0.06)),
    "poll": _m("ab_poll_stage", ["poll_plinth_tree", "poll_plinth_house"], (0.0, 0.8, 0.0)),
    "cta": _CTA("w1"),
}
_BUILDERS["KT-W1"] = _build_w1


# =============================================================================
# KT-W2 — GENANGAN + KABEL PUTUS (tegangan langkah)
# =============================================================================
W_END = (0.35, 0.03, 0.45)         # live wire end lying in the puddle
PUD = (0.1, 0.0, 0.5)              # puddle centre
POLE_L = (-2.8, 0.0, -2.0)
POLE_R = (3.4, 0.0, -2.0)
POLE_H = 4.2
_VCOLS = ("#EF4444", "#F97316", "#F59E0B", "#FACC15", "#A3E635", "#22C55E")


def _pole(base: Vec, h: float = POLE_H, tilt: float = 0.0) -> Mesh:
    x, y, z = base
    return M(cy(0.08, 0.06, h, "#78716C", pos=(x, h / 2, z), seg=10, rot=(0, 0, tilt)),
             bx(1.1, 0.07, 0.08, "#57534E", pos=(x - h * math.sin(tilt), h - 0.25, z)),
             *[cy(0.035, 0.035, 0.09, "#E5E7EB", pos=(x - h * math.sin(tilt) + dx, h - 0.17, z), seg=8) for dx in (-0.45, 0.0, 0.45)])


def _puddle(c: Vec = PUD, s: float = 1.0, hx: str = "#38BDF8", alpha: float = 0.55, emit: float = 0.25) -> Mesh:
    return M(cy(1.0, 1.0, 0.012, hx, pos=(0, 0, 0), seg=32, alpha=alpha, emit=emit).transformed(scale=(1.45 * s, 1.0, 0.95 * s), pos=(c[0], 0.012, c[2])),
             cy(1.0, 1.0, 0.012, hx, pos=(0, 0, 0), seg=24, alpha=alpha, emit=emit).transformed(scale=(0.7 * s, 1.0, 0.6 * s), pos=(c[0] - 1.1 * s, 0.012, c[2] + 0.35 * s)))


def _live_wire(end: Vec = W_END, top: Vec = (POLE_L[0] + 0.45, POLE_H - 0.17, POLE_L[2]), sag: float = 1.0) -> Mesh:
    mid = (lerp(top[0], end[0], 0.55), lerp(top[1], end[1], 0.55) - 0.6 * sag, lerp(top[2], end[2], 0.55))
    pts = [top, ((top[0] + mid[0]) / 2, (top[1] + mid[1]) / 2 - 0.15 * sag, (top[2] + mid[2]) / 2), mid,
           ((mid[0] + end[0]) / 2, max(0.06, (mid[1] + end[1]) / 2 - 0.3 * sag), (mid[2] + end[2]) / 2), (end[0] - 0.25, 0.04, end[2] - 0.05), end]
    return M(tb(pts, 0.025, "#111827", sides=6), cy(0.02, 0.02, 0.08, "#B45309", pos=(end[0] + 0.04, end[1], end[2]), rot=(0, 0, PI / 2), seg=6, emit=0.6))


def _street(reg: SceneObjectRegistry, t: float, rain: float = 0.25, wire: bool = True, night: bool = False) -> None:
    reg.add("wet_street_ground", ground("#3F3F46" if not night else "#27272A"))
    reg.add("road_asphalt", M(bx(16.0, 0.02, 3.6, "#27272A", pos=(0, 0.01, 0.2), rough=0.25), *[bx(0.9, 0.012, 0.1, "#E5E7EB", pos=(-6.5 + 1.8 * k, 0.025, -0.9)) for k in range(8)]))
    reg.add("sidewalk_curb", M(bx(16.0, 0.14, 1.2, "#A8A29E", pos=(0, 0.07, 2.6)), bx(16.0, 0.14, 1.0, "#A8A29E", pos=(0, 0.07, -2.1))))
    reg.add("houses_row_street", M([_house((-6.0 + 3.0 * k, 0.14, -4.0), ("#FDE68A", "#BFDBFE", "#FBCFE8", "#D9F99D", "#FED7AA")[k], ("#B91C1C", "#7C2D12", "#9A3412", "#1E3A8A", "#B91C1C")[k], s=1.3, lit=1.0 if night else 0.0) for k in range(5)]))
    reg.add("utility_pole_left", _pole(POLE_L))
    reg.add("utility_pole_right", _pole(POLE_R))
    reg.add("intact_wires", M(*[tb([(POLE_L[0] + dx, POLE_H - 0.17, POLE_L[2]), (0.3, POLE_H - 0.6, POLE_L[2]), (POLE_R[0] + dx, POLE_H - 0.17, POLE_R[2])], 0.012, "#111827", sides=5) for dx in (0.0, 0.45)]))
    reg.add("puddle_water", _puddle())
    if wire:
        reg.add("broken_wire_in_puddle", _live_wire())
    if rain > 0:
        _rain(reg, t, rain, box=(-4.0, 4.0, -3.0, 3.0), top=4.5)


def _vrings(c: Vec = W_END, n: int = 6, r_max: float = 2.4, y: float = 0.035, pulse: float = 0.0) -> Mesh:
    return M([ring_xz((c[0], y, c[2]), 0.22 + (r_max - 0.22) * k / (n - 1), 0.03 + 0.01 * (k == 0), _VCOLS[k], emit=3.0 - 0.3 * k + pulse, alpha=0.9) for k in range(n)])


def _fallen(pos: Vec, yaw: float = 0.0) -> Mesh:
    return person((0.0, 0.0, 0.0), 0.0, 1.0, role="civilian_m", jacket=KAMU, startled=1.0).transformed(rot=(-PI / 2, yaw, 0.0), pos=(pos[0], 0.12, pos[2]))


def _shock_zz(c: Vec, r: float, t: float, n: int = 6, hx: str = "#FDE047") -> Mesh:
    out = []
    for k in range(n):
        a = k * 2 * PI / n + t * 3.0
        p0 = (c[0] + r * math.cos(a), c[1] + 0.1 * math.sin(k), c[2] + r * math.sin(a))
        out.append(tb([p0, (p0[0] + 0.08, p0[1] + 0.12, p0[2]), (p0[0] - 0.04, p0[1] + 0.2, p0[2] + 0.05), (p0[0] + 0.06, p0[1] + 0.32, p0[2])], 0.014, hx, emit=4.0, sides=4))
    return M(out)


def _build_w2(scene: str, p: float, reg: SceneObjectRegistry) -> Cam:
    t = p * 2.0
    u = ease(p)
    if scene == "puddle_wire":
        _street(reg, t, 0.3)
        reg.add("danger_glow_ring", M([ring_xz((W_END[0], 0.03, W_END[2]), 0.25 + 0.3 * k + 0.12 * math.sin(t * 4), 0.02, "#FACC15", emit=2.2 - 0.5 * k, alpha=0.7) for k in range(3)]))
        reg.add("kamu_walker", person((-2.2 + 0.5 * u, 0.0, 1.5), 1.25, 1.0, role="civilian_m", jacket=KAMU, walk=t, t=t))
        return (-0.6, 0.45, 3.2), (-0.2, 0.5, 0.6), 48.0

    if scene == "wire_snap":
        _street(reg, t, 0.9, wire=False, night=True)
        top = (POLE_L[0] + 0.45, POLE_H - 0.17, POLE_L[2])
        brk = (-0.9, POLE_H - 0.45, POLE_L[2])
        fall_end = (lerp(brk[0], W_END[0], u), lerp(brk[1], W_END[1], u), lerp(brk[2], W_END[2], u))
        reg.add("falling_wire", M(tb([top, ((top[0] + brk[0]) / 2, brk[1] - 0.05, top[2]), brk], 0.02, "#111827", sides=5),
                                  tb([brk, ((brk[0] + fall_end[0]) / 2 - 0.2, (brk[1] + fall_end[1]) / 2 - 0.4 * u, (brk[2] + fall_end[2]) / 2), fall_end], 0.02, "#111827", sides=5)))
        reg.add("snap_spark_burst", M([tb([brk, (brk[0] + 0.3 * math.cos(a) * (0.4 + u), brk[1] + 0.3 * math.sin(a) * (0.4 + u), brk[2] + 0.1)], 0.016, "#FEF08A", emit=4.5) for a in [k * 0.785 + t for k in range(8)]],
                                      sp(0.12, "#FFFFFF", brk, emit=5.0, alpha=0.7)))
        reg.add("wind_streaks", M([tb([(-4.0 + ((t * 3 + k * 0.29) % 1.0) * 8.0, 2.4 + 0.25 * k, -1.2 + 0.2 * (k % 3)), (-3.2 + ((t * 3 + k * 0.29) % 1.0) * 8.0, 2.45 + 0.25 * k, -1.2 + 0.2 * (k % 3))], 0.012, "#E2E8F0", emit=1.8, alpha=0.7) for k in range(9)]))
        return (1.6, 2.0, 3.4), (-1.6, 3.0, -1.8), 46.0

    if scene == "street_walk":
        _street(reg, t, 0.15)
        reg.add("kamu_walker", person((-2.6 + 0.9 * u, 0.0, 1.3), 1.25, 1.0, role="civilian_m", jacket=KAMU, walk=t, t=t))
        reg.add("school_backpack", bx(0.26, 0.32, 0.14, "#F59E0B", pos=(-2.6 + 0.9 * u - 0.16, 0.95, 1.3 - 0.05), rot=(0, 1.25, 0), bevel=0.04))
        return (-0.4, 4.2, 5.4), (-0.8, 0.5, 0.8), 46.0

    if scene == "quiet_water":
        _street(reg, t, 0.0, wire=False)
        reg.add("wire_end_submerged", M(tb([(W_END[0] - 0.9, 0.05, W_END[2] - 0.1), (W_END[0] - 0.4, 0.03, W_END[2] - 0.04), W_END], 0.028, "#111827", sides=8),
                                        *[tb([W_END, (W_END[0] + 0.1, 0.02 + 0.015 * math.sin(k), W_END[2] + 0.03 * (k - 3))], 0.005, "#D97706", sides=4, emit=0.4) for k in range(7)]))
        reg.add("calm_ripple_rings", M([ring_xz((W_END[0] + 0.1, 0.026, W_END[2]), 0.12 + 0.12 * k + 0.05 * ((t * 0.5) % 1.0), 0.006, "#E0F2FE", emit=0.8, alpha=0.5) for k in range(4)]))
        reg.add("floating_leaves", M([bx(0.09, 0.006, 0.05, ("#65A30D", "#CA8A04", "#4D7C0F")[k % 3], pos=(W_END[0] - 0.5 + 0.25 * k, 0.03, W_END[2] + 0.25 * math.sin(k * 1.7)), rot=(0, k * 1.1 + 0.1 * t, 0)) for k in range(5)]))
        return (1.0, 0.45, 1.5), (0.25, 0.05, 0.45), 34.0

    if scene == "water_cut":
        _street(reg, t, 0.0)
        reg.add("xray_grid_plane", M(*[bx(4.0, 0.006, 0.012, "#0EA5E9", pos=(0.1, 0.03, -1.4 + 0.25 * k), emit=1.2, alpha=0.6) for k in range(14)],
                                     *[bx(0.012, 0.006, 3.4, "#0EA5E9", pos=(-1.9 + 0.25 * k, 0.03, 0.3), emit=1.2, alpha=0.6) for k in range(17)]))
        reg.add("current_flow_lines", M([tb([(W_END[0] + rr * math.cos(a), 0.04, W_END[2] + rr * math.sin(a)) for rr in [0.1 + (0.3 + 1.3 * u) * j / 6 for j in range(7)]], 0.014, "#FACC15", emit=3.2) for a in [k * 0.524 for k in range(12)]]))
        reg.add("water_ions", M([(_plus if k % 2 else _minus)((W_END[0] + (0.4 + 0.12 * k) * math.cos(k * 1.3 + t), 0.12, W_END[2] + (0.4 + 0.12 * k) * math.sin(k * 1.3 + t)), 0.08,
                                                              "#F87171" if k % 2 else "#60A5FA") for k in range(12)]))
        return (0.9, 2.2, 2.8), (0.3, 0.1, 0.45), 42.0

    if scene in ("voltage_rings", "rings_fade"):
        _street(reg, t, 0.0)
        reg.add("voltage_rings", _vrings(pulse=0.4 * math.sin(t * 6)))
        if scene == "voltage_rings":
            reg.add("voltage_meter_post", M(bx(0.1, 1.4, 0.1, "#1E293B", pos=(W_END[0] + 0.2, 0.7, W_END[2] - 0.35)),
                                            *[bx(0.16, 0.18, 0.12, _VCOLS[5 - k], pos=(W_END[0] + 0.2, 0.15 + 0.22 * k, W_END[2] - 0.29), emit=2.4 if k < 1 + int(5 * u) else 0.1) for k in range(6)]))
            return (0.6, 6.0, 2.2), (0.3, 0.0, 0.45), 46.0
        reg.add("voltage_staircase", M([bx(0.32, 1.3 - 0.21 * k, 0.32, _VCOLS[k], pos=(W_END[0] + 0.22 + 0.4 * k, (1.3 - 0.21 * k) * 0.5 * (0.3 + 0.7 * u), W_END[2] + 0.9),
                                           emit=1.4).transformed(scale=(1.0, 0.3 + 0.7 * u, 1.0), pos=(0, 0, 0)) for k in range(6)]))
        return (3.6, 1.6, 3.6), (1.2, 0.5, 0.8), 44.0

    if scene in ("wide_step", "leg_path"):
        _street(reg, t, 0.0)
        reg.add("voltage_rings", _vrings())
        kp = (W_END[0] + 1.3, 0.0, W_END[2])
        if scene == "wide_step":
            reg.add("kamu_wide_step", person(kp, -PI / 2, 1.0, role="civilian_m", jacket=KAMU, walk=0.26, startled=0.3 + 0.7 * u))
            reg.add("foot_ring_highlights", M(sp(0.09, "#EF4444", (kp[0] - 0.25, 0.05, kp[2]), emit=3.0, alpha=0.8), sp(0.09, "#22C55E", (kp[0] + 0.25, 0.05, kp[2]), emit=3.0, alpha=0.8),
                                              ring_xz((kp[0] - 0.25, 0.05, kp[2]), 0.16, 0.025, "#EF4444", emit=3.0), ring_xz((kp[0] + 0.25, 0.05, kp[2]), 0.16, 0.025, "#22C55E", emit=3.0)))
            return (kp[0] + 0.6, 0.9, 3.0), (kp[0] - 0.2, 0.6, W_END[2]), 44.0
        legs = [tb([(kp[0] - 0.08, 0.62, kp[2]), (kp[0] - 0.25, 0.04, kp[2])], 0.07, "#67E8F9", alpha=0.35, emit=0.5),
                tb([(kp[0] + 0.08, 0.62, kp[2]), (kp[0] + 0.25, 0.04, kp[2])], 0.07, "#67E8F9", alpha=0.35, emit=0.5),
                cy(0.16, 0.18, 0.2, "#67E8F9", pos=(kp[0], 0.7, kp[2]), seg=12, alpha=0.35, emit=0.5)]
        reg.add("legs_xray", M(legs))
        reg.add("leg_current_arrows", M(arrow((kp[0] - 0.25, 0.08, kp[2] + 0.1), (kp[0] - 0.09, 0.6, kp[2] + 0.1), "#FACC15", 0.025, 3.2),
                                        arrow((kp[0] - 0.06, 0.66, kp[2] + 0.1), (kp[0] + 0.06, 0.66, kp[2] + 0.1), "#FACC15", 0.025, 3.2),
                                        arrow((kp[0] + 0.09, 0.6, kp[2] + 0.1), (kp[0] + 0.25, 0.08, kp[2] + 0.1), "#FACC15", 0.025, 3.2)))
        reg.add("foot_contact_glow", M(sp(0.1, "#EF4444", (kp[0] - 0.25, 0.04, kp[2]), emit=3.0, alpha=0.7), sp(0.1, "#22C55E", (kp[0] + 0.25, 0.04, kp[2]), emit=3.0, alpha=0.7)))
        return (kp[0] + 0.3, 0.55, kp[2] + 1.7), (kp[0], 0.4, kp[2]), 36.0

    if scene in ("fall", "body_bridge"):
        _street(reg, t, 0.0)
        reg.add("voltage_rings", _vrings())
        fp = (W_END[0] + 1.15, 0.0, W_END[2])
        reg.add("kamu_fallen", _fallen(fp, PI / 2))
        if scene == "fall":
            reg.add("splash_droplets", M([sp(0.035, "#BAE6FD", (fp[0] + 0.5 * math.cos(k * 0.9) * (0.3 + u), 0.05 + 0.5 * math.sin(PI * min(1.0, u + k * 0.03)), fp[2] + 0.5 * math.sin(k * 0.9) * (0.3 + u)), emit=1.2) for k in range(14)]))
            reg.add("shock_zigzags", _shock_zz((fp[0], 0.15, fp[2]), 0.55, t))
            return (fp[0] + 1.2, 0.7, fp[2] + 1.8), (fp[0], 0.2, fp[2]), 42.0
        reg.add("chest_current_path", M(tb([(fp[0] - 0.7, 0.16, fp[2]), (fp[0] - 0.1, 0.2, fp[2]), (fp[0] + 0.35, 0.18, fp[2]), (fp[0] + 0.7, 0.14, fp[2])], 0.03, "#FACC15", emit=3.4),
                                        sp(0.09 * (1 + 0.15 * math.sin(t * 14)), "#EF4444", (fp[0] - 0.15, 0.24, fp[2]), emit=3.0)))
        return (fp[0] + 0.4, 3.6, fp[2] + 2.0), (fp[0] - 0.2, 0.0, fp[2]), 44.0

    if scene == "helper":
        _street(reg, t, 0.0)
        reg.add("voltage_rings", _vrings())
        fp = (W_END[0] + 1.15, 0.0, W_END[2])
        reg.add("kamu_fallen", _fallen(fp, PI / 2))
        hp = (fp[0] + 1.25, 0.0, fp[2] + 0.1)
        reg.add("friend_helper", person(hp, -PI / 2, 1.0, role="civilian_f", jacket="#DB2777", point=1.0, startled=u))
        reg.add("helper_shock_arc", M(_shock_zz((hp[0] - 0.45, 0.7, hp[2]), 0.25, t, 5), tb([(hp[0] - 0.5, 0.75, hp[2]), (fp[0] + 0.75, 0.2, fp[2])], 0.02, "#FDE047", emit=4.0)))
        return (hp[0] + 0.6, 0.45, hp[2] + 2.4), (fp[0] + 0.7, 0.6, fp[2]), 46.0

    if scene == "fix_stop":
        _street(reg, t, 0.1)
        reg.add("stop_hand_sign", M(cy(0.42, 0.42, 0.04, "#EF4444", pos=(-0.6, 1.4, 1.2), rot=(PI / 2, 0, 0), seg=8, emit=1.4),
                                    bx(0.32, 0.36, 0.05, "#F8FAFC", pos=(-0.6, 1.38, 1.23), emit=1.0),
                                    *[bx(0.06, 0.14, 0.05, "#F8FAFC", pos=(-0.72 + 0.08 * k, 1.62, 1.23), emit=1.0) for k in range(4)]))
        reg.add("kamu_hand_pov", M(sp(0.07, "#F2C7A5", (-0.9, 0.95, 2.2), sub=2), tb([(-1.2, 0.8, 2.6), (-0.9, 0.93, 2.2)], 0.05, KAMU)))
        return (-1.2, 1.25, 3.4), (-0.2, 0.5, 0.3), 52.0

    if scene == "fix_distance":
        _street(reg, t, 0.0)
        reg.add("safe_distance_ring", ring_xz((W_END[0], 0.04, W_END[2]), 3.6 * (0.4 + 0.6 * u), 0.05, "#22C55E", emit=3.0))
        reg.add("distance_ruler", M(tb([(W_END[0], 0.05, W_END[2] + 0.1), (W_END[0] + 3.6, 0.05, W_END[2] + 0.1)], 0.02, "#F8FAFC", emit=2.0),
                                    *[bx(0.025, 0.012, 0.18, "#F8FAFC", pos=(W_END[0] + 0.36 * k, 0.05, W_END[2] + 0.1), emit=2.0) for k in range(11)],
                                    _number((W_END[0] + 1.8, 0.5, W_END[2] + 0.4), "10", 0.4, "#22C55E")))
        reg.add("kamu_safe_spot", person((W_END[0] + 4.1, 0.0, W_END[2] + 0.6), -PI / 2, 1.0, role="civilian_m", jacket=KAMU, point=1.0))
        return (W_END[0] + 0.6, 8.0, W_END[2] + 3.0), (W_END[0] + 0.8, 0.0, W_END[2]), 46.0

    if scene == "fix_shuffle":
        _street(reg, t, 0.0)
        reg.add("voltage_rings", _vrings())
        sx = W_END[0] + 1.0 + 1.2 * u
        reg.add("shuffle_feet", M(bx(0.11, 0.08, 0.26, "#111827", pos=(sx, 0.04, W_END[2] - 0.08), rot=(0, PI / 2, 0), bevel=0.03),
                                  bx(0.11, 0.08, 0.26, "#111827", pos=(sx + 0.04, 0.04, W_END[2] + 0.08), rot=(0, PI / 2, 0), bevel=0.03),
                                  tb([(sx - 0.02, 0.08, W_END[2] - 0.08), (sx, 0.55, W_END[2] - 0.06)], 0.05, "#1E293B"), tb([(sx + 0.02, 0.08, W_END[2] + 0.08), (sx + 0.02, 0.55, W_END[2] + 0.06)], 0.05, "#1E293B")))
        reg.add("shoe_trail_marks", M([bx(0.2, 0.006, 0.2, "#94A3B8", pos=(W_END[0] + 1.0 + 0.15 * k, 0.04, W_END[2]), alpha=0.6) for k in range(int(8 * u) + 1)],
                                      arrow((sx + 0.3, 0.12, W_END[2]), (sx + 0.75, 0.12, W_END[2]), "#22C55E", 0.025, 2.6)))
        return (sx + 0.4, 0.45, W_END[2] + 1.5), (sx - 0.1, 0.15, W_END[2]), 38.0

    if scene == "fix_call":
        _street(reg, t, 0.0)
        reg.add("phone_pln_call", M(bx(0.36, 0.7, 0.04, "#0F172A", pos=(-1.5, 1.2, 1.4), bevel=0.04), bx(0.3, 0.6, 0.01, "#1E3A8A", pos=(-1.5, 1.2, 1.425), emit=1.6),
                                    _number((-1.5, 1.32, 1.44), "123", 0.12, "#FACC15"), cy(0.05, 0.05, 0.01, "#22C55E", pos=(-1.5, 1.0, 1.44), rot=(PI / 2, 0, 0), seg=14, emit=2.6)))
        tx = 2.4 - 0.8 * u
        reg.add("pln_truck", M(bx(1.6, 0.8, 0.9, "#F8FAFC", pos=(tx, 0.62, 1.2), bevel=0.05), bx(0.7, 0.8, 0.9, "#1D4ED8", pos=(tx - 1.15, 0.62, 1.2), bevel=0.05),
                               bx(0.05, 0.3, 0.92, "#FACC15", pos=(tx - 0.2, 0.7, 1.2), emit=1.2),
                               *[cy(0.2, 0.2, 0.12, "#111827", pos=(tx + dx, 0.2, 1.2 + dz), rot=(PI / 2, 0, 0), seg=14) for dx in (-1.1, 0.5) for dz in (-0.46, 0.46)],
                               sp(0.07, "#F97316", (tx - 1.15, 1.08, 1.2), emit=3.0 * (math.sin(t * 10) > 0))))
        reg.add("warning_cones", M([KitV6.traffic_cone((W_END[0] + 1.2 * math.cos(a), 0.0, W_END[2] + 1.2 * math.sin(a)), 0.9) for a in (0.4, 1.9, 3.4, 4.9)]))
        return (0.2, 1.6, 4.4), (0.2, 0.8, 1.0), 46.0

    if scene == "fix_noTouch":
        _street(reg, t, 0.0)
        fp = (W_END[0] + 1.15, 0.0, W_END[2])
        reg.add("victim_on_ground", _fallen(fp, PI / 2))
        reg.add("no_touch_stop", stop_ring((fp[0], 0.9, fp[2] + 0.2), 0.3))
        reg.add("helper_waiting", person((fp[0] + 2.6, 0.0, fp[2] + 0.6), -PI / 2 - 0.3, 1.0, role="civilian_f", jacket="#DB2777", point=0.4))
        reg.add("power_off_switch", M(bx(0.3, 0.45, 0.12, "#1E293B", pos=(fp[0] + 2.2, 1.1, fp[2] - 0.6)),
                                      tb([(fp[0] + 2.2, 1.1, fp[2] - 0.53), (fp[0] + 2.2 + 0.12 * (1 - 2 * u), 1.1 - 0.15, fp[2] - 0.46)], 0.025, "#EF4444" if u < 0.5 else "#22C55E", emit=2.6)))
        return (fp[0] + 1.6, 0.5, fp[2] + 3.0), (fp[0] + 1.2, 0.6, fp[2]), 46.0

    if scene == "boundary":
        _street(reg, t, 0.0, wire=False)
        reg.add("telecom_cable_black", M(tb([(-2.2, 0.05, 0.9), (-1.6, 0.04, 0.6), (-1.0, 0.04, 0.85), (-0.5, 0.05, 0.6)], 0.035, "#0A0A0A", sides=8),
                                         bx(0.24, 0.16, 0.12, "#57534E", pos=(-2.25, 0.1, 0.9))))
        reg.add("power_line_down", M(tb([(0.5, 0.05, 0.6), (1.1, 0.04, 0.85), (1.6, 0.04, 0.6), (2.2, 0.05, 0.9)], 0.035, "#0A0A0A", sides=8),
                                     cy(0.025, 0.025, 0.1, "#B45309", pos=(2.27, 0.05, 0.9), rot=(0, 0, PI / 2), seg=6)))
        reg.add("question_marks_pair", M(question_mark((-1.35, 0.55, 0.75), 0.4), question_mark((1.35, 0.55, 0.75), 0.4)))
        reg.add("danger_triangle_both", M(*[M(tb([(x - 0.22, 1.25, 0.75), (x + 0.22, 1.25, 0.75), (x, 1.63, 0.75), (x - 0.22, 1.25, 0.75)], 0.025, "#FACC15", emit=2.8 * u + 0.2),
                                              bx(0.03, 0.15, 0.02, "#FACC15", pos=(x, 1.42, 0.75), emit=2.8 * u + 0.2)) for x in (-1.35, 1.35)]))
        return (0.0, 1.6, 4.0), (0.0, 0.6, 0.7), 44.0

    if scene == "poll":
        left = M(_puddle((0.0, 0.0, 0.0), 0.28), tb([(-0.25, 0.55, -0.1), (-0.05, 0.25, 0.0), (0.08, 0.02, 0.05)], 0.012, "#111827"),
                 cy(0.03, 0.025, 0.6, "#78716C", pos=(-0.28, 0.3, -0.12), seg=8))
        right = M(bx(0.6, 0.02, 0.35, "#27272A", pos=(0, 0.01, 0)), cy(0.03, 0.025, 0.7, "#78716C", pos=(-0.2, 0.35, -0.12), seg=8),
                  tb([(-0.2, 0.68, -0.12), (0.3, 0.62, -0.12)], 0.008, "#111827"), check_mark((0.12, 0.35, 0.1), 0.12))
        return poll_stage(reg, p, ("poll_plinth_lowwire", "poll_plinth_safe"), left, right)

    if scene == "cta":
        return cta_stage(reg, p, "w2")
    raise KeyError(scene)


_WF = (W_END[0] + 1.15, 0.0, W_END[2])
SCENE_META["KT-W2"] = {
    "puddle_wire": _m("hook_danger", ["broken_wire_in_puddle", "puddle_water", "danger_glow_ring", "kamu_walker"], (W_END[0], 0.08, W_END[2])),
    "wire_snap": _m("story_action", ["utility_pole_left", "falling_wire", "snap_spark_burst", "wind_streaks"], (-0.9, POLE_H - 0.45, POLE_L[2])),
    "street_walk": _m("story_wide", ["kamu_walker", "puddle_water", "broken_wire_in_puddle", "school_backpack"], (-2.0, 1.4, 1.3)),
    "quiet_water": _m("story_detail", ["wire_end_submerged", "calm_ripple_rings", "floating_leaves"], (W_END[0], 0.05, W_END[2])),
    "water_cut": _m("reveal_cutaway", ["current_flow_lines", "water_ions", "xray_grid_plane", "broken_wire_in_puddle"], (W_END[0] + 0.4, 0.12, W_END[2])),
    "voltage_rings": _m("reveal_detail", ["voltage_rings", "voltage_meter_post", "broken_wire_in_puddle"], (W_END[0], 0.05, W_END[2])),
    "rings_fade": _m("reveal_detail", ["voltage_rings", "voltage_staircase", "broken_wire_in_puddle"], (W_END[0] + 1.2, 0.6, W_END[2] + 0.9)),
    "wide_step": _m("rising_threat", ["kamu_wide_step", "foot_ring_highlights"], (W_END[0] + 1.3, 0.08, W_END[2])),
    "leg_path": _m("reveal_detail", ["legs_xray", "leg_current_arrows", "foot_contact_glow"], (W_END[0] + 1.3, 0.66, W_END[2] + 0.1)),
    "fall": _m("fail_fall", ["kamu_fallen", "splash_droplets", "shock_zigzags"], (_WF[0], 0.2, _WF[2])),
    "body_bridge": _m("fail_body", ["kamu_fallen", "chest_current_path"], (_WF[0] - 0.15, 0.24, _WF[2])),
    "helper": _m("fail_helper", ["friend_helper", "kamu_fallen", "helper_shock_arc"], (_WF[0] + 0.75, 0.75, _WF[2] + 0.1)),
    "fix_stop": _m("fix_step", ["stop_hand_sign", "broken_wire_in_puddle", "puddle_water"], (-0.6, 1.4, 1.2)),
    "fix_distance": _m("fix_step", ["safe_distance_ring", "distance_ruler", "kamu_safe_spot", "broken_wire_in_puddle"], (W_END[0] + 1.8, 0.5, W_END[2] + 0.4)),
    "fix_shuffle": _m("fix_step", ["shuffle_feet", "shoe_trail_marks"], (W_END[0] + 1.6, 0.1, W_END[2])),
    "fix_call": _m("fix_step", ["phone_pln_call", "pln_truck", "warning_cones"], (-1.5, 1.3, 1.45)),
    "fix_noTouch": _m("fix_step", ["victim_on_ground", "no_touch_stop", "helper_waiting", "power_off_switch"], (_WF[0], 0.9, _WF[2] + 0.2)),
    "boundary": _m("boundary_check", ["telecom_cable_black", "power_line_down", "question_marks_pair", "danger_triangle_both"], (-1.35, 0.3, 0.75)),
    "poll": _m("ab_poll_stage", ["poll_plinth_lowwire", "poll_plinth_safe"], (0.0, 0.8, 0.0)),
    "cta": _CTA("w2"),
}
_BUILDERS["KT-W2"] = _build_w2


# =============================================================================
# KT-W3 — POHON ROBOH TANPA DITEBANG
# =============================================================================
TREE3 = (0.0, 0.0, -0.4)
H3 = 4.8
MOTO = (1.7, 0.0, 0.5)


def _roadside(reg: SceneObjectRegistry, t: float, wind: float = 0.0, rain: float = 0.0, tree: bool = True, tilt: float = 0.0,
              moto: bool = True, dark: bool = False, **tree_kw) -> None:
    reg.add("roadside_ground", ground("#3F6212" if not dark else "#2F4A10"))
    reg.add("roadside_asphalt", M(bx(18.0, 0.02, 3.0, "#3F3F46", pos=(0, 0.01, 2.2), rough=0.4), *[bx(1.0, 0.012, 0.1, "#F8FAFC", pos=(-7.5 + 2.0 * k, 0.025, 2.2)) for k in range(8)]))
    reg.add("houses_far_row", M([_house((-7.5 + 3.6 * k, 0.0, -5.5), ("#FDE68A", "#BFDBFE", "#FBCFE8", "#D9F99D", "#FED7AA")[k], ("#B91C1C", "#7C2D12", "#9A3412", "#1E3A8A", "#B91C1C")[k], s=1.4) for k in range(5)]))
    reg.add("street_lamp", KitV6.cobra_streetlight((-3.2, 0.0, 0.8), 0.0, 1.2).transformed(scale=1.6))
    sway = wind * 0.07 * math.sin(t * 5.0)
    if tree:
        _tree(reg, "big_tree", TREE3, tilt=tilt + sway, h=H3, crown=1.15, **tree_kw)
    if moto:
        reg.add("motor_parked", _motorbike(MOTO, 0.3))
    if rain > 0:
        _rain(reg, t, rain, box=(-4.0, 4.0, -3.0, 3.0), top=5.5)


def _wind(t: float, n: int = 10, y0: float = 2.4, x0: float = -4.5, x1: float = 3.5, z: float = -0.2, hx: str = "#E2E8F0") -> Mesh:
    return M([tb([(lerp(x0, x1, (t * 1.6 + k * 0.23) % 1.0), y0 + 0.32 * k, z + 0.25 * math.sin(k * 1.9)),
                  (lerp(x0, x1, (t * 1.6 + k * 0.23) % 1.0) + 0.9, y0 + 0.32 * k + 0.05, z + 0.25 * math.sin(k * 1.9))], 0.014, hx, emit=1.8, alpha=0.75) for k in range(n)])


def _leaves_fly(t: float, c: Vec, n: int = 14, spread: float = 2.5) -> Mesh:
    return M([bx(0.09, 0.008, 0.06, ("#65A30D", "#CA8A04", "#15803D")[k % 3],
                 pos=(c[0] + spread * (((t * 0.8 + k * 0.137) % 1.0) - 0.3), c[1] + 0.7 * math.sin(k * 2.1 + t * 2), c[2] + 0.6 * math.cos(k * 1.3)),
                 rot=(k + t * 3, k * 0.7, t * 2)) for k in range(n)])


def _soil_block(reg: SceneObjectRegistry, water: float = 0.0, t: float = 0.0, slip: float = 0.0) -> None:
    """Cutaway soil block under the tree (top at y=0), front face at z=TREE3[2]+0.9; no ground plane over it."""
    z0 = TREE3[2]
    reg.add("soil_cutaway_block", M(bx(5.0, 0.05, 2.0, "#4D7C0F", pos=(0, -0.02, z0 - 0.1)), bx(5.0, 2.2, 1.8, "#6B4423", pos=(0, -1.12, z0 - 0.1), rough=0.95),
                                    bx(9.0, 0.05, 9.0, "#1C1917", pos=(0, -2.25, z0))))
    reg.add("soil_layers_strata", M(bx(5.02, 0.35, 0.02, "#854D0E", pos=(0, -0.2, z0 + 0.81)), bx(5.02, 0.6, 0.02, "#78350F", pos=(0, -0.7, z0 + 0.81)),
                                    bx(5.02, 0.9, 0.02, "#57534E", pos=(0, -1.65, z0 + 0.81)),
                                    *[sp(0.07 + 0.03 * (k % 3), "#A8A29E", (-2.2 + 0.47 * k, -1.5 - 0.25 * (k % 3), z0 + 0.82)) for k in range(10)]))
    roots = []
    for k in range(9):
        a = -1.2 + 0.3 * k
        L = 1.2 + 0.4 * (k % 3)
        sy = slip * 0.25
        roots.append(tb([(0.0, -0.05 + sy, z0 + 0.82), (L * 0.45 * math.sin(a), -0.35 - 0.2 * (k % 2) + sy, z0 + 0.84), (L * math.sin(a), -0.7 - 0.45 * math.cos(a) + sy * 0.5, z0 + 0.84)],
                        0.06 - 0.003 * k, "#3F2A14", sides=6))
    reg.add("root_system_underground", M(roots))
    if water > 0:
        reg.add("pore_water_blue", bx(5.04, 2.0 * water, 0.03, "#38BDF8", pos=(0, -2.2 + 1.0 * water, z0 + 0.83), alpha=0.45, emit=0.6))


def _build_w3(scene: str, p: float, reg: SceneObjectRegistry) -> Cam:
    t = p * 2.0
    u = ease(p)
    if scene in ("tree_fall", "topple"):
        tilt = (0.12 + 1.15 * u) if scene == "tree_fall" else (0.35 + 0.75 * u)
        _roadside(reg, t, wind=1.0, rain=0.7, tilt=tilt, roots_up=0.6 + 0.4 * u, dark=True)
        bp = _tree_pt((-0.75, 0.0, 0.0), TREE3, tilt)
        reg.add("root_plate_lifted", cy(1.0, 0.85, 0.3, "#57381F", pos=(0, -0.1, 0), seg=18).transformed(rot=(0, 0, PI / 2 - tilt), pos=(bp[0], max(0.2, bp[1] + 0.4), TREE3[2])))
        reg.add("falling_leaves", _leaves_fly(t, _tree_pt((0.0, H3 * 0.8, 0.0), TREE3, tilt), 16, 2.6))
        if scene == "topple":
            reg.add("soil_burst_chunks", M([sp(0.08 + 0.04 * (k % 3), "#57381F", (-0.6 + 0.12 * k, 0.15 + 0.9 * u * math.sin(0.5 + k * 0.4), TREE3[2] + 0.5 * math.cos(k * 1.7))) for k in range(12)]))
            reg.add("dust_cloud_fall", smoke((-0.3, 0.2, TREE3[2]), 1.4 + 1.2 * u, 7, "#A8A29E", 0.55))
            return (1.8, 0.6, 5.0), (0.4, 1.4, TREE3[2]), 46.0
        return (1.2, 0.5, 5.6), (1.0, 1.8, 0.0), 50.0

    if scene == "parked_moto":
        _roadside(reg, t, wind=0.4, rain=0.5, dark=True)
        reg.add("helmet_on_seat", M(sp(0.17, "#FACC15", (MOTO[0] - 0.12, 0.85, MOTO[2] + 0.04), sub=2), bx(0.2, 0.08, 0.02, "#0F172A", pos=(MOTO[0] - 0.02, 0.86, MOTO[2] + 0.18), emit=0.4)))
        reg.add("rain_puddle_road", cy(0.8, 0.8, 0.012, "#38BDF8", pos=(MOTO[0] + 0.5, 0.02, MOTO[2] + 0.9), seg=24, alpha=0.45, emit=0.3))
        return (MOTO[0] + 1.4, 1.5, MOTO[2] + 3.0), (MOTO[0] - 0.5, 1.4, MOTO[2] - 0.4), 52.0

    if scene == "tree_healthy":
        _roadside(reg, t, wind=0.0)
        reg.add("birds_on_branch", M([M(sp(0.08, "#1E293B", (bx_, H3 * 0.74, bz), sub=1), cy(0.05, 0.0, 0.08, "#F59E0B", pos=(bx_ + 0.08, H3 * 0.74, bz), rot=(0, 0, -PI / 2), seg=6))
                                      for bx_, bz in ((0.75, -0.3), (-0.6, 0.15), (0.2, 0.5))]))
        reg.add("bench_under_tree", M(bx(1.1, 0.06, 0.36, "#92400E", pos=(-0.9, 0.42, 0.6)), bx(1.1, 0.3, 0.05, "#92400E", pos=(-0.9, 0.62, 0.43)),
                                      *[bx(0.05, 0.42, 0.05, "#1F2937", pos=(-0.9 + dx, 0.21, 0.6)) for dx in (-0.48, 0.48)]))
        reg.add("sunlight_rays", M([tb([(-3.0 + 0.6 * k, 7.0, -2.0), (-1.5 + 0.6 * k, 3.6, -0.4)], 0.05, "#FEF3C7", emit=1.4, alpha=0.25) for k in range(5)]))
        return (0.8, 4.6, 7.4), (0.0, 2.4, -0.4), 46.0

    if scene == "wind_gust":
        _roadside(reg, t, wind=1.0, rain=0.3)
        reg.add("wind_streaks_w3", _wind(t))
        reg.add("flying_leaves", _leaves_fly(t, (0.5, H3 * 0.8, TREE3[2]), 16, 3.0))
        reg.add("swaying_small_trees", M([KitV6.pine_tree((x, 0.0, -2.0), 1.4).transformed(rot=(0, 0, -0.12 - 0.08 * math.sin(t * 5 + x)), pos=(0, 0, 0)) for x in (-2.6, 2.4)]))
        return (2.8, 1.0, 6.0), (0.0, 2.6, -0.4), 48.0

    if scene == "sail_crown":
        _roadside(reg, t, wind=0.8, moto=False)
        cc = _tree_pt((0.0, H3 * 0.8, 0.0), TREE3)
        reg.add("wind_arrows_crown", M([arrow((cc[0] - 3.0, cc[1] - 0.8 + 0.5 * k, cc[2]), (cc[0] - 1.6 + 0.2 * u, cc[1] - 0.8 + 0.5 * k, cc[2]), "#38BDF8", 0.05, 2.6) for k in range(4)]))
        reg.add("crown_sail_outline", M(tb([(cc[0] - 0.3, cc[1] + 1.5, cc[2] + 0.2), (cc[0] - 0.3, cc[1] - 1.1, cc[2] + 0.2), (cc[0] + 1.4 + 0.2 * u, cc[1] - 1.1, cc[2] + 0.2), (cc[0] - 0.3, cc[1] + 1.5, cc[2] + 0.2)], 0.03, "#FACC15", emit=2.6),
                                        bx(1.4, 2.4, 0.01, "#FACC15", pos=(cc[0] + 0.25, cc[1] + 0.05, cc[2] + 0.18), alpha=0.18, emit=0.8)))
        reg.add("sailboat_icon", M(bx(0.9, 0.16, 0.3, "#F8FAFC", pos=(cc[0] + 2.6, 0.9, cc[2] + 0.6), bevel=0.06), cy(0.02, 0.02, 1.0, "#78350F", pos=(cc[0] + 2.6, 1.45, cc[2] + 0.6), seg=6),
                                   tb([(cc[0] + 2.62, 1.92, cc[2] + 0.6), (cc[0] + 2.62, 1.05, cc[2] + 0.6), (cc[0] + 3.1, 1.05, cc[2] + 0.6), (cc[0] + 2.62, 1.92, cc[2] + 0.6)], 0.02, "#FACC15", emit=2.0)))
        return (2.6, 2.6, 5.8), (0.6, 2.7, -0.4), 46.0

    if scene in ("lever", "torque_base"):
        _roadside(reg, t, wind=0.6, moto=False)
        cc = _tree_pt((0.0, H3 * 0.8, 0.0), TREE3)
        if scene == "lever":
            reg.add("lever_arm_line", M(tb([(TREE3[0] + 0.45, 0.05, TREE3[2] + 0.45), (cc[0] + 0.45, cc[1], cc[2] + 0.45)], 0.03, "#FACC15", emit=3.0),
                                        *[bx(0.16, 0.02, 0.02, "#FACC15", pos=(TREE3[0] + 0.45, 0.05 + cc[1] * k / 6, TREE3[2] + 0.45), emit=3.0) for k in range(7)]))
            reg.add("force_arrow_big", arrow((cc[0] - 2.2, cc[1], cc[2] + 0.5), (cc[0] - 0.6 - 0.2 * u, cc[1], cc[2] + 0.5), "#EF4444", 0.08, 3.0))
            reg.add("pivot_triangle", M(tb([(TREE3[0] - 0.35, 0.03, TREE3[2] + 0.5), (TREE3[0] + 0.35, 0.03, TREE3[2] + 0.5), (TREE3[0], 0.45, TREE3[2] + 0.5), (TREE3[0] - 0.35, 0.03, TREE3[2] + 0.5)], 0.03, "#22C55E", emit=2.6)))
            return (1.8, 2.4, 6.0), (0.0, 2.2, -0.4), 46.0
        reg.add("torque_curl_arrows", M([tb([(TREE3[0] + 0.55 * math.cos(a), 0.45 + 0.08 * j / 6, TREE3[2] + 0.55 * math.sin(a)) for j, a in enumerate([q * 0.25 + t + k * 2.1 for q in range(7)])], 0.025, "#F97316", emit=3.0) for k in range(3)]))
        reg.add("stress_glow_base", cy(0.34, 0.3, 0.7 * (0.5 + 0.5 * u), "#EF4444", pos=(TREE3[0], 0.35, TREE3[2]), seg=16, alpha=0.4, emit=2.4))
        reg.add("bark_cracks", M([tb([(TREE3[0] + 0.31 * math.cos(a), 0.15, TREE3[2] + 0.31 * math.sin(a)), (TREE3[0] + 0.3 * math.cos(a + 0.08), 0.35 + 0.25 * u, TREE3[2] + 0.3 * math.sin(a + 0.08)),
                                       (TREE3[0] + 0.29 * math.cos(a - 0.05), 0.55 + 0.35 * u, TREE3[2] + 0.29 * math.sin(a - 0.05))], 0.012, "#1C1208", sides=4) for a in (0.9, 1.4, 1.9)]))
        return (1.0, 0.8, 1.8), (0.0, 0.45, -0.4), 36.0

    if scene in ("soil_cut", "roots_wet", "roots_slip"):
        reg.add("cut_lab_floor", bx(14.0, 0.05, 14.0, "#1C1917", pos=(0, -2.3, 0)))
        slip = u if scene == "roots_slip" else 0.0
        _soil_block(reg, water=(0.35 + 0.55 * u) if scene == "roots_wet" else (0.9 if scene == "roots_slip" else 0.0), t=t, slip=slip)
        tilt = 0.12 * slip
        _tree(reg, "big_tree", TREE3, tilt=tilt, h=H3, crown=1.15)
        if scene == "soil_cut":
            return (2.2, 0.6, 4.6), (0.0, -0.4, TREE3[2]), 46.0
        if scene == "roots_wet":
            reg.add("rain_infiltration_drops", M([sp(0.045, "#7DD3FC", (-2.0 + 0.45 * (k % 9), -0.1 - 1.6 * ((t * 0.7 + k * 0.11) % 1.0), TREE3[2] + 0.86), emit=1.8) for k in range(18)]))
            return (1.4, -0.2, 3.0), (0.0, -0.8, TREE3[2]), 40.0
        reg.add("slip_arrows", M([arrow((x, -1.0, TREE3[2] + 0.9), (x - 0.15 * (1 if x > 0 else -1), -0.55 + 0.25 * u, TREE3[2] + 0.9), "#EF4444", 0.035, 3.0) for x in (-1.2, -0.5, 0.5, 1.2)]))
        reg.add("soil_gap_glow", M([tb([(0.6 * math.sin(-1.2 + 0.3 * k), -0.38 + 0.1, TREE3[2] + 0.86), (1.2 * math.sin(-1.2 + 0.3 * k), -0.75 + 0.1, TREE3[2] + 0.86)], 0.02 + 0.03 * u, "#FACC15", emit=2.4, alpha=0.8) for k in range(0, 9, 2)]))
        return (1.2, 0.2, 3.2), (0.0, -0.6, TREE3[2]), 40.0

    if scene == "hollow_trunk":
        reg.add("lab_floor_w3", M(ground("#1A2410"), cy(1.8, 1.9, 0.06, "#1E293B", pos=(0, 0.03, 0), seg=36)))
        wall = []
        for k in range(16):
            a = k * 2 * PI / 16
            if abs(math.sin(a / 2)) < 0.28:
                continue
            wall.append(bx(0.22, 1.6, 0.2, "#5B3A1E", pos=(-0.6 + 0.48 * math.sin(a), 0.85, 0.48 * math.cos(a)), rot=(0, a, 0)))
        reg.add("hollow_trunk_section", M(wall, cy(0.25, 0.25, 0.02, "#140C05", pos=(-0.6, 1.66, 0), seg=16)))
        reg.add("termite_rot_spots", M([sp(0.05, "#A16207", (-0.6 + 0.3 * math.cos(k * 1.3), 0.4 + 0.12 * k, 0.3 * math.sin(k * 1.3)), emit=0.4) for k in range(9)]))
        reg.add("healthy_trunk_compare", M(cy(0.5, 0.5, 1.6, "#5B3A1E", pos=(0.8, 0.85, 0), seg=20), cy(0.48, 0.48, 0.02, "#D6A266", pos=(0.8, 1.66, 0), seg=20),
                                           *[ring_xz((0.8, 1.675, 0), 0.08 + 0.09 * k, 0.01, "#A16207") for k in range(5)], check_mark((0.8, 2.15, 0.1), 0.2)))
        reg.add("fungus_brackets", M([cy(0.14, 0.1, 0.04, ("#F59E0B", "#FDE68A")[k % 2], pos=(-0.6 - 0.52 * math.sin(1.2 + 0.4 * k), 0.6 + 0.2 * k, 0.52 * math.cos(1.2 + 0.4 * k)), seg=12) for k in range(4)]))
        return (0.2, 2.2, 3.2), (0.1, 0.9, 0.0), 40.0

    if scene == "fall_zone":
        _roadside(reg, t, moto=False)
        reg.add("fall_zone_circle", M(cy(H3 * (0.5 + 0.5 * u), H3 * (0.5 + 0.5 * u), 0.012, "#EF4444", pos=(TREE3[0], 0.03, TREE3[2]), seg=48, alpha=0.3, emit=0.6),
                                      ring_xz((TREE3[0], 0.04, TREE3[2]), H3 * (0.5 + 0.5 * u), 0.05, "#EF4444", emit=2.8, n=48)))
        reg.add("height_equals_radius_arrows", M(arrow((TREE3[0] + 0.6, 0.05, TREE3[2]), (TREE3[0] + H3 - 0.1, 0.05, TREE3[2]), "#FACC15", 0.05, 3.0),
                                                 arrow((TREE3[0] - 0.55, 0.05, TREE3[2] + 0.4), (TREE3[0] - 0.55, H3, TREE3[2] + 0.4), "#FACC15", 0.05, 3.0)))
        reg.add("parked_car_zone", _car((2.4, 0.0, 1.6), 0.1, "#DC2626", s=1.5))
        return (1.0, 10.0, 4.0), (0.6, 0.0, 0.2), 48.0

    if scene == "signs_intro":
        reg.add("roadside_ground", ground("#3F6212"))
        trees = []
        for k in range(4):
            x = -3.3 + 2.2 * k
            tp = _tree_parts(h=3.2, crown=0.7, dead=1.0 if k == 3 else 0.0, roots_up=1.0 if k == 1 else 0.0, hollow=1.3 if k == 2 else 0.0, fungus=1.0 if k == 2 else 0.0)
            trees.append(M(*tp.values()).transformed(rot=(0, 0, -0.25 if k == 0 else 0.0), pos=(x, 0.0, 0.0)))
        reg.add("tree_row_four", M(trees))
        reg.add("four_tree_beacons", M([M(ring_xz((-3.3 + 2.2 * k, 0.04, 0.0), 0.9, 0.04, "#FACC15", emit=2.6 * min(1.0, max(0.0, u * 4 - k)) + 0.3),
                                          _digit((-3.3 + 2.2 * k + 0.0, 0.5, 1.1), k + 1, 0.4, "#FACC15")) for k in range(4)]))
        return (0.0, 4.0, 8.0), (0.0, 1.4, 0.0), 46.0

    if scene == "sign_lean":
        reg.add("roadside_ground", ground("#3F6212"))
        lean = 0.22 + 0.08 * u
        _tree(reg, "leaning_tree", (0.0, 0.0, 0.0), tilt=lean, h=4.2, crown=0.9)
        reg.add("vertical_reference_line", M([bx(0.03, 0.22, 0.03, "#F8FAFC", pos=(0.0, 0.2 + 0.35 * k, 0.4), emit=2.0) for k in range(10)]))
        reg.add("angle_arc_marker", M(tb([(1.2 * math.sin(a), 1.2 * math.cos(a), 0.4) for a in [lean * q / 8 for q in range(9)]], 0.025, "#FACC15", emit=2.8),
                                      tb([(0.0, 0.0, 0.4), (1.5 * math.sin(lean), 1.5 * math.cos(lean), 0.4)], 0.02, "#FACC15", emit=2.4)))
        return (2.2, 1.6, 5.0), (0.4, 1.8, 0.0), 46.0

    if scene == "sign_roots":
        reg.add("roadside_ground", ground("#3F6212"))
        _tree(reg, "big_tree", (0.0, 0.0, 0.0), tilt=0.06, h=H3, roots_up=1.0)
        reg.add("cracked_soil_mound", M(sp(1.0, "#6B4423", (0, 0, 0), sub=2).transformed(scale=(1.3, 0.22 + 0.08 * u, 1.1), pos=(-0.4, 0.0, 0.1)),
                                        *[tb([(-0.4 + 0.3 * math.cos(a), 0.2, 0.1 + 0.3 * math.sin(a)), (-0.4 + 1.25 * math.cos(a + 0.2), 0.03, 0.1 + 1.05 * math.sin(a + 0.2))], 0.03, "#1C1208", sides=4) for a in (2.3, 2.9, 3.6, 4.1)]))
        reg.add("lifted_roots_highlight", M([ring_xz((1.05 * math.cos(k * 0.898), 0.18, 1.05 * math.sin(k * 0.898)), 0.14, 0.015, "#FACC15", emit=2.6) for k in (2, 3, 4)]))
        return (1.6, 0.35, 2.8), (0.0, 0.5, 0.0), 44.0

    if scene == "sign_hollow":
        reg.add("roadside_ground", ground("#3F6212"))
        _tree(reg, "big_tree", (0.0, 0.0, 0.0), h=H3, hollow=1.8, fungus=1.6)
        reg.add("sawdust_pile", M([sp(0.05, "#D6A266", (0.08 * math.cos(k * 2.4) * (1 + k * 0.08), 0.02, 0.45 + 0.08 * math.sin(k * 2.4) * (1 + k * 0.08))) for k in range(16)]))
        reg.add("cavity_probe_light", M(sp(0.05, "#FEF08A", (0.0, 0.6, 0.6), emit=3.0), tb([(0.25, 0.4, 0.95), (0.0, 0.6, 0.6)], 0.012, "#FEF08A", emit=2.0, alpha=0.6)))
        return (0.6, 0.75, 1.8), (0.0, 0.6, 0.2), 36.0

    if scene == "sign_deadwood":
        reg.add("roadside_ground", ground("#3F6212"))
        _tree(reg, "big_tree", (0.0, 0.0, 0.0), h=H3, dead=1.0)
        reg.add("falling_twig", tb([(-1.2 + 0.2 * u, H3 * 0.95 - 3.0 * u, 0.8), (-0.9 + 0.2 * u, H3 * 0.9 - 3.0 * u, 0.85)], 0.03, "#A8A29E"))
        reg.add("leafless_patch_marker", M(ring_xy((-0.9, H3 * 1.0, 0.9), 0.55, 0.03, "#EF4444", emit=2.6), question_mark((-0.9, H3 * 1.0 + 0.7, 0.9), 0.35, "#EF4444")))
        return (1.6, 3.0, 5.0), (-0.3, 3.8, 0.0), 44.0

    if scene == "fix_park":
        _roadside(reg, t, wind=0.8, rain=0.3, moto=False)
        reg.add("no_parking_zone_red", M(cy(H3 * 0.75, H3 * 0.75, 0.012, "#EF4444", pos=(TREE3[0], 0.03, TREE3[2]), seg=40, alpha=0.25, emit=0.5),
                                         stop_ring((TREE3[0] + 1.2, 1.0, TREE3[2] + 1.2), 0.3)))
        mx = 1.7 + 3.0 * u
        reg.add("motor_moved_safe", _motorbike((mx, 0.0, 3.6), 0.0))
        reg.add("safe_zone_green", M(ring_xz((4.7, 0.04, 3.6), 1.0, 0.04, "#22C55E", emit=2.6), check_mark((4.7, 1.3, 3.8), 0.22)))
        return (6.2, 1.6, 7.2), (2.0, 1.2, 1.4), 50.0

    if scene == "fix_report":
        _roadside(reg, t, wind=0.0, moto=False)
        tx = 2.6
        arm = 0.6 + 0.3 * u
        reg.add("pruning_bucket_truck", M(bx(2.2, 0.9, 1.0, "#F97316", pos=(tx, 0.65, 1.6), bevel=0.05), bx(0.8, 0.9, 1.0, "#F8FAFC", pos=(tx - 1.5, 0.65, 1.6), bevel=0.05),
                                          *[cy(0.22, 0.22, 0.12, "#111827", pos=(tx + dx, 0.22, 1.6 + dz), rot=(PI / 2, 0, 0), seg=14) for dx in (-1.4, 0.6) for dz in (-0.5, 0.5)],
                                          tb([(tx + 0.4, 1.15, 1.6), (tx - 0.4, 1.15 + 2.2 * arm, 1.0)], 0.07, "#F8FAFC"),
                                          bx(0.5, 0.45, 0.5, "#FACC15", pos=(tx - 0.5, 1.4 + 2.2 * arm, 0.95), bevel=0.04)))
        reg.add("worker_in_bucket", person((tx - 0.5, 1.4 + 2.2 * arm, 0.95), PI * 0.8, 0.7, role="worker", jacket="#F97316", point=1.0))
        reg.add("cut_branch_falling", M(tb([(0.9, H3 * 0.72 - 2.2 * u, 0.0), (1.8, H3 * 0.78 - 2.4 * u, 0.2)], 0.06, "#5B3A1E"), sp(0.35, "#166534", (1.9, H3 * 0.8 - 2.4 * u, 0.2), sub=2)))
        reg.add("safety_cones_w3", M([KitV6.traffic_cone((tx - 2.4 + 0.9 * k, 0.0, 2.6), 0.9) for k in range(4)]))
        return (5.0, 2.2, 6.4), (1.4, 2.0, 0.6), 48.0

    if scene == "boundary":
        _roadside(reg, t, wind=1.0, rain=0.6, moto=False, dark=True)
        bp = _tree_pt((0.95, H3 * 0.72, 0.4), TREE3)
        reg.add("snapping_branch", M(tb([(bp[0] - 0.6, bp[1] - 0.4, bp[2]), (bp[0] + 0.4 * (1 - u), bp[1] - 1.6 * u, bp[2] + 0.2)], 0.09, "#5B3A1E"),
                                     sp(0.55, "#16A34A", (bp[0] + 0.6 * (1 - u) + 0.3, bp[1] - 1.8 * u, bp[2] + 0.3), sub=2),
                                     M([tb([(bp[0] - 0.6, bp[1] - 0.4, bp[2]), (bp[0] - 0.6 + 0.2 * math.cos(a), bp[1] - 0.4 + 0.2 * math.sin(a), bp[2] + 0.1)], 0.012, "#FDE68A", emit=3.0) for a in (0.3, 1.2, 2.4, 3.6)])))
        reg.add("storm_wind_arrows", M([arrow((-4.0, 2.0 + 0.6 * k, 0.4), (-1.6 + 0.3 * math.sin(t * 4 + k), 2.0 + 0.6 * k, 0.4), "#38BDF8", 0.05, 2.6) for k in range(4)]))
        reg.add("healthy_leaf_badge", M(check_mark((-1.6, H3 + 0.6, 0.0), 0.3), sp(0.18, "#22C55E", (-1.2, H3 + 0.5, 0.0), emit=1.6)))
        return (2.8, 2.0, 6.4), (0.3, 2.6, -0.2), 48.0

    if scene == "poll":
        left = M(*_tree_parts(h=4.2).values()).transformed(rot=(0, 0, -0.35), scale=0.14)
        right = M(*_tree_parts(h=4.2).values()).transformed(scale=0.14)
        return poll_stage(reg, p, ("poll_plinth_leaning", "poll_plinth_straight"), left, right)

    if scene == "cta":
        return cta_stage(reg, p, "w3")
    raise KeyError(scene)


_C3 = _tree_pt((0.0, H3 * 0.8, 0.0), TREE3)
SCENE_META["KT-W3"] = {
    "tree_fall": _m("hook_danger", ["big_tree_trunk", "big_tree_crown", "root_plate_lifted", "motor_parked"], (0.6, 1.4, TREE3[2])),
    "parked_moto": _m("story_detail", ["motor_parked", "helmet_on_seat", "big_tree_trunk", "rain_puddle_road"], (MOTO[0], 0.8, MOTO[2])),
    "tree_healthy": _m("story_wide", ["big_tree_crown", "big_tree_trunk", "birds_on_branch", "bench_under_tree"], (_C3[0], _C3[1] + 0.6, _C3[2] + 0.8)),
    "wind_gust": _m("rising_threat", ["big_tree_crown", "wind_streaks_w3", "flying_leaves", "swaying_small_trees"], (_C3[0] - 1.0, _C3[1], _C3[2] + 0.6)),
    "sail_crown": _m("reveal_detail", ["big_tree_crown", "wind_arrows_crown", "crown_sail_outline", "sailboat_icon"], (_C3[0] - 0.3, _C3[1] + 0.4, _C3[2] + 0.2)),
    "lever": _m("reveal_cutaway", ["lever_arm_line", "force_arrow_big", "pivot_triangle", "big_tree_trunk"], (TREE3[0] + 0.45, 2.0, TREE3[2] + 0.45)),
    "torque_base": _m("reveal_detail", ["torque_curl_arrows", "stress_glow_base", "bark_cracks", "big_tree_roots"], (TREE3[0], 0.5, TREE3[2] + 0.32)),
    "soil_cut": _m("reveal_cutaway", ["soil_cutaway_block", "root_system_underground", "soil_layers_strata", "big_tree_trunk"], (0.4, -0.4, TREE3[2] + 0.85)),
    "roots_wet": _m("reveal_detail", ["root_system_underground", "pore_water_blue", "rain_infiltration_drops"], (0.0, -0.9, TREE3[2] + 0.85)),
    "roots_slip": _m("rising_threat", ["root_system_underground", "slip_arrows", "soil_gap_glow"], (0.5, -0.7, TREE3[2] + 0.9)),
    "hollow_trunk": _m("reveal_detail", ["hollow_trunk_section", "termite_rot_spots", "fungus_brackets", "healthy_trunk_compare"], (-0.6, 1.2, 0.3)),
    "topple": _m("fail_topple", ["big_tree_trunk", "root_plate_lifted", "soil_burst_chunks", "dust_cloud_fall"], (-0.4, 0.5, TREE3[2])),
    "fall_zone": _m("reveal_detail", ["fall_zone_circle", "height_equals_radius_arrows", "big_tree_crown", "parked_car_zone"], (TREE3[0] + H3 * 0.6, 0.05, TREE3[2])),
    "signs_intro": _m("story_wide", ["tree_row_four", "four_tree_beacons"], (-3.3, 0.6, 1.1)),
    "sign_lean": _m("fix_step", ["leaning_tree_trunk", "leaning_tree_crown", "vertical_reference_line", "angle_arc_marker"], (0.6, 2.0, 0.4)),
    "sign_roots": _m("fix_step", ["big_tree_roots", "cracked_soil_mound", "lifted_roots_highlight"], (-0.4, 0.25, 0.6)),
    "sign_hollow": _m("fix_step", ["big_tree_trunk", "sawdust_pile", "cavity_probe_light"], (0.0, 0.6, 0.3)),
    "sign_deadwood": _m("fix_step", ["big_tree_crown", "falling_twig", "leafless_patch_marker"], (-0.9, H3, 0.9)),
    "fix_park": _m("fix_step", ["no_parking_zone_red", "motor_moved_safe", "safe_zone_green", "big_tree_trunk"], (4.7, 0.9, 3.6)),
    "fix_report": _m("fix_step", ["pruning_bucket_truck", "worker_in_bucket", "cut_branch_falling", "safety_cones_w3"], (2.1, 3.2, 0.95)),
    "boundary": _m("boundary_check", ["snapping_branch", "storm_wind_arrows", "big_tree_crown", "healthy_leaf_badge"], (0.5, 2.6, 0.0)),
    "poll": _m("ab_poll_stage", ["poll_plinth_leaning", "poll_plinth_straight"], (0.0, 0.8, 0.0)),
    "cta": _CTA("w3"),
}
_BUILDERS["KT-W3"] = _build_w3
