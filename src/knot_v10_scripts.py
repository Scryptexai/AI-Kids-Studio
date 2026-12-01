"""
Knot Theory V10 — Set B "Cuaca ekstrem" hot-hook Shorts (`src/knot_v10_scripts.py`)

Same format and rules as V9 (`src/knot_v9_scripts.py`): danger in frame 1, <= 5-word banner, 30-45 s, 20+ shots,
50+ distinct 3D objects, protagonist "kamu", rising tension -> 3D reveal -> fix -> spoken accuracy boundary ->
closing line -> A/B comment poll -> WHITE SUBSCRIBE button + loop line flowing into the hook. No "Oh, jadi".

News context (1 Des 2026): BMKG warns of heavy rain, lightning and strong wind 1-7 Dec (bibit siklon); DIY had
dozens of fallen trees, damaged power lines and the Gajahwong overflow on 30 Nov. Scenes stay generic (no victims,
no real locations).

  KT-W1 Petir: berteduh di bawah pohon (pohon tertinggi -> streamer -> side flash + arus tanah; mobil/bangunan;
        jongkok bukan pengaman; tunggu 30 menit)
  KT-W2 Genangan + kabel putus (cincin tegangan, tegangan langkah, jangan menolong dengan tangan; PLN 123)
  KT-W3 Pohon roboh tanpa ditebang (tajuk = layar, batang = tuas, tanah basah melepas akar, batang keropos;
        4 tanda pohon rawan; jauhi saat angin kencang)

Registers into the V9 tables (`knot_v9_scripts.STORY` / `V9_EPISODES`) so the V9 audio prep, director, density QA,
phone check and manifest tools run unchanged. Import this module BEFORE `src.knot_v9_director`.
"""

from __future__ import annotations

import src.knot_v10_scenes  # noqa: F401  (registers KT-W1..W3 builders + SCENE_META)
import src.knot_v9_scripts as v9s

V10_ORDER = ["KT-W1", "KT-W2", "KT-W3"]

_S = dict

STORY: dict[str, dict] = {
    # =========================================================================================
    # KT-W1 — Petir: kamu berteduh di bawah pohon
    # =========================================================================================
    "KT-W1": {
        "hook_banner": "JANGAN DI BAWAH POHON!",
        "sub": "BAHAYA PETIR",
        "accent": "#A78BFA",
        "bg": ((0.05, 0.06, 0.14), (0.28, 0.3, 0.45)),
        "title": "Hujan Petir, Kamu Berteduh di Bawah Pohon — Ini Kenapa Itu Tempat Terburuk #Shorts",
        "cta_question": "Jujur, kamu pernah berteduh di bawah pohon saat petir? (PERNAH vs TIDAK PERNAH)",
        "reference": "NOAA/NWS Lightning Safety — side flash & ground current; BMKG — imbauan keselamatan petir; aturan 30 menit setelah guntur terakhir.",
        "tags": ["Knot Theory", "petir", "bahaya petir", "berteduh di bawah pohon", "musim hujan", "keselamatan", "edukasi sains", "shorts indonesia"],
        "shots": [
            _S(scene="tree_shelter", badge="BERTEDUH DI POHON?", ptr="KAMU DI BAWAH POHON", cam="hero_low",
               text="Hujan petir. Kamu berteduh di bawah pohon."),
            _S(scene="leaves_dry", badge="TERASA AMAN", ptr="DAUN LEBAT", cam="pov", whip=True,
               text="Rasanya aman."),
            _S(scene="field_wide", badge="PALING TINGGI", ptr="POHON SENDIRIAN", cam="crane_down",
               text="Tapi pohonmu paling tinggi."),
            _S(scene="cloud_charge", badge="AWAN MENGISI MUATAN", ptr="AWAN BADAI", cam="dutch",
               text="Di atas, awan mengisi muatan."),
            _S(scene="cloud_cut", badge="KITA BELAH AWANNYA", ptr="DALAM AWAN", cam="pull_reveal", whip=True,
               text="Kita belah awannya."),
            _S(scene="ice_collide", badge="ES BERTABRAKAN", ptr="BUTIRAN ES", cam="macro",
               text="Es bertabrakan, memisahkan muatan."),
            _S(scene="charge_layers", badge="NEGATIF vs POSITIF", ptr="MUATAN BERLAWANAN", cam="orbit",
               text="Awan negatif, tanah positif."),
            _S(scene="leader_step", badge="PETIR MENCARI JALAN", ptr="LIDAH PETIR", cam="push_in",
               text="Petir turun mencari jalan."),
            _S(scene="streamer_tree", badge="POHON MENJEMPUT", ptr="PERCIKAN DARI PUCUK", cam="track",
               text="Pucuk pohon menjemputnya."),
            _S(scene="strike", badge="DISAMBAR!", ptr="SAMBARAN", cam="crash_zoom", whip=True,
               text="Pohonmu disambar!"),
            _S(scene="trunk_current", badge="ARUS LEWAT BATANG", ptr="BATANG BASAH", cam="macro",
               text="Arus turun lewat batang."),
            _S(scene="side_flash", badge="LONCAT KE TUBUHMU", ptr="SAMBARAN SAMPING", cam="hero_low",
               text="Arus melompat ke tubuhmu."),
            _S(scene="ground_ripple", badge="ARUS MENYEBAR", ptr="ARUS DI TANAH", cam="top_down",
               text="Sisanya menyebar di tanah."),
            _S(scene="step_voltage", badge="KAKI TERBUKA LEBAR", ptr="BEDA TEGANGAN", cam="crane_up",
               text="Kaki terbuka? Arus naik di satu kaki,"),
            _S(scene="heart_path", badge="LEWAT JANTUNG", ptr="JALUR ARUS", cam="orbit",
               text="lewat jantung, turun di kaki lain."),
            _S(scene="fix_building", badge="1. MASUK BANGUNAN", ptr="BANGUNAN BERATAP", cam="pov", whip=True,
               text="Yang benar: masuk bangunan."),
            _S(scene="car_cage", badge="2. MOBIL BERATAP LOGAM", ptr="ARUS DI KULIT MOBIL", cam="track",
               text="Atau mobil beratap logam: arus lewat bodinya,"),
            _S(scene="tire_myth", badge="BUKAN KARENA BAN", ptr="BAN KARET", cam="macro",
               text="bukan karena ban karet."),
            _S(scene="open_field", badge="3. JAUHI POHON TINGGI", ptr="JAUHI YANG TINGGI", cam="crane_down",
               text="Di lapangan? Jauhi pohon tinggi."),
            _S(scene="crouch", badge="JONGKOK, KAKI RAPAT", ptr="KAKI RAPAT", cam="hero_low",
               text="Jongkok, kaki rapat, tutup telinga."),
            _S(scene="crouch", p=(0.5, 1.0), badge="BUKAN PENGAMAN", ptr="TETAP BERISIKO", cam="orbit",
               text="Jongkok pun tak membuatmu aman.", boundary=True),
            _S(scene="wait_30", badge="TUNGGU 30 MENIT", ptr="SETELAH GUNTUR TERAKHIR", cam="track",
               text="Tunggu tiga puluh menit setelah guntur terakhir.", boundary=True),
            _S(scene="field_wide", p=(0.6, 1.0), badge="POHON MENARIK PETIR", ptr="INGAT INI", cam="crane_up",
               text="Ingat: pohon menarik petir, bukan melindungimu.", closing=True),
            _S(scene="poll", badge="KAMU PILIH MANA?", ptr="", cam="stage",
               text="Pernah berteduh di bawah pohon?"),
            _S(scene="cta", badge="TOMBOL PUTIH!", ptr="", cam="stage",
               text="Tekan tombol putih. Karena sore nanti,"),
        ],
    },
    # =========================================================================================
    # KT-W2 — Genangan biasa, ada kabel putus di dalamnya (tegangan langkah)
    # =========================================================================================
    "KT-W2": {
        "hook_banner": "ADA KABEL DI GENANGAN!",
        "sub": "LISTRIK DI AIR",
        "accent": "#FACC15",
        "bg": ((0.05, 0.08, 0.12), (0.3, 0.38, 0.45)),
        "title": "Genangan Biasa, Ada Kabel Putus di Dalamnya — Jangan Melangkah Lebar #Shorts",
        "cta_question": "Di jalan dekat rumahmu ada kabel menjuntai rendah? (ADA vs TIDAK ADA)",
        "reference": "PLN — imbauan keselamatan listrik saat banjir & kabel putus (Contact Center PLN 123); OSHA/utility safety — step potential, jarak aman ±10 m.",
        "tags": ["Knot Theory", "kabel putus", "genangan listrik", "tersengat listrik", "banjir", "keselamatan listrik", "edukasi sains", "shorts indonesia"],
        "shots": [
            _S(scene="puddle_wire", badge="KABEL DI GENANGAN!", ptr="KABEL PUTUS", cam="hero_low",
               text="Genangan biasa. Ada kabel putus di dalamnya."),
            _S(scene="wire_snap", badge="ANGIN SEMALAM", ptr="KABEL TERPUTUS", cam="dutch", whip=True,
               text="Angin semalam memutus kabel."),
            _S(scene="street_walk", badge="KAMU MAU LEWAT", ptr="KAMU", cam="crane_down",
               text="Kamu mau menyeberanginya."),
            _S(scene="quiet_water", badge="TAK ADA PERCIKAN", ptr="AIR TENANG", cam="macro",
               text="Tak ada percikan, tak ada bunyi."),
            _S(scene="water_cut", badge="KITA LIHAT ARUSNYA", ptr="ARUS DI AIR", cam="pull_reveal", whip=True,
               text="Kita lihat arusnya."),
            _S(scene="voltage_rings", badge="CINCIN TEGANGAN", ptr="UJUNG KABEL", cam="top_down",
               text="Tegangan tertinggi di ujung kabel,"),
            _S(scene="rings_fade", badge="MAKIN JAUH MAKIN TURUN", ptr="TEGANGAN TURUN", cam="orbit",
               text="lalu turun, cincin demi cincin."),
            _S(scene="wide_step", badge="LANGKAH LEBAR", ptr="DUA CINCIN BERBEDA", cam="track",
               text="Melangkah lebar, kakimu di dua cincin."),
            _S(scene="leg_path", badge="ARUS LEWAT KAKI", ptr="ARUS NAIK & TURUN", cam="macro",
               text="Beda tegangan mendorong arus ke kakimu."),
            _S(scene="fall", badge="OTOT KAKU!", ptr="JATUH KE AIR", cam="crash_zoom", whip=True,
               text="Otot kaku. Kamu jatuh ke air."),
            _S(scene="body_bridge", badge="LEWAT DADA", ptr="TUBUH MENYENTUH BANYAK CINCIN", cam="crane_up",
               text="Kini arus melewati dadamu."),
            _S(scene="helper", badge="PENOLONG IKUT TERSENGAT", ptr="TANGAN MENARIK", cam="hero_low",
               text="Temanmu menarikmu. Ia ikut tersengat."),
            _S(scene="fix_stop", badge="1. BERHENTI", ptr="LIHAT KABELNYA", cam="pov", whip=True,
               text="Yang benar: lihat kabel? Berhenti."),
            _S(scene="fix_distance", badge="2. JAUH 10 METER", ptr="JARAK AMAN", cam="top_down",
               text="Jaga jarak sepuluh meter."),
            _S(scene="fix_shuffle", badge="3. SERET KAKI RAPAT", ptr="KAKI TAK BERPISAH", cam="macro",
               text="Terlanjur dekat? Seret kaki rapat,"),
            _S(scene="fix_shuffle", p=(0.5, 1.0), badge="LANGKAH KECIL", ptr="MENJAUH PELAN", cam="track",
               text="langkah kecil menjauh."),
            _S(scene="fix_call", badge="4. TELEPON PLN 123", ptr="PLN 123", cam="orbit",
               text="Telepon PLN satu dua tiga."),
            _S(scene="fix_noTouch", badge="JANGAN SENTUH KORBAN", ptr="TUNGGU LISTRIK PADAM", cam="hero_low",
               text="Jangan sentuh korban sebelum listrik padam."),
            _S(scene="boundary", badge="TIDAK SEMUA BERTEGANGAN", ptr="KABEL TELEPON / INTERNET", cam="crane_down",
               text="Tak semua kabel jatuh bertegangan.", boundary=True),
            _S(scene="boundary", p=(0.5, 1.0), badge="ANGGAP SEMUA BERBAHAYA", ptr="TAK BISA DIBEDAKAN", cam="push_in",
               text="Tak bisa dibedakan, jadi anggap semua berbahaya.", boundary=True),
            _S(scene="puddle_wire", p=(0.6, 1.0), badge="TENANG ≠ AMAN", ptr="INGAT INI", cam="crane_up",
               text="Ingat: genangan yang tenang bisa paling berbahaya.", closing=True),
            _S(scene="poll", badge="KAMU PILIH MANA?", ptr="", cam="stage",
               text="Di jalanmu ada kabel menjuntai rendah?"),
            _S(scene="cta", badge="TOMBOL PUTIH!", ptr="", cam="stage",
               text="Tekan tombol putih. Karena besok pagi,"),
        ],
    },
    # =========================================================================================
    # KT-W3 — Pohon besar ini roboh tanpa ditebang
    # =========================================================================================
    "KT-W3": {
        "hook_banner": "ROBOH TANPA DITEBANG!",
        "sub": "POHON TUMBANG",
        "accent": "#4ADE80",
        "bg": ((0.06, 0.1, 0.08), (0.36, 0.46, 0.42)),
        "title": "Pohon Besar Ini Roboh Tanpa Ditebang — Kenali 4 Tanda Pohon Rawan Tumbang #Shorts",
        "cta_question": "Di dekat rumahmu ada pohon besar yang miring? (ADA vs TIDAK ADA)",
        "reference": "ISA (International Society of Arboriculture) — tree risk assessment; BPBD/BMKG — imbauan angin kencang & pohon tumbang; mekanika: gaya angin pada tajuk × lengan = momen di pangkal.",
        "tags": ["Knot Theory", "pohon tumbang", "angin kencang", "cuaca ekstrem", "musim hujan", "keselamatan", "edukasi sains", "shorts indonesia"],
        "shots": [
            _S(scene="tree_fall", badge="ROBOH SENDIRI!", ptr="POHON TUMBANG", cam="hero_low",
               text="Pohon besar ini roboh tanpa ditebang."),
            _S(scene="parked_moto", badge="MOTORMU DI BAWAHNYA", ptr="MOTORMU", cam="pov", whip=True,
               text="Motormu terparkir di bawahnya."),
            _S(scene="tree_healthy", badge="KELIHATAN SEHAT", ptr="DAUN HIJAU", cam="crane_down",
               text="Daunnya hijau, batangnya besar."),
            _S(scene="wind_gust", badge="ANGIN KENCANG", ptr="HEMBUSAN ANGIN", cam="dutch",
               text="Lalu angin kencang datang."),
            _S(scene="sail_crown", badge="TAJUK = LAYAR", ptr="TAJUK MENANGKAP ANGIN", cam="orbit",
               text="Tajuknya menangkap angin seperti layar."),
            _S(scene="lever", badge="BATANG = TUAS", ptr="LENGAN TUAS", cam="pull_reveal", whip=True,
               text="Batangnya jadi tuas raksasa."),
            _S(scene="torque_base", badge="GAYA MENUMPUK", ptr="PANGKAL BATANG", cam="macro",
               text="Gaya menumpuk di pangkal."),
            _S(scene="soil_cut", badge="KITA BELAH TANAHNYA", ptr="AKAR DI TANAH", cam="pull_reveal",
               text="Di bawah tanah,"),
            _S(scene="roots_wet", badge="TANAH LEMBEK", ptr="TANAH JENUH AIR", cam="macro",
               text="hujan melembekkan tanahnya."),
            _S(scene="roots_slip", badge="CENGKERAMAN LEPAS", ptr="AKAR TERGELINCIR", cam="push_in",
               text="Cengkeraman akar melemah."),
            _S(scene="hollow_trunk", badge="KEROPOS DI DALAM", ptr="BATANG BERONGGA", cam="track",
               text="Ada pula yang keropos."),
            _S(scene="topple", badge="AKAR TERCABUT!", ptr="TERJUNGKAL", cam="crash_zoom", whip=True,
               text="Satu hembusan lagi, tercabut!"),
            _S(scene="fall_zone", badge="JANGKAUAN = TINGGINYA", ptr="ZONA JATUH", cam="top_down",
               text="Jatuhnya sejauh tinggi pohon."),
            _S(scene="signs_intro", badge="POHON MEMBERI TANDA", ptr="PERHATIKAN", cam="crane_up",
               text="Pohon rawan memberi tanda."),
            _S(scene="sign_lean", badge="1. MAKIN MIRING", ptr="BATANG MIRING", cam="dutch",
               text="Satu: makin hari makin miring."),
            _S(scene="sign_roots", badge="2. AKAR TERANGKAT", ptr="TANAH RETAK DI PANGKAL", cam="hero_low",
               text="Dua: akar terangkat, tanah retak."),
            _S(scene="sign_hollow", badge="3. BERONGGA / JAMUR", ptr="JAMUR & RONGGA", cam="macro",
               text="Tiga: batang berongga atau berjamur."),
            _S(scene="sign_deadwood", badge="4. DAHAN MATI", ptr="DAHAN KERING", cam="orbit",
               text="Empat: dahan mati di tajuk."),
            _S(scene="fix_park", badge="JANGAN PARKIR DI BAWAH", ptr="ZONA AMAN", cam="pov", whip=True,
               text="Saat angin kencang, jangan parkir di bawahnya."),
            _S(scene="fix_report", badge="LAPOR UNTUK DIPANGKAS", ptr="PETUGAS MEMANGKAS", cam="track",
               text="Laporkan untuk dipangkas."),
            _S(scene="boundary", badge="YANG SEHAT PUN BISA", ptr="DAHAN PATAH", cam="crane_down",
               text="Tapi pohon sehat pun bisa patah.", boundary=True),
            _S(scene="boundary", p=(0.5, 1.0), badge="JAUHI SEMUA POHON BESAR", ptr="SAAT ANGIN KENCANG", cam="push_in",
               text="Saat angin ekstrem, jauhi semua pohon besar.", boundary=True),
            _S(scene="tree_healthy", p=(0.6, 1.0), badge="TAK SELALU TERLIHAT SAKIT", ptr="INGAT INI", cam="crane_up",
               text="Ingat: yang roboh tak selalu terlihat sakit.", closing=True),
            _S(scene="poll", badge="KAMU PILIH MANA?", ptr="", cam="stage",
               text="Ada pohon miring di dekatmu?"),
            _S(scene="cta", badge="TOMBOL PUTIH!", ptr="", cam="stage",
               text="Tekan tombol putih. Karena sore ini,"),
        ],
    },
}


def _register() -> None:
    for ep_id in V10_ORDER:
        v9s.STORY[ep_id] = STORY[ep_id]
        ep = v9s._build_episode(ep_id)
        ep["story_version"] = "v10_weather_set_b"
        v9s.V9_EPISODES[ep_id] = ep
    for ep_id in V10_ORDER:
        if ep_id not in v9s.V9_EPISODE_ORDER:
            v9s.V9_EPISODE_ORDER.append(ep_id)


_register()
V10_EPISODES = {ep: v9s.V9_EPISODES[ep] for ep in V10_ORDER}


def verify(check_objects: bool = False) -> dict:
    """Run the V9 script gate (shots, chars, banned phrases, hook, boundary, closing, poll + CTA, camera plan)."""
    saved = list(v9s.V9_EPISODE_ORDER)
    v9s.V9_EPISODE_ORDER[:] = V10_ORDER
    try:
        return v9s.verify_scripts(check_objects=check_objects)
    finally:
        v9s.V9_EPISODE_ORDER[:] = saved


if __name__ == "__main__":
    import sys
    for k, v in verify(check_objects="--objects" in sys.argv).items():
        c = v["cam"]
        print(f"{k}: {v['shots']} shots | {v['chars']} chars | objects={v['unique_objects']} | cam moves={c['distinct_moves']} "
              f"extreme={c['extreme_shots']} whips={c['whips']} | hook: {v['hook']}")
