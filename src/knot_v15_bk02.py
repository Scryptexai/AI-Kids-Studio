"""
BK-02 "Bintang Satu" — Bima Anak Kos episode 2 (`src/knot_v15_bk02.py`).

Bima ngojek after class to keep his 5.0 rating. A rude passenger (Pak Hendra) makes him ride through a storm, then
gives him ONE star. Hendra's thick wallet is left on the seat; Dodi says "ambil aja". Bima returns it, waits an hour
soaked in the lobby. The wallet holds the only photo of Hendra's kid. Apology, the star becomes five, and every
Monday Hendra books Bima again — with two coffees. Moral: "Rating bisa naik turun. Tapi jujur nggak pernah bikin rugi."

Voices: Bima narrator + dialogue voice-02 | Pak Hendra voice-06 | Dodi voice-03.
Registered into `src.knot_v15_story.EPISODES` (imported at the bottom of that module).
"""
from __future__ import annotations

import math

from src.knot_v14_story import bubble, darken, pop, sparkle, spot, walkp
from src.knot_v15_story import EPISODES, PHASE, WHITE, _L, char, room
from src.lidi import sets as S
from src.lidi import sets_bk02 as B
from src.lidi import sets_v15 as V
from src.lidi.core import INK, ease, ease_out, lerp, seg
from src.lidi.figure import pose_mix
from src.lidi.toon import CAST, Look, with_

# ---------------------------------------------------------------------------------------------- cast for this episode
CAST["bima_ojol"] = with_(CAST["bima"], shirt=B.OJOL, shirt_print="logo")
CAST["hendra"] = Look(skin=(204, 152, 112), hair=(52, 48, 50), hair_style="neat", shirt=(218, 232, 248), pants=(46, 50, 64),
                      shoes=(100, 62, 36), body_w=1.1)
CAST["satpam"] = with_(CAST["pak_kos"], shirt=(44, 58, 104), pants=(30, 36, 62), mustache=True)
PHASE.update({"bima_ojol": 0.0, "hendra": 2.7, "satpam": 4.9})
HELM_GREY = (120, 126, 140)
from src.lidi.toon import POSES  # noqa: E402
PUSH_STAND = {**POSES["stand"], **{k: POSES["push"][k] for k in ("ls", "le", "rs", "re")}}
YB = 1760                     # road line for the riding shots


def hendra(P, c, x, y, pose, mood, s, f=1, anchor="feet", look=(0, 0), helm=False, **kw):
    j = char(P, c, "hendra", x, y, pose, mood, s, f, anchor, look, **kw)
    B.tie(P, j, s)
    if helm:
        B.helmet(P, j, s, f, col=HELM_GREY, oid="helm_penumpang")
    return j


def hendra_cu(P, c, hx, hy, s, pose, mood, f=1, look=(0, 0), **kw):
    from src.lidi.toon import head_hip
    x, y = head_hip(hx, hy, s)
    return hendra(P, c, x, y, pose, mood, s, f, "hip", look, **kw)


def bima(P, c, x, y, pose, mood, s, f=1, anchor="feet", look=(0, 0), helm=True, fog=0.0, wet=0.0, **kw):
    j = char(P, c, "bima_ojol", x, y, pose, mood, s, f, anchor, look, **kw)
    if helm:
        B.helmet(P, j, s, f, visor_fog=fog)
    if wet > 0:
        B.drips(P, j, s, c.t, wet)
    return j


def bima_cu(P, c, hx, hy, s, pose, mood, f=1, look=(0, 0), **kw):
    from src.lidi.toon import head_hip
    x, y = head_hip(hx, hy, s)
    return bima(P, c, x, y, pose, mood, s, f, "hip", look, **kw)


def ride(P, c, x, s=1.5, moving=1.0, wet=0.0, bm="neutral", hm="angry", passenger=True, f=1, look_b=(1, 0), look_h=(1, 0),
         fog=0.0, bob=True, hpose="sit", bpose="drive"):
    """Scooter + Bima driving (+ Hendra on the back)."""
    by = 4 * math.sin(c.t * 18) * moving if bob else 0
    a = B.matic(P, x, YB + by, s, f, c.t, moving, wet)
    cs = s * 1.18
    jh = None
    if passenger:
        jh = hendra(P, c, a["passenger"][0], a["passenger"][1], hpose, hm, cs, f, "hip", look_h, helm=True, shadow=False)
    jb = bima(P, c, a["driver"][0], a["driver"][1], bpose, bm, cs, f, "hip", look_b, fog=fog, wet=wet, shadow=False)
    return a, jb, jh


# ============================================================================================== ACT 1 — hook + setup
def h01(P, c):        # Bintang satu.
    B.street(P, c.t, "night", rain=1.0)
    darken(P, 0.45)
    k = pop(c.lt, 0.02, 0.3)
    B.phone_app(P, 540, 1020, 1.5 * min(1, k), "rating", c.t, stars=1.0, rot=-3)
    for i in range(14):                                                            # raindrops on the glass
        P.circle((260 + (i * 137) % 560, 400 + (i * 211) % 900), 9 + i % 3 * 4, fill=(220, 236, 255), ink=(150, 170, 200), w=2, alpha=0.6)
    B.rain_fx(P, c.t, 0.8)
    P.reg("tetes_hujan_layar", (240, 380, 840, 1320))


def h02(P, c):        # Padahal gue nganterin dia nembus hujan. Empat puluh menit.
    B.street(P, c.t, "night", rain=1.0)
    a = B.matic(P, 470, YB, 1.5, 1, c.t, 0.0, wet=1.0)
    j = bima(P, c, a["driver"][0], a["driver"][1], "phone_look", "sad", 1.77, 1, "hip", (0.6, 0.6), wet=1.0, shadow=False,
             held=lambda P2, h: B.phone_app(P2, h[0] + 10, h[1] - 40, 0.22, "rating", c.t, stars=1.0))
    B.rain_fx(P, c.t, 1.0)
    S.onomatopoeia(P, 820, 420, "40 MENIT", 76, pop(c.lt, 0.45 * c.dur), col=(250, 214, 60), t=c.t, oid="teks_40_menit")


def s01(P, c):        # Sejak uang bulanan tinggal setengah, gue nyambi ngojek pulang kuliah.
    room(P, c)
    S.wallet(P, 860, 1180, 1.1, empty=True, t=c.t)
    P.text(860, 1060, "-50%", 70, (220, 50, 40), stroke=6)
    P.reg("tanda_minus", (760, 1020, 960, 1100))
    k = ease(seg(c.u, 0.1, 0.6))
    p = pose_mix("hold_box", "flex", k)
    j = bima_cu(P, c, 400, 820, 3.2, p, "happy" if k > 0.5 else "neutral", 1, look=(0.5, 0.2), helm=k > 0.8)
    if k <= 0.8:
        B.helmet(P, {"head": (760, 1500)}, 1.6, -1, oid="helm_ojol")
    P.reg("jaket_ojol", (j["neck"][0] - 160, j["neck"][1] - 40, j["neck"][0] + 160, j["hip"][1]))
    V.time_card(P, "PULANG KULIAH", pop(c.lt, 0.15), y=330)


def s02(P, c):        # Aturannya satu: rating harus bintang lima.
    P.rect(-600, -400, 1700, 2200, fill=(232, 246, 236))
    P.glow((540, 860), 700, (255, 240, 170), 0.4)
    B.phone_app(P, 640, 900, 1.65, "home", c.t, stars=5.0, rot=4)
    bima_cu(P, c, 230, 1180, 2.6, "flex", "happy", 1, look=(1, -0.4), helm=False)
    for i in range(5):
        kk = pop(c.lt, 0.25 + 0.1 * i)
        B.star_burst(P, 180 + i * 180, 260, 50 * kk, rot=c.t * 40)
    P.reg("lima_bintang", (100, 200, 1000, 320))


def s03(P, c):        # Turun dikit, orderan sepi.
    B.street(P, c.t, "day", rain=0.0)
    a = B.matic(P, 420, YB, 1.5, 1, c.t, 0.0)
    bima(P, c, a["driver"][0], a["driver"][1], "phone_look", "tired", 1.77, 1, "hip", (0.6, 0.6), shadow=False,
         held=lambda P2, h: S.phone_big(P2, h[0] + 6, h[1] - 20, 0.42, rot=-6, screen="home", t=c.t))
    S.tumbleweed(P, lerp(1200, -200, c.u), YB - 20, 1.0, c.t)
    bubble(P, 830, 640, 300, 150, (720, 760), "4.2...", 64, pop(c.lt, 0.3 * c.dur))
    P.reg("rating_turun", (680, 560, 980, 720))


def s04(P, c):        # Sore itu, order masuk.
    B.street(P, c.t, "grey", rain=0.0)
    a = B.matic(P, 360, YB, 1.5, 1, c.t, 0.0)
    bima(P, c, a["driver"][0], a["driver"][1], "phone_look", "shock" if c.u > 0.3 else "neutral", 1.77, 1, "hip", (1, 0.4), shadow=False)
    k = pop(c.lt, 0.15, 0.3)
    B.phone_app(P, 800, 800, 0.95 * min(1, k), "order", c.t, rot=6)
    V.time_card(P, "SORE ITU", pop(c.lt, 0.05), y=300, col=(200, 206, 220))


def s05(P, c):        # Pak Hendra. Kemeja rapi, jam mahal, muka kusut.
    B.gerbang_rumah(P, c.t, "grey")
    darken(P, 0.12)
    j = hendra(P, c, 560, 1700, "phone_look", "angry", 2.4, -1, look=(-0.4, 0.6))
    hx, hy = j["l_hand"]
    P.circle((hx, hy - 6), 22, fill=(230, 200, 90), ink=INK, w=4)                      # gold watch
    P.circle((hx, hy - 6), 14, fill=WHITE, ink=INK, w=2)
    P.reg("jam_tangan_mahal", (hx - 26, hy - 32, hx + 26, hy + 20))
    P.rect(j["hip"][0] + 60, j["hip"][1] + 20, j["hip"][0] + 210, j["hip"][1] + 130, fill=(70, 46, 30), ink=INK, w=5, r=10)   # briefcase
    P.rect(j["hip"][0] + 110, j["hip"][1] + 4, j["hip"][0] + 160, j["hip"][1] + 24, ink=INK, w=5, r=6)
    P.reg("tas_kerja", (j["hip"][0] + 60, j["hip"][1], j["hip"][0] + 210, j["hip"][1] + 130))
    V.name_card(P, 300, 420, "PAK HENDRA", "penumpang", (60, 100, 170), pop(c.lt, 0.15))


def s06(P, c):        # "Mas, cepetan! Saya telat meeting!"
    B.gerbang_rumah(P, c.t, "grey")
    darken(P, 0.18)
    j = hendra_cu(P, c, 560, 800, 3.6, "point", "angry", -1, look=(-1, 0))
    S.speed_lines(P, 540, 800, c.t, r0=520, alpha=0.25)
    S.onomatopoeia(P, 560, 380, "CEPETAN!", 96, pop(c.lt, 0.1), col=(255, 120, 80), t=c.t)



def s07(P, c):        # "Kok lewat sini? Mas nggak tahu jalan, ya?"
    B.street(P, c.t, "grey", scroll=c.t * 0.8)
    ride(P, c, 520, 1.5, 1.0, bm="worried", hm="angry", hpose=pose_mix("sit", "point", 0.7), look_b=(-0.4, 0), look_h=(1, 0))
    bubble(P, 300, 560, 220, 140, (330, 700), "?!", 80, pop(c.lt, 0.2))


def s08(P, c):        # Padahal itu jalan dari peta.
    P.rect(-600, -400, 1700, 2200, fill=(90, 96, 110))
    P.rect(-600, 1300, 1700, 2200, fill=(40, 40, 46))
    P.line((-100, 1420), (1200, 1380), INK, 60)                                       # handlebar macro
    P.line((-100, 1420), (1200, 1380), (60, 62, 70), 44)
    P.rect(330, 1180, 750, 1440, fill=(40, 40, 46), ink=INK, w=6, r=20)               # phone holder clamp
    B.phone_app(P, 540, 880, 1.25, "map", c.t, rot=0)
    P.reg("holder_hp", (330, 1180, 750, 1440))


def s09(P, c):        # Terus... hujan turun. Deras.
    B.street(P, c.t, "storm", rain=min(1, c.u * 2), scroll=c.t * 0.8)
    B.lightning(P, 0.25 * c.dur + (c.t - c.lt), c.t)
    ride(P, c, 520, 1.5, 1.0, wet=c.u, bm="shock", hm="angry", look_b=(0.3, -0.6), look_h=(0.3, -0.6))
    B.rain_fx(P, c.t, ease(seg(c.u, 0.1, 0.5)))
    S.onomatopoeia(P, 560, 380, "JDERR!", 110, pop(c.lt, 0.25 * c.dur), col=(255, 250, 200), t=c.t, oid="petir")


def s10(P, c):        # "Pak, neduh dulu, ya? Saya ambilin jas hujan."
    B.sky(P, "storm")
    B.awning_shelter(P, -40, 1120, 520, 1300)
    P.rect(-600, 1300, 1700, 2200, fill=B.ASPHALT)
    a = B.matic(P, 600, YB, 1.5, -1, c.t, 0.0, wet=1.0)
    hendra(P, c, a["passenger"][0], a["passenger"][1], "sit", "angry", 1.77, -1, "hip", (1, 0), helm=True, shadow=False)
    j = bima(P, c, 250, 1800, "hold_up", "worried", 2.0, 1, look=(1, -0.2), wet=0.8)
    B.jas_hujan(P, (j["l_hand"][0] + j["r_hand"][0]) / 2, min(j["l_hand"][1], j["r_hand"][1]) + 30, 0.9, unfold=1.0)
    B.rain_fx(P, c.t, 0.9)


def s11(P, c):        # "Nggak usah! Jalan aja! Saya udah telat!"
    B.sky(P, "storm")
    B.awning_shelter(P, -40, 1120, 520, 1300)
    darken(P, 0.2)
    hendra_cu(P, c, 540, 820, 3.7, PUSH_STAND, "angry", -1, look=(-1, 0), helm=True)
    B.rain_fx(P, c.t, 0.9)
    S.onomatopoeia(P, 560, 360, "NGGAK USAH!", 92, pop(c.lt, 0.1), col=(255, 110, 80), t=c.t)


def s12(P, c):        # Jadi gue jalan. Kuyup. Kaca helm berembun.
    B.street(P, c.t, "storm", rain=1.0, scroll=c.t * 1.2)
    darken(P, 0.2)
    bima_cu(P, c, 520, 860, 3.6, "drive", "tired", 1, look=(1, 0), fog=ease(seg(c.u, 0.2, 0.8)) * 0.85, wet=1.0)
    B.rain_fx(P, c.t, 1.0, wind=0.5)
    for i, w in enumerate(("KUYUP.", "BEREMBUN.")):
        S.onomatopoeia(P, 300 + i * 420, 360 + i * 90, w, 64, pop(c.lt, (0.3 + 0.25 * i) * c.dur), col=(200, 226, 255), t=c.t)


def s13(P, c):        # Pelan-pelan, jalanan licin.
    B.street(P, c.t, "storm", rain=1.0, scroll=c.t * 0.35)
    _, jb, _ = ride(P, c, 560, 1.5, 0.35, wet=1.0, bm="worried", hm="angry", look_b=(1, 0.5))
    for i in range(10):                                                                  # splash fan at the front tyre
        ph = (c.t * 2.2 + i * 0.1) % 1
        a = math.radians(200 + i * 14)
        P.circle((560 + 255 + 120 * ph * math.cos(a), YB - 40 + 120 * ph * math.sin(a) - 60 * ph), 10 * (1 - ph) + 3, fill=(190, 214, 244), alpha=0.8 * (1 - ph))
    P.reg("cipratan_air", (700, YB - 200, 1000, YB))
    B.rain_fx(P, c.t, 1.0)
    del jb


def s14(P, c):        # Empat puluh menit kemudian, kita sampai.
    B.office_tower(P, c.t, "storm", door_y=1420)
    a = B.matic(P, 560, YB, 1.5, 1, c.t, 0.0, wet=1.0)
    hendra(P, c, a["passenger"][0], a["passenger"][1], "sit", "angry", 1.77, 1, "hip", (1, 0), helm=True, shadow=False)
    bima(P, c, a["driver"][0], a["driver"][1], "drive", "tired", 1.77, 1, "hip", (1, 0), wet=1.0, shadow=False)
    B.rain_fx(P, c.t, 0.9)
    V.time_card(P, "40 MENIT KEMUDIAN", pop(c.lt, 0.05), y=300)


def s15(P, c):        # "Lama banget! Sepatu saya basah semua!"
    B.office_tower(P, c.t, "storm", door_y=1420)
    darken(P, 0.15)
    j = hendra(P, c, 560, 1760, pose_mix("stand", "kneel", 0.15), "angry", 2.6, -1, look=(-0.5, 0.6))
    fx, fy = j["r_foot"]
    for i in range(6):                                                                    # water pouring from the shoe
        ph = (c.t * 2 + i * 0.16) % 1
        P.ellipse((fx + 10, fy + 20 + ph * 120), 6, 12, fill=(170, 210, 250), ink=INK, w=1.5, alpha=1 - ph)
    P.reg("sepatu_basah", (fx - 60, fy - 40, fx + 60, fy + 140))
    B.rain_fx(P, c.t, 0.8)
    S.onomatopoeia(P, 540, 380, "LAMA BANGET!", 88, pop(c.lt, 0.1), col=(255, 120, 80), t=c.t)


def s16(P, c):        # Dia bayar pas, terus pergi tanpa nengok.
    B.office_tower(P, c.t, "storm", door_y=1420)
    k = ease(seg(c.u, 0.2, 1.0))
    hendra(P, c, lerp(620, 520, k), lerp(1700, 1450, k), walkp(c.t, 3.0) if k < 1 else "stand", "angry", lerp(2.2, 1.6, k), -1, look=(0, 0))
    j = bima(P, c, 260, 1830, "hold_box", "sad", 2.3, 1, look=(1, -0.4), wet=1.0)
    V.uang(P, (j["l_hand"][0] + j["r_hand"][0]) / 2, max(j["l_hand"][1], j["r_hand"][1]) + 10, 0.6, n=1, rot=-8)
    B.rain_fx(P, c.t, 0.8)


def s17(P, c):        # Sepuluh detik kemudian...
    B.office_tower(P, c.t, "storm", door_y=1420)
    darken(P, 0.25)
    bima_cu(P, c, 540, 860, 3.4, "phone_look", "neutral", 1, look=(0.4, 0.7), wet=0.8,
            held=lambda P2, h: S.phone_big(P2, h[0] + 6, h[1] - 30, 0.6, rot=-8, screen="notif", t=c.t, ring=1.0,
                                           text="1 PENILAIAN", sub="dari Pak Hendra"))
    B.rain_fx(P, c.t, 0.6)


def s18(P, c):        # Bintang satu. Komentarnya: lambat, nggak profesional.
    P.rect(-600, -400, 1700, 2200, fill=(40, 40, 52))
    spot(P, 540, 880, 560, 0.5)
    B.phone_app(P, 540, 880, 2.0, "rating", c.t, stars=1.0, comment="Lambat. Nggak profesional." if c.u > 0.35 else "", rot=-2)
    P.glow((540, 880), 500, (255, 80, 80), 0.12 + 0.06 * math.sin(c.t * 8))


def s19(P, c):        # Rasanya pengen berhenti aja.
    B.office_tower(P, c.t, "storm", door_y=1420)
    a = B.matic(P, 540, YB, 1.3, 1, c.t, 0.0, wet=1.0)
    bima(P, c, a["driver"][0], a["driver"][1], pose_mix("drive", "doze", 0.35), "cry", 1.53, 1, "hip", (0, 1), wet=1.0, shadow=False)
    darken(P, 0.3)
    spot(P, 540, 1400, 420, 0.5)
    B.rain_fx(P, c.t, 1.0)


def s20(P, c):        # Terus gue liat jok belakang.
    B.office_tower(P, c.t, "storm", door_y=1420)
    darken(P, 0.2)
    k = ease(seg(c.u, 0.2, 0.6))
    bima_cu(P, c, 600, 860, 3.6, "drive", "shock" if k > 0.6 else "sad", 1, look=(lerp(0.6, -1, k), lerp(0.3, 0.8, k)), wet=0.8)
    B.rain_fx(P, c.t, 0.7)
    if k > 0.6:
        S.onomatopoeia(P, 260, 420, "HAH?", 100, pop(c.lt, 0.6 * c.dur), col=(250, 214, 60), t=c.t)


def s21(P, c):        # Ada dompet. Tebel.
    P.rect(-600, -400, 1700, 2200, fill=(70, 74, 86))
    P.poly([(-200, 1500), (1300, 1300), (1300, 1900), (-200, 2100)], fill=(30, 30, 36), ink=INK, w=8)      # wet seat macro
    P.poly([(-200, 1500), (1300, 1300), (1300, 1340), (-200, 1540)], fill=(70, 70, 80))
    for i in range(12):
        P.ellipse((80 + i * 90, 1520 - i * 14 + (i % 3) * 30), 10, 6, fill=(170, 200, 240), alpha=0.7)
    P.reg("jok_motor_basah", (0, 1300, 1080, 1920))
    k = pop(c.lt, 0.1, 0.3)
    B.dompet(P, 540, 1240, 2.4 * min(1, k), 0.0, oid="dompet_kulit")
    sparkle(P, 860, 1000, 110, pop(c.lt, 0.35))
    S.onomatopoeia(P, 540, 560, "TEBEL!", 120, pop(c.lt, 0.45 * c.dur), col=(250, 214, 60), t=c.t)
    B.rain_fx(P, c.t, 0.5)


def s22(P, c):        # Gue buka buat cari nama. KTP, kartu, uang banyak...
    P.rect(-600, -400, 1700, 2200, fill=(60, 64, 76))
    P.glow((540, 900), 600, (255, 230, 170), 0.3)
    B.dompet(P, 540, 960, 2.1, open_k=0.5 + 0.5 * ease(seg(c.u, 0.0, 0.3)))
    for i, (lab, x, y) in enumerate((("KTP", 300, 600), ("KARTU", 300, 1380), ("UANG", 800, 600))):
        V.tag(P, x, y, lab, pop(c.lt, (0.3 + 0.18 * i) * c.dur), 44)


def s23(P, c):        # dan foto anak kecil pakai toga TK.
    P.rect(-600, -400, 1700, 2200, fill=(250, 230, 196))
    P.glow((540, 900), 700, (255, 210, 140), 0.45)
    B.foto_anak(P, 540, 900, 2.6 * min(1, pop(c.lt, 0.05, 0.3)) + 0.04 * math.sin(c.t * 2))
    S.heart(P, 840, 360, 40 * pop(c.lt, 0.5 * c.dur))


def s24b(P, c):       # split-screen wrapper: Dodi (top) / Bima under the awning (bottom)
    from src.knot_v15_story import phone_ear
    # bottom half: Bima soaked under the warung canopy, phone at ear
    B.sky(P, "storm")
    B.awning_shelter(P, -40, 1120, 1000, 1700)
    P.rect(-600, 1700, 1700, 2200, fill=B.ASPHALT)
    bima(P, c, 560, 1960, "phone_ear", "sad", 1.9, -1, look=(-0.4, 0.2), wet=0.8, behind=phone_ear(c.t, 0.42))
    B.rain_fx(P, c.t, 0.6)
    # top half: Dodi in the kos eating mi, phone at ear
    P.rect(-600, -400, 1700, 960, fill=(236, 214, 170))
    S.window(P, 820, 380, 260, 300, t=c.t, night=True)
    char(P, c, "dodi", 400, 1180, "phone_ear", "smirk", 1.9, 1, look=(0.6, 0), behind=phone_ear(c.t, 0.42))
    S.bowl_noodle(P, 800, 860, 0.8, c.t)
    P.rect(-600, 950, 1700, 972, fill=INK)
    P.reg("layar_terbagi", (0, 940, 1080, 980))
    S.onomatopoeia(P, 760, 160, "AMBIL AJA!", 72, pop(c.lt, 0.35 * c.dur), col=(255, 120, 80), t=c.t)



def s25(P, c):        # Jujur... sedetik gue mikir gitu.
    B.sky(P, "storm")
    B.awning_shelter(P, -40, 1120, 520, 1300)
    darken(P, 0.35)
    bima_cu(P, c, 360, 900, 3.3, "think", "smirk" if c.u > 0.4 else "think", 1, look=(0.8, -0.6), wet=0.6, helm=False)
    S.thought_bubble(P, 790, 520, 300, 220, (560, 760), pop(c.lt, 0.2))
    if c.lt > 0.3:
        V.uang(P, 790, 520, 0.9, n=2, rot=-10)
    B.rain_fx(P, c.t, 0.5)


def s26(P, c):        # Cukup buat bayar kos dua bulan.
    P.rect(-600, -400, 1700, 2200, fill=(70, 70, 90))
    S.thought_bubble(P, 540, 820, 470, 430, (360, 1400), pop(c.lt, 0.05))
    k = pop(c.lt, 0.2, 0.3)
    if k > 0:
        B.kuitansi_kos(P, 540, 760, 1.6 * min(1, k))
        V.uang(P, 560, 1000, 1.0, n=2, rot=8)
    S.onomatopoeia(P, 540, 1520, "2 BULAN!", 96, pop(c.lt, 0.45 * c.dur), col=(250, 214, 60), t=c.t)


def s27(P, c):        # Bima: "Nggak, Dod. Itu bukan punya gue."
    B.sky(P, "storm")
    B.awning_shelter(P, -40, 1120, 520, 1300)
    darken(P, 0.15)
    k = ease(seg(c.u, 0.4, 0.7))
    j = bima_cu(P, c, 520, 860, 3.4, pose_mix("think", "hold_box", k), "neutral", 1, look=(0.3, 0.3), wet=0.5, helm=False)
    B.dompet(P, (j["l_hand"][0] + j["r_hand"][0]) / 2, max(j["l_hand"][1], j["r_hand"][1]) + 30, 1.1, open_k=0.0 if k > 0.5 else 0.8)
    B.rain_fx(P, c.t, 0.4)


# ============================================================================================== ACT 2 — return
def s28(P, c):        # Gue balik ke gedung itu.
    B.office_tower(P, c.t, "storm", door_y=1420)
    k = ease(seg(c.u, 0.0, 0.8))
    char(P, c, "satpam", 760, 1480, PUSH_STAND if k > 0.6 else "stand", "neutral", 1.8, -1, look=(-1, 0))
    j = bima(P, c, lerp(120, 480, k), 1780, walkp(c.t, 3.0) if k < 1 else "hold_box", "neutral", 2.2, 1, look=(1, -0.2), wet=1.0)
    B.dompet(P, j["r_hand"][0] + 10, j["r_hand"][1] + 10, 0.5)
    B.rain_fx(P, c.t, 0.9)


def s29(P, c):        # Nunggu di lobi. Basah. Satu jam.
    B.lobby(P, c.t, clock=(19, (c.u * 60) % 60))
    j = bima(P, c, 830, 1240, "sit", "tired", 2.0, -1, "hip", look=(-0.5, 0.4), wet=1.0, helm=False)
    P.ellipse((830, 1400), 220 * (0.5 + 0.5 * c.u), 30 * (0.5 + 0.5 * c.u), fill=(170, 200, 236), ink=(120, 150, 190), w=3, alpha=0.8)
    P.reg("genangan_lantai", (600, 1370, 1060, 1430))
    B.dompet(P, j["r_hand"][0], j["r_hand"][1] + 20, 0.45)
    V.time_card(P, "SATU JAM", pop(c.lt, 0.4 * c.dur), y=560)


def s30(P, c):        # Pak Hendra turun. Pucat. Raba-raba kantong.
    B.lobby(P, c.t, clock=(20, 5))
    k = ease(seg(c.u, 0.0, 0.3))
    P.rect(90, 470, 90 + 160 * (1 - k), 1380, fill=(196, 204, 214), ink=INK, w=4)       # doors sliding open
    P.rect(410 - 160 * (1 - k), 470, 410, 1380, fill=(196, 204, 214), ink=INK, w=4)
    pat = 0.5 + 0.5 * math.sin(c.t * 9)
    hendra(P, c, 250, 1400, pose_mix("worried", "belly", pat), "worried", 2.1, 1, look=(0.3, 0.6))
    S.onomatopoeia(P, 700, 460, "DOMPET?!", 80, pop(c.lt, 0.4 * c.dur), col=(255, 140, 90), t=c.t)


def s31(P, c):        # Bima: "Pak... dompetnya ketinggalan di motor saya."
    B.lobby(P, c.t, clock=(20, 6))
    hendra(P, c, 300, 1720, "worried", "shock", 2.4, 1, look=(1, 0))
    j = bima(P, c, 790, 1740, "reach", "neutral", 2.4, -1, look=(-1, 0), wet=0.6, helm=False)
    B.dompet(P, j["r_hand"][0] - 20, j["r_hand"][1], 0.55)


def s32(P, c):        # Dia ngeliat dompet. Terus ngeliat gue, masih kuyup.
    B.lobby(P, c.t, clock=(20, 6))
    darken(P, 0.1)
    k = ease(seg(c.u, 0.4, 0.6))
    hendra_cu(P, c, 540, 860, 3.6, "worried", "shock", 1, look=(0.4, lerp(0.9, -0.1, k)))


def s33(P, c):        # Hendra: "Kamu... nggak ambil apa-apa?"
    B.lobby(P, c.t, clock=(20, 7))
    j = hendra_cu(P, c, 520, 860, 3.5, "hold_box", "worried", 1, look=(0.8, 0))
    B.dompet(P, (j["l_hand"][0] + j["r_hand"][0]) / 2, max(j["l_hand"][1], j["r_hand"][1]) + 40, 1.0)


def s34(P, c):        # Bima: "Bapak cek aja. Saya cuma buka buat cari nama."
    B.lobby(P, c.t, clock=(20, 7))
    bima_cu(P, c, 540, 860, 3.5, "shrug", "happy", -1, look=(-0.8, 0), wet=0.5, helm=False)


def s35(P, c):        # Yang pertama dia cek bukan uangnya. Tapi foto anak itu.
    P.rect(-600, -400, 1700, 2200, fill=(226, 222, 214))
    P.glow((540, 900), 600, (255, 236, 190), 0.3)
    k = ease(seg(c.u, 0.35, 0.8))
    B.dompet(P, 540, 1200, 2.0, open_k=1.0)
    if k > 0:
        B.foto_anak(P, 700, lerp(1240, 760, k), lerp(0.84, 1.4, k), oid="foto_anak_wisuda_tk")
    if c.u < 0.4:
        P.line((800, 1080), (980, 900), (220, 50, 40), 14)
        P.line((800, 900), (980, 1080), (220, 50, 40), 14)
        P.reg("bukan_uang", (790, 890, 990, 1090))


def s36(P, c):        # Hendra: "Ini anak saya. Sekarang dia tinggal jauh, ikut ibunya."
    B.lobby(P, c.t, clock=(20, 8))
    darken(P, 0.15)
    j = hendra_cu(P, c, 440, 820, 3.4, "phone_look", "sad", 1, look=(0.6, 0.7))
    B.foto_anak(P, j["r_hand"][0] + 60, j["r_hand"][1] - 80, 0.7)


def s37(P, c):        # Hendra: "Foto ini... nggak ada gantinya."
    P.rect(-600, -400, 1700, 2200, fill=(240, 220, 190))
    P.glow((540, 900), 700, (255, 210, 150), 0.4)
    B.foto_anak(P, 540, 900, 2.5)
    k = seg(c.u, 0.3, 0.9)
    if 0 < k < 1:
        P.ellipse((620, lerp(300, 820, k)), 14, 22, fill=(170, 210, 250), ink=INK, w=2)
    elif k >= 1:
        P.ellipse((620, 830), 30, 10, fill=(170, 210, 250), alpha=0.7)
    P.reg("air_mata", (590, 280, 650, 850))


def s38(P, c):        # Hendra: "Mas, maaf. Tadi saya kasar. Hari ini saya lagi kacau."
    B.lobby(P, c.t, clock=(20, 9))
    bow = ease(seg(c.u, 0.1, 0.4))
    p = dict(pose_mix("stand", "hold_box", 0.5))
    p["lean"] += 24 * bow
    p["head"] += 18 * bow
    hendra(P, c, 330, 1720, p, "sad", 2.4, 1, look=(1, 0.4))
    bima(P, c, 790, 1740, "stand", "shock" if bow > 0.5 else "neutral", 2.4, -1, look=(-1, 0), wet=0.4, helm=False)


def s39(P, c):        # Dia nyodorin uang. Gue tolak.
    B.lobby(P, c.t, clock=(20, 10))
    jh = hendra(P, c, 330, 1720, "reach", "happy", 2.4, 1, look=(1, 0))
    V.uang(P, jh["r_hand"][0] + 30, jh["r_hand"][1] - 20, 0.9, n=3, rot=-10)
    k = ease(seg(c.u, 0.45, 0.7))
    bima(P, c, 800, 1740, pose_mix("stand", PUSH_STAND, k), "happy", 2.4, -1, look=(-1, 0), wet=0.3, helm=False)
    if k > 0.5:
        S.onomatopoeia(P, 800, 520, "NGGAK USAH", 72, pop(c.lt, 0.55 * c.dur), col=(120, 220, 160), t=c.t)


def s40(P, c):        # Bima: "Nggak usah, Pak. Saya cuma balikin yang bukan punya saya."
    B.lobby(P, c.t, clock=(20, 10))
    P.glow((540, 860), 520, (255, 220, 150), 0.25)
    bima_cu(P, c, 540, 860, 3.6, "touch", "happy", -1, look=(-0.6, 0), wet=0.2, helm=False)


# ============================================================================================== ACT 3 — five stars + warm close
def s41(P, c):        # Malamnya, ada notifikasi baru.
    room(P, c, night=True)
    S.kasur(P, 540, 1560, 1000)
    char(P, c, "bima", 520, 1500, "lie", "tired", 2.2, 1, "hip", look=(0.2, -0.6), life=0.3)
    P.rect(240, 1430, 520, 1500, fill=(250, 250, 250), ink=INK, w=4, r=10)                       # towel
    P.reg("handuk", (240, 1430, 520, 1500))
    S.phone_big(P, 860, 1380, 0.55, rot=-8, screen="notif", t=c.t, ring=1.0 if c.u > 0.3 else 0.0, text="PENILAIAN BARU", sub="Pak Hendra")
    P.glow((860, 1380), 200, (180, 220, 255), 0.3)
    V.time_card(P, "MALAMNYA", pop(c.lt, 0.05), y=330, col=(140, 170, 255))


def s42(P, c):        # Bintang satunya diganti. Jadi bintang lima.
    P.rect(-600, -400, 1700, 2200, fill=(30, 36, 70))
    P.glow((540, 880), 640, (255, 220, 120), 0.3 + 0.25 * c.u)
    st = 1.0 + 4.0 * ease(seg(c.u, 0.25, 0.75))
    B.phone_app(P, 540, 880, 2.0, "rating", c.t, stars=math.floor(st + 1e-6) if st < 5 else 5.0, rot=0)
    if c.u > 0.75:
        for i in range(6):
            sparkle(P, 240 + i * 120, 330 + (i % 2) * 60, 70, pop(c.lt, (0.75 + i * 0.03) * c.dur))


def s43(P, c):        # Komentarnya: jujur, sabar, makasih Mas Bima.
    P.rect(-600, -400, 1700, 2200, fill=(30, 36, 70))
    P.glow((540, 880), 640, (255, 220, 120), 0.5)
    B.phone_app(P, 540, 880, 2.0, "rating", c.t, stars=5.0, comment="Jujur, sabar. Makasih Mas Bima.")
    for i in range(3):
        S.heart(P, 220 + i * 320, 300 + 20 * math.sin(c.t * 3 + i), 40 * pop(c.lt, (0.3 + 0.15 * i) * c.dur))


def s44(P, c):        # Sejak itu, tiap Senin pagi, ada satu order yang selalu masuk.
    B.street(P, c.t, "dawn")
    a = B.matic(P, 380, YB, 1.5, 1, c.t, 0.0)
    bima(P, c, a["driver"][0], a["driver"][1], "phone_look", "happy", 1.77, 1, "hip", (1, 0.4), shadow=False)
    B.phone_app(P, 800, 820, 0.9 * min(1, pop(c.lt, 0.2, 0.3)), "order", c.t, rot=5)
    V.time_card(P, "SENIN PAGI", pop(c.lt, 0.05), y=300, col=(255, 190, 110))


def s45(P, c):        # Penumpangnya sama. Nunggu di gerbang... bawa dua gelas kopi.
    B.gerbang_rumah(P, c.t, "dawn")
    j = hendra(P, c, 780, 1700, "hold_box", "happy", 2.2, -1, look=(-1, 0))
    for dx in (-40, 40):
        B.kopi_cup(P, (j["l_hand"][0] + j["r_hand"][0]) / 2 + dx, max(j["l_hand"][1], j["r_hand"][1]) + 40, 0.8, c.t,
                   oid="dua_gelas_kopi" if dx < 0 else None)
    k = ease_out(seg(c.u, 0.0, 0.6))
    a = B.matic(P, lerp(-400, 280, k), YB, 1.3, 1, c.t, 1.0 - k)
    bima(P, c, a["driver"][0], a["driver"][1], "drive", "happy", 1.53, 1, "hip", (1, 0), shadow=False)


def s46(P, c):        # Hendra: "Pagi, Mas Bima. Lewat jalan yang kemarin aja. Saya percaya kamu."
    B.gerbang_rumah(P, c.t, "dawn")
    a = B.matic(P, 470, YB, 1.5, 1, c.t, 0.0)
    jh = hendra(P, c, a["passenger"][0], a["passenger"][1], pose_mix("sit", "reach", 0.6), "happy", 1.77, 1, "hip", (1, 0), helm=True, shadow=False)
    bima(P, c, a["driver"][0], a["driver"][1], "drive", "laugh" if c.u > 0.6 else "happy", 1.77, 1, "hip", (-1, 0), shadow=False)
    B.kopi_cup(P, jh["r_hand"][0] + 30, jh["r_hand"][1] + 40, 0.7, c.t)


def s47(P, c):        # Rating bisa naik turun.
    P.rect(-600, -400, 1700, 2200, fill=(255, 236, 206))
    P.glow((540, 880), 640, (255, 210, 140), 0.4)
    sw = 0.5 + 0.5 * math.sin(c.t * 3)
    B.phone_app(P, 540, 900, 1.7, "home", c.t, stars=4.6 + 0.4 * sw, rot=4 * math.sin(c.t * 2))
    for side, up in ((-1, True), (1, False)):
        x = 540 + side * 400
        y = 900 + (-1 if up else 1) * 80 * sw
        P.poly([(x - 50, y + (40 if up else -40)), (x + 50, y + (40 if up else -40)), (x, y + (-50 if up else 50))],
               fill=(60, 190, 110) if up else (230, 80, 70), ink=INK, w=5)
    P.reg("panah_naik_turun", (90, 760, 990, 1040))


def s48(P, c):        # Tapi jujur itu nggak pernah bikin rugi.
    B.street(P, c.t, "dawn", scroll=c.t * 0.7)
    P.glow((540, 700), 700, (255, 200, 130), 0.35)
    _, jb, jh = ride(P, c, 520, 1.5, 1.0, bm="happy", hm="happy", look_b=(1, -0.2), look_h=(1, -0.2))
    B.kopi_cup(P, jh["r_hand"][0] + 20, jh["r_hand"][1] + 30, 0.6, c.t, oid="kopi")
    for i in range(3):
        S.heart(P, 300 + i * 240, 420 - 20 * math.sin(c.t * 2 + i), 34 * pop(c.lt, (0.4 + 0.12 * i) * c.dur))


# ============================================================================================== episode table
EPISODES["BK-02"] = dict(
    title="Bintang Satu",
    ep_no=2,
    hook="BINTANG SATU",
    lesson="Rating bisa naik turun. Tapi jujur nggak pernah bikin rugi.",
    warm_from=33,
    tail_s=3.2,
    shots=[
        _L("nar_a", "Bintang satu.", h01, "crash", (540, 880), sfx=("thunder", 0.35)),
        _L("nar_a", "Padahal gue nganterin dia nembus hujan. Empat puluh menit.", h02, "pull", (540, 1300), sfx=("rain", 0.3)),
        _L("nar_a", "Sejak uang bulanan tinggal setengah, gue nyambi ngojek pulang kuliah.", s01, "push", (500, 900), scene=True),
        _L("nar_a", "Aturannya satu: rating harus bintang lima.", s02, "push", (600, 900), sfx=("sparkle", 0.3)),
        _L("nar_a", "Turun dikit, orderan sepi.", s03, "stage", (540, 1200)),
        _L("nar_a", "Sore itu, order masuk.", s04, "push", (640, 1000), scene=True, sfx=("ding", 0.3)),
        _L("nar_a", "Pak Hendra. Kemeja rapi, jam mahal, muka kusut.", s05, "track", (560, 1200)),
        _L("hendra", "Mas, cepetan! Saya telat meeting!", s06, "crash", (540, 820), "hendra"),
        _L("hendra", "Kok lewat sini? Mas nggak tahu jalan, ya?", s07, "track", (540, 1300), "hendra"),
        _L("nar_a", "Terus... hujan turun. Deras.", s09, "shake", (540, 1200), sfx=("thunder", 0.5)),
        _L("bima_dlg", "Pak, neduh dulu, ya? Saya ambilin jas hujan.", s10, "stage", (500, 1300), "bima_ojol"),
        _L("hendra", "Nggak usah! Jalan aja! Saya udah telat!", s11, "crash", (540, 820), "hendra"),
        _L("nar_a", "Jadi gue jalan. Kuyup. Kaca helm berembun.", s12, "push", (520, 860)),
        _L("nar_a", "Pelan-pelan, jalanan licin.", s13, "track", (600, 1400), sfx=("splash", 0.3)),
        _L("nar_a", "Empat puluh menit kemudian, kita sampai.", s14, "pull", (540, 1200), scene=True),
        _L("hendra", "Lama banget! Sepatu saya basah semua!", s15, "push", (540, 1100), "hendra"),
        _L("nar_a", "Dia bayar pas, terus pergi tanpa nengok.", s16, "stage", (500, 1300), sfx=("vibrate", 0.35)),
        _L("nar_a", "Bintang satu. Komentarnya: lambat, nggak profesional.", s18, "macro", (540, 880), sfx=("sad_trombone", 0.55)),
        _L("nar_a", "Rasanya pengen berhenti aja.", s19, "pull", (540, 1300), sfx=("rain", 0.5)),
        _L("nar_a", "Terus gue liat jok belakang.", s20, "push", (600, 860)),
        _L("nar_a", "Ada dompet. Tebel.", s21, "crash", (540, 1200), sfx=("impact", 0.35)),
        _L("nar_a", "Gue buka buat cari nama. KTP, kartu, uang banyak...", s22, "push", (540, 960)),
        _L("nar_a", "dan foto anak kecil pakai toga TK.", s23, "macro", (540, 900), sfx=("warm_ting", 0.35)),
        _L("dodi", "Bro, dia ngasih lo bintang satu, kan? Ambil aja. Itung-itung ganti rugi.", s24b, "stage", (540, 960), "dodi", whip=True),
        _L("nar_b", "Jujur... sedetik gue mikir gitu.", s25, "push", (500, 800), sfx=("heartbeat", 0.45)),
        _L("nar_b", "Cukup buat bayar kos dua bulan.", s26, "stage", (540, 900)),
        _L("bima_dlg", "Nggak, Dod. Itu bukan punya gue.", s27, "push", (520, 900), "bima_ojol", sfx=("stamp", 0.4)),
        _L("nar_b", "Nunggu di lobi. Basah. Satu jam.", s29, "pull", (700, 1100), scene=True, sfx=("tick_tock", 0.5)),
        _L("nar_b", "Pak Hendra turun. Pucat. Raba-raba kantong.", s30, "push", (300, 1000), sfx=("ding", 0.3)),
        _L("bima_dlg", "Pak... dompetnya ketinggalan di motor saya.", s31, "stage", (540, 1200), "bima_ojol"),
        _L("nar_b", "Dia ngeliat dompet. Terus ngeliat gue, masih kuyup.", s32, "macro", (540, 900)),
        _L("hendra", "Kamu... nggak ambil apa-apa?", s33, "push", (520, 860), "hendra"),
        _L("bima_dlg", "Bapak cek aja. Saya cuma buka buat cari nama.", s34, "push", (540, 860), "bima_ojol"),
        _L("nar_b", "Yang pertama dia cek bukan uangnya. Tapi foto anak itu.", s35, "push", (640, 1000)),
        _L("hendra", "Ini anak saya. Sekarang dia tinggal jauh, ikut ibunya.", s36, "stage", (500, 860), "hendra"),
        _L("hendra", "Foto ini... nggak ada gantinya.", s37, "macro", (540, 900), "hendra", sfx=("warm_ting", 0.5)),
        _L("hendra", "Mas, maaf. Tadi saya kasar. Hari ini saya lagi kacau.", s38, "stage", (540, 1200), "hendra"),
        _L("nar_b", "Dia nyodorin uang. Gue tolak.", s39, "stage", (540, 1200)),
        _L("bima_dlg", "Nggak usah, Pak. Saya cuma balikin yang bukan punya saya.", s40, "push", (540, 860), "bima_ojol"),
        _L("nar_b", "Malamnya, ada notifikasi baru.", s41, "pull", (700, 1300), scene=True, sfx=("ding", 0.35)),
        _L("nar_b", "Bintang satunya diganti. Jadi bintang lima.", s42, "push", (540, 880), sfx=("sparkle", 0.45)),
        _L("nar_b", "Komentarnya: jujur, sabar, makasih Mas Bima.", s43, "stage", (540, 900)),
        _L("nar_b", "Sejak itu, tiap Senin pagi, ada satu order yang selalu masuk.", s44, "push", (600, 1000), scene=True, sfx=("ding", 0.3)),
        _L("nar_b", "Penumpangnya sama. Nunggu di gerbang... bawa dua gelas kopi.", s45, "track", (600, 1300)),
        _L("hendra", "Pagi, Mas Bima. Lewat jalan yang kemarin aja. Saya percaya kamu.", s46, "push", (500, 1300), "hendra"),
        _L("nar_b", "Rating bisa naik turun.", s47, "stage", (540, 900)),
        _L("nar_b", "Tapi jujur itu nggak pernah bikin rugi.", s48, "pull", (540, 1300), sfx=("warm_ting", 0.6)),
    ],
)
