"""
Knot Theory V15 — "BIMA ANAK KOS" long story Shorts (2-3 min, vertical) (`src/knot_v15_story.py`).

Creator direction (12-19): 30-45 s twist clips read as AI slop (unclear, hanging stories). V15 = COMPLETE stories that
end inside the episode: setup -> want -> try & fail -> complications -> climax -> resolution -> lesson + warm close.
No cliffhanger, no loop trick, no poll card. Every character has their own voice (multi-voice drama):
  Bima (narrator + dialogue) voice-02 | Dodi voice-03 | Sari voice-04 | Ibu voice-05

A shot = one VO line slice: clip (which recording it lives in), text (exact words, in clip order), fn (scene drawer),
cam, focus, talker (lip-flap), sfx pocket after the line, scene=True for a location/time change (longer gap + whoosh).
"""
from __future__ import annotations

import math
from typing import Dict

from src.knot_v14_story import Ctx, YEL, alive, bubble, darken, pop, sparkle, spot, walkp
from src.lidi import sets as S
from src.lidi import sets_v15 as V
from src.lidi.core import INK, Pen, ease, ease_out, lerp, seg
from src.lidi.figure import pose_mix
from src.lidi.toon import CAST, POSES, head_hip
from src.lidi.toon2 import hands_for, toon as toon2

WHITE = (255, 255, 255)
FLOOR = S.FLOOR
STOVE_Y = FLOOR - 488          # wok bottom sitting on the kompor in kitchen_corner


# ============================================================================================== V15.1 acting layer
PHASE = {"bima": 0.0, "dodi": 2.1, "sari": 4.3, "ibu": 1.2, "pak_kos": 3.3, "ojol": 5.1}
SILA_BITE = {**POSES["sila_eat"], **{k: POSES["eat"][k] for k in ("ls", "le", "rs", "re", "head")}}      # hand-to-mouth, still bersila
GESTURE_OK = {"stand", "point", "touch", "shrug", "worried", "arms_cross", "think", "hold_up", "reach", "point_up", "flex", "shock"}
_ACT = ("ls", "le", "rs", "re")


def _back(u: float) -> float:
    """ease-out-back 0..1 (overshoots ~8 %, then settles)."""
    u = max(0.0, min(1.0, u))
    c1 = 1.70158
    return 1 + (c1 + 1) * (u - 1) ** 3 + c1 * (u - 1) ** 2


def char(P: Pen, c: Ctx, who: str, x: float, y: float, pose, mood: str, s: float = 2.0, facing: int = 1, anchor="feet",
         look=(0.0, 0.0), held=None, life: float = 1.0, look_override=None, oid=None, behind=None, hands=None, shadow=True) -> dict:
    """toon2 + acting: settle-in at every cut, breathing, talk nods + hand beats, eye saccades, natural blinks."""
    lk = CAST[who] if look_override is None else look_override
    ph = PHASE.get(who, 0.7)
    base = dict(POSES[pose]) if isinstance(pose, str) else dict(pose)
    hands = hands or hands_for(pose)
    k = _back(c.lt / 0.42)
    if k < 1.0:                                       # settle: arms + head swing in from a relaxed pose (legs untouched)
        rest = POSES["stand"]
        for key in _ACT:
            base[key] = lerp(lerp(base[key], rest[key], 0.55), base[key], k)
        base["head"] = lerp(base["head"] - 6, base["head"], k)
    p = alive(base, c.t, life, ph=ph) if life > 0 else base
    tk = c.talk(who)
    if tk > 0:
        p["head"] += 4.5 * tk * math.sin(c.t * 7.0 + ph)
        p["lean"] += 1.5 * tk
        if isinstance(pose, str) and pose in GESTURE_OK:
            p["rs"] += 14 * tk * (0.6 + 0.4 * math.sin(c.t * 3.1 + ph))
            p["re"] += 18 * tk
    step = math.floor(c.t * 0.9 + ph)                  # eye saccades: tiny jumps every ~1.1 s
    jx = 0.12 * math.sin(step * 12.9898) * life
    jy = 0.08 * math.sin(step * 78.233) * life
    if shadow and anchor == "feet":
        P.ellipse((x, y + 4 * s), 52 * s * lk.body_w, 9 * s, fill=(0, 0, 0), alpha=0.16)
    return toon2(P, x, y, lk, p, mood, s, facing, anchor, oid or who, look_at=(look[0] + jx, look[1] + jy),
                 blink_t=c.t + ph * 1.37, talk=tk, held=held, behind=behind, hands=hands, t=c.t + ph,
                 breath=0.014 * math.sin(c.t * 2.3 + ph) * life)


def cu(P: Pen, c: Ctx, who: str, hx: float, hy: float, s: float, pose="stand", mood="neutral", facing=1, look=(0, 0), **kw) -> dict:
    """Close-up: place the HEAD at (hx, hy)."""
    x, y = head_hip(hx, hy, s)
    return char(P, c, who, x, y, pose, mood, s, facing, "hip", look, **kw)


# ============================================================================================== scene helpers
def kitchen(P: Pen, c: Ctx, content="santan", flame=0.45, smoke_k=0.0, mess=0.0, dawn=False, clock=None, smoke_col=(150, 150, 156)):
    S.kitchen_corner(P, c.t, stove_on=False, pot=False, steam_k=0)
    V.rak_gantung(P, 90, 470, FLOOR - 880, c.t)
    V.rice_cooker(P, 990, FLOOR - 460, 0.9)
    V.sabun_cuci(P, 40, FLOOR - 460, 0.9)
    if clock:
        V.clock_face(P, 880, 330, 70, clock[0], clock[1], t=c.t)
    if flame > 0:
        V.big_flame(P, 540, STOVE_Y + 6, flame, c.t)
    V.wajan(P, 540, STOVE_Y, 1.0, content, c.t, bubble=1.0 if flame > 0 else 0.0)
    if content in ("santan", "bumbu", "rendang_muda") and flame > 0:
        S.steam(P, 540, STOVE_Y - 120, 1.0, c.t, 0.7, oid=None)
    if mess > 0:
        P.ellipse((260, FLOOR - 470), 110 * mess, 18 * mess, fill=(250, 246, 230), ink=INK, w=3)          # spilled santan
        V.cabai(P, 740, FLOOR - 490, 0.45, n=6, oid="cabai_tumpah", rot=30)
        V.kelapa(P, 150, FLOOR - 520, 0.55, half=True, oid="batok_kelapa")
        V.garam(P, 850, FLOOR - 450, 0.6, rot=80)
        if mess > 0.6:
            P.ellipse((620, FLOOR - 445), 60, 10, fill=(214, 90, 40), alpha=0.9)
            V.cabai(P, 360, FLOOR - 470, 0.35, n=4, oid=None, rot=-20)
    V.smoke(P, 540, STOVE_Y - 120, 1.2, c.t, smoke_k, col=smoke_col)
    if dawn:
        darken(P, 0.28, (20, 30, 80))
        P.glow((540, STOVE_Y), 420, (255, 170, 90), 0.25)


def room(P: Pen, c: Ctx, night=False, evening=False):
    S.kos_room(P, c.t, night=night, cal=None, fan_x=-200 if not evening else 140, laundry=not evening)
    if evening:
        P.rect(-600, -400, 1700, 2200, fill=(255, 150, 60), alpha=0.12)


def phone_in_hand(text="Ibu", ring=0.0, t=0.0, s=0.5, rot=-10, screen="call"):
    def f(P2, h):
        S.phone_big(P2, h[0] + 6, h[1] - 20, s, rot=rot, screen=screen, text=text, t=t, ring=ring)
    return f


def phone_ear(t=0.0, s=0.5, rot=-14):
    """Phone pressed to the ear (side-on, no screen text bleeding over the hair)."""
    def f(P2, h):
        S.phone_big(P2, h[0] + 4, h[1] - 6, s, rot=rot, screen="home", text="", t=t, sub="")
    return f


def held_obj(fn):
    def f(P2, h):
        fn(P2, h[0], h[1])
    return f


def ibu_home_bg(P: Pen, c: Ctx):
    P.rect(-600, -400, 1700, 2200, fill=(244, 226, 190))
    P.rect(-600, 1300, 1700, 2200, fill=(196, 150, 104))
    S.window(P, 800, 520, 300, 330, t=c.t, curtain=(90, 160, 120), oid="jendela_rumah_ibu")
    S.rantang(P, 220, 1250, 1.0)
    S.clock_wall(P, 260, 330, t=c.t, oid="jam_rumah_ibu")
    P.reg("rumah_ibu", (0, 0, 1080, 1920))


# ============================================================================================== ACT 1 — the promise
def a01(P, c):        # Sabtu pagi, HP gue bunyi.
    room(P, c)
    S.kasur(P, 540, 1640, 1000)
    ring = 1.0
    cu(P, c, "bima", 470, 860, 3.6, "phone_look", "shock" if c.lt > 0.35 else "sleep", 1, look=(0.7, 0.2),
       held=phone_in_hand("Ibu", ring, c.t, 0.62))
    S.onomatopoeia(P, 560, 660, "DRRT! DRRT!", 70, pop(c.lt, 0.05), col=(120, 220, 255), t=c.t, oid="getar_hp")


def a02(P, c):        # Dari Ibu.
    P.rect(-600, -400, 1700, 2200, fill=(250, 236, 206))
    S.phone_big(P, 540, 880, 2.1, rot=-4, screen="call", text="Ibu", t=c.t, ring=1.0, sub="memanggil...")
    S.heart(P, 830, 420, 44 * pop(c.lt, 0.15))
    P.reg("layar_panggilan_ibu", (240, 300, 840, 1460))


def i01(P, c):        # "Nak, besok Ibu mampir ke kos, ya."
    ibu_home_bg(P, c)
    cu(P, c, "ibu", 540, 900, 3.6, "phone_ear", "happy", -1, look=(-0.3, 0.2), behind=phone_ear(c.t, 0.55))
    P.rect(40, 1460, 520, 1540, fill=(0, 0, 0), r=30, alpha=0.4)
    P.text(280, 1500, "Ibu di kampung", 40, WHITE)


def i02(P, c):        # "Ibu mau liat, kamu di sana makan apa."
    ibu_home_bg(P, c)
    cu(P, c, "ibu", 420, 960, 3.2, "phone_ear", "talk", 1, look=(0.6, -0.4), behind=phone_ear(c.t, 0.5))
    k = pop(c.lt, 0.4, 0.35)
    if k > 0:
        S.thought_bubble(P, 800, 520, 380, 300, (600, 760), k)
        V.piring_rendang(P, 800, 540, 0.7 * min(1, k), oid="piring_bayangan")
        P.text(800, 400, "?", 90 * min(1, k), (220, 60, 50), stroke=6)


def a03(P, c):        # Makan apa?
    room(P, c)
    cu(P, c, "bima", 540, 880, 4.6, "phone_ear", "shock", 1, look=(0, -0.2), behind=phone_ear(c.t, 0.6))
    for k in range(3):
        P.ellipse((380 + k * 40, 560 + 30 * ((c.lt * 2 + k * 0.3) % 1)), 10, 16, fill=(120, 200, 255), ink=INK, w=2)
    P.reg("keringat", (360, 540, 480, 620))
    S.onomatopoeia(P, 800, 400, "GLEK!", 100, pop(c.lt, 0.2), col=(255, 220, 60), t=c.t)


def a04(P, c):        # Jujur aja... mi instan, telur ceplok, sama gorengan depan gang.
    S.floor_tiles(P, 400, 2200, vp=(540, -400))
    P.rect(-600, -400, 1700, 400, fill=S.WALL_KOS)
    P.rect(-600, 360, 1700, 400, fill=S.WOOD_D)
    P.reg("lantai_kos", (0, 400, 1080, 1920))
    k1, k2, k3 = pop(c.lt, 0.25 * c.dur), pop(c.lt, 0.5 * c.dur), pop(c.lt, 0.72 * c.dur)
    if k1:
        S.mi_pack(P, 290, 720 - (1 - min(1, k1)) * 200, 2.1, rot=-12)
        V.tag(P, 290, 960, "MI INSTAN", k1, 46)
    if k2:
        V.telur_ceplok(P, 790, 760 - (1 - min(1, k2)) * 200, 1.9)
        V.tag(P, 790, 960, "TELUR CEPLOK", k2, 46)
    if k3:
        V.gorengan(P, 640, 1220 - (1 - min(1, k3)) * 200, 2.2)
    S.speed_lines(P, 540, 820, c.t, 520, 22, 0.12)
    cu(P, c, "bima", 200, 1420, 2.1, "shrug", "embarrassed", 1, look=(0.6, -0.6))


def b01(P, c):        # "Tenang, Bu! Besok Bima masakin rendang!"
    room(P, c)
    p = dict(POSES["phone_ear"])
    p["re"] = lerp(p["re"], -150, ease(seg(c.u, 0.3, 0.5)))
    cu(P, c, "bima", 540, 860, 3.5, "phone_ear", "laugh", 1, look=(0.4, -0.3), behind=phone_ear(c.t, 0.55))
    sparkle(P, 300, 520, 90, pop(c.lt, 0.4))
    sparkle(P, 820, 600, 70, pop(c.lt, 0.55))
    S.onomatopoeia(P, 760, 380, "SIAP!", 110, pop(c.lt, 0.5), col=(255, 200, 60), t=c.t)
    del p


def a05(P, c):        # Masalahnya... gue belum pernah masak rendang.
    room(P, c)
    k = ease(seg(c.u, 0.25, 0.6))
    cu(P, c, "bima", 380, 900, 3.4, "think", "worried" if k < 0.5 else "shock", 1, look=(0.8, -0.8))
    kb = pop(c.lt, 0.2, 0.35)
    if kb:
        S.thought_bubble(P, 790, 520, 400, 340, (560, 760), kb)
        V.wajan(P, 790, 600, 0.6 * min(1, kb), "rendang", c.t, oid="rendang_bayangan")
        P.text(790, 420, "???", 70 * min(1, kb), (220, 60, 50), stroke=5)


def a06(P, c):        # Sekali pun.
    room(P, c)
    spot(P, 540, 820, 360, 0.7)
    cu(P, c, "bima", 540, 820, 5.2, "stand", "shock", 1, look=(0, 0), life=0.3)
    for k in range(4):
        P.ellipse((300 + k * 30, 470 + 40 * ((c.lt * 1.5 + k * 0.25) % 1)), 12, 20, fill=(120, 200, 255), ink=INK, w=2)


# ============================================================================================== ACT 1b — the market
def a07(P, c):        # Siangnya gue ke pasar, bawa catatan dari video resep.
    V.pasar(P, c.t)
    k = ease_out(seg(c.u, 0.0, 0.7))
    x = lerp(-150, 520, k)
    char(P, c, "bima", x, 1780, walkp(c.t, 3.0) if k < 1 else "phone_look", "happy", 2.3, 1, look=(0.6, 0.6),
         held=phone_in_hand("", 0, c.t, 0.55, -6, "video"))
    V.timbangan(P, 960, 700, 0.75, 0.4 + 0.05 * math.sin(c.t * 3))
    if k > 0.6:
        V.catatan(P, 860, 1060, 0.75 * pop(c.lt, 0.7 * c.dur), rot=8)


ING = [("daging", "DAGING 1 KG", V.daging, (300, 700, 1.2)), ("kelapa", "KELAPA", V.kelapa, (780, 690, 1.15)),
       ("cabai", "CABAI", V.cabai, (300, 1010, 1.2)), ("lengkuas", "LENGKUAS", V.lengkuas, (780, 1010, 1.1)),
       ("serai", "SERAI", V.serai, (300, 1300, 1.1)), ("daun", "DAUN JERUK", V.daun_jeruk, (780, 1290, 1.1))]


def a08(P, c):        # Daging sekilo, kelapa, cabai, lengkuas, serai, daun jeruk.
    V.pasar(P, c.t)
    P.rect(-600, 520, 1700, 1500, fill=(126, 84, 52), ink=INK, w=6)         # close on the stall table
    for k in range(9):
        yy = 560 + k * 110
        P.line((-100, yy), (1200, yy), (96, 62, 38), 6)
        P.line((-100, yy + 8), (1200, yy + 8), (150, 104, 66), 2)
        kx = (k * 263) % 1000 + 40
        P.ellipse((kx, yy + 55), 26, 9, ink=(100, 66, 40), w=3)                 # wood knots
        P.ellipse((kx, yy + 55), 12, 4, fill=(100, 66, 40))
    P.rect(-600, 1480, 1700, 1530, fill=(96, 62, 38), ink=INK, w=6)            # table edge
    P.reg("meja_lapak", (0, 520, 1080, 1500))
    for i, (_, lab, fn, (x, y, s)) in enumerate(ING):
        V.tampah(P, x, y + 30, 0.95)
    P.reg("tampah", (120, 640, 960, 1360))
    for i, (_, lab, fn, (x, y, s)) in enumerate(ING):
        kk = pop(c.lt, (0.04 + 0.15 * i) * c.dur, 0.25)
        if kk <= 0:
            continue
        yy = y - (1 - min(1, kk)) * 120
        fn(P, x, yy, s * min(1, kk))
        V.tag(P, x, yy + 120, lab, kk, 36)


def a09(P, c):        # Uang bulanan gue... tinggal setengah.
    V.pasar(P, c.t)
    k = ease(seg(c.u, 0.35, 0.75))
    cu(P, c, "bima", 380, 820, 3.3, "hold_up", "happy" if k < 0.3 else "cry", 1, look=(0.6, 0.6))
    S.wallet(P, 760, 1080, 1.5, empty=False, t=c.t)
    V.uang(P, 760, 900 + 200 * k, 0.9, n=2 if k < 0.5 else 1, rot=10)
    if k > 0.4:
        P.text(760, 720, "-50%", 110, (220, 50, 40), stroke=8)
        P.reg("tanda_minus", (620, 650, 900, 790))


# ============================================================================================== ACT 2 — the disaster
def a10(P, c):        # Minggu subuh, gue mulai masak.
    kitchen(P, c, "kosong", flame=0.0, dawn=True, clock=(5, 0))
    char(P, c, "bima", 300, 1760, "fist_up", "happy", 2.3, 1, look=(1, -0.3))
    for i, (_, _, fn, _) in enumerate(ING[:3]):
        fn(P, 700 + i * 120, FLOOR - 500, 0.45)
    V.time_card(P, "MINGGU, 05.00", pop(c.lt, 0.1, 0.3))


def a11(P, c):        # Bumbu diblender, santan masuk, api gue gedein biar cepet.
    u = c.u
    if u < 0.36:
        P.rect(-600, -400, 1700, 2200, fill=(236, 240, 244))
        P.rect(-600, 1300, 1700, 2200, fill=(120, 124, 134))
        V.blender(P, 540, 1320, 2.0, c.t, on=True)
        S.onomatopoeia(P, 540, 300, "NGIIING!", 110, pop(c.lt, 0.05), col=(255, 220, 60), t=c.t)
    elif u < 0.66:
        kitchen(P, c, "santan", flame=0.4)
        lt = (u - 0.36) * c.dur
        P.poly([(470, 640), (560, 640), (548, 720), (482, 720)], fill=(240, 240, 236), ink=INK, w=5)
        P.stroke([(515, 720), (520, 860), (530, 960)], (252, 248, 236), 22)
        P.reg("santan_tuang", (460, 630, 580, 970))
        S.onomatopoeia(P, 820, 520, "BYURR", 90, pop(lt, 0.05), col=(250, 250, 250), t=c.t)
    else:
        P.rect(-600, -400, 1700, 2200, fill=(60, 62, 70))
        lt = (u - 0.66) * c.dur
        V.kompor_knob(P, 540, 860, 1.4, lerp(0, 110, ease(seg(lt, 0.0, 0.5))))
        V.big_flame(P, 540, 1600, 1.4 * ease(seg(lt, 0.2, 0.6)), c.t, 1.6)


def a12(P, c):        # Sepuluh menit kemudian...
    kitchen(P, c, "santan", flame=1.3, smoke_k=0.3)
    V.clock_face(P, 540, 760, 220, 5, lerp(0, 10, ease(seg(c.u, 0.1, 0.9))), t=c.t, oid="jam_besar")
    V.time_card(P, "10 MENIT KEMUDIAN", pop(c.lt, 0.15, 0.3), y=420)


def a13(P, c):        # santannya pecah. Minyaknya misah. Warnanya abu-abu.
    P.rect(-600, -400, 1700, 2200, fill=(40, 40, 46))
    V.wajan(P, 500, 1300, 1.9, "pecah", c.t, bubble=0)
    for k, (x, y) in enumerate(((360, 1080), (640, 1120), (500, 1150))):
        if c.u > 0.3 + k * 0.15:
            P.circle((x, y), 46, ink=YEL, w=8, alpha=0.6 + 0.4 * math.sin(c.t * 9))
    P.reg("santan_pecah", (100, 800, 980, 1200))
    j = cu(P, c, "bima", 740, 640, 2.2, "shock", "shock", -1, look=(-0.5, 1))
    del j
    S.onomatopoeia(P, 400, 440, "WADUH!", 96, pop(c.lt, 0.15), col=(255, 120, 80), t=c.t)


# ---------------------------------------------------------------------------------------------- Dodi
def d01(P, c):        # "Bro... ini bau apaan? Kebakaran?"
    S.wall(P, FLOOR, col=(226, 220, 200), stripe=False)
    S.floor_tiles(P, FLOOR)
    V.door_frame_open(P, 540, FLOOR + 40, 980, 520, inside=(60, 60, 70))
    V.smoke(P, 900, 900, 1.0, c.t, 0.6)
    j = char(P, c, "dodi", 540, 1760, "touch", "shock", 2.5, 1, look=(0.2, -0.2))
    for k in range(5):                                                         # bed hair sticking up
        a = math.radians(-60 + k * 30)
        P.line((j["head"][0] + 40 * math.cos(a), j["head"][1] - 120), (j["head"][0] + 90 * math.cos(a), j["head"][1] - 190), (40, 30, 26), 12)
    S.onomatopoeia(P, 820, 520, "SNIFF", 80, pop(c.lt, 0.1), col=(250, 250, 250), t=c.t)


def b02(P, c):        # "Dod, tolongin gue. Ibu dateng jam sepuluh."
    kitchen(P, c, "pecah", flame=0.9, smoke_k=0.4)
    char(P, c, "dodi", 820, 1760, "arms_cross", "worried", 2.3, -1, look=(-1, 0))
    p = pose_mix("worried", "point_up", ease(seg(c.u, 0.5, 0.65)))
    char(P, c, "bima", 300, 1760, p, "cry" if c.u < 0.5 else "worried", 2.3, 1, look=(1, -0.2))
    if c.u > 0.55:
        V.clock_face(P, 300, 560, 110, 10, 0, t=c.t, oid="jam_sepuluh")
        P.text(300, 720, "JAM 10!", 56, (220, 50, 40), stroke=5)


def d02(P, c):        # "Santai. Gue jago masak."
    kitchen(P, c, "pecah", flame=0.9, smoke_k=0.4)
    char(P, c, "bima", 260, 1760, "stand", "worried", 2.2, 1, look=(1, 0))
    cu(P, c, "dodi", 700, 900, 3.4, "flex", "smirk", -1, look=(-0.5, 0))
    sparkle(P, 900, 560, 90, pop(c.lt, 0.35))
    sparkle(P, 520, 640, 60, pop(c.lt, 0.5))


def a14(P, c):        # Dodi... cuma jago masak mi.
    kitchen(P, c, "pecah", flame=0.9, smoke_k=0.4)
    cu(P, c, "dodi", 700, 960, 3.0, "flex", "smirk", -1, look=(-0.5, 0))
    kb = pop(c.lt, 0.35 * c.dur, 0.35)
    if kb:
        S.thought_bubble(P, 330, 520, 420, 330, (520, 760), kb)
        S.bowl_noodle(P, 330, 560, 0.9 * min(1, kb), c.t)
        S.mi_pack(P, 470, 450, 0.45 * min(1, kb), rot=20, oid=None)
    cu(P, c, "bima", 180, 1450, 1.9, "arms_cross", "tired", 1, look=(1, -0.4))


def a15(P, c):        # Dia nuang cabai satu genggam penuh.
    kitchen(P, c, "merah" if c.u > 0.45 else "pecah", flame=0.9, smoke_k=0.4)
    j = char(P, c, "dodi", 780, 1760, "reach", "laugh", 2.4, -1, look=(-1, 0.6))
    hx, hy = j["r_hand"]
    V.cabai(P, hx, hy - 20, 0.6, n=8, oid="segenggam_cabai")
    for k in range(10):
        ph = (c.t * 1.8 + k * 0.1) % 1.0
        P.stroke([(lerp(hx, 540, ph) + (k % 3 - 1) * 20, lerp(hy, STOVE_Y - 90, ph)),
                  (lerp(hx, 540, ph) + (k % 3 - 1) * 20 + 14, lerp(hy, STOVE_Y - 90, ph) + 26)], (220, 36, 30), 12)
    char(P, c, "bima", 240, 1760, "shock", "shock", 2.2, 1, look=(1, 0))


def a16(P, c):        # Asapnya bikin kita berdua batuk-batuk.
    kitchen(P, c, "merah", flame=0.9, smoke_k=1.0, smoke_col=(220, 110, 90))
    bob = 12 * abs(math.sin(c.t * 9))
    char(P, c, "bima", 270, 1760 - bob, "worried", "cry", 2.3, 1, look=(0, 0.4))
    char(P, c, "dodi", 800, 1760 - (12 - bob), "touch", "cry", 2.3, -1, look=(0, 0.4))
    S.onomatopoeia(P, 270, 600, "UHUK!", 90, pop(c.lt, 0.1), col=(255, 160, 120), t=c.t)
    S.onomatopoeia(P, 800, 520, "UHUK! UHUK!", 80, pop(c.lt, 0.4), col=(255, 160, 120), t=c.t)
    P.rect(-600, -400, 1700, 2200, fill=(220, 90, 60), alpha=0.1)


# ---------------------------------------------------------------------------------------------- Sari
def s01(P, c):        # "Kalian ngapain sih? Satu lorong bersin semua!"
    V.lorong(P, c.t)
    V.smoke(P, 540, 1000, 1.4, c.t, 0.5, col=(220, 130, 110))
    for k, (x, y) in enumerate(((150, 900), (930, 860))):
        S.onomatopoeia(P, x, y - 200, "HACHI!", 64, pop(c.lt, 0.15 + 0.2 * k), col=(255, 240, 160), t=c.t)
    char(P, c, "sari", 540, 1780, "arms_cross" if c.u > 0.5 else "point", "angry", 2.6, -1, look=(-0.4, 0))


def a17(P, c):        # Itu Sari, anak kos sebelah. Neneknya orang Padang.
    V.lorong(P, c.t)
    cu(P, c, "sari", 360, 880, 3.0, "arms_cross", "smirk", 1, look=(0.5, 0))
    V.name_card(P, 540, 1630, "SARI", "anak kos sebelah", (150, 110, 210), pop(c.lt, 0.05, 0.35))
    kb = pop(c.lt, 0.5 * c.dur, 0.4)
    if kb:
        S.thought_bubble(P, 800, 460, 420, 360, (580, 700), kb)
        V.rumah_gadang(P, 800, 520, 0.6 * min(1, kb))
        P.text(800, 650, "PADANG", 40 * min(1, kb), INK)


def s02(P, c):        # "Ya ampun, rendang tuh nggak boleh pakai api gede! Sini, minggir."
    big = 1.2 * (1 - ease(seg(c.u, 0.55, 0.8))) + 0.3
    kitchen(P, c, "merah", flame=big, smoke_k=0.6, smoke_col=(220, 110, 90))
    char(P, c, "dodi", 900, 1760, "shock", "shock", 2.1, -1, look=(-1, 0))
    k = ease(seg(c.u, 0.0, 0.4))
    char(P, c, "sari", lerp(1200, 600, k), 1760, walkp(c.t, 3) if k < 1 else pose_mix("point", "push", 0.5 + 0.5 * math.sin(c.t * 6)),
         "angry", 2.3, -1, look=(-1, -0.2))
    char(P, c, "bima", lerp(300, 150, ease(seg(c.u, 0.6, 0.9))), 1760, "shock", "shock", 2.2, 1, look=(1, 0))


def a18(P, c):        # Sari ngaduk.
    kitchen(P, c, "merah", flame=0.35, smoke_k=0.3)
    j = char(P, c, "sari", 560, 1780, dict(POSES["stir"], re=POSES["stir"]["re"] + 16 * math.sin(c.t * 6)), "think", 2.3, 1, look=(0.3, 0.6), hands=("relax", "fist"))
    V.sutil(P, j["r_hand"], (540 + 30 * math.sin(c.t * 6), STOVE_Y - 90))


def _salt(P, c, who, x, face):
    j = char(P, c, who, x, 1760, "reach", "smirk", 2.3, face, look=(-face * 0.2, 0.6))
    hx, hy = j["r_hand"]
    V.garam(P, hx, hy + 60, 0.75, rot=180 + 20 * face, pour=1.0, t=c.t)


def a19(P, c):        # Dodi nambahin garam.
    kitchen(P, c, "merah", flame=0.35, smoke_k=0.3)
    char(P, c, "sari", 300, 1760, "stir", "think", 2.1, 1, look=(1, 0.6))
    _salt(P, c, "dodi", 800, -1)


def a20(P, c):        # Gue... nambahin garam juga.
    kitchen(P, c, "merah", flame=0.35, smoke_k=0.3)
    char(P, c, "dodi", 880, 1760, "arms_cross", "neutral", 2.1, -1, look=(-1, 0.4))
    _salt(P, c, "bima", 300, 1)


def a21(P, c):        # Nggak ada yang ngomong.
    kitchen(P, c, "merah", flame=0.35, smoke_k=0.2)
    for who, x, f in (("bima", 200, 1), ("sari", 540, 1), ("dodi", 880, -1)):
        char(P, c, who, x, 1800, "stand", "neutral", 2.0, f, look=(0.3 * f, 0.5), life=0.4)
    P.rect(-600, -400, 1700, 2200, fill=(10, 10, 30), alpha=0.15)
    bubble(P, 540, 440, 240, 130, (520, 560), "...", 80, pop(c.lt, 0.2))


def a22(P, c):        # Bawahnya mulai gosong.
    P.rect(-600, -400, 1700, 2200, fill=(40, 40, 46))
    V.big_flame(P, 540, 1360, 0.5, c.t, 2.4)
    V.wajan(P, 540, 1330, 2.6, "gosong", c.t, bubble=0)
    V.smoke(P, 540, 1000, 1.6, c.t, 0.9, col=(70, 70, 76))
    S.onomatopoeia(P, 540, 420, "GOSONG!", 120, pop(c.lt, 0.2), col=(80, 80, 86), t=c.t)


def a23(P, c):        # Dapur kayak habis perang.
    kitchen(P, c, "gosong", flame=0.3, smoke_k=1.0, mess=1.0, smoke_col=(110, 110, 116))
    for who, x, f, m in (("bima", 220, 1, "cry"), ("sari", 560, 1, "tired"), ("dodi", 880, -1, "embarrassed")):
        j = char(P, c, who, x, 1800, "worried", m, 2.0, f, look=(0, 0.3))
        V.smudge(P, j, 2.0)
    S.onomatopoeia(P, 540, 330, "BERANTAKAN!", 90, pop(c.lt, 0.15), col=(255, 120, 80), t=c.t)


def a24(P, c):        # Terus... ada yang ketok pintu.
    S.wall(P, FLOOR)
    S.floor_tiles(P, FLOOR)
    S.door(P, 540, FLOOR + 40, 1000, 520, 0.0)
    k = c.lt - 0.45 * c.dur
    hit = k > 0 and (k % 0.33) < 0.1
    S.onomatopoeia(P, 540, 520, "TOK! TOK! TOK!", 100, pop(c.lt, 0.45 * c.dur), col=(255, 220, 60), t=c.t)
    if hit:
        for r in (60, 110):
            P.circle((540, 900), r, ink=WHITE, w=6, alpha=0.6)


def a25(P, c):        # Jam delapan. Dua jam lebih cepet.
    kitchen(P, c, "gosong", flame=0.3, smoke_k=0.7, mess=1.0, smoke_col=(110, 110, 116))
    V.clock_face(P, 540, 620, 220, 8, 0, shake=1.0, t=c.t, oid="jam_delapan")
    for who, x, f in (("bima", 200, 1), ("sari", 540, 1), ("dodi", 880, -1)):
        j = char(P, c, who, x, 1820, "shock", "shock", 1.9, f, look=(0, -1))
        V.smudge(P, j, 1.9)
    P.text(540, 930, "08.00", 80, (220, 50, 40), stroke=7)
    P.reg("angka_jam", (400, 880, 680, 980))


def i03(P, c):        # "Assalamualaikum... Nak?"
    V.lorong(P, c.t)
    V.door_frame_open(P, 540, 1700, 1200, 640, inside=(250, 240, 214))
    j = char(P, c, "ibu", 540, 1760, "wave_a" if c.u < 0.5 else "stand", "happy" if c.u < 0.6 else "worried", 2.6, -1, look=(-0.2, 0))
    S.rantang(P, j["l_hand"][0] - 10, j["l_hand"][1] + 70, 0.9)
    V.smoke(P, 540, 1700, 1.2, c.t, 0.35, col=(150, 150, 156), oid=None)


# ============================================================================================== ACT 3 — confession
def n01(P, c):        # Ibu berdiri di pintu dapur.
    kitchen(P, c, "gosong", flame=0.0, smoke_k=0.5, mess=1.0, smoke_col=(130, 130, 136))
    V.door_frame_open(P, 140, FLOOR + 40, 900, 300, inside=(250, 240, 214))
    j = char(P, c, "ibu", 140, 1760, "stand", "shock", 2.3, 1, look=(1, 0))
    S.rantang(P, j["l_hand"][0] + 10, j["l_hand"][1] + 70, 0.8)


def n02(P, c):        # Ngeliat asap, panci gosong, dan tiga muka penuh bumbu.
    u = c.u
    kitchen(P, c, "gosong", flame=0.0, smoke_k=0.8, mess=1.0, smoke_col=(130, 130, 136))
    for k, (who, x, f) in enumerate((("bima", 200, 1), ("sari", 540, 1), ("dodi", 880, -1))):
        j = char(P, c, who, x, 1820, "stand", "embarrassed", 2.0, f, look=(-0.3, 0), life=0.6)
        V.smudge(P, j, 2.0)
        if u > 0.62 + k * 0.08:
            P.circle(j["head"], 150, ink=YEL, w=8, alpha=0.5 + 0.5 * math.sin(c.t * 8))
    if 0.15 < u < 0.4:
        P.circle((540, STOVE_Y - 300), 240, ink=YEL, w=10, alpha=0.7)
    if 0.38 < u < 0.62:
        P.circle((540, STOVE_Y - 60), 230, ink=YEL, w=10, alpha=0.7)


def b03(P, c):        # "Bu... maaf."
    kitchen(P, c, "gosong", flame=0.0, smoke_k=0.3, mess=1.0)
    darken(P, 0.25)
    j = cu(P, c, "bima", 540, 880, 3.8, "worried", "sad", 1, look=(0, 0.6))
    V.smudge(P, j, 3.8)


def b04(P, c):        # "Bima pengen Ibu liat, Bima udah bisa ngurus diri sendiri."
    kitchen(P, c, "gosong", flame=0.0, smoke_k=0.2, mess=1.0)
    darken(P, 0.3)
    j = cu(P, c, "bima", 540, 860, 4.2, "think", "sad", 1, look=(0.3, -0.2))
    V.smudge(P, j, 4.2)
    kb = pop(c.lt, 0.35 * c.dur, 0.4)
    if kb:
        S.thought_bubble(P, 800, 380, 360, 260, (640, 560), kb)
        S.heart(P, 800, 380, 50 * min(1, kb))


def b05(P, c):        # "Ternyata... masak aja nggak bisa."
    kitchen(P, c, "gosong", flame=0.0, smoke_k=0.2, mess=1.0)
    darken(P, 0.35)
    j = cu(P, c, "bima", 540, 820, 3.6, "hold_box", "cry", 1, look=(0, 0.8))
    V.smudge(P, j, 3.6)
    mx = (j["l_hand"][0] + j["r_hand"][0]) / 2
    V.wajan(P, mx, max(j["l_hand"][1], j["r_hand"][1]) + 70, 1.1, "gosong", c.t, bubble=0, oid="wajan_gosong")
    V.smoke(P, mx, max(j["l_hand"][1], j["r_hand"][1]) - 60, 0.6, c.t, 0.5, oid=None)


def n03(P, c):        # Ibu diem. Lama.
    kitchen(P, c, "gosong", flame=0.0, smoke_k=0.15, mess=1.0)
    darken(P, 0.3)
    cu(P, c, "ibu", 540, 860, 4.4, "stand", "neutral", -1, look=(0, 0.2), life=0.15)
    V.clock_face(P, 900, 360, 80, 8, 2 + c.lt * 0.5, t=c.t, oid="jam_detik")


def n04(P, c):        # Terus... Ibu ketawa. Sampai keluar air mata.
    kitchen(P, c, "gosong", flame=0.0, smoke_k=0.15, mess=1.0)
    k = ease(seg(c.u, 0.2, 0.4))
    bob = 14 * abs(math.sin(c.t * 10)) * k
    j = cu(P, c, "ibu", 540, 860 - bob, 4.2, "celebrate" if k > 0.5 else "stand", "laugh" if k > 0.3 else "neutral", -1, look=(0, -0.3))
    if c.u > 0.6:
        for side in (-1, 1):
            for q in range(3):
                ph = (c.t * 1.4 + q * 0.33) % 1
                P.ellipse((j["head"][0] + side * (120 + 90 * ph), j["head"][1] - 20 + 160 * ph), 14, 22, fill=(140, 210, 255), ink=INK, w=2)
        P.reg("air_mata_ketawa", (j["head"][0] - 260, j["head"][1] - 40, j["head"][0] + 260, j["head"][1] + 160))
    S.onomatopoeia(P, 820, 360, "HAHAHA!", 96, pop(c.lt, 0.3 * c.dur), col=(255, 210, 80), t=c.t)


def i04(P, c):        # "Kamu ini. Rendang itu bukan masakan buru-buru, Nak."
    kitchen(P, c, "gosong", flame=0.0, smoke_k=0.0, mess=1.0)
    char(P, c, "bima", 300, 1780, "worried", "embarrassed", 2.2, 1, look=(1, -0.3))
    wag = pose_mix("point_up", "point", 0.5 + 0.5 * math.sin(c.t * 5))
    char(P, c, "ibu", 760, 1780, wag, "smirk", 2.4, -1, look=(-1, -0.1))


def i05(P, c):        # "Apinya kecil. Diaduk pelan. Sabar."
    u = c.u
    if u < 0.38:
        P.rect(-600, -400, 1700, 2200, fill=(60, 62, 70))
        V.kompor_knob(P, 540, 820, 1.4, lerp(110, 0, ease(seg(u, 0.0, 0.3))))
        V.big_flame(P, 540, 1620, 0.25, c.t, 1.4)
    elif u < 0.72:
        kitchen(P, c, "santan", flame=0.22)
        j = char(P, c, "ibu", 760, 1780, dict(POSES["stir"], re=POSES["stir"]["re"] + 8 * math.sin(c.t * 2)), "happy", 2.3, -1, look=(-1, 0.6), hands=("relax", "fist"))
        V.sutil(P, j["r_hand"], (540 + 20 * math.sin(c.t * 2), STOVE_Y - 90))
    else:
        kitchen(P, c, "santan", flame=0.22)
        cu(P, c, "ibu", 540, 880, 3.8, "stand", "happy", -1, look=(-0.2, 0))
        S.heart(P, 840, 520, 40 * pop((u - 0.72) * c.dur, 0.1))


def n05(P, c):        # Ibu gulung lengan bajunya.
    kitchen(P, c, "kosong", flame=0.0, mess=1.0)
    k = 0.5 + 0.5 * math.sin(c.t * 7)
    j = cu(P, c, "ibu", 540, 820, 3.5, pose_mix("flex", "fist_up", k), "smirk", -1, look=(0, -0.2))
    for h in ("l_hand", "r_hand"):
        x, y = j[h]
        P.rect(x - 40, y + 40, x + 40, y + 80, fill=(60, 110, 160), ink=INK, w=4, r=10)
    sparkle(P, 260, 560, 90, pop(c.lt, 0.2))
    S.onomatopoeia(P, 820, 420, "AYO!", 100, pop(c.lt, 0.3), col=(255, 210, 80), t=c.t)


def n06(P, c):        # Bumbu diulang dari awal.
    P.rect(-600, -400, 1700, 2200, fill=(126, 84, 52))
    P.reg("meja_dapur", (0, 0, 1080, 1920))
    for i, (_, lab, fn, (x, y, s)) in enumerate(ING):
        kk = pop(c.lt, 0.08 * i * c.dur, 0.2)
        if kk:
            fn(P, x, y - 100, s * min(1, kk))
    V.time_card(P, "ULANG DARI AWAL", pop(c.lt, 0.15, 0.3), y=300)


def n07(P, c):        # Sari ngulek, Dodi marut kelapa, gue yang ngaduk.
    P.rect(-600, -400, 1700, 2200, fill=(24, 24, 30))
    panels = [(40, 300, 1040, 720), (40, 740, 1040, 1160), (40, 1180, 1040, 1600)]
    shown = [c.u > 0.0, c.u > 0.33, c.u > 0.62]
    for k, (x0, y0, x1, y1) in enumerate(panels):
        if not shown[k]:
            continue
        P.rect(x0, y0, x1, y1, fill=(250, 238, 214), ink=INK, w=8, r=20)
        cy = (y0 + y1) / 2
        if k == 0:
            V.cobek(P, 700, cy + 120, 0.9, c.t)
            cu(P, c, "sari", 260, cy - 20, 1.7, "stir", "happy", 1, look=(1, 0.6), life=0.5)
        elif k == 1:
            V.parutan(P, 700, cy + 170, 0.8, c.t)
            cu(P, c, "dodi", 260, cy - 20, 1.6, "reach", "happy", 1, look=(1, 0.4), life=0.5)
        else:
            V.wajan(P, 700, cy + 150, 0.9, "rendang_muda", c.t)
            j = cu(P, c, "bima", 260, cy - 20, 1.7, "stir", "happy", 1, look=(1, 0.6), life=0.5)
            V.sutil(P, j["r_hand"], (690 + 20 * math.sin(c.t * 3), cy + 60), 0.8)
        P.rect(-600, y1, 1700, 2400, fill=(24, 24, 30))                  # mask body overflow below the panel
        P.rect(x0, y0, x1, y1, ink=INK, w=8, r=20)
    P.reg("panel_komik", (40, 300, 1040, 1600))


def n08(P, c):        # Empat jam, gantian.
    k = ease(seg(c.u, 0.0, 1.0))
    kitchen(P, c, "rendang_muda" if k < 0.6 else "rendang", flame=0.22)
    V.clock_face(P, 540, 560, 200, 8 + 4 * k, (240 * k) % 60, t=c.t, oid="jam_berputar")
    who = ["sari", "dodi", "bima", "ibu"][min(3, int(k * 4))]
    j = char(P, c, who, 300, 1780, dict(POSES["stir"], re=POSES["stir"]["re"] + 10 * math.sin(c.t * 3)), "happy", 2.2, 1, look=(1, 0.6), hands=("relax", "fist"))
    V.sutil(P, j["r_hand"], (540 + 20 * math.sin(c.t * 3), STOVE_Y - 90))
    V.time_card(P, "4 JAM KEMUDIAN", pop(c.lt, 0.5 * c.dur, 0.3), y=300)


# ============================================================================================== ACT 4 — together
def _floor_meal(P, c, eaten=0.0):
    room(P, c, evening=True)
    V.tikar(P, 540, 1500, 1100, 420)
    V.piring_rendang(P, 540, 1470, 1.2, eaten)
    S.rantang(P, 900, 1420, 0.6)
    for x in (330, 760):
        P.ellipse((x, 1560), 50, 16, fill=WHITE, ink=INK, w=3)
        P.circle((x, 1548), 22, fill=(252, 252, 246))
    P.reg("piring_kecil", (270, 1520, 820, 1580))


def n09(P, c):        # Sorenya, kita makan bareng di lantai kamar kos.
    _floor_meal(P, c)
    char(P, c, "ibu", 540, 1300, "sila", "happy", 1.6, 1, look=(0, 0.3))
    char(P, c, "bima", 220, 1700, "sila_eat", "happy", 1.9, 1, look=(1, -0.2))
    char(P, c, "dodi", 880, 1700, "sila_eat", "laugh", 1.9, -1, look=(-1, -0.2))
    char(P, c, "sari", 760, 1330, "sila", "happy", 1.5, -1, look=(-1, 0.2))
    V.time_card(P, "SORE HARI", pop(c.lt, 0.1, 0.3), y=330, col=(255, 170, 90))


def n10(P, c):        # Pakai tangan.
    P.rect(-600, -400, 1700, 2200, fill=(222, 184, 110))
    P.glow((540, 700), 600, (255, 220, 150), 0.3)
    k = 0.5 + 0.5 * math.sin(c.t * 4)
    cu(P, c, "bima", 540, 700, 3.4, pose_mix("sila_eat", SILA_BITE, k), "happy" if k < 0.5 else "laugh", 1, look=(0, 0.6))
    V.piring_rendang(P, 540, 1420, 2.3, 0.3 * c.u)
    S.onomatopoeia(P, 740, 360, "NYAM!", 90, pop(c.lt, 0.15), col=(255, 210, 80), t=c.t)
    P.reg("makan_pakai_tangan", (200, 500, 880, 1500))


def i06(P, c):        # "Mandiri itu bukan berarti semuanya harus bisa sendiri."
    _floor_meal(P, c, 0.4)
    cu(P, c, "ibu", 620, 820, 3.2, "sila", "happy", -1, look=(-0.6, 0.2))
    cu(P, c, "bima", 200, 1100, 2.4, "sila_eat", "neutral", 1, look=(1, -0.6))
    P.glow((620, 820), 500, (255, 200, 120), 0.2)


def i07(P, c):        # "Mandiri itu tahu kapan minta tolong."
    _floor_meal(P, c, 0.5)
    j = cu(P, c, "ibu", 640, 860, 3.0, "tap_shoulder", "happy", -1, look=(-0.6, 0.3))
    del j
    cu(P, c, "bima", 300, 980, 3.0, "sila", "cry" if c.u > 0.6 else "sad", 1, look=(1, -0.4))
    P.glow((480, 860), 600, (255, 200, 120), 0.3)
    S.heart(P, 470, 480, 40 * pop(c.lt, 0.6 * c.dur))


def n11(P, c):        # Rendangnya agak keasinan.
    _floor_meal(P, c, 0.5)
    k = 0.5 + 0.5 * math.sin(c.t * 9)
    cu(P, c, "bima", 540, 860, 4.0, SILA_BITE, "tired" if k > 0.5 else "embarrassed", 1, look=(0, 0))
    V.garam(P, 860, 1180, 0.9)
    S.onomatopoeia(P, 820, 420, "ASIN!", 100, pop(c.lt, 0.3 * c.dur), col=(250, 250, 250), t=c.t)


def n12(P, c):        # Gara-gara gue sama Dodi.
    _floor_meal(P, c, 0.5)
    cu(P, c, "bima", 330, 900, 2.8, "sila_eat", "embarrassed", 1, look=(1, 0))
    cu(P, c, "dodi", 760, 900, 2.8, "sila_eat", "embarrassed", -1, look=(-1, 0))
    for x in (480, 610):
        P.ellipse((x, 560), 12, 20, fill=(120, 200, 255), ink=INK, w=2)


def n13(P, c):        # Tapi itu rendang paling enak yang pernah gue makan.
    _floor_meal(P, c, 0.6)
    cu(P, c, "bima", 540, 860, 3.8, "sila_eat", "laugh", 1, look=(0, -0.3))
    sparkle(P, 260, 560, 100, pop(c.lt, 0.2))
    sparkle(P, 840, 520, 80, pop(c.lt, 0.4))
    S.heart(P, 820, 420, 46 * pop(c.lt, 0.5 * c.dur))
    P.glow((540, 860), 520, (255, 210, 130), 0.3)


def d03(P, c):        # "Bu... minggu depan mampir lagi, ya?"
    _floor_meal(P, c, 0.8)
    cu(P, c, "dodi", 540, 880, 3.8, "sila_eat", "laugh", 1, look=(-0.3, -0.2))
    for k in range(4):
        P.circle((640 + k * 20, 1000 + 10 * math.sin(c.t * 6 + k)), 8, fill=(252, 252, 246), ink=INK, w=2)
    P.reg("nasi_di_mulut", (620, 980, 720, 1020))


def n14(P, c):        # Ibu cuma geleng-geleng.
    _floor_meal(P, c, 0.8)
    sh = math.sin(c.t * 7)
    cu(P, c, "ibu", 540 + 10 * sh, 860, 3.8, "sila", "laugh", -1, look=(sh, 0.1))


def n15(P, c):        # Tapi sebelum pulang, Ibu ninggalin satu kotak rendang di kulkas.
    S.wall(P, FLOOR, col=(226, 220, 200), stripe=False)
    S.floor_tiles(P, FLOOR)
    k = ease(seg(c.u, 0.0, 0.35))
    V.kulkas(P, 420, FLOOR + 60, 1.25, open_k=k, inside=lambda x0, y0, x1, y1: V.kotak_rendang(P, (x0 + x1) / 2, y1 - 80, 0.65, note=True, note_k=1.0))
    j = char(P, c, "ibu", 900, 1780, "reach" if c.u < 0.7 else "wave_a", "happy", 2.3, -1, look=(-1, 0))
    del j
    S.window(P, 900, 420, 200, 220, t=c.t, night=True, oid="jendela_malam") if c.u > 0.8 else None


def n16(P, c):        # Ada tulisannya: Buat anak-anak kos Ibu.
    P.rect(-600, -400, 1700, 2200, fill=(246, 250, 252))
    P.glow((540, 700), 700, (220, 240, 255), 0.4)
    for y in (420, 1360):
        P.rect(-100, y - 8, 1200, y + 8, fill=(200, 214, 226), ink=(160, 170, 180), w=2)
    V.kotak_rendang(P, 540, 960, 2.2, note=True, note_k=ease(seg(c.u, 0.1, 0.45)))
    if c.u > 0.5:
        S.heart(P, 540, 440, 50 * pop(c.lt, 0.5 * c.dur))


# ============================================================================================== episode table
def _L(clip, text, fn, cam="stage", focus=(540, 900), talker="", sfx=None, scene=False, whip=False):
    return dict(clip=clip, text=text, fn=fn, cam=cam, focus=focus, talker=talker, sfx=sfx, scene=scene, whip=whip)


SERIES = "BIMA ANAK KOS"
EPISODES: Dict[str, dict] = {
    "BK-01": dict(
        title="Rendang Pertama Bima",
        ep_no=1,
        hook="RENDANG PERTAMA BIMA",
        lesson="Mandiri itu tahu kapan minta tolong.",
        warm_from=36,
        tail_s=3.2,
        shots=[
            _L("nar_a", "Sabtu pagi, HP gue bunyi.", a01, "crash", (470, 860), sfx=("vibrate", 0.25)),
            _L("nar_a", "Dari Ibu.", a02, "push", (540, 880)),
            _L("ibu", "Nak, besok Ibu mampir ke kos, ya.", i01, "push", (540, 900), "ibu"),
            _L("ibu", "Ibu mau liat, kamu di sana makan apa.", i02, "stage", (540, 900), "ibu"),
            _L("nar_a", "Makan apa?", a03, "crash", (540, 880), sfx=("gulp", 0.3)),
            _L("nar_a", "Jujur aja... mi instan, telur ceplok, sama gorengan depan gang.", a04, "pull", (540, 860)),
            _L("bima_dlg", "Tenang, Bu! Besok Bima masakin rendang!", b01, "push", (540, 860), "bima", sfx=("sparkle", 0.3)),
            _L("nar_a", "Masalahnya... gue belum pernah masak rendang.", a05, "dutch", (540, 820)),
            _L("nar_a", "Sekali pun.", a06, "macro", (540, 820), sfx=("cricket", 0.55)),
            _L("nar_a", "Siangnya gue ke pasar, bawa catatan dari video resep.", a07, "track", (540, 1000), scene=True),
            _L("nar_a", "Daging sekilo, kelapa, cabai, lengkuas, serai, daun jeruk.", a08, "stage", (540, 1000)),
            _L("nar_a", "Uang bulanan gue... tinggal setengah.", a09, "push", (540, 900), sfx=("sad_trombone", 0.6)),
            _L("nar_a", "Minggu subuh, gue mulai masak.", a10, "pull", (540, 1000), scene=True),
            _L("nar_a", "Bumbu diblender, santan masuk, api gue gedein biar cepet.", a11, "push", (540, 900), sfx=("sizzle", 0.35)),
            _L("nar_a", "Sepuluh menit kemudian...", a12, "stage", (540, 760)),
            _L("nar_a", "santannya pecah. Minyaknya misah. Warnanya abu-abu.", a13, "macro", (540, 1000), sfx=("sad_trombone", 0.55)),
            _L("dodi", "Bro... ini bau apaan? Kebakaran?", d01, "push", (540, 900), "dodi", whip=True),
            _L("bima_dlg", "Dod, tolongin gue. Ibu dateng jam sepuluh.", b02, "stage", (540, 1000), "bima"),
            _L("dodi", "Santai. Gue jago masak.", d02, "crash", (700, 900), "dodi", sfx=("sparkle", 0.25)),
            _L("nar_a", "Dodi... cuma jago masak mi.", a14, "stage", (540, 900), sfx=("cricket", 0.45)),
            _L("nar_a", "Dia nuang cabai satu genggam penuh.", a15, "push", (640, 1000)),
            _L("nar_a", "Asapnya bikin kita berdua batuk-batuk.", a16, "shake", (540, 1000), sfx=("cough", 0.45)),
            _L("sari", "Kalian ngapain sih? Satu lorong bersin semua!", s01, "push", (540, 1000), "sari", whip=True),
            _L("nar_a", "Itu Sari, anak kos sebelah. Neneknya orang Padang.", a17, "stage", (540, 900)),
            _L("sari", "Ya ampun, rendang tuh nggak boleh pakai api gede! Sini, minggir.", s02, "track", (540, 1000), "sari"),
            _L("nar_a", "Sari ngaduk.", a18, "push", (540, 1000)),
            _L("nar_a", "Dodi nambahin garam.", a19, "push", (700, 1000)),
            _L("nar_a", "Gue... nambahin garam juga.", a20, "push", (380, 1000)),
            _L("nar_a", "Nggak ada yang ngomong.", a21, "pull", (540, 1000), sfx=("cricket", 0.6)),
            _L("nar_a", "Bawahnya mulai gosong.", a22, "macro", (540, 1100)),
            _L("nar_a", "Dapur kayak habis perang.", a23, "pull", (540, 1000)),
            _L("nar_a", "Terus... ada yang ketok pintu.", a24, "push", (540, 900), sfx=("knock", 0.6)),
            _L("nar_a", "Jam delapan. Dua jam lebih cepet.", a25, "crash", (540, 700), sfx=("impact", 0.3)),
            _L("ibu", "Assalamualaikum... Nak?", i03, "push", (540, 900), "ibu", sfx=("creak", 0.3)),
            _L("nar_b", "Ibu berdiri di pintu dapur.", n01, "stage", (400, 1000), scene=False),
            _L("nar_b", "Ngeliat asap, panci gosong, dan tiga muka penuh bumbu.", n02, "track", (540, 1000)),
            _L("bima_dlg", "Bu... maaf.", b03, "push", (540, 880), "bima"),
            _L("bima_dlg", "Bima pengen Ibu liat, Bima udah bisa ngurus diri sendiri.", b04, "push", (540, 860), "bima"),
            _L("bima_dlg", "Ternyata... masak aja nggak bisa.", b05, "stage", (540, 900), "bima", sfx=("tick_tock", 0.5)),
            _L("nar_b", "Ibu diem. Lama.", n03, "macro", (540, 860), sfx=("tick_tock", 0.4)),
            _L("nar_b", "Terus... Ibu ketawa. Sampai keluar air mata.", n04, "push", (540, 860)),
            _L("ibu", "Kamu ini. Rendang itu bukan masakan buru-buru, Nak.", i04, "stage", (540, 1000), "ibu"),
            _L("ibu", "Apinya kecil. Diaduk pelan. Sabar.", i05, "push", (540, 900), "ibu"),
            _L("nar_b", "Ibu gulung lengan bajunya.", n05, "push", (540, 820)),
            _L("nar_b", "Bumbu diulang dari awal.", n06, "stage", (540, 900), sfx=("blender", 0.3)),
            _L("nar_b", "Sari ngulek, Dodi marut kelapa, gue yang ngaduk.", n07, "stage", (540, 950)),
            _L("nar_b", "Empat jam, gantian.", n08, "push", (540, 800), sfx=("tick_tock", 0.4)),
            _L("nar_b", "Sorenya, kita makan bareng di lantai kamar kos.", n09, "pull", (540, 1300), scene=True),
            _L("nar_b", "Pakai tangan.", n10, "macro", (600, 1000)),
            _L("ibu", "Mandiri itu bukan berarti semuanya harus bisa sendiri.", i06, "push", (540, 900), "ibu"),
            _L("ibu", "Mandiri itu tahu kapan minta tolong.", i07, "push", (480, 900), "ibu", sfx=("warm_ting", 0.6)),
            _L("nar_b", "Rendangnya agak keasinan.", n11, "stage", (540, 860)),
            _L("nar_b", "Gara-gara gue sama Dodi.", n12, "stage", (540, 900)),
            _L("nar_b", "Tapi itu rendang paling enak yang pernah gue makan.", n13, "push", (540, 860)),
            _L("dodi", "Bu... minggu depan mampir lagi, ya?", d03, "push", (540, 880), "dodi"),
            _L("nar_b", "Ibu cuma geleng-geleng.", n14, "stage", (540, 860)),
            _L("nar_b", "Tapi sebelum pulang, Ibu ninggalin satu kotak rendang di kulkas.", n15, "track", (540, 1000)),
            _L("nar_b", "Ada tulisannya: Buat anak-anak kos Ibu.", n16, "push", (540, 960), sfx=("warm_ting", 0.5)),
        ],
    ),
}


# episode modules register themselves into EPISODES
from src import knot_v15_bk02  # noqa: E402,F401
