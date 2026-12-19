"""
Knot Theory V14 — "BIMA ANAK KOS": relatable Indonesian story Shorts (`src/knot_v14_story.py`).

Creator decisions (12-19): drop Sains & Survival (every video stuck at ~1k: weak retention/attention); new niche =
short relatable stories about a recurring character in everyday Indonesian conflicts with a funny twist; keep our
own engine but upgrade the figure, props, sets and animation; VO = relaxed storytelling (voice-02).

Format (from retention research, see docs/FORMAT_V14_CERITA_RELATE.md):
  * cold open: a FACE + motion in frame 1, the conflict stated in the first line (< 3 s)
  * 15-19 shots, every line illustrated literally, comic FX (onomatopoeia, sweat, sound lines)
  * twist in the last third, comment trigger "Tim A atau Tim B?", last line loops into the first
  * 30-36 s, first-person narrator (Bima), quoted lines are lip-synced on the speaking character

Each shot: text (exact VO slice), fn (scene drawer), cam (move), focus (camera anchor), talker, sfx pocket.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Dict, Optional

from src.lidi import sets as S
from src.lidi.core import INK, Pen, ease, ease_out, lerp, seg
from src.lidi.figure import pose_mix
from src.lidi.toon import CAST, POSES, head_hip, toon

WHITE = (255, 255, 255)
YEL = (255, 214, 50)


@dataclass
class Ctx:
    u: float
    t: float
    lt: float
    dur: float
    talker: str
    env: Callable[[float], float]

    def talk(self, who: str) -> float:
        return self.env(self.t) if who == self.talker else 0.0


# ---------------------------------------------------------------------------------------------- helpers
def alive(pose, t: float, amt: float = 1.0, ph: float = 0.0) -> dict:
    """Idle life: breathing lean, head sway, tiny arm drift."""
    p = dict(POSES[pose]) if isinstance(pose, str) else dict(pose)
    p["lean"] += 1.4 * amt * math.sin(t * 1.9 + ph)
    p["head"] += 2.5 * amt * math.sin(t * 1.3 + ph * 2)
    p["ls"] += 2.0 * amt * math.sin(t * 1.7 + ph)
    p["rs"] -= 2.0 * amt * math.sin(t * 1.6 + ph)
    return p


def pop(lt: float, at: float, d: float = 0.22) -> float:
    """0 -> 1 with a little overshoot, starting at local time `at`."""
    if lt <= at:
        return 0.0
    k = min(1.0, (lt - at) / d)
    return k + 0.18 * math.sin(math.pi * k) if k < 1 else 1.0


def char(P: Pen, c: Ctx, who: str, x: float, y: float, pose, mood: str, s: float = 2.0, facing: int = 1, anchor="feet",
         look=(0.0, 0.0), held=None, life: float = 1.0, look_override=None, oid: Optional[str] = None, behind=None) -> dict:
    lk = CAST[who] if look_override is None else look_override
    p = alive(pose, c.t, life, ph=hash(who) % 7) if life > 0 else pose
    return toon(P, x, y, lk, p, mood, s, facing, anchor, oid or who, look_at=look, blink_t=c.t + (hash(who) % 5) * 0.37,
                talk=c.talk(who), held=held, behind=behind)


def cu(P: Pen, c: Ctx, who: str, hx: float, hy: float, s: float, pose="stand", mood="neutral", facing=1, look=(0, 0), **kw) -> dict:
    """Close-up: place the HEAD at (hx, hy)."""
    x, y = head_hip(hx, hy, s)
    return char(P, c, who, x, y, pose, mood, s, facing, "hip", look, **kw)


def walkp(t: float, speed: float = 2.6, run: bool = False) -> dict:
    k = 0.5 + 0.5 * math.sin(t * speed * math.pi)
    return pose_mix("run_a", "run_b", k) if run else pose_mix("walk_a", "walk_b", k)


def darken(P: Pen, a: float, col=(10, 10, 30)) -> None:
    P.rect(-800, -800, 1900, 2700, fill=col, alpha=a)


def spot(P: Pen, x: float, y: float, r: float, a: float = 0.55) -> None:
    """Vignette spotlight: darken everything except a disc."""
    for k in range(6):
        rr = r + k * 90
        pts = [(x + rr * math.cos(i * math.pi / 30), y + rr * math.sin(i * math.pi / 30)) for i in range(61)]
        P.poly([(-900, -900), (2000, -900), (2000, 2800), (-900, 2800), (-900, -900)] + pts[::-1], fill=(8, 8, 20), alpha=a / 6)


def rain_cloud(P: Pen, x: float, y: float, t: float, s: float = 1.0) -> None:
    for i in range(14):
        ph = (t * 1.6 + i * 0.37) % 1.0
        dx = (i * 53) % 220 - 110
        P.line((x + dx * s, y + 40 * s + ph * 260 * s), (x + dx * s - 6 * s, y + 70 * s + ph * 260 * s), (110, 170, 240), 6 * s)
    for dx, dy, r in ((-90, 10, 60), (-30, -20, 80), (50, -6, 70), (110, 16, 52)):
        P.circle((x + dx * s, y + dy * s), r * s, fill=(110, 116, 132), ink=INK, w=5 * s)
    P.reg("awan_hujan", (x - 160 * s, y - 100 * s, x + 170 * s, y + 300 * s))


def confetti(P: Pen, t: float, k: float = 1.0, n: int = 46) -> None:
    for i in range(n):
        ph = (t * 0.5 + i * 0.137) % 1.0
        x = (i * 97) % 1080 + 30 * math.sin(t * 3 + i)
        y = 200 + ph * 1300
        col = [(250, 80, 80), (250, 210, 60), (80, 200, 120), (90, 150, 250), (220, 110, 230)][i % 5]
        a = math.radians(t * 300 + i * 40)
        P.poly([(x + 14 * math.cos(a), y + 6 * math.sin(a)), (x - 14 * math.cos(a), y - 6 * math.sin(a)),
                (x - 14 * math.cos(a) + 4, y - 6 * math.sin(a) + 10), (x + 14 * math.cos(a) + 4, y + 6 * math.sin(a) + 10)], fill=col, alpha=k)
    P.reg("konfeti", (0, 200, 1080, 1500))


def sparkle(P: Pen, x: float, y: float, r: float, k: float) -> None:
    if k <= 0:
        return
    for i in range(8):
        a = i * math.pi / 4
        rr = r * (0.6 + 0.4 * (i % 2))
        P.line((x + 0.4 * rr * math.cos(a) * k, y + 0.4 * rr * math.sin(a) * k), (x + rr * math.cos(a) * k, y + rr * math.sin(a) * k), YEL, 8)


def bubble(P: Pen, x: float, y: float, w: float, h: float, tail, txt: str = "", size: float = 60, k: float = 1.0) -> None:
    """Speech bubble with text (used for '...' silences)."""
    if k <= 0:
        return
    w, h = w * min(1, k * 1.2), h * min(1, k * 1.2)
    P.poly([(x - 30, y + h / 2 - 6), (x + 30, y + h / 2 - 6), tail], fill=WHITE, ink=INK, w=5)
    P.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, fill=WHITE, ink=INK, w=5, r=h * 0.45)
    P.rect(x - 34, y + h / 2 - 14, x + 34, y + h / 2 + 2, fill=WHITE)
    if txt:
        P.text(x, y, txt, size * min(1, k * 1.2), INK)


def card(P: Pen, x: float, y: float, w: float, h: float, title: str, col, k: float, body: Callable[[], None]) -> None:
    if k <= 0:
        return
    sc = min(1.0, k)
    yy = y + (1 - sc) * 400
    P.rect(x - w / 2 + 10, yy - h / 2 + 14, x + w / 2 + 10, yy + h / 2 + 14, fill=(0, 0, 0), r=36, alpha=0.25)
    P.rect(x - w / 2, yy - h / 2, x + w / 2, yy + h / 2, fill=(252, 248, 240), ink=INK, w=7, r=36)
    P.rect(x - w / 2, yy - h / 2, x + w / 2, yy - h / 2 + 130, fill=col, ink=INK, w=7, r=36)
    P.rect(x - w / 2 + 4, yy - h / 2 + 90, x + w / 2 - 4, yy - h / 2 + 126, fill=col)
    lines = title.split("\n")
    for i, ln in enumerate(lines):
        P.text(x, yy - h / 2 + 66 + (i - (len(lines) - 1) / 2) * 50, ln, 46, WHITE, stroke=4)
    body()


def poll_scene(P: Pen, c: Ctx, a_title: str, b_title: str, a_body, b_body, bg=((255, 200, 80), (250, 140, 60))) -> None:
    for i in range(10):
        P.rect(-600, -400 + i * 260, 1700, -140 + i * 260 + 2, fill=tuple(int(lerp(x, y, i / 9)) for x, y in zip(*bg)))
    S.speed_lines(P, 540, 820, c.t, 380, 30, 0.18)
    P.text(540, 330, "KAMU TIM MANA?", 74, WHITE, stroke=7)
    P.reg("judul_polling", (200, 290, 880, 370))
    ka, kb = pop(c.lt, 0.05, 0.35), pop(c.lt, 0.35, 0.35)
    card(P, 290, 780, 470, 700, a_title, (40, 120, 220), ka, lambda: a_body(290, 780 + (1 - min(1, ka)) * 400))
    card(P, 790, 780, 470, 700, b_title, (220, 60, 60), kb, lambda: b_body(790, 780 + (1 - min(1, kb)) * 400))
    vs = pop(c.lt, 0.6, 0.25)
    if vs > 0:
        P.circle((540, 800), 64 * vs, fill=YEL, ink=INK, w=6)
        P.text(540, 800, "VS", 58 * vs, INK)
    P.reg("kartu_tim_a", (55, 430, 525, 1130))
    P.reg("kartu_tim_b", (555, 430, 1025, 1130))


def screen_mask(P: Pen, x0: float, y0: float, x1: float, y1: float, col) -> None:
    """Occlude everything outside a rectangle (fake clipping for windows / phone screens)."""
    P.rect(-900, -900, 2000, y0, fill=col)
    P.rect(-900, y1, 2000, 2900, fill=col)
    P.rect(-900, y0 - 1, x0, y1 + 1, fill=col)
    P.rect(x1, y0 - 1, 2000, y1 + 1, fill=col)


def phone_frame(P: Pen, c: Ctx, inner: Callable[[float, float, float, float], None], bg=(40, 44, 60), label: str = "",
                pip: Optional[Callable[[float, float, float, float], None]] = None, ended: float = 0.0) -> None:
    """Full-frame video-call phone: paints `inner` into the screen, then bezel + UI."""
    x0, y0, x1, y1 = 250, 330, 830, 1590
    inner(x0, y0, x1, y1)
    if pip:
        pip(x1 - 190, y0 + 40, x1 - 30, y0 + 270)
    if ended > 0:
        P.rect(x0, y0, x1, y1, fill=(30, 30, 36), alpha=min(1.0, ended * 1.5))
        P.text(540, 900, "Panggilan", 52, WHITE, alpha=min(1.0, ended * 2))
        P.text(540, 970, "berakhir", 52, WHITE, alpha=min(1.0, ended * 2))
        P.circle((540, 1120), 56, fill=(220, 50, 50), alpha=min(1.0, ended * 2))
    screen_mask(P, x0, y0, x1, y1, bg)
    P.rect(x0 - 26, y0 - 70, x1 + 26, y1 + 70, ink=(20, 20, 26), w=52, r=90)
    P.rect(x0 - 50, y0 - 94, x1 + 50, y1 + 94, ink=INK, w=6, r=110)
    P.rect(480, y0 - 52, 600, y0 - 30, fill=(10, 10, 14), r=10)
    if label:
        P.rect(x0 + 24, y0 + 24, x0 + 24 + 30 * len(label) + 40, y0 + 84, fill=(0, 0, 0), r=24, alpha=0.45)
        S.heart(P, x0 + 56, y0 + 54, 16)
        P.text(x0 + 84, y0 + 54, label, 34, WHITE, anchor="lm")
    if ended <= 0:
        P.circle((540, y1 - 90), 50, fill=(225, 50, 50), ink=INK, w=4)
        P.rect(515, y1 - 98, 565, y1 - 82, fill=WHITE, r=8)
    P.reg("hp_video_call", (x0 - 50, y0 - 94, x1 + 50, y1 + 94))


# ============================================================================================== EPISODE 1
ROOM_CAL = dict(x=230, y=640, s=1.0, day=28)


def e1_cal(P: Pen, c: Ctx, month="NOVEMBER", prev=("27", "NOVEMBER"), mood_after="shock"):
    S.kos_room(P, c.t, cal=None, fan_x=-200, laundry=False)
    k = seg(c.lt, 0.05, 0.7)
    S.calendar(P, 700, 620, 2.0, 28, month, circled=k > 0.6)
    if k < 1:   # yesterday's page flies away -> motion in frame 1
        fx, fy = 700 + 520 * ease(k), 620 - 380 * ease(k)
        a = math.radians(-35 * k)
        w, h = 190, 188
        pts = [(fx + (px * math.cos(a) - py * math.sin(a)) * 2, fy + (px * math.sin(a) + py * math.cos(a)) * 2)
               for px, py in ((-w / 2, -h / 2 + 26), (w / 2, -h / 2 + 26), (w / 2, h / 2 + 26), (-w / 2, h / 2 + 26))]
        P.poly(pts, fill=(250, 250, 246), ink=INK, w=8)
        P.text(fx, fy + 70, prev[0], 200, (40, 40, 46))
    mood = "worried" if k < 0.55 else mood_after
    cu(P, c, "bima", 360, 990, 4.0, "stand", mood, 1, look=(0.8, -0.9))
    if k > 0.55:
        P.poly([(560, 760), (580, 810), (560, 830), (540, 810)], fill=(150, 210, 250), ink=INK, w=4)


def e1_01(P, c):
    e1_cal(P, c)


def e1_02(P, c):
    S.kos_room(P, c.t, cal=ROOM_CAL, laundry=True)
    # empty cardboard box: nothing left but dust
    bx, by = 840, 1640
    P.poly([(bx - 170, by - 200), (bx + 170, by - 200), (bx + 150, by), (bx - 150, by)], fill=(196, 150, 96), ink=INK, w=6)
    P.poly([(bx - 170, by - 200), (bx - 250, by - 290), (bx - 90, by - 290), (bx - 20, by - 200)], fill=(214, 170, 112), ink=INK, w=6)
    P.poly([(bx + 170, by - 200), (bx + 250, by - 290), (bx + 90, by - 290), (bx + 20, by - 200)], fill=(214, 170, 112), ink=INK, w=6)
    P.text(bx, by - 100, "STOK", 44, (120, 80, 40))
    P.reg("kardus_kosong", (bx - 250, by - 290, bx + 250, by))
    k = seg(c.lt, 0.0, 0.5)
    pose = pose_mix("reach", "hold_up", ease(k))
    j = char(P, c, "bima", 380, 1700, pose, "shock" if k < 0.9 else "happy", 2.3, 1, look=(0.3, -1))
    mx = (j["l_hand"][0] + j["r_hand"][0]) / 2
    my = j["head"][1] - 250
    S.mi_pack(P, mx, my, 1.0, rot=6 * math.sin(c.t * 3), glow=ease(k))


def e1_03(P, c):
    S.kos_room(P, c.t, cal=ROOM_CAL)
    S.mi_pack(P, 820, 1600, 0.7, rot=-12)
    j = char(P, c, "bima", 460, 1700, "belly", "worried", 2.5, 1, look=(0, 0.6))
    b = j["r_hand"]
    k = pop(c.lt, 0.25)
    S.sound_lines(P, b[0], b[1], 90, c.t, n=3)
    S.onomatopoeia(P, 760, 1140, "KRUCUK~", 110, k, col=(255, 160, 60), t=c.t, oid="bunyi_perut")


def e1_04(P, c):
    S.kos_room(P, c.t, cal=ROOM_CAL)
    S.mi_pack(P, 560, 1640, 0.75, glow=0.5 + 0.2 * math.sin(c.t * 4))
    char(P, c, "bima", 250, 1720, "stand", "worried", 2.2, 1, look=(0.5, 0.8))
    k = ease_out(seg(c.lt, 0.0, 0.75))
    x = lerp(1300, 860, k)
    pose = walkp(c.t, 3.0) if k < 1 else "stand"
    char(P, c, "dodi", x, 1720, pose, "shock" if k > 0.9 else "neutral", 2.2, -1, look=(-0.5, 0.8))


def e1_05(P, c):
    S.kos_room(P, c.t, cal=ROOM_CAL)
    P.rect(-600, -400, 1700, 2200, fill=(250, 140, 40), alpha=0.28)                  # western dusk wash
    cu(P, c, "bima", 270, 780, 3.3, "arms_cross", "smirk", 1, look=(1, 0))
    cu(P, c, "dodi", 810, 780, 3.3, "arms_cross", "smirk", -1, look=(-1, 0))
    for k in range(5):
        y = 520 + k * 90
        ph = (c.t * 0.9 + k * 0.23) % 1.0
        P.line((-100 + ph * 1400, y), (60 + ph * 1400, y), WHITE, 5, alpha=0.6)
    S.tumbleweed(P, lerp(-140, 1220, c.u), 1640, 1.6, c.t)
    P.reg("angin", (0, 500, 1080, 900))


def e1_06(P, c):
    S.kos_room(P, c.t, cal=ROOM_CAL)
    S.mi_pack(P, 540, 1660, 0.7)
    nod = 10 * max(0, math.sin(c.lt * 7)) if c.lt > 0.6 else 0
    bp = dict(POSES["stand"])
    bp["head"] += nod
    char(P, c, "bima", 260, 1720, bp, "neutral", 2.2, 1, look=(1, 0))
    k = ease_out(seg(c.lt, 0.0, 0.35))
    char(P, c, "dodi", 790, 1720, pose_mix("stand", "fist_up", k), "talk", 2.3, -1, look=(-1, 0))


def e1_07(P, c):
    for i in range(8):
        P.rect(-600, -400 + i * 330, 1700, -70 + i * 330, fill=(int(lerp(250, 200, i / 7)), int(lerp(120, 50, i / 7)), 50))
    S.speed_lines(P, 540, 820, c.t, 300, 34, 0.25)
    rev = c.u > 0.62
    sh = 0.0 if rev else 1.0
    S.hand_rps(P, 300, 860, 1.5, "gunting" if rev else "batu", CAST["bima"].skin, 1, sh, c.t, oid="tangan_suit_bima")
    S.hand_rps(P, 780, 860, 1.5, "batu", CAST["dodi"].skin, -1, sh, c.t + 0.1, oid="tangan_suit_dodi")
    if rev:
        k = pop(c.u * c.dur, 0.62 * c.dur, 0.18)
        for i in range(12):
            a = i * math.pi / 6
            P.line((540 + 80 * math.cos(a) * k, 860 + 80 * math.sin(a) * k), (540 + 230 * math.cos(a) * k, 860 + 230 * math.sin(a) * k), YEL, 14)
        P.text(250, 520, "GUNTING", 72, WHITE, stroke=7)
        P.text(830, 520, "BATU", 72, WHITE, stroke=7)
    else:
        n = min(3, int(c.u / 0.2) + 1)
        P.text(540, 520, ["BATU...", "GUNTING...", "KERTAS!"][n - 1], 90, WHITE, stroke=8)
    P.reg("suit", (100, 480, 980, 1000))


def e1_08(P, c):
    S.kos_room(P, c.t, cal=ROOM_CAL)
    char(P, c, "dodi", 900, 1640, "celebrate" if int(c.t * 4) % 2 else "wave_b", "laugh", 1.9, -1)
    spot(P, 380, 1150, 420, 0.75)
    char(P, c, "bima", 380, 1720, "kneel", "cry", 2.5, 1, look=(0, 1))
    rain_cloud(P, 400, 640, c.t, 1.1)


def e1_09(P, c):
    S.kitchen_corner(P, c.t, stove_on=True, pot=True, steam_k=1.0)
    st = dict(POSES["stir"])
    st["re"] += 14 * math.sin(c.t * 6)
    char(P, c, "bima", 300, 1720, st, "tired", 2.3, 1, look=(1, 0.4))
    # chopsticks in the pot moving with the stir
    a = c.t * 6
    P.line((520 + 30 * math.sin(a), 900), (560 + 20 * math.sin(a), 1050), (200, 150, 90), 10)
    P.line((540 + 30 * math.sin(a), 900), (575 + 20 * math.sin(a), 1050), (200, 150, 90), 10)
    P.reg("sumpit", (480, 890, 620, 1060))


def e1_10(P, c):
    S.floor_tiles(P, 400, 2200, vp=(540, -400))
    P.rect(-600, -400, 1700, 400, fill=S.WALL_KOS)
    P.rect(-600, 360, 1700, 400, fill=S.WOOD_D)
    S.bowl_noodle(P, 360, 1120, 1.4, c.t, 0.0, 1.0)
    ring = 1.0 if c.u > 0.45 else 0.0
    S.phone_big(P, 760, 1200, 1.3, rot=78, screen="call" if ring else "home", t=c.t, ring=ring, text="Dodi")
    if ring:
        S.onomatopoeia(P, 760, 820, "DRRT! DRRT!", 100, pop(c.lt, 0.45 * c.dur), col=(120, 220, 255), t=c.t, oid="getar_hp")
    P.reg("lantai_kos", (0, 400, 1080, 1920))


def e1_11(P, c):
    S.kos_room(P, c.t, cal=ROOM_CAL)
    confetti(P, c.t, min(1.0, c.lt * 3))
    jump = abs(math.sin(c.t * 7)) * 60
    j = char(P, c, "dodi", 680, 1720 - jump, "celebrate", "laugh", 2.3, -1)
    h = j["r_hand"]
    S.phone_big(P, h[0], h[1] - 70, 0.6, rot=-10, screen="notif", t=c.t)
    S.notif_card(P, 540, 470, "GAJI MASUK!", "Rp 4.500.000", 1.0, pop(c.lt, 0.1, 0.3))
    cu(P, c, "bima", 150, 1130, 3.0, "stand", "shock", 1, look=(1, -0.5))


def e1_12(P, c):
    S.kos_room(P, c.t, cal=ROOM_CAL)
    k = seg(c.u, 0.35, 0.8)
    j = char(P, c, "dodi", 600, 1460, "sit_floor" if k > 0 else "phone_look", "happy", 2.3, -1, anchor="hip" if k > 0 else "feet",
             look=(0, 1))
    if k <= 0:
        h = j["r_hand"]
        S.phone_big(P, h[0], h[1] - 40, 0.55, screen="app", text="Ayam Geprek", sub="PESAN")
    else:
        S.plastic_bag(P, 860, 1600, 0.8, c.t)
        S.geprek_box(P, 420, 1640, 1.3, ease(k))
        S.steam(P, 470, 1460, 1.0, c.t, ease(k))
        sparkle(P, 300, 1360, 90, pop(c.u * c.dur, 0.8 * c.dur))


def e1_13(P, c):
    S.kos_room(P, c.t, cal=ROOM_CAL)
    S.geprek_box(P, 560, 1660, 1.2, 1.0)
    chew = math.sin(c.t * 10)
    j = char(P, c, "dodi", 760, 1470, "sit_eat", "happy", 2.4, -1, anchor="hip", look=(-0.2, 0.2))
    h = j["r_hand"]
    P.ellipse((h[0] - 10, h[1] - 30), 30, 46, rot=30, fill=(210, 140, 50), ink=INK, w=5)          # drumstick
    P.line((h[0] + 10, h[1] + 4), (h[0] + 26, h[1] + 30), (250, 246, 236), 12)
    P.reg("paha_ayam", (h[0] - 50, h[1] - 80, h[0] + 40, h[1] + 40))
    cu(P, c, "bima", 170, 900, 3.4, "stand", "sad", 1, look=(1, 0.4))
    P.text(700, 560, "SATU.", 96, WHITE, stroke=8)
    del chew


def e1_14(P, c):
    S.kos_room(P, c.t, cal=ROOM_CAL)
    k = ease(seg(c.u, 0.15, 0.85))
    char(P, c, "dodi", 820, 1470, "push", "happy", 2.2, -1, anchor="hip")
    S.bowl_noodle(P, lerp(640, 380, k), 1560, 1.0, c.t, 0.5 + 0.2 * k, 0.4)
    char(P, c, "bima", 220, 1470, "sit_floor", "worried", 2.2, 1, anchor="hip", look=(1, 0.6))


def e1_15(P, c):
    S.kos_room(P, c.t, cal=None, fan_x=-300, laundry=False)
    darken(P, 0.25)
    cu(P, c, "bima", 540, 600, 3.4, "stand", "tired", 1, look=(0, 1))
    k = ease(seg(c.u, 0.1, 0.9))
    S.bowl_noodle(P, 540, 1150, 2.2, c.t, 0.3 + 0.7 * k, 0.0)
    S.onomatopoeia(P, 700, 1620, "MEKAR...", 80, pop(c.lt, 0.6 * c.dur), col=(250, 230, 160), t=c.t)


def e1_16(P, c):
    def a(x, y):
        S.bowl_noodle(P, x, y + 210, 0.9, c.t, 1.0, 0.0)
        cu(P, c, "bima", x, y - 40, 1.5, "eat", "happy", 1, life=0.5)

    def b(x, y):
        cu(P, c, "bima", x, y - 40, 1.5, "belly", "worried", -1, life=0.5)
        S.onomatopoeia(P, x, y + 230, "KRUCUK", 60, 1.0, col=(255, 160, 60))
    poll_scene(P, c, "TIM MI\nKEMBANG", "TIM NAHAN\nLAPER", a, b)


def e1_17(P, c):
    e1_cal(P, c, month="DESEMBER", prev=("28", "NOVEMBER"))


# ============================================================================================== EPISODE 2
def e2_room_call(P, c, ring: float):
    S.kos_room(P, c.t, cal=None, fan_x=980)
    S.kasur(P, 540, 1600, 900)
    S.pillow(P, 260, 1570)

    def ph(P2, h):
        S.phone_big(P2, h[0] + 6, h[1] - 20, 0.5, rot=-10, screen="call", text="Driver", t=c.t, ring=ring)
    cu(P, c, "bima", 500, 900, 3.4, "phone_ear", "happy", 1, look=(0.6, -0.2), behind=ph)
    S.onomatopoeia(P, 700, 470, "DI DEPAN!", 90, pop(c.lt, 0.3), col=(120, 230, 140), t=c.t)


def e2_01(P, c):
    e2_room_call(P, c, 1.0 if c.lt < 0.35 else 0.0)


def e2_02(P, c):
    S.gang(P, c.t)
    k = ease_out(seg(c.u, 0.0, 0.55))
    x = lerp(-120, 460, k)
    pose = walkp(c.t, 4.0, run=True) if k < 1 else "shock"
    char(P, c, "bima", x, 1740, pose, "happy" if k < 1 else "shock", 2.2, 1, look=(1, 0))


def e2_03(P, c):
    S.gang(P, c.t, cat_k=1.0)
    look = math.sin(c.t * 2.5)
    char(P, c, "bima", 470, 1720, "shrug", "worried", 1.6, 1 if look > 0 else -1, look=(1 if look > 0 else -1, 0))
    S.tumbleweed(P, lerp(1180, -120, c.u), 1760, 1.2, c.t)


def e2_04(P, c):
    S.gang(P, c.t)
    tap = 6 * max(0, math.sin(c.t * 9))
    p = dict(POSES["phone_ear"])
    p["rh"] += tap
    char(P, c, "bima", 420, 1740, p, "worried", 2.5, 1, look=(0.6, -0.3),
         behind=lambda P2, h: S.phone_big(P2, h[0] + 6, h[1] - 24, 0.55, rot=-10, screen="call", text="Driver"))
    S.phone_big(P, 840, 600, 1.1, rot=6, screen="call", text="Driver Ojol", sub="memanggil...", t=c.t)


def e2_05(P, c):
    S.gang(P, c.t)
    k = ease_out(seg(c.lt, 0.0, 0.4))
    j = char(P, c, "bima", 250, 1740, pose_mix("phone_ear", "point", k), "talk", 2.5, 1, look=(1, -0.3))
    S.phone_big(P, j["l_hand"][0] + 6, j["l_hand"][1] - 24, 0.55, rot=-10, screen="call", text="Driver")
    for (x0, y0, x1, y1) in ((360, 1180, 720, 1420), (600, 820, 1060, 1420)):
        a = 0.5 + 0.5 * math.sin(c.t * 8)
        P.rect(x0, y0, x1, y1, ink=YEL, w=10, r=30, alpha=a * k)


def e2_driver(P, c, scroll: float, mood: str, pose: str, s: float = 1.7, x: float = 640, behind=None):
    S.gang(P, c.t, scroll=scroll, cat_k=0.0)
    m = S.motor_ojol(P, x, 1800, s * 0.8, facing=-1, t=c.t)
    j = char(P, c, "ojol", m["seat"][0], m["seat"][1] + 8 * s, pose, mood, s, -1, anchor="hip", look=(-0.6, 0), behind=behind)
    S.ojol_gear(P, j, s, -1)
    return j


def e2_06(P, c):
    e2_driver(P, c, 820, "neutral", "phone_ear", 2.2, 700,
              behind=lambda P2, h: S.phone_big(P2, h[0] - 6, h[1] - 24, 0.6, rot=10, screen="call", text="Customer"))
    dots = "." * (1 + int(c.lt * 3) % 3)
    bubble(P, 330, 560, 300, 160, (430, 700), dots, 90, pop(c.lt, 0.1))


def e2_07(P, c):
    j = e2_driver(P, c, 820 + 500 * ease(c.u), "talk", "point", 2.0, 720)
    del j
    for i in range(4):
        gx = (i * 600 - (820 + 500 * ease(c.u)) % 600 - 60)
        P.rect(gx - 210, 1160, gx + 210, 1420, ink=YEL, w=9, r=24, alpha=0.6 + 0.4 * math.sin(c.t * 7 + i))


def e2_08(P, c):
    S.gang(P, c.t, scroll=60)
    left = c.u < 0.5
    cu(P, c, "bima", 540, 900, 3.6, "stand", "worried", -1 if left else 1, look=(-1 if left else 1, 0))
    P.text(200 if left else 880, 560, "?", 160, WHITE, stroke=10)


def e2_09(P, c):
    sc = 1500 * ease(c.u)
    S.gang(P, c.t, scroll=sc)
    for i in range(-1, 4):
        gx = i * 600 + (-sc % 600) - 60
        P.rect(gx - 210, 1160, gx + 210, 1420, ink=(120, 255, 160), w=9, r=24, alpha=0.7)
    char(P, c, "bima", 540, 1760, "shock", "shock", 1.5, 1 if math.sin(c.t * 3) > 0 else -1)


def e2_10(P, c):
    S.gang(P, c.t, scroll=290, cat_k=0.0)
    k = seg(c.u, 0.45, 0.72)
    hit = c.u > 0.72
    j = char(P, c, "bima", 540, 1740, "stand" if not hit else "shock", "worried" if not hit else "shock", 2.2, 1, look=(0, -1))
    hx, hy = j["head"]
    my = lerp(620, hy - 150, ease(k) ** 2) if not hit else hy - 150 - 60 * math.sin(min(1, (c.u - 0.72) * 6) * math.pi)
    mx = hx + (40 if hit else 0) + (c.u - 0.72) * 400 * hit
    P.ellipse((mx, my), 34, 46, rot=20, fill=(240, 190, 50), ink=INK, w=5)
    P.ellipse((mx - 8, my - 18), 16, 18, rot=20, fill=(140, 190, 60))
    P.reg("buah_mangga", (mx - 40, my - 50, mx + 40, my + 50))
    if hit:
        S.onomatopoeia(P, hx + 220, hy - 200, "BUK!", 120, pop(c.u * c.dur, 0.72 * c.dur), t=c.t)
        for i in range(3):
            a = c.t * 5 + i * 2.1
            P.text(hx + 90 * math.cos(a), hy - 110 + 24 * math.sin(a), "*", 70, YEL, stroke=4)


def e2_11(P, c):
    S.gang(P, c.t, scroll=60, cat_k=1.0)
    char(P, c, "sari", 870, 1560, "arms_cross", "think", 1.5, -1, look=(-1, 0))
    k = 0.5 + 0.5 * math.sin(c.t * 8)
    char(P, c, "bima", 420, 1760, pose_mix("wave_a", "wave_b", k), "happy" if c.u < 0.5 else "worried", 2.3, 1, look=(0.3, -0.2))
    for i in range(2):
        P.arc((420, 1000), 260 + i * 40, 200, 250, WHITE, 6, alpha=0.6)
        P.arc((420, 1000), 260 + i * 40, 290, 340, WHITE, 6, alpha=0.6)


def e2_12(P, c):
    S.gang(P, c.t, scroll=60)
    char(P, c, "bima", 420, 1620, "sit_floor", "tired", 2.2, 1, anchor="hip", look=(0.4, 0.4))
    P.circle((720, 640), 180, fill=WHITE, ink=INK, w=10)
    a = c.lt * 14
    P.line((720, 640), (720 + 140 * math.sin(a), 640 - 140 * math.cos(a)), INK, 10)
    P.line((720, 640), (720 + 90 * math.sin(a / 12), 640 - 90 * math.cos(a / 12)), INK, 14)
    for i in range(12):
        aa = math.radians(i * 30)
        P.line((720 + 150 * math.sin(aa), 640 - 150 * math.cos(aa)), (720 + 168 * math.sin(aa), 640 - 168 * math.cos(aa)), INK, 6)
    P.reg("jam", (540, 460, 900, 820))
    P.text(720, 900, "+10 MENIT", 80, YEL, stroke=7)


def e2_13(P, c):
    S.gang(P, c.t, scroll=60)
    char(P, c, "bima", 420, 1620, "sit_floor", "sad", 2.2, 1, anchor="hip", look=(0.6, -0.8))
    k = pop(c.lt, 0.1, 0.3)
    S.thought_bubble(P, 720, 620, 520, 380, (520, 900), k)
    if k > 0:
        S.nasi_bungkus(P, 720, 640, 1.3 * min(1, k))
        P.rect(560, 520, 880, 740, fill=(170, 220, 255), alpha=0.35)
        for i in range(7):
            sx, sy = 600 + (i * 53) % 260, 520 + ((c.t * 60 + i * 47) % 220)
            P.text(sx, sy, "*", 54, WHITE, stroke=3)
        P.text(720, 820, "DINGIN...", 50, (60, 140, 220))


def e2_14(P, c):
    S.gang(P, c.t, scroll=60)
    k = ease_out(seg(c.u, 0.1, 0.45))
    hit = c.u > 0.45
    jump = 40 * math.sin(min(1, (c.u - 0.45) * 5) * math.pi) if hit else 0
    j = cu(P, c, "bima", 470, 880 - jump, 3.4, "stand" if not hit else "shock", "neutral" if not hit else "shock", 1, look=(1, 0))
    sx, sy = j["neck"][0] + 120, j["neck"][1] + 40
    hx = lerp(1250, sx + 30, k)
    P.stroke([(1400, sy - 40), (hx, sy)], INK, 92)
    P.stroke([(1400, sy - 40), (hx, sy)], S.OJOL_GREEN, 80)
    P.circle((hx - 20, sy + 10), 42, fill=CAST["ojol"].skin, ink=INK, w=6)
    P.reg("tangan_driver", (hx - 70, sy - 80, 1080, sy + 60))
    if hit:
        S.onomatopoeia(P, 820, 560, "PUK!", 110, pop(c.u * c.dur, 0.45 * c.dur), t=c.t)


def e2_15(P, c):
    S.gang(P, c.t, scroll=60)
    m = S.motor_ojol(P, 820, 1800, 1.2, facing=-1, t=c.t)
    del m
    j = char(P, c, "ojol", 660, 1760, "hold_box", "tired", 2.3, -1, look=(-1, 0))
    S.ojol_gear(P, j, 2.3, -1)
    S.plastic_bag(P, (j["l_hand"][0] + j["r_hand"][0]) / 2 - 30, j["r_hand"][1] + 40, 0.9, c.t)
    char(P, c, "bima", 230, 1760, "stand", "embarrassed", 2.3, 1, look=(1, -0.3))


def e2_16(P, c):
    def a(x, y):
        S.phone_big(P, x, y + 30, 1.25, screen="map", t=c.t)

    def b(x, y):
        S.mango_tree(P, x + 90, y + 300, 0.5, c.t)
        cu(P, c, "bima", x - 60, y - 20, 1.4, "point", "talk", 1, life=0.6)
    poll_scene(P, c, "TIM SHARE\nLOKASI", "TIM JELASIN\nPATOKAN", a, b, bg=((120, 220, 160), (40, 150, 110)))


def e2_17(P, c):
    e2_room_call(P, c, 1.0)


# ============================================================================================== EPISODE 3
def bed_top(P: Pen, c: Ctx) -> None:
    """Top-down view onto the kasur (we look down at Bima lying): sprei pattern + pillow."""
    P.rect(-600, -400, 1700, 2300, fill=(214, 206, 196))
    P.rect(40, -200, 1040, 2300, fill=(96, 140, 210), ink=INK, w=8, r=40)
    for i in range(12):
        for j in range(20):
            P.circle((90 + i * 90 + (j % 2) * 45, -150 + j * 120), 14, fill=(140, 180, 240))
    P.reg("kasur", (40, -200, 1040, 1920))


def pillow_top(P: Pen, x: float, y: float, w: float, h: float) -> None:
    """Pillow seen from above: soft rounded rectangle with a seam + pattern."""
    P.rect(x - w / 2 + 10, y - h / 2 + 14, x + w / 2 + 10, y + h / 2 + 14, fill=(0, 0, 0), r=h * 0.35, alpha=0.18)
    P.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, fill=(250, 244, 230), ink=INK, w=6, r=h * 0.35)
    P.rect(x - w / 2 + 26, y - h / 2 + 24, x + w / 2 - 26, y + h / 2 - 24, ink=(220, 210, 190), w=4, r=h * 0.28)
    for i in range(7):
        P.circle((x - w / 2 + 60 + i * (w - 120) / 6, y - h / 2 + 50), 9, fill=(240, 170, 170))
    P.reg("bantal", (x - w / 2, y - h / 2, x + w / 2, y + h / 2))


def blanket(P: Pen, y0: float, t: float) -> None:
    """Selimut over the legs (top-down): makes 'lying in bed' unmistakable."""
    wob = 6 * math.sin(t * 1.4)
    pts = [(60, y0 + 30), (300, y0 + wob), (540, y0 + 24), (780, y0 - wob), (1020, y0 + 30), (1020, 2300), (60, 2300)]
    P.poly(pts, fill=(240, 150, 60), ink=INK, w=7)
    for i in range(6):
        yy = y0 + 90 + i * 110
        P.stroke([(80, yy), (540, yy + 20), (1000, yy)], (220, 120, 40), 6)
    P.stroke([(60, y0 + 50), (540, y0 + 74), (1020, y0 + 50)], (250, 200, 120), 10)
    P.reg("selimut", (60, y0, 1020, 1920))


def lying(P: Pen, c: Ctx, hx: float, hy: float, s: float, pose, mood: str, look=(0, 0.8), cover: bool = True, **kw) -> dict:
    pillow_top(P, hx, hy - 30 * s, 260 * s, 110 * s)
    j = cu(P, c, "bima", hx, hy, s, pose, mood, 1, look=look, **kw)
    if cover:
        blanket(P, j["hip"][1] + 20 * s, c.t)
    return j


def e3_lying(P, c, phone_screen="call", ring=0.0, mood="shock", s=3.0, chips=True, pose="phone_look"):
    bed_top(P, c)
    j = lying(P, c, 540, 720, s, pose, mood)
    if chips:
        S.keripik(P, 330, j["hip"][1] + 10, 0.45 * s, rot=20)
    if phone_screen:
        h = j["r_hand"]
        S.phone_big(P, h[0] - 10, h[1] - 120, 0.9, rot=0, screen=phone_screen, text="Ibu", sub="video call...", t=c.t, ring=ring)
    return j


def e3_01(P, c):
    e3_lying(P, c, "call", 1.0, "shock")


def e3_02(P, c):
    bed_top(P, c)
    k = c.u > 0.45
    lying(P, c, 540, 860, 4.6, "stand", "tired" if k else "happy", look=(0, 0), cover=False)
    if k:
        sparkle(P, 300, 640, 120, pop(c.u * c.dur, 0.45 * c.dur))
        sparkle(P, 790, 1080, 90, pop(c.u * c.dur, 0.5 * c.dur))
        for i in range(3):   # dark circles under the eyes
            P.arc((470 + i * 3, 900), 50, 20, 160, (120, 90, 130), 5, alpha=0.5)
            P.arc((640 + i * 3, 900), 50, 20, 160, (120, 90, 130), 5, alpha=0.5)
    P.reg("muka_capek", (300, 560, 780, 1150))


def ibu_home(P, c, x0, y0, x1, y1, mood="talk", pose="stand", wave=False):
    P.rect(x0, y0, x1, y1, fill=(244, 226, 190))
    S.window(P, 690, 640, 220, 260, t=c.t, curtain=(90, 160, 120), oid="jendela_rumah_ibu")
    S.rantang(P, 360, 900, 0.8)
    P.reg("dapur_ibu", (x0, y0, x1, y1))
    if wave:
        p = pose_mix("wave_a", "wave_b", 0.5 + 0.5 * math.sin(c.t * 7))
    else:
        p = pose
    cu(P, c, "ibu", 540, 980, 3.6, p, mood, -1, look=(-0.2, 0.3))


def bima_selfie(P, c, x0, y0, x1, y1, mood="tired", s=3.4, hy=None):
    P.rect(x0, y0, x1, y1, fill=(238, 236, 230))
    cx = (x0 + x1) / 2
    P.circle((cx + 120 * s / 3.4, y0 + 60 * s / 3.4), 40 * s / 3.4, fill=(255, 250, 220))          # ceiling lamp
    P.glow((cx + 120 * s / 3.4, y0 + 60 * s / 3.4), 160 * s / 3.4, (255, 240, 200), 0.3)
    cu(P, c, "bima", cx, hy or (y0 + (y1 - y0) * 0.5), s, "stand", mood, 1, look=(0, 0))


def e3_03(P, c):
    phone_frame(P, c, lambda *r: ibu_home(P, c, *r), label="Ibu",
                pip=lambda *r: bima_selfie(P, c, *r, s=0.9, hy=r[1] + 110))


def e3_04(P, c):
    def inner(x0, y0, x1, y1):
        bima_selfie(P, c, x0, y0, x1, y1, "tired", 3.6, 980)
        P.poly([(640, 760), (656, 800), (640, 816), (624, 800)], fill=(150, 210, 250), ink=INK, w=4)
    phone_frame(P, c, inner, label="Ibu", pip=lambda *r: _pip_ibu(P, c, *r))


def _pip_ibu(P, c, x0, y0, x1, y1):
    P.rect(x0, y0, x1, y1, fill=(244, 226, 190), ink=INK, w=4, r=14)
    cu(P, c, "ibu", (x0 + x1) / 2, y0 + 100, 0.95, "stand", "neutral", -1, life=0.3)
    P.rect(x0, y0, x1, y1, ink=WHITE, w=6, r=14)


def e3_05(P, c):
    k = ease_out(seg(c.u, 0.0, 0.5))
    j = e3_lying(P, c, "video", 0.0, "shock", s=lerp(3.4, 2.0, k))
    del j
    S.onomatopoeia(P, 540, 420, "SKRRTT!", 110, pop(c.lt, 0.05), col=(255, 90, 90), t=c.t)


def e3_06(P, c):
    bed_top(P, c)
    j = lying(P, c, 540, 600, 2.0, "phone_look", "happy")
    S.phone_big(P, j["r_hand"][0] - 6, j["r_hand"][1] - 80, 0.6, screen="video")
    S.keripik(P, 610, 1000, 0.7, rot=-20)


def e3_07(P, c):
    S.kos_room(P, c.t, cal=None, fan=False, laundry=True)
    S.kipas(P, 520, 1800, 2.1, c.t)
    for i in range(6):
        ph = (c.t * 1.2 + i * 0.17) % 1.0
        y = 700 + i * 70
        P.stroke([(760 + ph * 500, y), (860 + ph * 500, y - 10), (960 + ph * 500, y)], WHITE, 7, alpha=1 - ph)
    S.onomatopoeia(P, 850, 520, "WUSSH", 90, pop(c.lt, 0.1), col=(200, 240, 255), t=c.t)


def e3_08(P, c):
    bed_top(P, c)
    j = lying(P, c, 540, 470, 2.4, "eat", "happy")
    S.keripik(P, 560, 1220, 1.6, rot=-8)
    h = j["r_hand"]
    P.ellipse((h[0] + 10, h[1] - 30), 30, 18, rot=20, fill=(246, 196, 90), ink=INK, w=4)
    for i in range(8):                     # crumbs flying
        ph = (c.t * 2 + i * 0.13) % 1.0
        P.circle((h[0] + 40 + 160 * ph * math.cos(i), h[1] + 60 * ph * math.sin(i) + 200 * ph * ph), 7, fill=(246, 196, 90))
    P.reg("remah_keripik", (h[0] - 60, h[1] - 80, h[0] + 220, h[1] + 240))
    S.onomatopoeia(P, 820, 760, "KRAUK!", 100, pop(c.lt, 0.3 * c.dur), col=(255, 200, 80), t=c.t)


def e3_09(P, c):
    phone_frame(P, c, lambda *r: ibu_home(P, c, *r, mood="smirk"), label="Ibu",
                pip=lambda *r: bima_selfie(P, c, *r, mood="tired", s=0.9, hy=r[1] + 110))


def e3_10(P, c):
    ended = seg(c.u, 0.82, 1.0)
    phone_frame(P, c, lambda *r: ibu_home(P, c, *r, mood="talk", wave=True), label="Ibu", ended=ended,
                pip=lambda *r: bima_selfie(P, c, *r, mood="happy", s=0.9, hy=r[1] + 110))


def e3_11(P, c):
    bed_top(P, c)
    j = lying(P, c, 540, 650, 2.4, "worried", "happy", look=(0, 0))
    S.phone_big(P, 850, 1000, 0.8, rot=30, screen="home")
    S.keripik(P, 600, j["hip"][1] + 40, 1.0, rot=-20)
    k = c.lt % 1.2 / 1.2
    P.text(800, 520 - 60 * k, "Fiuh~", 70, WHITE, stroke=6, alpha=1 - k)


def window_scene(P, c, who_inside: Optional[Callable[[], None]] = None, bars: bool = True):
    x0, y0, x1, y1 = 180, 360, 900, 1240
    P.rect(x0, y0, x1, y1, fill=(160, 205, 235))
    for i in range(3):     # neighbour roofs outside
        P.poly([(x0 + i * 260, y1 - 100), (x0 + 130 + i * 260, y1 - 220), (x0 + 260 + i * 260, y1 - 100)], fill=(190, 96, 60))
    P.rect(x0, y1 - 100, x1, y1, fill=(230, 220, 200))
    if who_inside:
        who_inside()
    screen_mask(P, x0, y0, x1, y1, S.WALL_KOS)
    P.rect(x0 - 30, y0 - 30, x1 + 30, y1 + 30, ink=S.WOOD, w=40)
    P.rect(x0 - 50, y0 - 50, x1 + 50, y1 + 50, ink=INK, w=6)
    if bars:
        P.line(((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1), S.WOOD, 22)
        P.line((x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2), S.WOOD, 18)
    P.poly([(x0 + 30, y0 + 30), (x0 + 120, y0 + 30), (x0 + 30, y0 + 200)], fill=WHITE, alpha=0.3)
    P.rect(-600, y1 + 50, 1700, 2300, fill=S.WALL_KOS_D)
    P.reg("jendela_kos", (x0 - 50, y0 - 50, x1 + 50, y1 + 50))


def e3_12(P, c):
    n = min(3, int(c.lt / 0.42) + 1) if c.lt > 0.15 else 0

    def fist():
        kx = 720 + (14 if (c.lt % 0.42) < 0.1 else 0)
        P.stroke([(kx + 40, 1300), (kx + 10, 700)], (70, 56, 50), 90, alpha=0.75)
        P.circle((kx, 640), 95, fill=(70, 56, 50), alpha=0.8)
        for i in range(4):
            P.circle((kx - 64 + i * 42, 570), 30, fill=(56, 44, 40), alpha=0.85)
        P.reg("kepalan_tangan", (kx - 110, 530, kx + 110, 1240))
    window_scene(P, c, fist)
    for i in range(n):
        S.onomatopoeia(P, 330 + i * 220, 540 + (i % 2) * 120, "TOK!", 120, 1.0, t=c.t + i, oid="ketukan")


def e3_13(P, c):
    bed_top(P, c)
    look = (ease(seg(c.u, 0.2, 0.7)), -0.2)
    j = lying(P, c, 540, 470, 2.4, "eat", "worried", look=look, life=0.0)
    h = j["r_hand"]
    P.ellipse((h[0] + 10, h[1] - 30), 30, 18, rot=20, fill=(246, 196, 90), ink=INK, w=4)
    S.keripik(P, 560, 1220, 1.6, rot=-8)
    P.text(900, 520, "!?", 140, (255, 90, 90), stroke=8)


def e3_14(P, c):
    S.kos_room(P, c.t, cal=None, fan_x=-300)
    S.kasur(P, 540, 1600, 900)
    k = ease(seg(c.u, 0.1, 0.9))
    j = char(P, c, "bima", 380, 1440, "sit_floor", "worried", 2.4, 1 if k > 0.5 else -1, anchor="hip",
             look=(lerp(-1, 1, k), 0), life=0.0)
    del j
    P.rect(-600, -400, 1700, 2300, fill=(10, 10, 30), alpha=0.25)
    P.text(840, 700, "deg...", 70, WHITE, stroke=5, alpha=0.5 + 0.5 * math.sin(c.t * 8))


def e3_15(P, c):
    def ibu():
        j = cu(P, c, "ibu", 720, 590, 2.5, "hold_box", "smirk", -1, look=(-0.5, 0.4))
        mx = (j["l_hand"][0] + j["r_hand"][0]) / 2
        S.rantang(P, mx - 20, max(j["l_hand"][1], j["r_hand"][1]) + 60, 1.0)
    window_scene(P, c, ibu)
    S.speed_lines(P, 540, 820, c.t, 560, 26, 0.25 * pop(c.lt, 0.05))


def e3_16(P, c):
    k = ease(seg(c.u, 0.35, 0.75))

    def ibu():
        cu(P, c, "ibu", 720, 590, 2.5, "arms_cross", "smirk", -1, look=(lerp(-1, -0.6, k), lerp(0, 0.9, k)))
    window_scene(P, c, ibu)
    j = char(P, c, "bima", 220, 1880, "hide", "embarrassed", 2.8, 1, look=(1, -0.5))
    S.keripik(P, j["l_hand"][0] - 40, j["l_hand"][1], 0.9, rot=30)
    a = 0.5 + 0.5 * math.sin(c.t * 9)
    P.circle((j["l_hand"][0] - 40, j["l_hand"][1]), 150, ink=YEL, w=10, alpha=a * k)


def e3_17(P, c):
    def ibu():
        cu(P, c, "ibu", 540, 820, 4.0, "arms_cross", "smirk", -1, look=(-0.4, 0.2))
    window_scene(P, c, ibu, bars=False)


def e3_18(P, c):
    def a(x, y):
        cu(P, c, "bima", x, y - 20, 1.4, "kneel", "cry", 1, life=0.5)
        S.keripik(P, x + 120, y + 240, 0.5)

    def b(x, y):
        cu(P, c, "bima", x, y - 20, 1.4, "shrug", "smirk", -1, life=0.5)
        P.text(x, y + 250, "\"lagi meeting\"", 40, INK)
    poll_scene(P, c, "TIM\nNGAKU", "TIM\nNGELES", a, b, bg=((250, 170, 200), (200, 90, 150)))


def e3_19(P, c):
    e3_lying(P, c, "call", 1.0, "shock")


# ============================================================================================== EPISODES
def _S(text, fn, cam="stage", focus=(540, 900), talker="", sfx=None, whip=False):
    return dict(text=text, fn=fn, cam=cam, focus=focus, talker=talker, sfx=sfx, whip=whip)


SERIES = "BIMA ANAK KOS"
EPISODES: Dict[str, dict] = {
    "BK-E1": dict(
        title="Mi Terakhir di Tanggal Tua",
        ep_no=1,
        hook="TANGGAL 28, MI TINGGAL SATU",
        poll=("TIM MI KEMBANG", "TIM NAHAN LAPER"),
        shots=[
            _S("Tanggal dua puluh delapan...", e1_01, "crash", (560, 860)),
            _S("dan di kosan, cuma sisa satu bungkus mi.", e1_02, "push", (420, 900)),
            _S("Masalahnya, yang laper ada dua.", e1_03, "dutch", (520, 1100), sfx=("growl", 0.35)),
            _S("Gue... sama Dodi.", e1_04, "track", (600, 1200)),
            _S("Kita saling liat. Hening.", e1_05, "push", (540, 780), sfx=("cricket", 0.55)),
            _S("\"Suit aja,\" kata Dodi.", e1_06, "push", (760, 1000), talker="dodi"),
            _S("Oke. Batu, gunting, kertas!", e1_07, "shake", (540, 820), sfx=("impact", 0.3)),
            _S("Gue kalah.", e1_08, "pull", (380, 1100), sfx=("sad_trombone", 0.7)),
            _S("Ya udah, ikhlas. Gue masakin buat dia.", e1_09, "push", (420, 1000)),
            _S("Pas mi-nya mateng... HP Dodi bunyi.", e1_10, "push", (700, 1100), sfx=("vibrate", 0.35)),
            _S("\"Bro, gue gajian!\"", e1_11, "crash", (620, 900), talker="dodi", sfx=("cash", 0.35)),
            _S("Dia langsung pesen ayam geprek.", e1_12, "push", (560, 1300), whip=True),
            _S("Satu. Buat dia sendiri.", e1_13, "track", (600, 1200)),
            _S("Mi-nya? Dikasih ke gue...", e1_14, "pull", (500, 1300)),
            _S("udah kembang.", e1_15, "macro", (540, 1080), sfx=("boing", 0.4)),
            _S("Kalian tim mi kembang, atau tim nahan laper?", e1_16, "stage", (540, 800)),
            _S("Soalnya bulan depan... tanggal dua puluh delapan lagi,", e1_17, "crash", (560, 860)),
        ],
    ),
    "BK-E2": dict(
        title="Ojol Bilang Udah di Depan",
        ep_no=2,
        hook="\"MAS, SAYA UDAH DI DEPAN\"",
        poll=("TIM SHARE LOKASI", "TIM JELASIN PATOKAN"),
        shots=[
            _S("\"Mas, saya udah di depan.\"", e2_01, "crash", (470, 900), sfx=None),
            _S("Gue keluar... kosong.", e2_02, "track", (460, 1300)),
            _S("Nggak ada siapa-siapa.", e2_03, "pull", (480, 1300), sfx=("wind", 0.4)),
            _S("Gue telepon balik.", e2_04, "push", (420, 1100)),
            _S("\"Pak, rumahnya pager ijo, ada pohon mangga.\"", e2_05, "pull", (500, 1100), talker="bima"),
            _S("Dia diem bentar.", e2_06, "push", (600, 900), sfx=("cricket", 0.5)),
            _S("\"Mas... di sini pager ijo semua.\"", e2_07, "track", (640, 1100), talker="ojol"),
            _S("Gue liat kiri, kanan.", e2_08, "stage", (540, 900)),
            _S("Bener. Satu gang pager ijo.", e2_09, "pull", (540, 1300), whip=True),
            _S("Pohon mangga semua.", e2_10, "tilt", (540, 1000), sfx=("bonk", 0.35)),
            _S("Gue lambai-lambai di tengah jalan, kayak orang ilang.", e2_11, "stage", (540, 1200)),
            _S("Sepuluh menit.", e2_12, "push", (700, 700), sfx=("tick_tock", 0.4)),
            _S("Nasi padang gue makin dingin.", e2_13, "push", (640, 800)),
            _S("Terus ada yang nepuk pundak.", e2_14, "shake", (560, 900), sfx=("tap", 0.35)),
            _S("\"Mas... saya dari tadi di belakang Mas.\"", e2_15, "pull", (520, 1200), talker="ojol"),
            _S("Kalian tim share lokasi, atau tim jelasin patokan?", e2_16, "stage", (540, 800)),
            _S("Soalnya besoknya, HP gue bunyi lagi,", e2_17, "crash", (470, 900)),
        ],
    ),
    "BK-E3": dict(
        title="Bilang Sibuk ke Ibu",
        ep_no=3,
        hook="BILANG SIBUK KE IBU...",
        poll=("TIM NGAKU", "TIM NGELES"),
        shots=[
            _S("Ibu video call.", e3_01, "crash", (540, 760)),
            _S("Gue langsung pasang muka capek.", e3_02, "push", (540, 860), sfx=("sparkle", 0.3)),
            _S("\"Kapan pulang, Nak?\"", e3_03, "stage", (540, 960), talker="ibu"),
            _S("\"Aduh, Bu... kerjaan numpuk banget.\"", e3_04, "push", (540, 980), talker="bima"),
            _S("Padahal?", e3_05, "pull", (540, 800), sfx=("scratch", 0.4)),
            _S("Gue rebahan.", e3_06, "stage", (540, 900)),
            _S("Kipas nyala.", e3_07, "push", (520, 1000)),
            _S("Keripik di perut.", e3_08, "push", (560, 1000), sfx=("crunch", 0.35)),
            _S("\"Oh, sibuk ya...\" kata Ibu.", e3_09, "push", (540, 980), talker="ibu"),
            _S("\"Ya udah, Ibu tutup ya.\"", e3_10, "stage", (540, 960), talker="ibu"),
            _S("Gue lega. Aman.", e3_11, "pull", (540, 800)),
            _S("Terus... tok, tok, tok.", e3_12, "push", (540, 800), sfx=("knock", 0.5)),
            _S("Ada yang ketok jendela.", e3_13, "push", (600, 500)),
            _S("Gue nengok.", e3_14, "dutch", (420, 1000), sfx=("heartbeat", 0.4)),
            _S("Ibu. Bawa rendang.", e3_15, "crash", (540, 820), sfx=("impact", 0.3)),
            _S("Ngeliatin gue... sama keripiknya.", e3_16, "track", (500, 1100)),
            _S("\"Katanya sibuk?\"", e3_17, "push", (540, 860), talker="ibu"),
            _S("Kalian tim ngaku, atau tim ngeles?", e3_18, "stage", (540, 800)),
            _S("Soalnya minggu depan, Ibu video call lagi,", e3_19, "crash", (540, 760)),
        ],
    ),
}
ORDER = ["BK-E1", "BK-E2", "BK-E3"]

VO_TEXT = {ep: " ".join(sh["text"] for sh in spec["shots"]) for ep, spec in EPISODES.items()}
