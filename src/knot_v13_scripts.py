"""
Knot Theory V13 — Sains & Survival, Lidi Sinematik (`src/knot_v13_scripts.py`).

Creator decisions (12-09): niche broadened to "Sains & Survival" (second person, "bisakah kamu selamat?", a choice at
the end), stick-figure style B, same channel; first batch = the Nataru safety topics reframed as survival scenarios.
Rules kept: V9 script gates (>= 20 shots, hook <= 48 chars, banner <= 5 words, accuracy note, one closing line, A/B poll,
CTA that loops into the hook), V12 pockets (5-8 SFX pockets, 3.5-6 s), YPP variety (original calculation per
episode, distinct hook formula / CTA / title pattern). Each shot names the scene drawn by `src/knot_v13_scenes.py`.

Original calculations ("Hitungan kami"):
  N1: 100 km/h = 27.8 m/s -> 4 s eyes closed = 111 m (Korlantas: 3 s at 96 km/h ~ 100 m)
  N2: unbelted 60 kg at 60 km/h (16.7 m/s) stopped by the seat back in ~0.15 m -> a = v^2/2d ~ 930 m/s^2 ~ 95 g
      -> F ~ 56 kN ~ 5.7 tonne-force; belted (~0.65 m ride-down) -> ~13 kN, about a quarter
  N3: body capacitance ~150 pF charged to ~15 kV -> E = 1/2 C V^2 ~ 17 mJ vs ~0.2 mJ minimum ignition energy of
      gasoline vapour -> ~80x
"""
from __future__ import annotations

import src.knot_v9_scripts as v9s
from src.knot_v13_scenes import SCENES

V13_ORDER = ["KT-N1", "KT-N2", "KT-N3"]
HOOK_FORMULA = {"KT-N1": "Skenario-Waktu", "KT-N2": "Skenario-Benturan", "KT-N3": "Skenario-Mitos"}
ORIGINAL_ANALYSIS = {
    "KT-N1": "100 km/jam = 27,8 m/detik -> terpejam 4 detik = 111 m tanpa kendali (lebih panjang dari lapangan bola 105 m).",
    "KT-N2": "60 kg di 60 km/jam berhenti dalam ~15 cm: a = v^2/2d ~ 95 g -> ~56 kN ~ 5,7 ton-gaya; dengan sabuk ~1/4-nya.",
    "KT-N3": "Kapasitansi tubuh ~150 pF x 15 kV: E = 1/2 C V^2 ~ 17 mJ vs energi nyala minimum uap bensin ~0,2 mJ -> ~80x.",
}

_S = dict

STORY: dict[str, dict] = {
    "KT-N1": {
        "hook_banner": "4 DETIK TERPEJAM DI TOL",
        "sub": "SAINS & SURVIVAL",
        "accent": "#F59E0B",
        "bg": ((0.03, 0.04, 0.10), (0.12, 0.15, 0.26)),
        "title": "Microsleep 4 Detik di Tol: Mobilmu Melaju 111 Meter Tanpa Pengemudi #Shorts",
        "cta_question": "Ngantuk di tol, 30 km lagi sampai rumah. Kamu pilih? (KOPI & LANJUT vs TIDUR 15 MENIT)",
        "reference": ("Korlantas Polri (2024): microsleep — mata terpejam 3 detik di 96 km/jam = keluar jalur ±100 m; "
                      "microsleep berlangsung sepersekian detik sampai <30 detik dan sering tidak disadari; "
                      "anjuran istirahat tiap ±2 jam dan tidur singkat 15-20 menit (Toyota-Astra, CNBC Indonesia 2026); "
                      "kafein butuh sekitar 20-30 menit untuk mulai bekerja."),
        "tags": ["Knot Theory", "microsleep", "mudik", "nataru", "jalan tol", "keselamatan berkendara", "sains", "survival", "shorts indonesia"],
        "shots": [
            _S(scene="hook_doze", badge="4 DETIK", ptr="", cam="crash_zoom",
               text="Jam dua pagi di tol. Matamu terpejam 4 detik.", sfx=("rumble_strip", 0.75)),
            _S(scene="night_toll", badge="100 KM/JAM", ptr="MOBILMU", cam="track", whip=True,
               text="Mobil tetap melaju 100 km per jam."),
            _S(scene="feel_strong", badge="MERASA KUAT", ptr="KAMU", cam="hero_low",
               text="Tadi kamu merasa kuat."),
            _S(scene="head_drop", badge="TERSENTAK", ptr="KEPALA JATUH", cam="dutch",
               text="Kepalamu jatuh.", sfx=("heartbeat", 0.5)),
            _S(scene="brain_sleep", badge="MICROSLEEP", ptr="OTAK TERTIDUR", cam="macro",
               text="Itu microsleep: otakmu tidur."),
            _S(scene="seconds_bar", badge="1-10 DETIK", ptr="DURASI", cam="push_in",
               text="Satu sampai sepuluh detik,"),
            _S(scene="unaware", badge="TIDAK SADAR", ptr="INGATAN HILANG", cam="crane_down",
               text="dan kamu tak sadar.", sfx=("riser", 0.5)),
            _S(scene="calc_speed", p=(0.0, 0.5), badge="HITUNGAN KAMI", ptr="SPIDOMETER", cam="top_down",
               text="Bisakah selamat? Hitungan kami:"),
            _S(scene="calc_speed", p=(0.5, 1.0), badge="28 METER/DETIK", ptr="100 KM/JAM", cam="orbit",
               text="100 km per jam, 28 meter tiap detik.", sfx=("tick_tock", 0.5)),
            _S(scene="distance_111", p=(0.0, 0.6), badge="111 METER", ptr="TANPA PENGEMUDI", cam="hero_low", whip=True,
               text="Empat detik: 111 meter tanpa sopir.", sfx=("impact", 0.6)),
            _S(scene="distance_111", p=(0.6, 1.0), badge="> LAPANGAN BOLA", ptr="LAPANGAN BOLA", cam="crane_up",
               text="Lebih dari lapangan bola."),
            _S(scene="no_control", badge="TANPA KENDALI", ptr="SETIR", cam="pov",
               text="Tanpa setir. Tanpa rem."),
            _S(scene="coffee_wait", badge="KOPI: ±20 MENIT", ptr="KOPI", cam="push_in",
               text="Kopi? Bekerja 20 menit lagi."),
            _S(scene="open_window", badge="SEGAR SEBENTAR", ptr="ANGIN", cam="track", whip=True,
               text="Buka jendela? Segar sebentar."),
            _S(scene="power_nap", badge="TIDUR 15-20 MENIT", ptr="REST AREA", cam="crane_down",
               text="Terbukti: tidur 15 sampai 20 menit.", sfx=("ding", 0.4)),
            _S(scene="every_2h", badge="ISTIRAHAT TIAP 2 JAM", ptr="2 JAM", cam="orbit",
               text="Istirahat tiap dua jam."),
            _S(scene="boundary_calc", badge="KECEPATAN TETAP", ptr="ASUMSI", cam="top_down", boundary=True,
               text="Catatan: itu di kecepatan tetap."),
            _S(scene="closing_wake", badge="TIDURKAN KANTUKNYA", ptr="SELAMAT SAMPAI", cam="dutch", closing=True,
               text="Kantuk cuma bisa ditidurkan."),
            _S(scene="poll", badge="KAMU PILIH MANA?", ptr="", cam="stage",
               text="Kamu pilih yang mana?", sfx=("pop", 0.3)),
            _S(scene="cta", badge="IKUTI CHANNEL INI", ptr="", cam="stage",
               text="Ikuti channel ini. Karena suatu hari,"),
        ],
    },
    "KT-N2": {
        "hook_banner": "60 KG JADI 5 TON",
        "sub": "SAINS & SURVIVAL",
        "accent": "#38BDF8",
        "bg": ((0.05, 0.05, 0.09), (0.21, 0.18, 0.23)),
        "title": "Jok Belakang Tanpa Sabuk: Tubuh 60 Kg Menghantam Seberat 5 Ton #Shorts",
        "cta_question": "Di jok belakang, kamu biasanya? (SELALU PAKAI SABUK vs JARANG)",
        "reference": ("UU 22/2009 LLAJ Pasal 106 ayat (6): sabuk wajib bagi pengemudi dan penumpang di sampingnya; "
                      "Pasal 289 (denda maks. Rp250 ribu). Perhitungan kami: 60 kg, 60 km/jam (16,7 m/s), jarak henti "
                      "±15 cm tanpa sabuk vs ±65 cm dengan sabuk + zona remuk — perkiraan orde besaran, bukan data uji tabrak."),
        "tags": ["Knot Theory", "sabuk pengaman", "jok belakang", "mudik", "nataru", "fisika tabrakan", "sains", "survival", "shorts indonesia"],
        "shots": [
            _S(scene="crash_hook", badge="TANPA SABUK", ptr="", cam="hero_low",
               text="Jok belakang tanpa sabuk. Mobil menabrak.", sfx=("impact", 0.6)),
            _S(scene="rear_relax", badge="MERASA AMAN", ptr="SABUK TERGANTUNG", cam="track", whip=True,
               text="Merasa aman di belakang?"),
            _S(scene="law_book", p=(0.0, 0.5), badge="ATURAN: YANG DEPAN", ptr="UU LLAJ", cam="push_in",
               text="Aturan cuma wajibkan yang depan.", sfx=("stamp", 0.4)),
            _S(scene="law_book", p=(0.5, 1.0), badge="PASAL 106 AYAT 6", ptr="PASAL 106", cam="crane_up",
               text="Pasal 106: sopir dan sebelahnya."),
            _S(scene="physics_card", badge="FISIKA", ptr="HUKUM GERAK", cam="dutch",
               text="Fisika tak membaca pasal.", sfx=("riser", 0.5)),
            _S(scene="crash_60", badge="60 KM/JAM", ptr="TABRAKAN", cam="crash_zoom", whip=True,
               text="Bisakah kamu selamat? 60 km per jam.", sfx=("crash", 0.75)),
            _S(scene="car_stops", badge="MOBIL BERHENTI", ptr="TUBUHMU", cam="pov",
               text="Mobil berhenti. Tubuhmu tidak."),
            _S(scene="body_flies", badge="17 METER/DETIK", ptr="TERUS MELUNCUR", cam="crane_down",
               text="Meluncur 17 meter per detik."),
            _S(scene="calc_force", p=(0.0, 0.5), badge="HITUNGAN KAMI", ptr="JARAK HENTI", cam="top_down",
               text="Hitungan kami: henti dalam 15 senti,"),
            _S(scene="calc_force", p=(0.5, 1.0), badge="±5 TON", ptr="GAYA BENTURAN", cam="hero_low", whip=True,
               text="60 kilo menghantam seperti lima ton.", sfx=("thud", 0.6)),
            _S(scene="elephant", badge="SEBERAT GAJAH", ptr="GAJAH", cam="orbit",
               text="Seberat gajah."),
            _S(scene="arms_hold", badge="DITAHAN TANGAN?", ptr="LENGANMU", cam="push_in",
               text="Ditahan tangan? Tak sanggup."),
            _S(scene="front_seat", badge="KURSI DEPAN", ptr="BENTURAN", cam="pull_reveal",
               text="Kamu menghantam kursi depan."),
            _S(scene="front_hurt", badge="IKUT TERLUKA", ptr="PENGEMUDI", cam="crane_up",
               text="Orang di depan ikut terluka."),
            _S(scene="belt_on", p=(0.0, 0.5), badge="DENGAN SABUK", ptr="SABUK", cam="track",
               text="Pakai sabuk, tubuhmu ikut melambat."),
            _S(scene="belt_on", p=(0.5, 1.0), badge="GAYA ±1/4", ptr="GAYA TURUN", cam="push_in",
               text="Gayanya tinggal seperempat.", sfx=("click", 0.45)),
            _S(scene="boundary", badge="PERKIRAAN", ptr="ASUMSI", cam="orbit", boundary=True,
               text="Catatan: perkiraan kasar."),
            _S(scene="closing", badge="KLIK!", ptr="SABUK", cam="dutch", closing=True,
               text="Klik dua detik, tubuhmu tertahan."),
            _S(scene="poll", badge="KAMU YANG MANA?", ptr="", cam="stage",
               text="Kamu yang mana?", sfx=("pop", 0.3)),
            _S(scene="cta", badge="KIRIM KE TEMANMU", ptr="", cam="stage",
               text="Kirim ke temanmu. Ingat,"),
        ],
    },
    "KT-N3": {
        "hook_banner": "HP DILARANG, PELAKUNYA LAIN",
        "sub": "SAINS & SURVIVAL",
        "accent": "#FB923C",
        "bg": ((0.05, 0.04, 0.05), (0.18, 0.15, 0.12)),
        "title": "Larangan HP di SPBU: Hampir 200 Kebakaran, Pelakunya Listrik Statis dari Tubuhmu #Shorts",
        "cta_question": "Menurutmu, mana yang lebih berbahaya di SPBU? (MAIN HP vs MASUK MOBIL)",
        "reference": ("Petroleum Equipment Institute (PEI) — Stop Static: hampir 200 insiden kebakaran saat isi BBM terkait "
                      "listrik statis, tidak satu pun terdokumentasi akibat ponsel; aturan: matikan mesin, jangan merokok, "
                      "jangan masuk kembali ke kendaraan saat mengisi. FCC: tidak ada insiden terdokumentasi akibat ponsel. "
                      "Perhitungan kami: kapasitansi tubuh ±150 pF, ±15 kV, energi nyala minimum uap bensin ±0,2 mJ."),
        "tags": ["Knot Theory", "SPBU", "listrik statis", "HP di SPBU", "isi bensin", "mitos", "sains", "survival", "shorts indonesia"],
        "shots": [
            _S(scene="spbu_fire", badge="API DI POMPA", ptr="", cam="push_in",
               text="Isi bensin, masuk mobil sebentar. Lalu api.", sfx=("flame", 0.8)),
            _S(scene="no_phone", badge="DILARANG MAIN HP", ptr="STIKER", cam="track", whip=True,
               text="Semua takut main HP di SPBU."),
            _S(scene="search_cases", badge="KAMI CARI KASUSNYA", ptr="ARSIP BERITA", cam="crane_down",
               text="Kami cari kasusnya."),
            _S(scene="pei_report", badge="±200 KEBAKARAN", ptr="LAPORAN PEI", cam="orbit",
               text="PEI mencatat hampir 200 kebakaran."),
            _S(scene="phone_zero", badge="DARI HP: 0", ptr="HP", cam="push_in",
               text="Dari HP? Nol kasus.", sfx=("ding", 0.4)),
            _S(scene="static_reveal", badge="LISTRIK STATIS", ptr="TUBUHMU", cam="dutch",
               text="Pelakunya: listrik statis tubuhmu.", sfx=("zap", 0.4)),
            _S(scene="enter_car", badge="MASUK MOBIL", ptr="PINTU", cam="pov",
               text="Saat menunggu, kamu masuk mobil."),
            _S(scene="rub_seat", badge="GESEKAN", ptr="JOK", cam="push_in",
               text="Jaketmu bergesekan dengan jok."),
            _S(scene="volts", badge="±15.000 VOLT", ptr="TEGANGAN", cam="hero_low", whip=True,
               text="Tubuhmu menyimpan belasan ribu volt.", sfx=("riser", 0.5)),
            _S(scene="touch_nozzle", badge="PEGANG NOSEL", ptr="NOSEL", cam="crane_up",
               text="Kamu keluar, memegang nosel,"),
            _S(scene="zap_fire", badge="UAP MENYALA", ptr="PERCIKAN", cam="crash_zoom", whip=True,
               text="zap. Uap bensin menyala.", sfx=("impact", 0.7)),
            _S(scene="calc_energy", p=(0.0, 0.5), badge="HITUNGAN KAMI", ptr="PERCIKANMU", cam="top_down",
               text="Bisakah dicegah? Percikanmu 17 milijoule."),
            _S(scene="calc_energy", p=(0.5, 1.0), badge="CUKUP 0,2 mJ", ptr="UAP BENSIN", cam="orbit",
               text="Uap bensin cukup 0,2."),
            _S(scene="ratio_80", badge="80 KALI", ptr="80x", cam="hero_low",
               text="Itu 80 kali lebih dari cukup."),
            _S(scene="touch_metal", badge="SENTUH LOGAM DULU", ptr="BODI MOBIL", cam="track",
               text="Sentuh logam mobil dulu.", sfx=("click", 0.45)),
            _S(scene="stay_out", badge="JANGAN MASUK", ptr="PINTU", cam="crane_down",
               text="Jangan masuk mobil saat mengisi."),
            _S(scene="boundary", badge="HP TETAP DILARANG", ptr="LENGAH", cam="track", boundary=True,
               text="HP tetap dilarang: bikin lengah."),
            _S(scene="closing", badge="BAHAYA DI TUBUHMU", ptr="MUATAN", cam="pull_reveal", closing=True,
               text="Bahayanya ada di tubuhmu."),
            _S(scene="poll", badge="MENURUTMU?", ptr="", cam="stage",
               text="Menurutmu?", sfx=("pop", 0.3)),
            _S(scene="cta", badge="SIMPAN VIDEO INI", ptr="", cam="stage",
               text="Simpan video ini. Karena di SPBU,"),
        ],
    },
}

RECIPE = {"poll": "ab_poll_stage", "cta": "cta_white_stage"}


def _register() -> None:
    for ep_id in V13_ORDER:
        v9s.SCENE_META[ep_id] = {
            name: {"recipe": RECIPE.get(name, "lidi_story"), "ptr": sc["ptr"], "hero": sc["hero"]}
            for name, sc in SCENES[ep_id].items()
        }
        v9s.STORY[ep_id] = STORY[ep_id]
        ep = v9s._build_episode(ep_id)
        for sh, st in zip(ep["shots"], STORY[ep_id]["shots"]):
            sh["sfx"] = list(st["sfx"]) if st.get("sfx") else None
        ep["story_version"] = "v13_lidi_sains_survival"
        ep["hook_formula"] = HOOK_FORMULA[ep_id]
        ep["original_analysis"] = ORIGINAL_ANALYSIS[ep_id]
        v9s.V9_EPISODES[ep_id] = ep
        if ep_id not in v9s.V9_EPISODE_ORDER:
            v9s.V9_EPISODE_ORDER.append(ep_id)


_register()
V13_EPISODES = {ep: v9s.V9_EPISODES[ep] for ep in V13_ORDER}
MAX_CHARS_V13 = 600


def verify() -> dict:
    saved = list(v9s.V9_EPISODE_ORDER)
    v9s.V9_EPISODE_ORDER[:] = V13_ORDER
    try:
        rep = v9s.verify_scripts(check_objects=False)
    finally:
        v9s.V9_EPISODE_ORDER[:] = saved
    for ep_id in V13_ORDER:
        n = len(v9s.full_narration_text(ep_id))
        pk = [sh["sfx"] for sh in V13_EPISODES[ep_id]["shots"] if sh.get("sfx")]
        tot = sum(s for _, s in pk)
        assert n <= MAX_CHARS_V13, f"{ep_id}: {n} chars > {MAX_CHARS_V13}"
        assert 5 <= len(pk) <= 8 and 3.5 <= tot <= 6.0, f"{ep_id}: pockets {len(pk)} / {tot:.1f}s"
        objs = set()
        for sh in V13_EPISODES[ep_id]["shots"]:
            objs |= set(sh["objects"])
        rep[ep_id]["pockets"] = f"{len(pk)} ({tot:.2f}s)"
        rep[ep_id]["narrated_objects"] = len(objs)
    return rep


if __name__ == "__main__":
    for k, v in verify().items():
        print(f"{k}: {v['shots']} shots | {v['chars']} chars | pockets={v['pockets']} | narrated objs={v['narrated_objects']} | "
              f"cam distinct={v['cam']['distinct_moves']} ext={v['cam']['extreme_shots']} whips={v['cam']['whips']} | hook: {v['hook']}")
