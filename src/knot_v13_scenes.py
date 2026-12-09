"""
Knot Theory V13 — "Sains & Survival" scenes in the Lidi Sinematik 2D style (`src/knot_v13_scenes.py`).

Creator decisions (12-09): visual style B (white-head stick figure, orange-shirt hero = "kamu", dark set, one light),
niche broadened to Sains & Survival (second-person "bisakah kamu selamat?" scenarios), same channel.

Each scene: fn(P, u, t) draws in stage coordinates (1080x1920, content zone y 280-1300; HUD header above, captions
at 70-74 %). `SCENES[ep][name] = {fn, ptr, hero}`; `hero` = objects the narration names (density QA checks that
every one of them is drawn and on screen).
"""
from __future__ import annotations

import math
from typing import Callable, Dict

import numpy as np

from src.lidi import props as pr
from src.lidi.core import (
    GREEN, GREY, HERO, INK, OTHER, OTHER2, RED, WHITE, YELLOW, Pen, ease, ease_out, light_cone, lerp, mix, seg,
)
from src.lidi.figure import pose_mix, stickman, walk

SCENES: Dict[str, Dict[str, dict]] = {"KT-N1": {}, "KT-N2": {}, "KT-N3": {}}
PALETTE = {
    "KT-N1": ((7, 10, 26), (30, 38, 66)),       # night toll road
    "KT-N2": ((14, 13, 22), (54, 46, 58)),      # dusk
    "KT-N3": ((12, 10, 14), (46, 38, 30)),      # sodium-lit fuel station
}


def scene(ep: str, name: str, ptr, hero):
    def deco(fn: Callable):
        SCENES[ep][name] = {"fn": fn, "ptr": tuple(ptr), "hero": list(hero)}
        return fn
    return deco


# ============================================================================ shared bits
def night(P: Pen, t: float, moon_xy=(860, 400), hills_y=1000):
    pr.stars(P, t)
    pr.moon(P, *moon_xy)
    pr.hills(P, hills_y, oid="bukit")


def toll_road(P: Pen, t: float, speed: float = 0.0, y: float = 1060, lamp_x=(150,), lamps_scroll: bool = False):
    pr.ground(P, y - 10)
    for lx in lamp_x:
        x = (lx - (t * speed * 0.6 if lamps_scroll else 0)) % 1500 - 200
        head = pr.street_lamp(P, x, y - 40, 560, oid="lampu_jalan")
        light_cone(P, head, 230, y + 90, alpha=0.08)
    pr.guard_rail(P, y - 60, t, speed)
    sx = (980 - (t * speed * 0.6 if lamps_scroll else 0)) % 1500 - 200
    pr.speed_sign(P, sx, y - 50, "100", h=260)
    pr.km_post(P, (sx + 520) % 1500 - 200, y - 50)
    pr.road(P, y, 170, t, speed)


def stage_floor(P: Pen, y: float = 1180, col=(30, 32, 44)):
    pr.ground(P, y, col)
    light_cone(P, (540, 300), 360, y + 40, alpha=0.07)


def car_cutaway(P: Pen, x: float, yg: float, S: float = 2.2, col=(70, 76, 96), t: float = 0.0, spin: float = 0.0,
                oid: str = "mobil", facing: int = 1) -> dict:
    """Big see-through car: body outline + dim interior, so seated figures read at full size."""
    f = facing
    body = [(-210, -30), (-214, -78), (-192, -98), (-120, -104), (-78, -156), (62, -158), (122, -106), (196, -98), (214, -72), (212, -30)]
    pts = [(x + f * S * a, yg + S * b) for a, b in body]
    P.poly(pts, fill=mix(col, (10, 10, 14), 0.45), alpha=0.9)
    for wp in ([(-68, -146), (-6, -146), (-6, -108), (-106, -108)], [(6, -146), (56, -146), (104, -108), (6, -108)]):
        P.poly([(x + f * S * a, yg + S * b) for a, b in wp], fill=(150, 186, 205), alpha=0.22)
        P.poly([(x + f * S * a, yg + S * b) for a, b in wp], ink=(150, 186, 205), w=5)
    P.poly(pts, ink=(150, 170, 210), w=12)
    P.poly(pts, ink=INK, w=4)
    for wx in (-130, 130):
        c = (x + f * wx * S, yg - 34 * S)
        P.circle(c, 34 * S, fill=(26, 26, 30), ink=INK, w=6)
        P.circle(c, 15 * S, fill=(170, 174, 184))
        a = spin * t
        for k in range(3):
            P.line(c, (c[0] + 14 * S * math.cos(a + k * 2.09), c[1] + 14 * S * math.sin(a + k * 2.09)), INK, 4)
    xs = [p[0] for p in pts]
    P.reg(oid, (min(xs), yg - 158 * S, max(xs), yg))
    P.reg("roda", (x - 164 * S, yg - 68 * S, x + 164 * S, yg))
    P.reg("kaca_jendela", (x - 106 * S, yg - 146 * S, x + 104 * S, yg - 108 * S))
    return dict(front=(x + f * 40 * S, yg - 50 * S), rear=(x - f * 80 * S, yg - 50 * S), nose=(x + f * 214 * S, yg - 60 * S),
                dash=(x + f * 120 * S, yg - 104 * S))


def speed_lines(P: Pen, x: float, y: float, t: float, n: int = 6, length: float = 220, col=(220, 230, 250), facing: int = 1):
    for k in range(n):
        ph = (t * 3 + k * 0.37) % 1
        yy = y + (k - n / 2) * 30
        xx = x - facing * (60 + ph * 160)
        P.line((xx, yy), (xx - facing * length * (0.5 + 0.5 * (k % 2)), yy), col, 6, alpha=0.7 * (1 - ph))


def stage_icons(P: Pen, t: float, left: Callable, right: Callable, mood="think"):
    stage_floor(P, 860)
    left(P, 230, 640)
    right(P, 850, 640)
    bob = 6 * math.sin(t * 3)
    stickman(P, 540, 850 + bob * 0, "shrug", s=0.95, mood=mood, oid="kamu")
    P.text(540, 300, "?", 120, YELLOW, stroke=6)


def cta_stage(P: Pen, t: float, prop: Callable):
    stage_floor(P, 1060)
    prop(P)
    stickman(P, 400, 1060, "point_dn", s=1.05, mood="happy", oid="kamu", blink_t=t)


# ============================================================================ KT-N1  Microsleep di tol
E = "KT-N1"


@scene(E, "hook_doze", (520, 1040), ["mobil", "pengemudi", "truk_depan", "zzz"])
def n1_hook(P, u, t):
    night(P, t)
    toll_road(P, t, 900, lamp_x=(150, 900), lamps_scroll=True)
    pr.truck_rear(P, 900 - 50 * u, 1215, 0.8 + 0.12 * u)
    drift = 20 * math.sin(t * 1.3)
    pr.car(P, 470 + 40 * u, 1222 + drift * 0.2, 1.18, col=(200, 60, 60), t=t, spin=30,
           occupants=[("front", "doze", "sleep", HERO, "pengemudi")])
    pr.zzz(P, 520, 960, t, 1.2)
    pr.stopwatch(P, 210, 620, 92, min(1.0, 0.25 + u), oid="stopwatch", label="4 DETIK")


@scene(E, "night_toll", (560, 1110), ["mobil", "spidometer", "jam", "jalan_tol"])
def n1_toll(P, u, t):
    night(P, t, (300, 430))
    toll_road(P, t, 1200, lamp_x=(100, 700, 1300), lamps_scroll=True)
    pr.car(P, 560, 1222, 1.1, col=(200, 60, 60), t=t, spin=34, occupants=[("front", "drive", "tired", HERO, "kamu")])
    speed_lines(P, 300, 1130, t)
    pr.gauge(P, 260, 640, 120, 100, 160, "100", oid="spidometer")
    pr.clock(P, 820, 640, 100, 2, 0, oid="jam")


@scene(E, "feel_strong", (430, 860), ["kamu", "mobil", "energi"])
def n1_strong(P, u, t):
    night(P, t)
    pr.ground(P, 1180, (40, 42, 50))
    head = pr.street_lamp(P, 900, 1180, 600, facing=-1)
    light_cone(P, head, 260, 1220, alpha=0.1)
    pr.car(P, 760, 1180, 0.9, col=(200, 60, 60), facing=-1, lights=False)
    stickman(P, 380, 1180, "flex", s=1.5, mood="determined" if u < 0.6 else "tired", oid="kamu", blink_t=t)
    pr.thermo_bar(P, 150, 520, 900, lerp(0.95, 0.22, ease(u)), mix(GREEN, RED, ease(u)), "energi", "ENERGI")


@scene(E, "head_drop", (540, 640), ["kamu", "setir", "detak_jantung"])
def n1_drop(P, u, t):
    pr.ground(P, 1300, (26, 28, 36))
    pr.car_seat(P, 420, 1260, 2.0, oid="jok")
    k = ease(seg(u, 0.0, 0.7))
    snap = seg(u, 0.78, 0.86)
    pose = pose_mix("drive", "doze", k * (1 - snap))
    mood = "sleep" if (k > 0.5 and snap < 0.5) else ("shock" if snap >= 0.5 else "tired")
    stickman(P, 470, 1100, pose, s=1.9, mood=mood, anchor="hip", oid="kamu")
    pr.steering(P, 780, 860, 2.0)
    pr.heart_line(P, 120, 960, 1240, t, col=RED if snap > 0.5 else GREEN)


@scene(E, "brain_sleep", (540, 660), ["otak", "zzz", "mata"])
def n1_brain(P, u, t):
    stage_floor(P, 1260)
    pr.brain(P, 540, 560, 1.6, asleep=ease(seg(u, 0.1, 0.6)))
    pr.zzz(P, 680, 570, t, 1.2)
    pr.eye(P, 540, 890, 1.2, 1.0, look=(10 * math.sin(t), 0))
    P.text(540, 1010, "MATA TERBUKA", 42, WHITE, stroke=5)


@scene(E, "seconds_bar", (540, 640), ["stopwatch", "skala_detik", "kamu"])
def n1_seconds(P, u, t):
    stage_floor(P, 1240)
    pr.stopwatch(P, 540, 640, 175, lerp(0.1, 1.0, ease(u)), oid="stopwatch")
    n = int(1 + 9 * ease(u))
    for k in range(10):
        x = 120 + k * 94
        P.rect(x - 38, 920, x + 38, 1000, fill=YELLOW if k < n else (50, 52, 64), ink=INK, w=5, r=10)
        P.text(x, 960, str(k + 1), 36, INK if k < n else GREY)
    P.reg("skala_detik", (80, 920, 1000, 1000))
    stickman(P, 540, 1240, "stand", s=0.8, mood="sleep", oid="kamu")


@scene(E, "unaware", (540, 620), ["kamu", "rol_film"])
def n1_unaware(P, u, t):
    stage_floor(P, 1220)
    pr.film_strip(P, 540 - 60 * u, 620, 1.05)
    k = seg(u, 0.25, 0.4)
    stickman(P, 540, 1220, pose_mix("stand", "shock", k), s=1.35, mood="sleep" if k < 0.5 else "shock", oid="kamu")
    if k > 0.5:
        P.text(700, 820, "?", 120, YELLOW, stroke=6)


@scene(E, "calc_speed", (300, 600), ["spidometer", "angka_28", "mobil", "penanda_detik"])
def n1_calc(P, u, t):
    night(P, t, (940, 330), 980)
    toll_road(P, t, 600, y=1080, lamp_x=())
    pr.gauge(P, 290, 600, 150, 100, 160, "100 km/j", oid="spidometer")
    pr.arrow(P, (470, 600), (600, 600), WHITE, 12)
    pr.big_num(P, 800, 600, "28 m/s", 110, YELLOW, oid="angka_28", pop=seg(u, 0.52, 0.68))
    for k in range(4):
        x = 160 + k * 260
        P.line((x, 1050), (x, 1265), YELLOW, 6)
        P.text(x, 1020, f"{k} dtk", 30, YELLOW, stroke=3)
    P.reg("penanda_detik", (160, 1000, 940, 1265))
    cx = 160 + 780 * ((t * 0.5) % 1)
    pr.car(P, cx, 1240, 0.55, col=(200, 60, 60), t=t, spin=30)


@scene(E, "distance_111", (540, 760), ["mobil", "pita_ukur", "lapangan_bola", "stopwatch"])
def n1_dist(P, u, t):
    night(P, t, (930, 330), 700)
    pr.ground(P, 690, (30, 44, 40))
    pr.road(P, 700, 120, t, 0)
    x = lerp(120, 960, ease(u))
    pr.car(P, x, 805, 0.5, col=(200, 60, 60), t=t, spin=40, occupants=[("front", "doze", "sleep", HERO, "pengemudi")])
    pr.tape(P, 80, 1030, 900, "111 m", grow=ease(u), size=64)
    pr.football_field(P, 80, 940, 1240)
    P.text(510, 1470, "lapangan 105 m", 40, WHITE, stroke=4)
    pr.stopwatch(P, 170, 470, 80, min(1, u * 1.1), oid="stopwatch", label="4 DETIK")


@scene(E, "no_control", (720, 900), ["setir", "pedal_rem", "kamu", "silang"])
def n1_noctrl(P, u, t):
    pr.ground(P, 1300, (26, 28, 36))
    pr.dashboard(P, 640, 760, 1.4)
    pr.car_seat(P, 330, 1250, 1.8, oid="jok")
    stickman(P, 380, 1100, "doze", s=1.7, mood="sleep", anchor="hip", oid="kamu")
    pr.steering(P, 700, 860, 1.8)
    pr.pedal(P, 860, 1230, 1.3, "REM", "pedal_rem")
    pr.pedal(P, 990, 1230, 1.1, "GAS", "pedal_gas")
    k = seg(u, 0.15, 0.35)
    if k > 0:
        pr.check(P, 700, 640, 1.0 * k, False, "silang")
        pr.check(P, 860, 1020, 0.8 * k, False, "silang")


@scene(E, "coffee_wait", (380, 860), ["kopi", "stopwatch_20", "kamu"])
def n1_coffee(P, u, t):
    stage_floor(P, 1220)
    pr.coffee(P, 360, 1000, 1.8, t)
    pr.bottle(P, 560, 1170, 1.1)
    pr.stopwatch(P, 780, 620, 125, ease(u), oid="stopwatch_20", label="20 MENIT")
    stickman(P, 820, 1220, "think", s=1.05, mood="tired", oid="kamu", facing=-1, blink_t=t)


@scene(E, "open_window", (600, 960), ["mobil", "angin", "kamu", "segar"])
def n1_window(P, u, t):
    night(P, t, (220, 380), 1000)
    toll_road(P, t, 900, lamp_x=(800,), lamps_scroll=True)
    pr.car(P, 540, 1225, 1.55, col=(200, 60, 60), t=t, spin=30, window_tint=(40, 46, 60),
           occupants=[("front", "drive", "happy" if u < 0.45 else "tired", HERO, "kamu")])
    pr.window_wind(P, 640, 960, t, 1.0)
    pr.thermo_bar(P, 140, 480, 820, lerp(0.9, 0.25, ease(seg(u, 0.35, 0.9))), mix(CYAN_, GREY, seg(u, 0.35, 0.9)), "segar", "SEGAR")


CYAN_ = (103, 232, 249)


@scene(E, "power_nap", (440, 1080), ["rambu_rest_area", "mobil", "kamu", "alarm_hp", "timer_tidur"])
def n1_nap(P, u, t):
    night(P, t, (200, 400))
    pr.ground(P, 1180, (40, 42, 50))
    head = pr.street_lamp(P, 980, 1180, 640, facing=-1)
    light_cone(P, head, 280, 1230, alpha=0.1)
    pr.sign_board(P, 800, 560, ["REST AREA", "KM 57"], "rambu_rest_area", w=340, size=40, post=520)
    pr.bin_(P, 960, 1180, 0.9)
    pr.car(P, 430, 1180, 1.25, col=(200, 60, 60), lights=False, occupants=[("front", "nap", "sleep", HERO, "kamu")])
    pr.zzz(P, 500, 940, t, 1.2)
    pr.phone(P, 760, 1010, 1.1, ang=-10, oid="alarm_hp", ring=0.5 + 0.5 * math.sin(t * 9) if u > 0.6 else 0)
    pr.stopwatch(P, 220, 600, 95, ease(u), oid="timer_tidur", label="15-20 MNT", col=CYAN_)


@scene(E, "every_2h", (540, 640), ["jam_2", "mobil", "rambu_rest_area", "kamu"])
def n1_2h(P, u, t):
    night(P, t, (930, 360))
    toll_road(P, t, 300, lamp_x=())
    pr.clock(P, 540, 620, 150, 2 * ease(u), 120 * ease(u) % 60, oid="jam_2")
    P.text(540, 830, "TIAP 2 JAM", 60, YELLOW, stroke=6)
    pr.sign_board(P, 880, 950, ["REST", "AREA"], "rambu_rest_area", w=200, size=34, post=60)
    pr.car(P, lerp(150, 560, ease(u)), 1222, 0.8, col=(200, 60, 60), t=t, spin=20 * (1 - u),
           occupants=[("front", "drive", "happy", HERO, "kamu")])


@scene(E, "boundary_calc", (540, 720), ["grafik", "garis_tetap", "mobil_ikon", "catatan"])
def n1_bound(P, u, t):
    stage_floor(P, 1240)
    P.rect(120, 420, 960, 1040, fill=(240, 236, 220), ink=INK, w=8, r=18)
    P.reg("catatan", (120, 420, 960, 1040))
    P.stroke([(200, 480), (200, 960), (900, 960)], INK, 7)
    P.text(560, 1000, "waktu", 34, INK)
    P.text(240, 470, "jarak", 34, INK, anchor="lm")
    k = ease(u)
    P.stroke([(200, 960), (lerp(200, 880, k), lerp(960, 520, k))], (220, 80, 40), 10)
    P.reg("garis_tetap", (200, 520, 880, 960))
    P.reg("grafik", (200, 480, 900, 960))
    P.stroke([(200, 960), (420, 820), (640, 760), (880, 745)], (60, 120, 200), 7, alpha=0.6 * k)
    P.text(700, 560, "KECEPATAN TETAP", 40, (220, 80, 40))
    pr.car(P, lerp(260, 820, k), lerp(930, 560, k), 0.25, col=(200, 60, 60), oid="mobil_ikon", lights=False)
    stickman(P, 900, 1240, "think", s=0.9, mood="think", facing=-1, oid="kamu")


@scene(E, "closing_wake", (520, 980), ["matahari_terbit", "kamu", "mobil", "rambu_rest_area"])
def n1_close(P, u, t):
    k = ease(u)
    P.rect(-400, 0, 1500, 1300, fill=(255, 170, 110), alpha=0.10 + 0.12 * k)
    pr.sun(P, 300, 960 - 140 * k, 80)
    pr.hills(P, 1000, (30, 34, 50))
    pr.ground(P, 1180, (40, 42, 50))
    pr.sign_board(P, 840, 640, ["REST AREA"], "rambu_rest_area", w=320, size=40, post=470)
    pr.car(P, 640, 1180, 1.0, col=(200, 60, 60), lights=False)
    stickman(P, 330, 1180, pose_mix("stand", "celebrate", k), s=1.35, mood="happy", oid="kamu", blink_t=t)


def _icon_coffee(P, x, y):
    pr.coffee(P, x, y + 130, 1.5, 0.0, oid="kopi")
    P.text(x, y + 190, "KOPI", 40, WHITE, stroke=4)


def _icon_pillow(P, x, y):
    pr.pillow(P, x, y + 60, 1.5, oid="bantal")
    P.text(x, y - 60, "Z z", 50, (210, 220, 255), stroke=4)
    P.text(x, y + 190, "TIDUR", 40, WHITE, stroke=4)


@scene(E, "poll", (540, 640), ["kamu", "kopi", "bantal"])
def n1_poll(P, u, t):
    stage_icons(P, t, _icon_coffee, _icon_pillow)


@scene(E, "cta", (540, 900), ["kamu", "mobil"])
def n1_cta(P, u, t):
    cta_stage(P, t, lambda P_: pr.car(P_, 780, 1060, 0.75, col=(200, 60, 60), t=t, spin=0, lights=True))


# ============================================================================ KT-N2  Sabuk jok belakang
E = "KT-N2"
DRV = OTHER


def _cut_scene(P, t, u, hero_pose="sit", hero_mood="neutral", belt_hero=False, hero_dx=0.0, spin=0.0, road_speed=0.0,
               driver_mood="neutral", star=0.0, seat_push=0.0, x=540, yg=1150):
    pr.ground(P, yg + 6, (34, 34, 44))
    if road_speed:
        pr.road(P, yg + 6, 90, t, road_speed, oid="jalan")
    c = car_cutaway(P, x, yg, 2.25, t=t, spin=spin)
    fx, fy = c["front"]
    rx, ry = c["rear"]
    pr.car_seat(P, fx - 10 + seat_push, yg - 20, 0.95, oid="jok_depan")
    pr.car_seat(P, rx - 10, yg - 20, 0.95, oid="jok_belakang")
    pr.steering(P, c["dash"][0] - 30, c["dash"][1] + 60, 0.8)
    pr.mirror(P, c["dash"][0] - 80, yg - 300, 0.9)
    pr.bag(P, rx - 120 + 0.7 * hero_dx, yg - 80, 0.8)
    d = stickman(P, fx + 10 + seat_push * 1.3, yg - 110, "drive", s=0.78, mood=driver_mood, shirt=DRV, anchor="hip", oid="pengemudi")
    pr.seatbelt(P, (d["neck"][0] - 8, d["neck"][1] + 6), (d["hip"][0] + 22, d["hip"][1] + 4), (d["hip"][0] - 30, d["hip"][1]), 0.8, oid="sabuk_depan")
    h = stickman(P, rx + 10 + hero_dx, yg - 110 - 0.3 * abs(hero_dx) * 0.3, hero_pose, s=0.78, mood=hero_mood, anchor="hip", oid="kamu", blink_t=t)
    if belt_hero:
        pr.seatbelt(P, (h["neck"][0] - 8, h["neck"][1] + 6), (h["hip"][0] + 22, h["hip"][1] + 4), (h["hip"][0] - 30, h["hip"][1]), 0.8, oid="sabuk")
    if star > 0:
        pr.impact_star(P, fx - 60 + seat_push, yg - 250, 60, star, oid="benturan")
    return c, h, d


@scene(E, "crash_hook", (480, 900), ["mobil", "kamu", "tembok_beton", "jok_depan"])
def n2_hook(P, u, t):
    k = ease_out(seg(u, 0.0, 0.5))
    pr.barrier(P, 1010, 1156, 1.4)
    c, h, d = _cut_scene(P, t, u, pose_mix("sit", "fly", k), "shock", hero_dx=140 * k, driver_mood="shock",
                         star=seg(u, 0.35, 0.6), x=520)
    pr.impact_star(P, 975, 1000, 110, 1 - seg(u, 0.2, 0.9), col=(255, 120, 60), oid="tabrakan")
    speed_lines(P, h["hip"][0] - 60, h["hip"][1] - 60, t, 5, 160)


@scene(E, "rear_relax", (360, 900), ["kamu", "jok_belakang", "sabuk_lepas", "mobil"])
def n2_relax(P, u, t):
    P.rect(-400, 0, 1500, 1100, fill=(255, 150, 100), alpha=0.06)
    pr.hills(P, 1000, (34, 30, 44))
    c, h, d = _cut_scene(P, t, u, "sit", "happy", spin=25, road_speed=700)
    bx, by = c["rear"][0] - 70, c["rear"][1] - 120
    P.stroke([(bx, by - 120), (bx + 6, by), (bx - 4, by + 40)], (40, 40, 46), 14)
    P.rect(bx - 16, by + 30, bx + 14, by + 56, fill=RED, ink=INK, w=4)
    P.reg("sabuk_lepas", (bx - 20, by - 120, bx + 20, by + 60))


@scene(E, "law_book", (360, 720), ["buku_uu", "ikon_depan", "ikon_belakang"])
def n2_law(P, u, t):
    stage_floor(P, 1220)
    pr.law_book(P, 340, 720, 1.5 + 0.05 * ease(u))
    pr.big_num(P, 340, 1000, "PASAL 106", 54, YELLOW)
    pr.gavel(P, 300, 1110, 0.9, k=seg(u, 0.3, 0.45))
    for i, (lbl, ok, oid) in enumerate((("DEPAN", True, "ikon_depan"), ("BELAKANG", None, "ikon_belakang"))):
        y = 560 + i * 330
        pr.car_seat(P, 800, y + 110, 0.85, oid=oid + "_jok")
        P.text(800, y + 160, lbl, 38, WHITE, stroke=4)
        if ok:
            pr.check(P, 920, y - 20, 0.7, True, oid)
        else:
            P.circle((920, y - 20), 35, fill=(70, 72, 84), ink=INK, w=5)
            P.text(920, y - 20, "-", 50, WHITE)
            P.reg(oid, (720, y - 60, 960, y + 120))
    stamp = seg(u, 0.1, 0.25)
    if stamp > 0:
        P.rect(150, 820, 530, 900, ink=RED, w=8, r=10, alpha=stamp)
        P.text(340, 860, "WAJIB: DEPAN", 40, RED, alpha=stamp)


@scene(E, "physics_card", (420, 640), ["papan_rumus", "kamu", "buku_uu"])
def n2_phys(P, u, t):
    stage_floor(P, 1220)
    P.rect(100, 420, 760, 860, fill=(30, 70, 50), ink=(120, 80, 40), w=18, r=8)
    P.text(430, 600, "F = m × a", 96, WHITE)
    P.text(430, 740, "tubuh tetap melaju", 40, (200, 230, 210))
    P.reg("papan_rumus", (100, 420, 760, 860))
    pr.law_book(P, 880, 1080, 0.55 + 0.0 * u)
    stickman(P, 830, 1220, "point", s=1.1, mood="determined", facing=-1, oid="kamu", blink_t=t)


@scene(E, "crash_60", (800, 1030), ["mobil", "tembok_beton", "spidometer"])
def n2_crash(P, u, t):
    pr.hills(P, 1000, (34, 30, 44))
    pr.ground(P, 1156, (34, 34, 44))
    pr.road(P, 1160, 90, t, 0, oid="jalan")
    pr.barrier(P, 990, 1160, 1.5)
    pr.speed_sign(P, 120, 1160, "60", h=300)
    pr.cone(P, 880, 1250, 0.9)
    pr.km_post(P, 300, 1160, "KM 12")
    k = ease(seg(u, 0.0, 0.55))
    x = lerp(220, 740, k)
    pr.car(P, x - 40, 1200, 1.35, col=(60, 120, 200), t=t, spin=30 * (1 - k), occupants=[("rear", "sit", "shock", HERO, "kamu")])
    if k < 0.98:
        speed_lines(P, x - 260, 1100, t, 6, 200)
    pr.impact_star(P, 975, 1060, 120, seg(u, 0.5, 0.7) * (1 - seg(u, 0.85, 1.0) * 0.5), col=(255, 140, 60), oid="tabrakan")
    pr.gauge(P, 420, 640, 110, 60 * (1 - seg(u, 0.55, 0.6)), 160, "60", oid="spidometer")


@scene(E, "car_stops", (420, 900), ["mobil", "kamu", "panah_gerak"])
def n2_stops(P, u, t):
    pr.barrier(P, 1010, 1156, 1.4)
    k = ease(u)
    c, h, d = _cut_scene(P, t, u, pose_mix("sit", "fly", k), "shock", hero_dx=150 * k, driver_mood="worried", x=520)
    pr.arrow(P, (h["hip"][0] - 40, 700), (h["hip"][0] + 260, 700), YELLOW, 14, 44)
    P.reg("panah_gerak", (h["hip"][0] - 40, 650, h["hip"][0] + 260, 750))
    P.text(540, 560, "MOBIL: 0 km/j", 44, WHITE, stroke=5)


@scene(E, "body_flies", (540, 820), ["kamu", "angka_17", "garis_laju"])
def n2_flies(P, u, t):
    stage_floor(P, 1260, (26, 26, 36))
    x = lerp(380, 640, ease(u))
    stickman(P, x, 900, "fly", s=1.6, mood="shock", anchor="hip", oid="kamu")
    speed_lines(P, x - 180, 820, t, 7, 260)
    P.reg("garis_laju", (x - 520, 700, x - 160, 940))
    pr.big_num(P, 540, 470, "17 m/s", 120, YELLOW, oid="angka_17", pop=seg(u, 0.1, 0.4))
    pr.bottle(P, x + 300, 980 - 40 * math.sin(t * 3), 1.2, rot=t * 300)
    pr.car_key(P, x - 260, 1080, 1.3, oid="kunci_mobil")


@scene(E, "calc_force", (540, 760), ["beban_60kg", "beban_5ton", "penggaris_15cm"])
def n2_force(P, u, t):
    stage_floor(P, 1220)
    pr.weight(P, 250, 1220, 0.75, "60 KG", oid="beban_60kg")
    k = seg(u, 0.45, 0.7)
    pr.arrow(P, (400, 1100), (560, 1100), WHITE, 12, alpha=max(0.3, k))
    pr.weight(P, 790, 1220, 0.75 + 0.6 * ease(k), "5 TON", oid="beban_5ton", col=mix((70, 74, 86), (150, 40, 40), k))
    pr.car_seat(P, 300, 720, 0.9, oid="jok_depan_ikon")
    pr.tape(P, 420, 720, 560, "15 cm", oid="penggaris_15cm", size=50)


@scene(E, "elephant", (520, 960), ["gajah", "kamu", "label_5ton"])
def n2_eleph(P, u, t):
    stage_floor(P, 1220)
    pr.elephant(P, 480, 1220, 1.25 + 0.05 * ease(u))
    pr.big_num(P, 480, 560, "± 5 TON", 100, YELLOW, oid="label_5ton")
    stickman(P, 900, 1220, "shock", s=0.85, mood="shock", facing=-1, oid="kamu")


@scene(E, "arms_hold", (640, 880), ["kamu", "jok_depan", "panah_gaya", "lengan"])
def n2_arms(P, u, t):
    stage_floor(P, 1240, (30, 30, 40))
    pr.car_seat(P, 300, 1200, 1.7, oid="jok_belakang")
    pr.car_seat(P, 860, 1200, 1.7, oid="jok_depan")
    shake = 6 * math.sin(t * 40) * seg(u, 0.3, 0.6)
    h = stickman(P, 360 + shake, 1060, "sit_brace", s=1.5, mood="worried", anchor="hip", oid="kamu")
    P.reg("lengan", (h["neck"][0], min(h["r_hand"][1], h["neck"][1]) - 30, h["r_hand"][0] + 30, max(h["r_hand"][1], h["neck"][1]) + 30))
    pr.arrow(P, (200, 640), (720, 640), RED, 22, 60)
    P.text(450, 580, "5 TON", 64, RED, stroke=6)
    P.reg("panah_gaya", (200, 560, 720, 680))
    P.text(460, 480, "kuat lengan ≈ berat badanmu", 38, WHITE, stroke=4)


@scene(E, "front_seat", (700, 880), ["kamu", "jok_depan", "benturan"])
def n2_front(P, u, t):
    pr.barrier(P, 1010, 1156, 1.4)
    k = ease_out(seg(u, 0.0, 0.4))
    _cut_scene(P, t, u, "fly", "shock", hero_dx=150 + 40 * k, driver_mood="worried", star=seg(u, 0.25, 0.5), seat_push=26 * k, x=520)


@scene(E, "front_hurt", (720, 860), ["pengemudi", "setir", "jok_depan", "kamu"])
def n2_hurt(P, u, t):
    pr.barrier(P, 1010, 1156, 1.4)
    c, h, d = _cut_scene(P, t, u, "fly", "worried", hero_dx=190, driver_mood="worried", star=0.6 + 0.2 * math.sin(t * 8), seat_push=26, x=520)
    pr.arrow(P, (d["head"][0] - 120, d["head"][1] - 120), (d["head"][0] - 10, d["head"][1] - 30), RED, 10, 34)


@scene(E, "belt_on", (380, 860), ["kamu", "sabuk", "mobil", "grafik_gaya"])
def n2_belt(P, u, t):
    c, h, d = _cut_scene(P, t, u, pose_mix("sit", "sit_brace", 0.25 * ease(seg(u, 0.0, 0.5))), "neutral", belt_hero=True,
                         hero_dx=18 * ease(seg(u, 0.0, 0.5)), spin=10 * (1 - u), x=540)
    k = seg(u, 0.4, 0.8)
    pr.thermo_bar(P, 300, 330, 620, 1.0, RED, "bar_tanpa", "TANPA", wdt=80)
    pr.thermo_bar(P, 780, 330, 620, 1.0 - 0.75 * ease(k), GREEN, "bar_sabuk", "SABUK", wdt=80)
    P.reg("grafik_gaya", (260, 330, 820, 680))
    if k > 0.6:
        P.text(540, 470, "¼", 110, YELLOW, stroke=6)


@scene(E, "boundary", (540, 700), ["catatan", "kamu", "penggaris"])
def n2_bound(P, u, t):
    stage_floor(P, 1240)
    P.rect(140, 420, 940, 980, fill=(240, 236, 220), ink=INK, w=8, r=18)
    P.reg("catatan", (140, 420, 940, 980))
    P.text(540, 500, "PERKIRAAN KASAR", 48, (180, 60, 40))
    pr.tape(P, 260, 820, 700, "jarak henti?", oid="penggaris", size=44, col=(200, 120, 20))
    P.text(540, 850, "beda tiap tabrakan", 40, INK)
    stickman(P, 900, 1240, "think", s=0.95, mood="think", facing=-1, oid="kamu", blink_t=t)


@scene(E, "closing", (430, 840), ["kamu", "sabuk", "jok_belakang"])
def n2_close(P, u, t):
    c, h, d = _cut_scene(P, t, u, "sit_click", "happy", belt_hero=u > 0.3, spin=25, road_speed=500)
    if 0.3 < u < 0.7:
        P.text(c["rear"][0] + 40, 640, "KLIK!", 80, YELLOW, stroke=6, alpha=1 - seg(u, 0.55, 0.7))


def _icon_belt(P, x, y):
    P.stroke([(x - 70, y - 60), (x + 50, y + 80)], (40, 40, 46), 26)
    P.rect(x + 20, y + 60, x + 90, y + 110, fill=(170, 176, 188), ink=INK, w=5, r=8)
    pr.check(P, x - 80, y + 90, 0.6, True, "centang_sabuk")
    P.reg("ikon_sabuk", (x - 90, y - 70, x + 90, y + 110))
    P.text(x, y + 190, "SELALU", 40, WHITE, stroke=4)


def _icon_loose(P, x, y):
    P.stroke([(x - 40, y - 80), (x - 30, y + 40), (x - 40, y + 90)], (40, 40, 46), 22)
    P.rect(x - 56, y + 80, x - 20, y + 116, fill=RED, ink=INK, w=5, r=6)
    P.reg("ikon_lepas", (x - 70, y - 80, x + 40, y + 120))
    P.text(x, y + 190, "JARANG", 40, WHITE, stroke=4)


@scene(E, "poll", (540, 640), ["kamu", "ikon_sabuk", "ikon_lepas"])
def n2_poll(P, u, t):
    stage_icons(P, t, _icon_belt, _icon_loose)


@scene(E, "cta", (540, 900), ["kamu", "jok_belakang"])
def n2_cta(P, u, t):
    cta_stage(P, t, lambda P_: pr.car_seat(P_, 820, 1060, 1.3, oid="jok_belakang"))


# ============================================================================ KT-N3  HP vs listrik statis di SPBU
E = "KT-N3"
CAR3 = (70, 110, 180)


def spbu_set(P, t, pump_x=230, yg=1220):
    pr.canopy(P, 420)
    pr.ground(P, yg, (58, 58, 62))
    for x in (-100, 1180):
        P.rect(x - 30, 420, x + 30, yg, fill=(220, 220, 214), ink=INK, w=6)
    P.reg("tiang_kanopi", (-130, 420, 1210, yg))
    pr.warn_sign(P, 760, 560, ["MATIKAN", "MESIN"], "papan_matikan_mesin", icon="smoke")
    pr.extinguisher(P, pump_x - 150, yg, 0.9)
    pr.bin_(P, 1000, yg, 0.8)
    pr.cone(P, 960, yg + 150, 0.8)
    pr.price_board(P, 960, 780)
    return pr.fuel_pump(P, pump_x, yg)


@scene(E, "spbu_fire", (640, 1000), ["pompa_bensin", "nosel", "api", "kamu", "mobil"])
def n3_hook(P, u, t):
    f = spbu_set(P, t)
    c = pr.car(P, 760, 1220, 1.15, col=CAR3, facing=-1, lights=False)
    pr.nozzle(P, f["hose_root"], (c["box"][0] + 70, 1110))
    pr.flame(P, c["box"][0] + 120, 1110, 1.1, t, k=min(1.0, 0.55 + u))
    stickman(P, 470, 1220, "shock", s=1.2, mood="shock", facing=1, oid="kamu")


@scene(E, "no_phone", (300, 600), ["stiker_dilarang_hp", "hp", "kamu", "pompa_bensin"])
def n3_nophone(P, u, t):
    f = spbu_set(P, t, pump_x=300)
    pr.no_phone_sign(P, 300, 640, 70 + 6 * math.sin(t * 4))
    h = stickman(P, 640, 1220, "phone", s=1.35, mood="worried", oid="kamu", facing=-1, blink_t=t)
    pr.phone(P, h["r_hand"][0] - 6, h["r_hand"][1] - 26, 0.9, oid="hp")
    stickman(P, 900, 1220, "point", s=1.0, mood="angry", shirt=OTHER, facing=-1, oid="petugas")


@scene(E, "search_cases", (520, 780), ["kamu", "kaca_pembesar", "tumpukan_berita"])
def n3_search(P, u, t):
    stage_floor(P, 1220)
    for k in range(6):
        y = 1210 - k * 46
        P.rect(320 + 8 * math.sin(k * 2), y - 40, 760 + 8 * math.sin(k * 2), y, fill=(236, 232, 220), ink=INK, w=5, r=4)
        P.rect(350, y - 30, 520, y - 22, fill=(90, 90, 100))
    P.reg("tumpukan_berita", (320, 930, 770, 1220))
    mx = 540 + 120 * math.sin(t * 1.4)
    pr.magnifier(P, mx, 780, 1.4)
    stickman(P, 160, 1220, "think", s=1.0, mood="think", oid="kamu", blink_t=t)


@scene(E, "pei_report", (420, 760), ["laporan", "angka_200", "ikon_api"])
def n3_pei(P, u, t):
    stage_floor(P, 1240)
    pr.clipboard(P, 360, 800, 1.3, "PEI 1992-2010", [(0.3, (251, 146, 60)), (0.6, (251, 146, 60)), (0.9, (239, 68, 68))])
    pr.big_num(P, 820, 620, "±200", 110, YELLOW, oid="angka_200", pop=seg(u, 0.2, 0.5))
    P.text(820, 720, "kebakaran", 44, WHITE, stroke=4)
    for k in range(3):
        pr.flame(P, 720 + k * 100, 1080, 0.35, t + k, oid="ikon_api")


@scene(E, "phone_zero", (420, 760), ["hp", "angka_0", "silang"])
def n3_zero(P, u, t):
    stage_floor(P, 1240)
    pr.phone(P, 380, 780, 3.0, oid="hp")
    pr.check(P, 380, 780, 1.6, False, "silang")
    pr.big_num(P, 820, 760, "0", 260, YELLOW, oid="angka_0", pop=seg(u, 0.15, 0.4))
    P.text(820, 940, "kasus", 54, WHITE, stroke=5)


@scene(E, "static_reveal", (540, 800), ["kamu", "muatan_statis", "petir_listrik"])
def n3_static(P, u, t):
    stage_floor(P, 1240)
    h = stickman(P, 540, 1240, "shock", s=1.6, mood="shock", oid="kamu")
    pr.charges(P, 540, 900, 190, t, 14, min(1.0, 0.3 + u * 1.2))
    pr.bolt(P, 860, 560, 1.4)
    P.glow((540, 900), 360, (250, 204, 21), 0.18 + 0.1 * math.sin(t * 10))


@scene(E, "enter_car", (620, 1060), ["mobil", "pintu", "kamu", "nosel", "pompa_bensin"])
def n3_enter(P, u, t):
    f = spbu_set(P, t)
    c = pr.car(P, 760, 1220, 1.15, col=CAR3, facing=-1, lights=False, door_open=0.8)
    P.reg("pintu", (c["box"][0] + 180, 1000, c["box"][0] + 330, 1180))
    pr.nozzle(P, f["hose_root"], (c["box"][0] + 70, 1110))
    x = lerp(470, 700, ease(u))
    h = stickman(P, x, 1220, walk(t), s=1.15, mood="neutral", facing=1, oid="kamu")
    pr.car_key(P, h["r_hand"][0], h["r_hand"][1] + 10, 0.9)


@scene(E, "rub_seat", (540, 900), ["jok", "kamu", "muatan_statis", "gesekan"])
def n3_rub(P, u, t):
    pr.ground(P, 1260, (30, 30, 38))
    pr.car_seat(P, 470, 1240, 2.0, col=(90, 80, 110), oid="jok")
    slide = 30 * math.sin(t * 6)
    h = stickman(P, 520 + slide, 1060, "sit", s=1.7, mood="neutral", anchor="hip", oid="kamu")
    for k in range(3):
        y = 1080 + k * 30
        P.stroke([(300 + j * 40, y + 10 * math.sin(j + t * 12)) for j in range(9)], YELLOW, 5, alpha=0.8)
    P.reg("gesekan", (300, 1060, 640, 1150))
    pr.charges(P, 540, 880, 220, t, 14, min(1.0, 0.2 + u))


@scene(E, "volts", (480, 800), ["kamu", "angka_volt", "voltmeter"])
def n3_volts(P, u, t):
    stage_floor(P, 1240)
    stickman(P, 360, 1240, "hold_up", s=1.4, mood="shock", oid="kamu")
    pr.charges(P, 360, 900, 170, t, 14, 1.0)
    P.glow((360, 900), 320, (250, 204, 21), 0.25)
    pr.gauge(P, 800, 560, 140, 150 * ease(u), 160, "kV", oid="voltmeter", danger=0.5)
    pr.big_num(P, 780, 860, "±15.000 V", 74, YELLOW, oid="angka_volt", pop=seg(u, 0.2, 0.5))


@scene(E, "touch_nozzle", (520, 1080), ["kamu", "nosel", "mobil", "tangan"])
def n3_touch(P, u, t):
    f = spbu_set(P, t)
    c = pr.car(P, 760, 1220, 1.15, col=CAR3, facing=-1, lights=False)
    tip = (c["box"][0] + 70, 1110)
    pr.nozzle(P, f["hose_root"], tip)
    h = stickman(P, lerp(360, 420, ease(u)), 1220, pose_mix("stand", "reach", ease(u)), s=1.2, mood="neutral", oid="kamu")
    pr.charges(P, h["neck"][0], h["neck"][1] + 60, 110, t, 8, 1.0)
    P.reg("tangan", (h["r_hand"][0] - 30, h["r_hand"][1] - 30, h["r_hand"][0] + 30, h["r_hand"][1] + 30))


@scene(E, "zap_fire", (560, 1080), ["percikan", "uap_bensin", "api", "nosel"])
def n3_zap(P, u, t):
    f = spbu_set(P, t)
    c = pr.car(P, 760, 1220, 1.15, col=CAR3, facing=-1, lights=False)
    tip = (c["box"][0] + 70, 1110)
    pr.nozzle(P, f["hose_root"], tip)
    pr.vapor(P, tip[0] + 40, 1080, 1.1, t, alpha=0.7)
    h = stickman(P, 420, 1220, "reach", s=1.2, mood="shock" if u > 0.25 else "neutral", oid="kamu")
    pr.spark(P, h["r_hand"], (tip[0] - 4, tip[1] - 6), t, k=1.0 if u < 0.45 else 0.4)
    pr.flame(P, tip[0] + 60, 1110, 1.0, t, k=max(0.15, seg(u, 0.2, 0.55)))


@scene(E, "calc_energy", (540, 760), ["bar_percikan", "bar_uap", "percikan_ikon", "uap_ikon"])
def n3_energy(P, u, t):
    stage_floor(P, 1240)
    g = ease(seg(u, 0.0, 0.5))
    pr.thermo_bar(P, 330, 420, 1020, 1.0 * g, YELLOW, "bar_percikan", "17 mJ", wdt=120)
    pr.thermo_bar(P, 750, 420, 1020, 0.012 + 0.0 * u, (190, 220, 160), "bar_uap", "0,2 mJ", wdt=120)
    pr.bolt(P, 330, 340, 0.6, oid="percikan_ikon")
    pr.vapor(P, 750, 360, 0.7, t, oid="uap_ikon", alpha=0.8)
    if u > 0.5:
        pr.arrow(P, (820, 960), (820, 1012), RED, 8, 26)


@scene(E, "ratio_80", (540, 700), ["angka_80", "bar_percikan", "bar_uap", "kamu"])
def n3_ratio(P, u, t):
    stage_floor(P, 1240)
    pr.thermo_bar(P, 200, 460, 1060, 1.0, YELLOW, "bar_percikan", "17", wdt=90)
    pr.thermo_bar(P, 340, 460, 1060, 0.012, (190, 220, 160), "bar_uap", "0,2", wdt=90)
    pr.big_num(P, 680, 640, "80x", 200, YELLOW, oid="angka_80", pop=seg(u, 0.05, 0.3))
    stickman(P, 760, 1240, "shock", s=1.0, mood="shock", facing=-1, oid="kamu")


@scene(E, "touch_metal", (560, 1000), ["kamu", "bodi_logam", "mobil", "centang"])
def n3_metal(P, u, t):
    spbu_set(P, t)
    c = pr.car(P, 760, 1220, 1.15, col=CAR3, facing=-1, lights=False)
    P.reg("bodi_logam", (c["box"][0] + 120, 1040, c["box"][0] + 260, 1140))
    h = stickman(P, 470, 1220, "touch", s=1.2, mood="happy", oid="kamu", blink_t=t)
    fade = 1 - ease(seg(u, 0.2, 0.8))
    pr.charges(P, h["neck"][0], h["neck"][1] + 60, 110, t, 8, fade)
    if 0.2 < u < 0.4:
        pr.spark(P, h["r_hand"], (h["r_hand"][0] + 40, h["r_hand"][1]), t, 0.5, oid="percikan_kecil", s=0.5)
    pr.check(P, 470, 640, 0.9 * ease(seg(u, 0.5, 0.7)) + 0.001, True, "centang")


@scene(E, "stay_out", (640, 1000), ["kamu", "pintu_tertutup", "nosel", "silang_pintu"])
def n3_stay(P, u, t):
    f = spbu_set(P, t)
    c = pr.car(P, 760, 1220, 1.15, col=CAR3, facing=-1, lights=False)
    P.reg("pintu_tertutup", (c["box"][0] + 180, 1000, c["box"][0] + 330, 1180))
    pr.nozzle(P, f["hose_root"], (c["box"][0] + 70, 1110))
    stickman(P, 500, 1220, "stand", s=1.2, mood="determined", oid="kamu", blink_t=t)
    pr.check(P, c["box"][0] + 260, 900, 0.8, False, "silang_pintu")


@scene(E, "boundary", (520, 760), ["hp", "stiker_dilarang_hp", "kamu"])
def n3_bound(P, u, t):
    f = spbu_set(P, t, pump_x=250)
    pr.no_phone_sign(P, 250, 640, 70)
    h = stickman(P, 620, 1220, "phone", s=1.35, mood="neutral", oid="kamu", facing=-1)
    pr.phone(P, h["r_hand"][0] - 6, h["r_hand"][1] - 26, 0.9, oid="hp")
    P.text(780, 760, "LENGAH", 60, YELLOW, stroke=6)


@scene(E, "closing", (540, 900), ["kamu", "muatan_statis", "pompa_bensin"])
def n3_close(P, u, t):
    spbu_set(P, t, pump_x=230)
    stickman(P, 600, 1220, "think", s=1.4, mood="think", oid="kamu", blink_t=t)
    pr.charges(P, 600, 900, 160, t, 10, 0.6 + 0.4 * math.sin(t * 2))


def _icon_phone(P, x, y):
    pr.phone(P, x, y + 50, 2.2, oid="hp")
    P.text(x, y + 190, "MAIN HP", 40, WHITE, stroke=4)


def _icon_car(P, x, y):
    pr.car(P, x - 20, y + 130, 0.55, col=CAR3, facing=-1, lights=False, door_open=0.8, oid="mobil_ikon")
    P.text(x, y + 190, "MASUK MOBIL", 36, WHITE, stroke=4)


@scene(E, "poll", (540, 640), ["kamu", "hp", "mobil_ikon"])
def n3_poll(P, u, t):
    stage_icons(P, t, _icon_phone, _icon_car)


@scene(E, "cta", (540, 900), ["kamu", "pompa_bensin"])
def n3_cta(P, u, t):
    cta_stage(P, t, lambda P_: pr.fuel_pump(P_, 850, 1060, 0.85))


_ = (np, HERO, OTHER2, lerp)
