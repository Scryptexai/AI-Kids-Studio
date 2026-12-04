"""
Knot Theory V12 scenes for the KT-K1..K3 remake (`src/knot_v12_scenes.py`).

Rule (docs/STANDAR_V12_BENTUK_JELAS_DAN_JEDA.md §2): every hero object must be nameable at 360 px without its label.
How this module gets there without rewriting all 60 V11 shots:

1. **Swap the shared V11 helpers** for V12 library models (`src/knot_v12_models.py`) — every V11 scene that called
   them now draws the recognisable model: trucks (cab + sacks + straps + tyres), the horeg speaker wall (cones,
   tweeters, frame), the ear (helix, lobe, canal), money (red Rp100.000 bundles instead of green slabs), coins,
   hourglass, balance, nuclear plant (dome + turbine hall + stack), diesel generators, centrifugal pumps, and the
   real-coastline Indonesia map.
2. **Rebuild the shots the V11 audit flagged** (abstract cubes/bars standing in for quantities): ETLE gantry, potholes,
   repair cost, wage, axle load, 2x->16x, +10 %->+46 %, three axles, dB ruler, 10x / 100,000x energy, 15 minutes,
   distance (now the "Hitungan kami" 100 dB @10 m -> 85 dB @55 m), pellet = 1 ton coal, ring of fire, dry casks,
   decay heat, passive cooling, the "not final" boundary, and the polls. Quantities are shown with REAL objects
   (speakers, trucks, potholes, money, sacks) + 7-segment digits next to them, never as bare cubes.

Import order: `src.knot_v12_scripts` imports this module, which imports the V11 scenes first.
"""

from __future__ import annotations

import math

import src.knot_v11_scenes as v11s
from src import knot_v12_models as V
from src.knot_v6_objects import SceneObjectRegistry
from src.knot_v8_scenes import (
    PI, Cam, M, Vec, arrow, bx, check_mark, cy, ease, person, poll_stage, question_mark, ring_xz, smoke, sp, stop_ring, tb,
)
from src.knot_v9_scenes import _BUILDERS, SCENE_META, _m, ground
from src.renderer3d import Mesh

LAB = v11s.LAB
TRUCK_S = v11s.TRUCK_S


# =============================================================================
# 1. V12 replacements for the shared V11 helpers
# =============================================================================
def truck12(pos: Vec, s: float = TRUCK_S, yaw: float = 0.0, cab: str = "#F59E0B", load: float = 0.0, sag: float = 0.0) -> Mesh:
    """V12 cargo truck centred on `pos` (V12 model faces +X with its nose at x=0.33, tail at -2.08)."""
    k = s * 0.975
    return V.overloaded_truck(load, col=cab, sag=sag).transformed(pos=(0.875, 0.0, 0.0)).transformed(pos=pos, rot=(0.0, yaw, 0.0), scale=k)


def _truck(pos: Vec, s: float = TRUCK_S, yaw: float = 0.0, cab: str = "#F59E0B", box: str = "#E2E8F0", spin: float = 0.0) -> Mesh:
    return truck12(pos, s, yaw, cab, load=0.0)


def overheight_marker(pos: Vec, s: float = TRUCK_S, yaw: float = 0.0, over: float = 1.0, t: float = 0.0) -> Mesh:
    """Legal-height line (dashed green) + red bracket showing how far the sack pile sticks out above it."""
    k = s * 0.975
    legal = 0.95
    top = 0.94 + 0.15 * max(0, int(round(1 + 3 * over)) - 1) + 0.12
    parts = [bx(0.16, 0.012, 0.012, "#22C55E", pos=(-2.2 + 0.24 * i, legal, 0.42), emit=2.6) for i in range(11)]
    if top > legal + 0.05:
        parts += [tb([(0.45, legal, 0.42), (0.55, legal, 0.42), (0.55, top, 0.42), (0.45, top, 0.42)], 0.014, "#EF4444", emit=3.0),
                  arrow((0.62, legal + 0.02, 0.42), (0.62, top + 0.04 * math.sin(t * 6), 0.42), "#EF4444", 0.02, 3.0)]
    return M(parts).transformed(pos=(0.875, 0.0, 0.0)).transformed(pos=pos, rot=(0.0, yaw, 0.0), scale=k)


def _cargo_heap(pos: Vec, s: float = TRUCK_S, yaw: float = 0.0, over: float = 1.0, t: float = 0.0) -> Mesh:
    return overheight_marker(pos, s, yaw, over, t)


def _odol(reg: SceneObjectRegistry, pos: Vec, t: float, over: float = 1.0, spin: float = 0.0, yaw: float = 0.0, heap: bool = True) -> None:
    reg.add("overloaded_truck", truck12(pos, yaw=yaw, load=over, sag=over))
    if heap:
        reg.add("cargo_heap_bulging", overheight_marker(pos, yaw=yaw, over=over, t=t))


def coins12(c: Vec, n: int, r: float = 0.12, hx: str = "#EAB308") -> Mesh:
    """Stack of n flat coins (V12 coin: rim + face relief)."""
    return M([V.coin(pos=(c[0] + 0.006 * math.sin(k * 1.7), c[1] + r * 0.16 + k * r * 0.27, c[2]), r=r, hx=hx, rot=(PI / 2, 0.0, 0.0))
              for k in range(max(1, n))])


def bills12(c: Vec, n: int, w: float = 0.42, hx: str = "#16A34A") -> Mesh:
    """Stack of red Rp100.000 bundles (~1 bundle per 4 V11 'bills'), sized to the V11 footprint `w`."""
    nb = max(1, n // 4)
    s = w / 0.46
    return M([V.money_bundle(pos=(0.0, 0.075 * k, 0.0), yaw=0.08 * math.sin(k * 1.9)) for k in range(nb)]).transformed(pos=c, scale=s)


def hourglass12(c: Vec, s: float = 0.5, u: float = 0.5) -> Mesh:
    return V.hourglass(pos=c, s=s * 1.5, sand=1.0 - u)


def balance12(c: Vec, tilt: float = 0.0, s: float = 1.0, left_hx: str = "#38BDF8", right_hx: str = "#FB923C") -> Mesh:
    return V.beam_balance(pos=(c[0] - 0.15 * s, c[1], c[2]), tilt=tilt, s=1.3 * s)


# ---- K2: horeg truck + speaker wall ------------------------------------------------------------------------------
HOREG_K = 1.4


def horeg_parts(pos: Vec, t: float, rows: int = 5, k: float = HOREG_K):
    """(truck, wall) of the V12 horeg truck, centred on pos; the speaker wall faces +Z (towards camera)."""
    truck = M(V.truck_cab("#7C3AED"), V.chassis(1.9, pos=(-0.28, 0, 0), axles=(-1.25, -1.70)),
              bx(1.9, 0.06, 0.78, "#374151", pos=(-1.23, 0.33, 0)), V.diesel_generator(s=0.45, pos=(-2.05, 0.36, 0.0)))
    wall = V.speaker_wall(4, rows, pump=0.5 + 0.5 * math.sin(t * 22.0), cell=0.36).transformed(rot=(0, PI / 2, 0)).transformed(pos=(-1.23, 0.36, 0.0))
    xf = dict(pos=pos, scale=k)
    return truck.transformed(pos=(1.0, 0.0, 0.0)).transformed(**xf), wall.transformed(pos=(1.0, 0.0, 0.0)).transformed(**xf)


def _horeg(reg: SceneObjectRegistry, t: float, pos: Vec = v11s.TRUCK_P, spin: float = 0.0, rows: int = 4) -> None:
    truck, wall = horeg_parts(pos, t, rows=rows + 1)
    reg.add("horeg_truck", truck)
    reg.add("speaker_tower", wall)


def _speaker_tower(pos: Vec, s: float = v11s.HOREG_S, yaw: float = 0.0, t: float = 0.0, rows: int = 4) -> Mesh:
    """Stand-alone speaker stack (small icon use in V11: rule boards, poll plinth)."""
    return V.speaker_wall(3, rows, pump=0.5 + 0.5 * math.sin(t * 22.0), cell=0.4).transformed(pos=(0.0, 0.0, 0.0)).transformed(
        pos=(pos[0] + 0.2 * s, pos[1], pos[2]), rot=(0.0, yaw, 0.0), scale=s * 1.6)


def _ear(reg: SceneObjectRegistry, t: float, dmg: float = 0.0) -> None:
    """V11 ear cutaway, with the V12 outer ear (helix, antihelix, concha, lobe) instead of a tube + blob."""
    reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 2.6, 0.03, "#F472B6", emit=1.0)))
    reg.add("outer_ear", V.ear(pos=(-2.05, 1.0, 0.0), s=2.0, cut=True))
    reg.add("ear_canal", cy(0.15, 0.12, 1.1, "#FDA4AF", pos=(-1.05, 1.0, 0.0), rot=(0, 0, PI / 2), seg=18, alpha=0.55))
    reg.add("eardrum", M(cy(0.2, 0.2, 0.02, "#FB7185", pos=(-0.48 + 0.03 * math.sin(t * 30), 1.0, 0.0), rot=(0, 0, PI / 2 + 0.2), seg=22, emit=0.6 + 1.5 * dmg),
                         *[sp(0.05, "#F8FAFC", (-0.3 + 0.13 * k, 1.05 + 0.04 * k, 0.0)) for k in range(3)]))
    pts = [(0.55 + (0.42 - 0.035 * k) * math.cos(k * 0.45), 1.0 + (0.42 - 0.035 * k) * math.sin(k * 0.45), 0.0) for k in range(11)]
    reg.add("cochlea_spiral", M(tb(pts, 0.07, "#F9A8D4", emit=0.4), tb([(0.2, 1.05, 0), (0.55, 1.42, 0)], 0.05, "#F9A8D4")))
    hair = []
    for k in range(12):
        bend = dmg * (0.6 if k % 3 else 1.0)
        bx0 = -0.35 + 0.08 * k
        hair.append(tb([(bx0, 0.2, 0.8), (bx0 + 0.08 * bend, 0.42, 0.8), (bx0 + 0.18 * bend, 0.55 - 0.15 * bend, 0.8)], 0.012,
                       "#EF4444" if bend > 0.5 and k % 3 == 0 else "#86EFAC", emit=2.0))
    hair.append(bx(1.1, 0.06, 0.2, "#F472B6", pos=(0.1, 0.18, 0.8)))
    reg.add("hair_cells", M(hair))


# ---- K3: plant, generators, pumps, map ---------------------------------------------------------------------------
SEA_Z = v11s.SEA_Z
MAP_K = 0.15
GEN_P = ((-2.6, 0.0, -2.2), (-1.5, 0.0, -2.2))
PUMP_P = ((0.0, 0.0, SEA_Z + 0.8), (1.1, 0.0, SEA_Z + 0.8))


def _npp(reg: SceneObjectRegistry, t: float, steam: float = 1.0, gens: bool = True, pumps: bool = True,
         running: float = 1.0, flooded: float = 0.0) -> None:
    reg.add("site_ground", M(ground("#3F6212"), bx(9.0, 0.06, 5.2, "#A8A29E", pos=(0.4, 0.03, -0.6))))
    v11s._sea(reg, t)
    reg.add("seawall", bx(14.0, 0.8, 0.3, "#78716C", pos=(0.0, 0.4, SEA_Z + 0.2)))
    reg.add("reactor_dome", V.nuclear_plant(pos=(-0.4, 0.0, 0.0), s=1.7))
    reg.add("turbine_hall", smoke((2.2, 2.0 + 0.2 * ((t * 1.5) % 1.0), 0.0), 0.6 * steam + 0.05, 5, "#F1F5F9", 0.6))
    if gens:
        reg.add("diesel_generators", M(*[V.diesel_generator(pos=g, s=0.85, running=running, flooded=flooded) for g in GEN_P]))
    if pumps:
        reg.add("cooling_pumps", M(*[V.water_pump(pos=pp, s=0.75, spinning=running, flow=running) for pp in PUMP_P],
                                   tb([(0.0, 0.35, SEA_Z + 1.0), (0.0, 0.35, -1.0), (-0.3, 0.35, -0.8)], 0.06, "#3B82F6"),
                                   tb([(1.1, 0.35, SEA_Z + 1.0), (1.1, 0.35, -0.8)], 0.06, "#3B82F6")))


def map_xz(lon: float, lat: float) -> tuple:
    return V.map_point(lon, lat, MAP_K)


BABEL = (106.4, -2.4)
KALBAR = (109.3, 0.2)


def _map(reg: SceneObjectRegistry, t: float, babel_glow: float = 1.0) -> None:
    reg.add("map_sea_plane", ground("#0C4A6E"))
    reg.add("indonesia_islands", V.indonesia_map(k=MAP_K, highlight=("bangka", "belitung")))
    bx_, bz_ = map_xz(*BABEL)
    reg.add("babel_island", ring_xz((bx_, 0.08, bz_), 0.55 + 0.04 * math.sin(t * 4), 0.025, "#22D3EE", emit=2.6 * babel_glow))


# install the swaps (V11 builders look these names up at call time)
for _name, _fn in {"_truck": _truck, "_cargo_heap": _cargo_heap, "_odol": _odol, "_coins": coins12, "_bills": bills12,
                   "_hourglass": hourglass12, "_balance": balance12, "_horeg": _horeg, "_speaker_tower": _speaker_tower,
                   "_ear": _ear, "_npp": _npp, "_map": _map}.items():
    setattr(v11s, _name, _fn)


def seg(text: str, h: float, hx: str, pos: Vec, emit: float = 2.6) -> Mesh:
    """7-segment digits on a dark backing plate (always readable against any set)."""
    w = len(text) * h * 0.72 + h * 0.3
    return M(bx(w, h * 1.45, 0.04, "#0B1120", pos=(pos[0], pos[1], pos[2] - 0.035), emit=0.05),
             V.seven_seg(text, h, hx, pos=pos, emit=emit))


# =============================================================================
# 2. Rebuilt shots
# =============================================================================
def _road(reg: SceneObjectRegistry, t: float, shoulder: bool = True, scroll: float = 0.0) -> None:
    v11s._highway(reg, t, shoulder=shoulder, scroll=scroll)


def _build_k1(scene: str, p: float, reg: SceneObjectRegistry) -> Cam:
    t = p * 2.0
    u = ease(p)
    if scene == "etle_gantry":
        _road(reg, t)
        x = -2.4 + 2.2 * u
        _odol(reg, (x, 0.0, 0.8), t)
        reg.add("etle_gantry_frame", V.etle_gantry(pos=(1.4, 0.0, 0.0), span=2.6, flash=1.0 if 0.45 < p < 0.6 else 0.0).transformed(scale=1.0))
        reg.add("etle_cameras", M(*[tb([(1.45, 2.05, z), (x + 0.6, 1.1, 0.8)], 0.012, "#F87171", emit=2.6, alpha=0.5) for z in (-0.5, 0.5)]))
        reg.add("overload_screen_47", M(bx(1.9, 1.1, 0.08, "#0F172A", pos=(-2.0, 3.0, -2.2)), bx(0.1, 2.5, 0.1, "#64748B", pos=(-2.0, 1.25, -2.25)),
                                        V.seven_seg("47", 0.5, "#EF4444", pos=(-2.35, 3.05, -2.13)), V.seven_seg("+", 0.3, "#EF4444", pos=(-1.55, 3.05, -2.13)),
                                        truck12((-2.0, 2.55, -2.13), 0.18, cab="#EF4444", load=1.0)))
        return (3.6, 1.0, 5.2), (0.2, 1.4, 0.2), 50.0

    if scene == "road_damage":
        reg.add("highway_asphalt", M(ground("#3F4A2A"), bx(26.0, 0.03, 4.4, v11s.ROAD, pos=(0, 0.015, 0), rough=0.8)))
        reg.add("potholes", M(V.pothole_road(pos=(-0.9, 0.035, 0.5), w=2.6, d=1.8, damage=0.6 + 0.4 * u, seed=5),
                              V.pothole_road(pos=(1.8, 0.035, -0.6), w=2.2, d=1.6, damage=0.8, seed=9)))
        reg.add("alligator_cracks", M(*[tb([(x0 + 0.25 * i, 0.06, z0 + 0.25 * j), (x0 + 0.25 * i + 0.25, 0.06, z0 + 0.25 * j + 0.08 * math.sin(i + j))], 0.014, "#0A0A0A")
                                        for x0, z0 in ((2.6, 0.9),) for i in range(4) for j in range(3)]))
        reg.add("wheel_ruts", M(*[bx(10.0, 0.012, 0.34, "#18181B", pos=(0, 0.034, z), rough=0.3) for z in (-1.6, 1.6)]))
        reg.add("repair_patches", M(*[cy(0.1, 0.0, 0.32, "#F97316", pos=(-3.0 + 0.6 * k, 0.17, -1.4), seg=10) for k in range(3)]))
        _odol(reg, (-5.6 + 3.0 * u, 0.0, -1.0), t, heap=False)
        return (0.4, 3.4, 2.6), (0.3, 0.0, 0.0), 50.0

    if scene == "repair_cost":
        reg.add("highway_asphalt", M(ground("#3F4A2A"), bx(26.0, 0.03, 4.4, v11s.ROAD, pos=(0, 0.015, 0), rough=0.8)))
        reg.add("money_stack_41", M(V.money_pile(n=8 + int(10 * u), pos=(-1.3, 0.0, 0.2), seed=4).transformed(scale=1.3),
                                    seg("41", 0.42, "#FACC15", (-1.3, 1.35 + 0.15 * u, 0.2))))
        reg.add("road_roller", M(cy(0.5, 0.5, 1.2, "#FACC15", pos=(1.6, 0.5, 0.2), rot=(PI / 2, 0, 0), seg=28, rough=0.3),
                                 cy(0.52, 0.52, 0.06, "#A16207", pos=(1.6, 0.5, 0.82), rot=(PI / 2, 0, 0), seg=28),
                                 bx(1.2, 0.7, 1.0, "#F59E0B", pos=(2.5, 0.75, 0.2)), bx(0.6, 0.6, 0.8, "#0F172A", pos=(2.6, 1.4, 0.2), alpha=0.6),
                                 V.wheel(0.32, 0.22, pos=(2.8, 0.32, 0.72)), V.wheel(0.32, 0.22, pos=(2.8, 0.32, -0.32))))
        reg.add("road_worker", person((0.4, 0.0, 1.3), -0.6, 1.0, role="engineer", jacket="#F97316", t=t))
        reg.add("asphalt_patch_hot", M(V.pothole_road(pos=(0.3, 0.035, -0.9), w=1.6, d=1.0, damage=1.0 - u, seed=3),
                                       smoke((0.3, 0.2, -0.9), 0.7, 5, "#94A3B8", 0.4)))
        return (0.0, 1.5, 4.0), (0.0, 0.8, 0.0), 46.0

    if scene == "driver_wage":
        reg.add("lab_floor", M(ground("#1C1917"), ring_xz((0, 0.02, 0), 2.0, 0.03, "#FACC15", emit=1.2)))
        reg.add("wage_coins", M(V.banknote(pos=(-0.55, 0.02, 0.35), yaw=0.15), V.banknote(pos=(0.05, 0.03, 0.42), yaw=-0.1),
                                coins12((0.75, 0.0, 0.5), 4, 0.1), coins12((0.98, 0.0, 0.3), 2, 0.1)))
        reg.add("wage_number_200", seg("200", 0.36, "#FACC15", (-0.15, 1.25, -0.2)))
        reg.add("driver_wallet", M(V.rbox(0.5, 0.06, 0.36, "#78350F", pos=(0.9, 0.04, -0.3), r=0.02) if hasattr(V, "rbox") else bx(0.5, 0.06, 0.36, "#78350F", pos=(0.9, 0.04, -0.3))))
        reg.add("fuel_receipts", M(truck12((-1.2, 0.0, -0.4), 0.42, cab="#F59E0B", load=0.6),
                                   *[bx(0.18, 0.005, 0.32, "#F8FAFC", pos=(-1.4 + 0.12 * k, 0.02 + 0.006 * k, 0.6), rot=(0, 0.3 * k, 0), emit=0.5) for k in range(4)]))
        return (0.2, 1.0, 2.3), (-0.1, 0.55, 0.1), 46.0

    if scene == "axle_press":
        v11s._road_layers(reg, 0.12 * u)
        reg.add("axle_wheel_pair", M(V.wheel(0.42, 0.26, pos=(-0.25, 2.12 - 0.12 * u, 0.4)), V.wheel(0.42, 0.26, pos=(0.62, 2.12 - 0.12 * u, 0.4)),
                                     bx(1.4, 0.1, 0.1, "#1F2937", pos=(0.18, 2.12 - 0.12 * u, 0.4)),
                                     V.overloaded_truck(1.0).transformed(pos=(0.9, 0.0, 0.0)).transformed(pos=(0.0, 2.0 - 0.12 * u, -0.6), scale=0.9)))
        reg.add("stress_bulb", M(*[M(sp(1.0, c, (0, 0, 0), alpha=0.22, emit=0.8).transformed(scale=(0.35 + 0.32 * k, 0.25 + 0.3 * k * (0.5 + 0.5 * u), 0.5), pos=(0.18, 1.62, 0.9)))
                                   for k, c in enumerate(("#EF4444", "#F97316", "#FACC15", "#FDE68A"))]))
        reg.add("load_arrow_down", arrow((0.18, 3.6, 0.6), (0.18, 2.75, 0.6), "#EF4444", 0.07, 3.0))
        return (0.6, 2.0, 4.8), (0.1, 1.7, 0.3), 46.0

    if scene == "power_law":
        reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 3.2, 0.03, "#F59E0B", emit=1.0)))
        reg.add("load_weight_1x", truck12((-1.6, 0.0, -0.9), 0.75, cab="#22C55E", load=0.0))
        reg.add("damage_bar_1", M(V.pothole_road(pos=(-1.6, 0.03, 0.55), w=1.6, d=1.0, damage=0.12, seed=2), seg("1", 0.3, "#22C55E", (-1.6, 0.55, 1.15))))
        reg.add("load_weight_2x", M(truck12((1.6, 0.0, -0.9), 0.75, cab="#EF4444", load=1.0, sag=1.0), seg("2", 0.3, "#F59E0B", (1.9, 1.65, -0.9)),
                                    V.seven_seg("x", 0.3, "#F59E0B", pos=(1.5, 1.65, -0.88))))
        reg.add("damage_bars_16", V.pothole_road(pos=(1.6, 0.03, 0.55), w=1.6, d=1.0, damage=0.25 + 0.75 * u, seed=7))
        reg.add("damage_number_16", M(seg("16", 0.36, "#EF4444", (1.75, 0.6, 1.15)), V.seven_seg("x", 0.3, "#EF4444", pos=(1.2, 0.6, 1.17))))
        return (0.0, 1.9, 3.7), (0.0, 0.5, 0.0), 48.0

    if scene == "ten_percent":
        reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 2.8, 0.03, "#F59E0B", emit=1.0)))
        reg.add("load_bar_110", M(truck12((-1.4, 0.0, -0.8), 0.7, cab="#F59E0B", load=0.35), seg("+10%", 0.24, "#F59E0B", (-1.4, 1.55, -0.8))))
        reg.add("damage_bar_146", M(V.pothole_road(pos=(-1.4, 0.03, 0.6), w=1.5, d=0.95, damage=0.3, seed=4),
                                    V.pothole_road(pos=(1.4, 0.03, 0.6), w=1.5, d=0.95, damage=0.3 + 0.35 * u, seed=4)))
        reg.add("number_plus_46", seg("+46%", 0.3, "#EF4444", (1.4, 1.55, -0.2)))
        reg.add("compare_arrow", arrow((-0.4, 0.5, 0.6), (0.4, 0.5, 0.6), "#FACC15", 0.05, 2.6))
        return (0.0, 1.8, 3.6), (0.0, 0.6, 0.0), 48.0

    if scene == "tridem":
        _road(reg, t, shoulder=False)
        a = 1.0 if p < 0.5 else 0.0                       # first half: 2 axles; second half: 3 axles
        two = M(V.truck_cab("#F59E0B"), V.chassis(1.75, pos=(-0.28, 0, 0), axles=(-1.20, -1.62)),
                V.overloaded_truck(0.4).transformed(pos=(0, 0, 0)))
        three = M(V.truck_cab("#0EA5E9"), V.chassis(1.75, pos=(-0.28, 0, 0), axles=(-0.98, -1.36, -1.74)),
                  V.rbox(1.70, 0.55, 0.74, "#E5E7EB", pos=(-1.15, 0.575, 0.0), r=0.03),
                  *[V.rbox(0.28, 0.15, 0.34, "#C8A165", pos=(-0.45 - i * 0.30, 0.94, -0.18 + j * 0.36), r=0.07) for i in range(5) for j in range(2)])
        k = 1.5
        if a > 0.0:
            reg.add("tridem_truck", two.transformed(pos=(0.875, 0, 0)).transformed(pos=(-0.4, 0.0, 0.4), scale=k))
            reg.add("pressure_footprints", M(*[ring_xz((-0.4 + (x + 0.875) * k, 0.04, 0.4 + 0.33 * k + 0.25), 0.3, 0.03, "#EF4444", emit=3.0) for x in (-1.20, -1.62)]))
            reg.add("tridem_axles", seg("2", 0.32, "#EF4444", (-0.9, 2.6, 0.4)))
        else:
            reg.add("tridem_truck", three.transformed(pos=(0.875, 0, 0)).transformed(pos=(-0.4, 0.0, 0.4), scale=k))
            reg.add("pressure_footprints", M(*[ring_xz((-0.4 + (x + 0.875) * k, 0.04, 0.4 + 0.33 * k + 0.25), 0.22, 0.03, "#22C55E", emit=3.0) for x in (-0.98, -1.36, -1.74)]))
            reg.add("tridem_axles", seg("-70%", 0.3, "#22C55E", (-0.9, 2.6, 0.4)))
        reg.add("tridem_check", (check_mark((0.9, 2.6, 0.4), 0.3) if a == 0.0 else question_mark((0.9, 2.6, 0.4), 0.3)))
        return (1.2, 1.0, 5.6), (-0.6, 0.9, 0.4), 48.0

    if scene == "boundary":
        reg.add("test_field", ground("#3F6212"))
        reg.add("test_loop_track", M(*[ring_xz((0, 0.02, 0), r, 0.12, "#3F3F46", n=48) for r in (2.6, 2.75, 2.9)], ring_xz((0, 0.03, 0), 2.75, 0.015, "#F8FAFC", emit=0.6, n=48)))
        a = t * 1.5
        reg.add("old_test_trucks", M(*[truck12((2.75 * math.cos(a + k * 2.1), 0.0, 2.75 * math.sin(a + k * 2.1)), 0.55, yaw=-(a + k * 2.1) - PI / 2, cab="#4D7C0F", load=0.5) for k in range(3)]))
        reg.add("year_1958", seg("1958", 0.5, "#FDE68A", (-0.5, 1.0, 0.0)))
        reg.add("exponent_range", M(seg("2-4", 0.5, "#38BDF8", (1.2, 2.0, 0.0)),
                                    bx(1.3 * (0.2 + 0.8 * u), 0.06, 0.06, "#38BDF8", pos=(0.55 + 0.65 * (0.2 + 0.8 * u), 1.45, 0.0), emit=2.6)))
        return (0.0, 2.2, 4.2), (0.2, 0.8, 0.0), 48.0

    if scene == "poll":
        left = M(truck12((0.0, 0.0, 0.0), 0.32, cab="#0EA5E9", load=0.0), check_mark((0.0, 0.8, 0.2), 0.16))
        right = hourglass12((0.0, 0.0, 0.0), 0.45, 0.4 + 0.4 * p)
        return poll_stage(reg, p, ("poll_plinth_zero_odol", "poll_plinth_tunda"), left, right)
    return _V11["KT-K1"](scene, p, reg)


def _build_k2(scene: str, p: float, reg: SceneObjectRegistry) -> Cam:
    t = p * 2.0
    u = ease(p)
    if scene == "db_meter":
        reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 2.4, 0.03, "#22C55E", emit=1.0)))
        reg.add("db_meter_dial", V.sound_level_meter("85", pos=(-0.9, 0.0, 0.2), s=1.9, warn=False))
        reg.add("number_85", seg("85", 0.4, "#22C55E", (0.7, 2.0, 0.0)))
        reg.add("clock_8h", M(v11s._clock((0.7, 1.0, 0.0), 0.67 * (0.3 + 0.7 * u), 0.5, "#22C55E"), seg("8", 0.26, "#F8FAFC", (1.5, 1.0, 0.0))))
        reg.add("number_135", V.ear(pos=(1.7, 0.45, 0.4), s=0.6))
        return (0.0, 1.3, 4.4), (0.0, 1.1, 0.0), 44.0

    if scene == "log_ruler":
        reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 2.6, 0.03, "#A78BFA", emit=1.0)))
        reg.add("linear_ruler", V.sound_level_meter("135", pos=(-1.3, 0.0, 0.3), s=1.8))
        reg.add("log_ruler", M(*[V.speaker_cabinet(pos=(0.1 + 0.55 * i, 0.0, -0.2), w=0.36 + 0.06 * i, h=0.5 + 0.12 * i, d=0.3) for i in range(4)]))
        reg.add("db_mini_meter", v11s._db_dial((0.9, 2.3, -0.2), 85 + 50 * u, 0.5))
        reg.add("ruler_question", question_mark((-1.3, 2.4, 0.3), 0.32))
        return (0.0, 1.5, 4.8), (0.0, 1.1, 0.0), 44.0

    if scene == "energy_x10":
        reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 2.8, 0.03, "#A78BFA", emit=1.0)))
        reg.add("energy_cubes_x10", M(V.speaker_cabinet(pos=(-1.8, 0.0, 0.3), w=0.5, h=0.78, d=0.42), seg("1", 0.3, "#22C55E", (-1.8, 1.25, 0.3))))
        n = max(1, int(10 * min(1.0, 1.4 * u)))
        reg.add("db_step_stairs", M(*[V.speaker_cabinet(pos=(-0.2 + 0.5 * (k % 5), 0.8 * (k // 5), 0.0), w=0.48, h=0.78, d=0.42) for k in range(n)]))
        reg.add("times_10_label", M(seg("10", 0.36, "#FACC15", (0.95, 2.15, 0.0)), V.seven_seg("x", 0.3, "#FACC15", pos=(0.25, 2.15, 0.02)),
                                    seg("+10", 0.24, "#A78BFA", (-1.8, 1.75, 0.3))))
        return (0.0, 1.3, 4.0), (0.0, 0.9, 0.0), 48.0

    if scene == "energy_100k":
        reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 3.2, 0.03, "#EF4444", emit=1.0)))
        reg.add("energy_tiny_cube", M(V.speaker_cabinet(pos=(-2.0, 0.0, 0.6), w=0.3, h=0.46, d=0.26), seg("85", 0.2, "#22C55E", (-2.0, 0.75, 0.6))))
        g = 0.55 + 0.45 * u
        reg.add("energy_giant_block", V.speaker_wall(6, 6, pump=0.5 + 0.5 * math.sin(t * 22), cell=0.42).transformed(pos=(0.6, 0.0, -0.6), scale=g))
        reg.add("number_100000", M(seg("100000", 0.3, "#FACC15", (0.35, 3.25, 0.4)), V.seven_seg("x", 0.28, "#FACC15", pos=(-1.25, 3.25, 0.42))))
        reg.add("number_135_tag", seg("135", 0.24, "#F8FAFC", (0.6, 2.75 * g + 0.25, 0.2)))
        return (0.0, 1.8, 6.2), (0.0, 1.5, 0.0), 48.0

    if scene == "safe_15":
        reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 2.4, 0.03, "#EF4444", emit=1.0)))
        reg.add("clock_15_min", V.hourglass(pos=(-1.2, 0.0, 0.2), s=1.6, sand=1.0 - u))
        reg.add("number_100_db", M(V.sound_level_meter("100", pos=(0.1, 0.0, 0.3), s=1.4), ))
        reg.add("number_15", seg("15", 0.4, "#EF4444", (1.3, 1.6, 0.0)))
        reg.add("ear_warning_icon", V.ear(pos=(1.3, 0.55, 0.2), s=0.8))
        return (0.0, 1.2, 4.2), (0.0, 0.9, 0.0), 44.0

    if scene == "distance":
        reg.add("village_road", M(ground("#1C1917"), bx(26.0, 0.02, 3.4, "#3F3F46", pos=(0, 0.01, 0.9), rough=0.8)))
        truck, wall = horeg_parts((-2.2, 0.0, 0.0), t, rows=4, k=1.1)
        reg.add("speaker_tower", M(truck, wall))
        cx = -2.6
        reg.add("distance_rings", M(*[ring_xz((cx, 0.04, 0.6), r, 0.05, c, emit=2.6, n=56) for r, c in ((1.4, "#EF4444"), (3.0, "#F97316"), (6.0, "#22C55E"))]))
        reg.add("number_10m", M(seg("10", 0.5, "#EF4444", (cx + 1.4, 1.0, 1.6)), seg("100", 0.42, "#F8FAFC", (cx + 1.4, 1.85, 1.6))))
        reg.add("number_40m", M(seg("55", 0.5, "#22C55E", (cx + 6.0, 1.0, 1.6)), seg("85", 0.42, "#F8FAFC", (cx + 6.0, 1.85, 1.6))))
        reg.add("listeners_near_far", M(person((cx + 1.6, 0.0, -0.4), -1.4, 1.0, role="civilian_f", jacket="#DB2777", startled=0.8, t=t),
                                        person((cx + 6.2, 0.0, -0.2), -1.4, 1.0, role="civilian_m", jacket="#0EA5E9", t=t),
                                        V.house_genteng(pos=(cx + 4.3, 0.0, -1.8), s=1.6, shake=0.3 * (1 - u), t=t)))
        return (0.4, 4.2, 5.4), (0.4, 0.4, 0.4), 52.0

    if scene == "economy":
        reg.add("village_road", M(ground("#1C1917"), bx(26.0, 0.02, 3.4, "#3F3F46", pos=(0, 0.01, 0.9), rough=0.8)))
        carts = []
        for k, (x, c) in enumerate(((-2.0, "#0EA5E9"), (0.0, "#16A34A"))):
            carts += [bx(1.1, 0.55, 0.62, c, pos=(x, 0.62, -0.6)), bx(1.15, 0.05, 0.66, "#F8FAFC", pos=(x, 0.92, -0.6)),
                      bx(0.9, 0.32, 0.5, "#E0F2FE", pos=(x, 1.12, -0.6), alpha=0.45),            # glass display case
                      V.wheel(0.2, 0.1, pos=(x - 0.38, 0.2, -0.24)), V.wheel(0.2, 0.1, pos=(x + 0.38, 0.2, -0.24)),
                      tb([(x + 0.55, 0.85, -0.6), (x + 1.0, 0.7, -0.6)], 0.025, "#78350F"),            # push handle
                      cy(0.75, 0.0, 0.32, "#F8FAFC" if k else "#FACC15", pos=(x, 2.05, -0.6), seg=14), cy(0.02, 0.02, 1.0, "#78350F", pos=(x, 1.5, -0.6), seg=6),
                      smoke((x - 0.2, 1.4, -0.6), 0.35, 4, "#E5E7EB", 0.5)]
        reg.add("food_carts", M(carts))
        reg.add("sound_crew", M(person((1.6, 0.0, 0.4), -0.6, 1.0, role="engineer", jacket="#111827", t=t), person((2.3, 0.0, 0.0), -1.2, 1.0, role="engineer", jacket="#111827", point=0.6, t=t)))
        reg.add("rental_amp_racks", M(V.speaker_cabinet(pos=(2.0, 0.0, -1.0)), V.speaker_cabinet(pos=(2.55, 0.0, -1.0))))
        reg.add("cash_flow_arrows", M(*[V.banknote(pos=(-1.6 + 2.0 * k + 0.5 * u, 2.6 + 0.1 * math.sin(t * 3 + k), -0.3), yaw=0.3).transformed(rot=(1.2, 0, 0)) for k in range(2)]))
        return (0.2, 1.4, 3.9), (0.1, 1.0, -0.4), 48.0

    if scene == "poll":
        left = M(stop_ring((0.0, 0.85, 0.2), 0.22), _speaker_tower((-0.3, 0.0, -0.1), 0.22, rows=2))
        right = M(V.sound_level_meter("85", pos=(0.0, 0.0, 0.0), s=0.75, warn=False))
        return poll_stage(reg, p, ("poll_plinth_larang", "poll_plinth_atur_db"), left, right)
    return _V11["KT-K2"](scene, p, reg)


def _build_k3(scene: str, p: float, reg: SceneObjectRegistry) -> Cam:
    t = p * 2.0
    u = ease(p)
    if scene == "reactor_quake":
        _V11["KT-K3"](scene, p, reg)
        return (1.7, 0.6, 3.9), (0.1, 1.0, 0.0), 50.0

    if scene == "plan_map":
        _map(reg, t)
        sites = [map_xz(*BABEL), map_xz(*KALBAR)]
        reg.add("site_markers", M(*[V.location_pin(pos=(x, 0.06 + 0.05 * math.sin(t * 5 + i), z), s=2.2) for i, (x, z) in enumerate(sites)]))
        reg.add("year_2032", seg("2032", 0.4, "#22D3EE", (0.9, 1.3, -1.6)))
        reg.add("mini_smr_icon", V.nuclear_plant(pos=(sites[0][0] - 0.5, 0.06, sites[0][1] + 0.9), s=0.25 + 0.15 * u))
        cx_, cz_ = (sites[0][0] + sites[1][0]) / 2, (sites[0][1] + sites[1][1]) / 2
        return (cx_ - 0.2, 2.6, cz_ + 2.2), (cx_, 0.1, cz_ - 0.1), 50.0

    if scene == "ring_of_fire":
        reg.add("map_sea_plane", ground("#0C4A6E"))
        reg.add("indonesia_islands", V.indonesia_map(k=MAP_K))
        reg.add("ring_of_fire_line", V.indonesia_map(k=MAP_K, ring=True, sea=False))
        epi = [map_xz(110.4, -8.3), map_xz(100.4, -0.9), map_xz(119.8, -0.9), map_xz(124.8, 1.5)]
        reg.add("quake_epicenters", M(*[ring_xz((x, 0.09, z), 0.15 + 0.5 * ((t * 0.8 + i * 0.25) % 1.0), 0.02, "#EF4444", emit=2.8) for i, (x, z) in enumerate(epi)]))
        reg.add("volcano_cones", M(*[M(cy(0.25, 0.05, 0.35, "#7C2D12", pos=(x, 0.2, z), seg=14), smoke((x, 0.45, z), 0.2, 3, "#A8A29E", 0.5)) for x, z in epi[:2]]))
        return (0.0, 3.8, 3.2), (0.0, 0.0, -0.3), 54.0

    if scene == "babel_low":
        _map(reg, t)
        bx_, bz_ = map_xz(*BABEL)
        jx, jz = map_xz(110.4, -7.6)
        reg.add("low_seismic_rings", M(*[ring_xz((bx_, 0.09, bz_), 0.1 + 0.2 * ((t + k * 0.5) % 1.0), 0.015, "#22C55E", emit=2.6) for k in range(2)]))
        reg.add("java_quake_rings", M(*[ring_xz((jx, 0.09, jz), 0.2 + 0.8 * ((t * 0.8 + k * 0.33) % 1.0), 0.025, "#EF4444", emit=2.6) for k in range(3)]))
        reg.add("babel_check", check_mark((bx_, 0.7, bz_), 0.3))
        return (bx_, 3.4, bz_ + 3.0), (bx_, 0.1, bz_ + 0.3), 46.0

    if scene == "coal_plant":
        reg.add("site_ground", ground("#44403C"))
        reg.add("coal_power_plant", M(bx(2.6, 1.4, 1.6, "#78716C", pos=(0.0, 0.7, -0.6)), *[cy(0.28, 0.2, 3.4, "#A8A29E", pos=(-0.8 + 1.6 * k, 1.7, -1.4), seg=18) for k in range(2)],
                                      *[ring_xz((-0.8 + 1.6 * k, 3.0, -1.4), 0.24, 0.04, "#DC2626") for k in range(2)], V.cooling_tower(pos=(-2.6, 0.0, -1.6), h=2.4, steam=1.0)))
        reg.add("coal_smoke", M(*[smoke((-0.8 + 1.6 * k + 0.3 * u, 3.6 + 0.4 * ((t + k * 0.5) % 1.0), -1.4), 1.4, 7, "#57534E", 0.75) for k in range(2)]))
        reg.add("coal_pile", V.coal_heap(1.6, 0.6, 1.2, pos=(2.4, 0.0, 0.7), n=90))
        reg.add("coal_conveyor", V.dump_truck_coal(pos=(1.2 + 0.6 * u, 0.0, 1.6)).transformed(scale=1.0))
        return (1.0, 1.2, 4.7), (0.3, 1.5, -0.4), 52.0

    if scene == "fuel_pellet":
        reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 2.6, 0.03, "#22D3EE", emit=1.0)))
        reg.add("fuel_pellet", M(ring_xz((-0.75, 0.03, 0.5), 0.62, 0.025, "#22D3EE", emit=2.6),
                                 V.fuel_pellet(pos=(-0.75, 0.0, 0.5), s=11.0, glow=0.25 + 0.2 * math.sin(t * 4) ** 2)))   # magnified pellet
        reg.add("fingertip_hand", seg("1", 0.3, "#22D3EE", (-0.75, 1.15, 0.5)))
        reg.add("equals_sign", M(bx(0.5, 0.07, 0.05, "#F8FAFC", pos=(0.2, 0.85, 0.4), emit=2.0), bx(0.5, 0.07, 0.05, "#F8FAFC", pos=(0.2, 0.65, 0.4), emit=2.0)))
        reg.add("coal_ton_pile", M(V.dump_truck_coal(pos=(0.0, 0.0, 0.0), fill=1.0).transformed(pos=(1.75, 0.0, -0.2), scale=0.75),
                                   V.coal_heap(0.9, 0.4, 0.7, pos=(1.3, 0.0, 0.75), n=50), seg("1", 0.3, "#F8FAFC", (1.5, 1.45, 0.4))))
        return (0.0, 1.3, 3.7), (0.0, 0.7, 0.2), 48.0

    if scene == "waste_cask":
        reg.add("lab_floor", M(ground("#1E293B"), bx(5.0, 0.04, 3.0, "#475569", pos=(0, 0.02, -0.4))))
        reg.add("dry_casks", M(*[V.waste_cask(pos=(-1.6 + 1.0 * k, 0.04, -0.8 + 0.25 * (k % 2)), s=1.6) for k in range(4)]))
        reg.add("radiation_trefoil", V.radiation_sign(pos=(1.9, 1.5, 0.4), r=0.45, board="triangle"))
        reg.add("waste_timeline", M(V.hourglass(pos=(1.8, 0.0, 0.9), s=1.0, sand=0.9 - 0.2 * u), seg("1000", 0.22, "#FACC15", (0.2, 2.2, 0.4))))
        reg.add("spent_fuel_pool", M(bx(1.6, 0.06, 0.9, "#0EA5E9", pos=(-1.2, 0.05, 1.0), alpha=0.7, emit=0.8)))
        return (0.2, 1.8, 5.0), (0.0, 0.9, -0.2), 46.0

    if scene == "decay_heat":
        v11s._reactor_cut(reg, t, ins=1.0, heat=0.45, shell=False)
        reg.add("decay_thermometer", V.thermometer(pos=(-1.4, 0.0, 0.4), s=2.6, level=0.5 + 0.35 * u))
        reg.add("heat_shimmer", M(*[tb([(-0.3 + 0.15 * k, 1.5 + 0.08 * j, 0.0 + 0.05 * math.sin(j + t * 8 + k)) for j in range(10)], 0.01, "#FB923C", emit=2.6, alpha=0.7) for k in range(5)],
                                  *([seg("30", 0.32, "#F97316", (1.3, 2.4, 0.4))] if p > 0.5 else [])))
        return (0.6, 1.4, 4.0), (-0.1, 1.2, 0.0), 44.0

    if scene == "gen_flood":
        _npp(reg, t, steam=0.1, running=1.0 - u, flooded=u)
        wl = 0.18 + 0.24 * u                              # water climbs over the generator skids up to mid-body
        reg.add("flood_water", M(*[bx(1.0, wl, 1.04, "#0E4F6B", pos=(-4.5 + 1.0 * i, wl / 2, -3.28 + 1.04 * j), bevel=0.0, emit=0.1, rough=0.75)   # tiled: no near-plane clipping
                                   for i in range(9) for j in range(5)],
                                 *[ring_xz((GEN_P[k][0] + 0.0, wl + 0.01, GEN_P[k][2]), 0.55 + 0.1 * math.sin(t * 6 + k), 0.03, "#E0F2FE", emit=1.2) for k in range(2)],
                                 *[tb([(-4.5 + 0.9 * j, wl + 0.01, -0.2 + 0.6 * i + 0.15 * math.sin(j + t * 3)) for j in range(10)], 0.015, "#BAE6FD", emit=0.8) for i in range(2)]))
        reg.add("short_sparks", M(*[smoke((GEN_P[k][0], wl + 0.3, GEN_P[k][2]), 0.3, 3, "#E2E8F0", 0.5) for k in range(2)]))
        reg.add("pump_stop_sign", M(stop_ring((PUMP_P[0][0] + 0.5, 1.6, PUMP_P[0][2]), 0.35), stop_ring((GEN_P[0][0] + 0.5, 2.0, GEN_P[0][2]), 0.3)))
        reg.add("floating_debris", M(*[bx(0.18, 0.04, 0.08, "#78350F", pos=(-3.4 + 0.5 * k, wl + 0.03, -1.4 + 0.2 * math.sin(k)), rot=(0, k, 0)) for k in range(6)]))
        return (-3.4, 1.2, 0.4), (-1.9, 0.6, -2.2), 50.0

    if scene == "passive_cool":
        reg.add("lab_floor", M(ground(LAB), ring_xz((0, 0.02, 0), 2.6, 0.03, "#22C55E", emit=1.0)))
        reg.add("smr_module", M(V.nuclear_plant(pos=(-0.6, 0.0, -1.2), s=1.0),
                                cy(0.42, 0.42, 1.5, "#94A3B8", pos=(0.0, 0.75, 0.3), seg=24, alpha=0.45),
                                *[cy(0.03, 0.03, 0.7, "#22D3EE", pos=(-0.15 + 0.1 * i, 0.55, 0.2 + 0.1 * j), seg=6, emit=2.0) for i in range(4) for j in range(3)]))
        reg.add("passive_water_tank", M(cy(0.8, 0.8, 0.7, "#1E3A8A", pos=(0.0, 2.75, 0.3), seg=28, alpha=0.55), cy(0.76, 0.76, 0.55, "#38BDF8", pos=(0.0, 2.7, 0.3), seg=28, alpha=0.6, emit=0.6)))
        reg.add("gravity_arrows", M(*[arrow((x, 2.35, 0.9), (x, 1.5 - 0.2 * u, 0.9), "#38BDF8", 0.04, 2.8) for x in (-0.6, 0.6)]))
        f = (t * 0.6) % 1.0
        reg.add("convection_loop", M(tb([(0.45, 0.4, 0.8), (1.2, 0.6, 0.8), (1.2, 2.2, 0.8), (0.6, 2.4, 0.8)], 0.03, "#F97316", emit=2.0),
                                     tb([(-0.6, 2.4, 0.8), (-1.2, 2.2, 0.8), (-1.2, 0.6, 0.8), (-0.45, 0.4, 0.8)], 0.03, "#38BDF8", emit=2.0),
                                     sp(0.06, "#FDE68A", (1.2, 0.6 + 1.6 * f, 0.8), emit=3.0), sp(0.06, "#BAE6FD", (-1.2, 2.2 - 1.6 * f, 0.8), emit=3.0)))
        reg.add("no_pump_icon", M(V.water_pump(pos=(2.0, 0.0, 0.6), s=0.7, spinning=0.0, flow=0.0), v11s._xmark((2.0, 1.1, 0.7), 0.25)))
        return (0.4, 1.6, 5.0), (0.3, 1.4, 0.2), 46.0

    if scene == "boundary":
        reg.add("desk_floor", ground("#1E293B"))
        reg.add("blueprint_sheet", M(bx(2.6, 0.06, 1.7, "#78350F", pos=(0.0, 0.77, 0.0)), *[cy(0.05, 0.05, 0.76, "#78350F", pos=(x, 0.38, z), seg=8) for x in (-1.2, 1.2) for z in (-0.75, 0.75)],
                                     V.indonesia_map(pos=(-0.55, 0.82, -0.1), k=0.035, highlight=("bangka", "belitung", "borneo"))))
        reg.add("site_question", question_mark((-0.5, 1.35 + 0.05 * math.sin(t * 4), 0.0), 0.4))
        reg.add("regulation_folder", V.draft_document(pos=(0.65, 0.81, 0.15), s=1.7))
        reg.add("pending_hourglass", V.hourglass(pos=(1.0, 0.8, -0.45), s=0.8, sand=1.0 - u))
        return (0.3, 1.9, 2.1), (0.2, 0.95, 0.0), 46.0

    if scene == "poll":
        left = M(V.nuclear_plant(pos=(-0.25, 0.0, 0.0), s=0.32), check_mark((0.0, 0.85, 0.2), 0.16))
        right = M(V.nuclear_plant(pos=(-0.25, 0.0, 0.0), s=0.32), stop_ring((0.0, 0.85, 0.2), 0.16))
        return poll_stage(reg, p, ("poll_plinth_setuju", "poll_plinth_tolak"), left, right)
    return _V11["KT-K3"](scene, p, reg)


_V11 = {ep: _BUILDERS[ep] for ep in ("KT-K1", "KT-K2", "KT-K3")}
_BUILDERS["KT-K1"] = _build_k1
_BUILDERS["KT-K2"] = _build_k2
_BUILDERS["KT-K3"] = _build_k3

# pointer anchors that moved with the rebuilt sets
SCENE_META["KT-K1"]["power_law"] = _m("reveal_detail", ["load_weight_2x", "damage_bars_16", "damage_number_16", "damage_bar_1", "load_weight_1x"], (1.6, 0.4, 0.55))
SCENE_META["KT-K1"]["tridem"] = _m("fix_step", ["tridem_truck", "tridem_axles", "pressure_footprints", "tridem_check"], (-1.0, 0.4, 1.2))
SCENE_META["KT-K1"]["etle_gantry"] = _m("story_detail", ["etle_gantry_frame", "etle_cameras", "overloaded_truck", "overload_screen_47"], (1.4, 2.0, 0.3))
SCENE_META["KT-K2"]["distance"] = _m("boundary_check", ["distance_rings", "number_10m", "number_40m", "speaker_tower", "listeners_near_far"], (3.4, 0.9, 1.6))
SCENE_META["KT-K2"]["energy_100k"] = _m("reveal_detail", ["energy_giant_block", "energy_tiny_cube", "number_100000"], (0.35, 3.25, 0.4))
SCENE_META["KT-K2"]["db_meter"] = _m("reveal_detail", ["db_meter_dial", "number_85", "clock_8h", "number_135"], (-0.9, 1.5, 0.3))
SCENE_META["KT-K3"]["fuel_pellet"] = _m("reveal_detail", ["fuel_pellet", "fingertip_hand", "equals_sign", "coal_ton_pile"], (-0.9, 0.85, 0.5))
SCENE_META["KT-K3"]["plan_map"] = _m("story_wide", ["indonesia_islands", "babel_island", "site_markers", "year_2032"], (map_xz(*BABEL)[0], 0.6, map_xz(*BABEL)[1]))
SCENE_META["KT-K3"]["babel_low"] = _m("fix_step", ["babel_island", "low_seismic_rings", "java_quake_rings", "babel_check"], (map_xz(*BABEL)[0], 0.3, map_xz(*BABEL)[1]))
SCENE_META["KT-K3"]["ring_of_fire"] = _m("rising_threat", ["ring_of_fire_line", "volcano_cones", "indonesia_islands", "quake_epicenters"], (map_xz(110.4, -8.3)[0], 0.2, map_xz(110.4, -8.3)[1]))


# ---- V12 framing: hero subset (`frame`) and side-crop (`frame_shrink`) so the subject fills >=35% of frame height
_FRAME = {
    "KT-K1": {"etle_gantry": (["overloaded_truck", "etle_gantry_frame"], 0.85), "deadline": (["calendar_2027", "zero_tolerance_barrier"], None),
              "road_damage": (None, 0.7), "repair_cost": (None, 0.75), "driver_ticket": (None, 0.7), "more_trucks": (None, 0.6),
              "boundary": (["year_1958", "exponent_range", "old_test_trucks"], 0.6)},
    "KT-K2": {"horeg_hook": (["speaker_tower", "roof_tiles_shaking", "house_front"], None), "economy": (None, 0.75),
              "city_rules": (["rule_board_ban", "rule_board_limit_100", "rule_divider"], None), "distance": (None, 0.8)},
    "KT-K3": {"reactor_quake": (None, 0.55), "fuel_pellet": (["fuel_pellet", "coal_ton_pile"], None), "plan_map": (["babel_island", "site_markers", "mini_smr_icon"], None),
              "coal_plant": (None, 0.75), "ring_of_fire": (None, 0.7), "tsunami": (["reactor_dome", "diesel_generators"], None),
              "gen_flood": (["diesel_generators", "short_sparks"], None), "boundary": (None, 0.8)},
}
for _ep, _d in _FRAME.items():
    for _sc, (_ids, _k) in _d.items():
        SCENE_META[_ep][_sc] = dict(SCENE_META[_ep][_sc], **({"frame": _ids} if _ids else {}), **({"frame_shrink": _k} if _k else {}))
