"""
Knot Theory V12 — shape primitives beyond box / cylinder / sphere / tube (`src/knot_shapes.py`).

Why: V11 review ("bentuknya cuma kubus, segitiga — tidak dimengerti itu apa"). Recognisable objects need
silhouettes that boxes cannot make: speaker cones, pump volutes, cooling towers, coastlines, ears, trefoils.

  lathe(profile, hx)        revolve an (r, y) profile around +Y  -> cones, bowls, bottles, towers, casks
  extrude(poly, depth, hx)  extrude an XY polygon along Z        -> outlines, signs, ear helix, gears
  slab(poly, h, hx)         extrude an XZ polygon upward (+Y)    -> map islands, puddles, road patches
  torus(R, r, hx)           ring around +Y                       -> tyres, speaker surrounds, rims
  rbox(...)                 rounded box (bigger bevel)           -> casings, cabinets
  grille(...)               rows of thin bars                    -> radiators, speaker grilles, vents

All return `renderer3d.Mesh` (flat-shaded per triangle, like the rest of the engine).
"""

from __future__ import annotations

import math
from typing import List, Sequence, Tuple

import numpy as np

from src.renderer3d import FLAG_DEFAULT, FLAG_DOUBLE_SIDED, Mesh, hex_rgb, make_beveled_box

# Lathe / extrude / torus winding is not hand-verified per face, so they render double-sided (the rasterizer
# flips the normal toward the camera). Costs nothing visible and removes every "missing face" risk.
FLAG_SHAPE = FLAG_DEFAULT | FLAG_DOUBLE_SIDED

Vec = Tuple[float, float, float]
P2 = Tuple[float, float]


def _mesh(tris: List[Tuple[Vec, Vec, Vec]], hx: str, emit=0.0, alpha=1.0, rough=0.55, flags=FLAG_SHAPE) -> Mesh:
    """Build a Mesh from explicitly wound triangles (CCW seen from outside)."""
    nt = len(tris)
    if nt == 0:
        return Mesh.empty()
    v = np.asarray(tris, dtype=np.float32).reshape(-1, 3)
    t = np.arange(nt * 3, dtype=np.int32).reshape(-1, 3)
    return Mesh(
        v, t,
        np.tile(np.array(hex_rgb(hx), dtype=np.float32), (nt, 1)),
        np.full((nt,), float(alpha), dtype=np.float32),
        np.full((nt,), float(emit), dtype=np.float32),
        np.full((nt,), float(rough), dtype=np.float32),
        np.full((nt,), int(flags), dtype=np.int32),
    )


def _place(m: Mesh, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), scale=1.0) -> Mesh:
    return m.transformed(pos=tuple(pos), rot=tuple(rot), scale=scale)


# ----------------------------------------------------------------------------- lathe
def lathe(profile: Sequence[P2], hx: str, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), seg: int = 28,
          emit=0.0, alpha=1.0, rough=0.5, cap_bottom=True, cap_top=True, arc: float = 2 * math.pi) -> Mesh:
    """Revolve profile [(r, y), ...] (ordered bottom -> top) around +Y."""
    prof = [(max(0.0, float(r)), float(y)) for r, y in profile]
    full = abs(arc - 2 * math.pi) < 1e-6
    n_a = seg if full else seg + 1
    angs = [arc * i / seg for i in range(n_a)]
    ring = lambda r, y, a: (r * math.cos(a), y, -r * math.sin(a))  # noqa: E731
    tris = []
    for j in range(len(prof) - 1):
        (r0, y0), (r1, y1) = prof[j], prof[j + 1]
        for i in range(seg):
            a0, a1 = angs[i], angs[(i + 1) % n_a] if full else angs[i + 1]
            p00, p01 = ring(r0, y0, a0), ring(r0, y0, a1)
            p10, p11 = ring(r1, y1, a0), ring(r1, y1, a1)
            if r0 > 1e-6:
                tris.append((p00, p01, p11))
            if r1 > 1e-6:
                tris.append((p00, p11, p10))
    if cap_bottom and prof[0][0] > 1e-6:
        r, y = prof[0]
        for i in range(seg):
            a0, a1 = angs[i], angs[(i + 1) % n_a] if full else angs[i + 1]
            tris.append(((0.0, y, 0.0), ring(r, y, a1), ring(r, y, a0)))
    if cap_top and prof[-1][0] > 1e-6:
        r, y = prof[-1]
        for i in range(seg):
            a0, a1 = angs[i], angs[(i + 1) % n_a] if full else angs[i + 1]
            tris.append(((0.0, y, 0.0), ring(r, y, a0), ring(r, y, a1)))
    return _place(_mesh(tris, hx, emit, alpha, rough), pos, rot)


# ----------------------------------------------------------------------------- polygon triangulation
def _area(poly: Sequence[P2]) -> float:
    return 0.5 * sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                     for i in range(len(poly)))


def _inside(p, a, b, c) -> bool:
    def s(p1, p2, p3):
        return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])
    d1, d2, d3 = s(p, a, b), s(p, b, c), s(p, c, a)
    neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
    pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
    return not (neg and pos)


def triangulate(poly: Sequence[P2]) -> List[Tuple[int, int, int]]:
    """Ear-clipping for a simple polygon; returns CCW index triples."""
    pts = [tuple(map(float, p)) for p in poly]
    if len(pts) > 3 and pts[0] == pts[-1]:
        pts = pts[:-1]
    idx = list(range(len(pts)))
    if _area(pts) < 0:
        idx.reverse()
    out = []
    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        ear = False
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = pts[i0], pts[i1], pts[i2]
            cross = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if cross <= 1e-12:
                continue
            if any(_inside(pts[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            out.append((i0, i1, i2))
            idx.pop(k)
            ear = True
            break
        if not ear:  # degenerate remainder: fan it
            break
    for k in range(1, len(idx) - 1):
        out.append((idx[0], idx[k], idx[k + 1]))
    return out


def _clean(poly: Sequence[P2]) -> List[P2]:
    pts = [tuple(map(float, p)) for p in poly]
    if len(pts) > 3 and pts[0] == pts[-1]:
        pts = pts[:-1]
    if _area(pts) < 0:
        pts = pts[::-1]
    return pts


# ----------------------------------------------------------------------------- extrusions
def extrude(poly: Sequence[P2], depth: float, hx: str, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), scale=1.0,
            emit=0.0, alpha=1.0, rough=0.55, side_hx: str | None = None) -> Mesh:
    """Polygon in the XY plane (facing +Z), extruded from z=-depth/2 to +depth/2."""
    pts = _clean(poly)
    tri = triangulate(pts)
    hz = depth * 0.5
    front = [((pts[a][0], pts[a][1], hz), (pts[b][0], pts[b][1], hz), (pts[c][0], pts[c][1], hz)) for a, b, c in tri]
    back = [((pts[a][0], pts[a][1], -hz), (pts[c][0], pts[c][1], -hz), (pts[b][0], pts[b][1], -hz)) for a, b, c in tri]
    sides = []
    for i in range(len(pts)):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
        sides.append(((x0, y0, -hz), (x1, y1, -hz), (x1, y1, hz)))
        sides.append(((x0, y0, -hz), (x1, y1, hz), (x0, y0, hz)))
    m = Mesh.merge([_mesh(front + back, hx, emit, alpha, rough), _mesh(sides, side_hx or hx, emit, alpha, rough)])
    return _place(m, pos, rot, scale)


def slab(poly_xz: Sequence[P2], h: float, hx: str, pos=(0.0, 0.0, 0.0), yaw=0.0, scale=1.0, emit=0.0,
         alpha=1.0, rough=0.6, side_hx: str | None = None) -> Mesh:
    """Polygon given as (x, z) points (seen from above, +x right, +z toward camera), raised from y=0 to y=h."""
    # extrude() faces +Z; map (x, z) -> XY with y = -z, then tip it so +Z becomes +Y.
    m = extrude([(x, -z) for x, z in poly_xz], h, hx, emit=emit, alpha=alpha, rough=rough, side_hx=side_hx)
    m = m.transformed(rot=(-math.pi / 2, 0.0, 0.0)).transformed(pos=(0.0, h * 0.5, 0.0))
    return _place(m, pos, (0.0, yaw, 0.0), scale)


def torus(R: float, r: float, hx: str, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), seg: int = 28, sides: int = 10,
          emit=0.0, alpha=1.0, rough=0.5) -> Mesh:
    tris = []

    def P(i, j):
        u = 2 * math.pi * i / seg
        v = 2 * math.pi * j / sides
        rr = R + r * math.cos(v)
        return (rr * math.cos(u), r * math.sin(v), -rr * math.sin(u))

    for i in range(seg):
        for j in range(sides):
            a, b, c, d = P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)
            tris.append((a, b, c))
            tris.append((a, c, d))
    return _place(_mesh(tris, hx, emit, alpha, rough), pos, rot)


def rbox(w, h, d, hx, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), r=0.08, emit=0.0, alpha=1.0, rough=0.5) -> Mesh:
    return make_beveled_box(w, h, d, hex_rgb(hx), bevel=r, alpha=alpha, emission=emit, roughness=rough).transformed(
        pos=pos, rot=rot)


def grille(w, h, n, hx, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), bar=0.012, depth=0.02, vertical=False,
           emit=0.0) -> Mesh:
    """n thin bars across a w x h panel (in the XY plane, facing +Z)."""
    parts = []
    for k in range(n):
        u = (k + 0.5) / n - 0.5
        if vertical:
            parts.append(rbox(bar, h, depth, hx, pos=(u * w, 0.0, 0.0), r=bar * 0.3, emit=emit))
        else:
            parts.append(rbox(w, bar, depth, hx, pos=(0.0, u * h, 0.0), r=bar * 0.3, emit=emit))
    return Mesh.merge(parts).transformed(pos=pos, rot=rot)


def circle_poly(r: float, n: int = 24, cx=0.0, cy=0.0, a0=0.0) -> List[P2]:
    return [(cx + r * math.cos(a0 + 2 * math.pi * i / n), cy + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]


def ring_poly(r_out: float, r_in: float, a_from: float, a_to: float, n: int = 16) -> List[P2]:
    """Annular sector polygon (for trefoil blades, gauge arcs, C-shapes)."""
    outer = [(r_out * math.cos(a_from + (a_to - a_from) * i / n), r_out * math.sin(a_from + (a_to - a_from) * i / n))
             for i in range(n + 1)]
    inner = [(r_in * math.cos(a_to - (a_to - a_from) * i / n), r_in * math.sin(a_to - (a_to - a_from) * i / n))
             for i in range(n + 1)]
    return outer + inner


def smooth_closed(pts: Sequence[P2], iters: int = 2) -> List[P2]:
    """Chaikin corner cutting -> organic outlines (islands, ears, puddles) from a few control points."""
    p = [tuple(map(float, q)) for q in pts]
    for _ in range(iters):
        q = []
        for i in range(len(p)):
            a, b = p[i], p[(i + 1) % len(p)]
            q.append((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]))
            q.append((0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))
        p = q
    return p
