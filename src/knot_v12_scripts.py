"""
Knot Theory V12 remake of KT-K1..K3 (`src/knot_v12_scripts.py`)

Standards: `docs/STANDAR_V12_BENTUK_JELAS_DAN_JEDA.md` (recognisable models + SFX pockets, script <= 600 chars) and
`docs/KEPATUHAN_YPP_FACELESS_2026.md` (anti-template rules). The topics and the neutral pro/kontra stance stay the same as
V11 (user decision). What changes per the YPP rules:
  * every episode carries one ORIGINAL Knot Theory calculation ("Hitungan kami"), so the video is not just a re-read of
    the news:
      K1: same load spread over 2 vs 3 axles -> damage ~ n*(W/n)^4 = W^4/n^3 -> (2/3)^3 = 0.30 -> ~70 % less
      K2: 100 dB at 10 m, free field -6 dB per doubling -> 85 dB at 10*10^(15/20) = 56 m (MUI Jember: 80-90 dB at 40 m)
      K3: decay heat ~1-1.5 % of thermal power 1 h after shutdown; Fukushima units 2-3 = 2,381 MWt -> ~25-35 MW
  * signposts, closing words and CTA wording differ per episode (no two share "Kubu pro / Intinya / Tekan tombol putih")
  * titles do not reuse the "— Ini yang Terjadi" / "X atau Y?" patterns of the previous 10 uploads

Shots may carry `sfx=(key, seconds)` = a narration-free pocket after the line (`tools/prepare_v12_audio.py`).
Import order: this module imports `src.knot_v12_scenes` (which imports the V11 scenes and swaps in the V12 models).
"""

from __future__ import annotations

import importlib

import src.knot_v9_scripts as v9s

importlib.import_module("src.knot_v12_scenes")  # V12 models + rebuilt scenes for KT-K1..K3

V12_ORDER = ["KT-K1", "KT-K2", "KT-K3"]
HOOK_FORMULA = {"KT-K1": "Angka-Kontra", "KT-K2": "Skenario-Konflik", "KT-K3": "Klaim-Tanya"}
ORIGINAL_ANALYSIS = {
    "KT-K1": "Muatan sama di 2 vs 3 sumbu: kerusakan ~ W^4/n^3 -> (2/3)^3 = 0,30 -> turun ~70 %.",
    "KT-K2": "100 dB di 10 m, medan terbuka -6 dB per jarak 2x -> 85 dB baru di ~56 m (cocok dgn ukur MUI 80-90 dB di 40 m).",
    "KT-K3": "Panas peluruhan ~1-1,5 % daya termal sejam setelah padam; unit 2-3 Fukushima 2.381 MWt -> ~25-35 MW.",
}

_S = dict

STORY: dict[str, dict] = {
    "KT-K1": {
        "hook_banner": "2X BERAT, 16X RUSAK",
        "sub": "ZERO ODOL 2027",
        "accent": "#F59E0B",
        "bg": ((0.07, 0.05, 0.03), (0.42, 0.32, 0.18)),
        "title": "Zero ODOL 2027: Sopir Protes, Jalan Rusak 16x Lebih Cepat. Kamu Pihak Mana? #Shorts",
        "cta_question": "Zero ODOL mulai 1 Januari 2027. Pilihanmu? (DUKUNG vs TUNDA DULU)",
        "reference": ("AASHO Road Test 1958-1960 (hukum pangkat empat beban gandar); Korlantas ETLE 11 Sep-8 Okt 2026 "
                      "(47.361 truk kelebihan muatan); Kemenhub — Zero ODOL 1 Januari 2027; Bappenas — porsi ODOL dalam "
                      "kecelakaan; estimasi biaya perbaikan jalan ±Rp41 triliun/tahun."),
        "tags": ["Knot Theory", "ODOL", "zero ODOL", "truk ODOL", "jalan rusak", "beban sumbu", "teknik sipil", "edukasi sains", "shorts indonesia"],
        "shots": [
            _S(scene="truck_hook", badge="MUATAN 2X LIPAT", ptr="TRUK ODOL", cam="hero_low",
               text="Muatan dua kali. Jalan rusak 16 kali.", sfx=("air_brake", 0.7)),
            _S(scene="etle_gantry", badge="47 RIBU TRUK", ptr="KAMERA ETLE", cam="pov", whip=True,
               text="Sebulan, 47 ribu truk melanggar.", sfx=("shutter", 0.4)),
            _S(scene="deadline", badge="1 JANUARI 2027", ptr="TANPA TOLERANSI", cam="crane_down",
               text="2027: tanpa toleransi.", sfx=("tick_tock", 0.5)),
            _S(scene="versus", badge="ADIL ATAU TIDAK?", ptr="SETUJU vs MENOLAK", cam="dutch",
               text="Adilkah?"),
            _S(scene="road_damage", badge="SETUJU: JALAN HANCUR", ptr="JALAN BERLUBANG", cam="top_down", whip=True,
               text="Yang setuju: jalan cepat hancur."),
            _S(scene="repair_cost", badge="Rp41 TRILIUN/TAHUN", ptr="BIAYA PERBAIKAN", cam="orbit",
               text="Perbaikan: 41 triliun setahun.", sfx=("cash", 0.5)),
            _S(scene="driver_ticket", badge="MENOLAK: SOPIR DITILANG", ptr="SOPIR", cam="track", whip=True,
               text="Yang menolak: sopir ditilang, bos aman."),
            _S(scene="driver_wage", badge="±Rp200 RIBU SEKALI JALAN", ptr="UPAH SOPIR", cam="macro",
               text="Upahnya cuma 200 ribu."),
            _S(scene="more_trucks", badge="TRUK HARUS DITAMBAH", ptr="MUATAN DIBAGI", cam="crane_up",
               text="Truk harus ditambah."),
            _S(scene="road_cut", badge="KITA BELAH JALANNYA", ptr="LAPISAN JALAN", cam="pull_reveal", whip=True,
               text="Kita belah jalannya.", sfx=("riser", 0.6)),
            _S(scene="axle_press", badge="BEBAN PER SUMBU", ptr="SUMBU RODA", cam="macro",
               text="Perusaknya: beban per sumbu."),
            _S(scene="power_law", badge="2X BEBAN = 16X RUSAK", ptr="HUKUM PANGKAT EMPAT", cam="orbit",
               text="Dua kali beban, 16 kali rusak.", sfx=("impact", 0.6)),
            _S(scene="ten_percent", badge="+10% BEBAN = +46%", ptr="KERUSAKAN", cam="push_in",
               text="Lebih 10 persen? Rusak naik 46."),
            _S(scene="tridem", p=(0.0, 0.45), badge="HITUNGAN KAMI", ptr="2 SUMBU vs 3 SUMBU", cam="track",
               text="Hitungan kami: tiga sumbu,"),
            _S(scene="tridem", p=(0.55, 1.0), badge="RUSAK TURUN ±70%", ptr="MUATAN SAMA", cam="hero_low",
               text="rusak turun 70 persen.", sfx=("ding", 0.4)),
            _S(scene="boundary", badge="DATA UJI 1958", ptr="UJI JALAN AASHO", cam="crane_down",
               text="Tapi itu data lama.", boundary=True),
            _S(scene="boundary", p=(0.5, 1.0), badge="PANGKAT 2 SAMPAI 4", ptr="STUDI MODERN", cam="top_down",
               text="Studi baru: pangkat 2 sampai 4.", boundary=True),
            _S(scene="versus", p=(0.6, 1.0), badge="SIAPA MENANGGUNG?", ptr="PERTANYAANNYA", cam="crane_up",
               text="Jadi, siapa yang bayar?", closing=True),
            _S(scene="poll", badge="KAMU PILIH MANA?", ptr="", cam="stage",
               text="Dukung, atau tunda?", sfx=("pop", 0.3)),
            _S(scene="cta", badge="TOMBOL PUTIH!", ptr="", cam="stage",
               text="Tekan tombol putih. Karena di jalanmu,"),
        ],
    },
    "KT-K2": {
        "hook_banner": "135 DESIBEL DEPAN RUMAH",
        "sub": "HITUNG DESIBEL",
        "accent": "#F472B6",
        "bg": ((0.07, 0.03, 0.08), (0.36, 0.18, 0.4)),
        "title": "Sound Horeg 135 dB: Kami Hitung Jarak Aman dari Speakernya #Shorts",
        "cta_question": "Menurutmu sound horeg sebaiknya bagaimana? (LARANG TOTAL vs ATUR DESIBEL)",
        "reference": ("NIOSH/WHO — batas paparan 85 dBA selama 8 jam, laju tukar 3 dB; pengukuran MUI Jember (>100 dB di 10 m, "
                      "80-90 dB di 40 m); hukum kuadrat terbalik (-6 dB per jarak dua kali lipat, medan terbuka); SE Bersama "
                      "Jatim 6 Agustus 2025 (85 dBA); SE Wali Kota Malang 22/2026; kebijakan Kota Batu (100 dB); pemberitaan Agustus 2026."),
        "tags": ["Knot Theory", "sound horeg", "desibel", "kebisingan", "jarak aman", "fisika bunyi", "karnaval", "edukasi sains", "shorts indonesia"],
        "shots": [
            _S(scene="horeg_hook", badge="135 DESIBEL", ptr="GENTENGMU", cam="crash_zoom",
               text="135 desibel. Gentengmu ikut bergetar.", sfx=("bass_drop", 0.75)),
            _S(scene="tower_tall", badge="SETINGGI RUMAH", ptr="MENARA SPEAKER", cam="hero_low",
               text="Setinggi rumah."),
            _S(scene="versus", badge="WARGA TERBELAH", ptr="PRO vs KONTRA", cam="dutch",
               text="Warga terbelah."),
            _S(scene="crowd_dance", badge="PRO: HIBURAN RAKYAT", ptr="WARGA BERJOGET", cam="crane_down", whip=True,
               text="Pro: hiburan rakyat."),
            _S(scene="economy", badge="ADA YANG CARI MAKAN", ptr="PEDAGANG & KRU", cam="track",
               text="Pedagang ikut untung."),
            _S(scene="ear_cut", badge="KONTRA: TELINGA", ptr="GENDANG TELINGA", cam="pull_reveal", whip=True,
               text="Kontra: telinga punya batas."),
            _S(scene="db_meter", badge="AMAN: 85 dB, 8 JAM", ptr="BATAS AMAN", cam="push_in",
               text="Aman: 85 desibel, 8 jam."),
            _S(scene="gapura_hit", badge="3 NYAWA DI KARNAVAL", ptr="GAPURA", cam="hero_low",
               text="Agustus lalu, tiga nyawa melayang.", sfx=("soft_boom", 0.8)),
            _S(scene="city_rules", badge="MALANG vs BATU", ptr="ATURAN BERBEDA", cam="track",
               text="Malang larang, Batu batasi."),
            _S(scene="log_ruler", badge="BUKAN SKALA BIASA", ptr="SKALA DESIBEL", cam="pull_reveal", whip=True,
               text="Desibel bukan skala biasa.", sfx=("riser", 0.65)),
            _S(scene="energy_x10", badge="+10 dB = 10X ENERGI", ptr="ENERGI BUNYI", cam="crane_up",
               text="Naik 10 desibel, energi 10 kali."),
            _S(scene="energy_100k", badge="100.000X LIPAT", ptr="135 vs 85 dB", cam="orbit",
               text="135 lawan 85? 100 ribu kali.", sfx=("impact", 0.6)),
            _S(scene="safe_15", badge="100 dB = 15 MENIT", ptr="WAKTU AMAN", cam="push_in",
               text="100 desibel? 15 menit."),
            _S(scene="tile_resonance", badge="GENTENG BERESONANSI", ptr="GENTENG", cam="dutch",
               text="Genteng beresonansi.", sfx=("tile_rattle", 0.6)),
            _S(scene="distance", badge="HITUNGAN KAMI", ptr="100 dB DI 10 m", cam="crane_down",
               text="Hitungan kami: 100 di 10 meter,"),
            _S(scene="distance", p=(0.4, 0.8), badge="85 dB DI ±55 m", ptr="JARAK AMAN", cam="top_down",
               text="jadi 85 di 55 meter."),
            _S(scene="distance", p=(0.7, 1.0), badge="LAPANGAN TERBUKA", ptr="TEMBOK IKUT MEREDAM", cam="track",
               text="Di lapangan terbuka.", boundary=True),
            _S(scene="versus", p=(0.6, 1.0), badge="BERAPA DESIBEL?", ptr="SOALNYA", cam="crane_up",
               text="Jadi, seberapa keras?", closing=True),
            _S(scene="poll", badge="KAMU PILIH MANA?", ptr="", cam="stage",
               text="Larang, atau atur?", sfx=("pop", 0.3)),
            _S(scene="cta", badge="TOMBOL PUTIH!", ptr="", cam="stage",
               text="Subscribe. Karena malam ini,"),
        ],
    },
    "KT-K3": {
        "hook_banner": "NUKLIR DI NEGERI GEMPA?",
        "sub": "PLTN & FUKUSHIMA",
        "accent": "#22D3EE",
        "bg": ((0.03, 0.06, 0.09), (0.16, 0.34, 0.42)),
        "title": "PLTN Pertama Indonesia 2032: Apa yang Sebenarnya Gagal di Fukushima? #Shorts",
        "cta_question": "PLTN pertama di Indonesia, pilihanmu? (SETUJU vs TOLAK)",
        "reference": ("IAEA & laporan NAIIC — kronologi Fukushima Daiichi 2011 (reaktor shutdown otomatis, tsunami merendam "
                      "generator diesel cadangan); kurva panas peluruhan (±1-1,5 % daya termal sejam setelah padam), daya termal "
                      "unit 2-3 Fukushima Daiichi 2.381 MWt; NEI — satu pelet uranium ≈ satu ton batu bara; Kompas 2 Des 2026 — "
                      "rencana SMR 2x250 MW mulai 2032, kandidat Babel & Kalbar, perpres NEPIO belum terbit."),
        "tags": ["Knot Theory", "PLTN", "nuklir", "Fukushima", "panas peluruhan", "SMR", "energi", "edukasi sains", "shorts indonesia"],
        "shots": [
            _S(scene="reactor_quake", badge="NUKLIR + GEMPA?", ptr="REAKTOR NUKLIR", cam="dutch",
               text="Reaktor nuklir di negeri gempa?", sfx=("rumble", 0.7)),
            _S(scene="plan_map", badge="RENCANA 2032", ptr="KANDIDAT LOKASI", cam="crane_down", whip=True,
               text="PLTN pertama: 2032."),
            _S(scene="versus", badge="SOLUSI ATAU BOM WAKTU?", ptr="PENDUKUNG vs PENOLAK", cam="push_in",
               text="Solusi, atau bom waktu?"),
            _S(scene="coal_plant", badge="PENDUKUNG: GANTI PLTU", ptr="PLTU BATU BARA", cam="crane_up", whip=True,
               text="Pendukung: ganti batu bara."),
            _S(scene="fuel_pellet", badge="1 PELET = 1 TON", ptr="PELET URANIUM", cam="push_in",
               text="Satu pelet: satu ton batu bara.", sfx=("ding", 0.4)),
            _S(scene="ring_of_fire", badge="PENOLAK: CINCIN API", ptr="JALUR GEMPA", cam="top_down", whip=True,
               text="Penolak: cincin api."),
            _S(scene="tsunami", badge="FUKUSHIMA 2011", ptr="TSUNAMI", cam="crash_zoom",
               text="Fukushima: gempa, lalu tsunami.", sfx=("water_rush", 0.8)),
            _S(scene="waste_cask", badge="LIMBAH RIBUAN TAHUN", ptr="LIMBAH RADIOAKTIF", cam="push_in",
               text="Limbahnya radioaktif ribuan tahun."),
            _S(scene="reactor_cut", badge="APA YANG GAGAL?", ptr="DALAM REAKTOR", cam="pull_reveal", whip=True,
               text="Apa yang gagal?", sfx=("riser", 0.6)),
            _S(scene="scram", badge="MATI OTOMATIS", ptr="BATANG KENDALI", cam="macro",
               text="Reaktor mati otomatis."),
            _S(scene="decay_heat", badge="PANAS SISA", ptr="BAHAN BAKAR", cam="crane_up",
               text="Tapi panasnya tersisa."),
            _S(scene="decay_heat", p=(0.5, 1.0), badge="HITUNGAN KAMI: ±30 MW", ptr="SEJAM SETELAH PADAM", cam="push_in",
               text="Hitungan kami: puluhan megawatt."),
            _S(scene="pumps", badge="POMPA BUTUH LISTRIK", ptr="GENERATOR CADANGAN", cam="track",
               text="Pompanya butuh generator."),
            _S(scene="gen_flood", badge="GENERATOR TERENDAM", ptr="POMPA BERHENTI", cam="crane_down",
               text="Tsunami merendam generatornya.", sfx=("power_down", 0.8)),
            _S(scene="overheat", badge="INTI KEPANASAN", ptr="BAHAN BAKAR", cam="push_in",
               text="Pompa mati, inti kepanasan.", sfx=("alarm", 0.5)),
            _S(scene="passive_cool", badge="TANPA POMPA", ptr="PENDINGIN PASIF", cam="crane_up",
               text="Desain baru: tanpa pompa."),
            _S(scene="boundary", badge="BELUM FINAL", ptr="PERPRES DITUNGGU", cam="crane_down",
               text="Lokasi belum final.", boundary=True),
            _S(scene="passive_cool", p=(0.6, 1.0), badge="PENDINGIN TETAP JALAN", ptr="KUNCINYA", cam="orbit",
               text="Kuncinya: pendingin saat padam.", closing=True),
            _S(scene="poll", badge="KAMU PILIH MANA?", ptr="", cam="stage",
               text="Setuju, atau tolak?", sfx=("pop", 0.3)),
            _S(scene="cta", badge="TOMBOL PUTIH!", ptr="", cam="stage",
               text="Ikuti kami. Sekali lagi,"),
        ],
    },
}


def _register() -> None:
    for ep_id in V12_ORDER:
        v9s.STORY[ep_id] = STORY[ep_id]
        ep = v9s._build_episode(ep_id)
        for sh, st in zip(ep["shots"], STORY[ep_id]["shots"]):
            sh["sfx"] = list(st["sfx"]) if st.get("sfx") else None
        ep["story_version"] = "v12_bentuk_jelas_jeda_ypp"
        ep["hook_formula"] = HOOK_FORMULA[ep_id]
        ep["original_analysis"] = ORIGINAL_ANALYSIS[ep_id]
        v9s.V9_EPISODES[ep_id] = ep
        if ep_id not in v9s.V9_EPISODE_ORDER:
            v9s.V9_EPISODE_ORDER.append(ep_id)


_register()
V12_EPISODES = {ep: v9s.V9_EPISODES[ep] for ep in V12_ORDER}
MAX_CHARS_V12 = 600


def verify(check_objects: bool = False) -> dict:
    """V9 script gate + V12 budget (<= 600 chars, 5-8 SFX pockets totalling 3.5-6 s)."""
    saved = list(v9s.V9_EPISODE_ORDER)
    v9s.V9_EPISODE_ORDER[:] = V12_ORDER
    try:
        rep = v9s.verify_scripts(check_objects=check_objects)
    finally:
        v9s.V9_EPISODE_ORDER[:] = saved
    for ep_id in V12_ORDER:
        n = len(v9s.full_narration_text(ep_id))
        pk = [sh["sfx"] for sh in V12_EPISODES[ep_id]["shots"] if sh.get("sfx")]
        tot = sum(s for _, s in pk)
        assert n <= MAX_CHARS_V12, f"{ep_id}: {n} chars > {MAX_CHARS_V12}"
        assert 5 <= len(pk) <= 8 and 3.5 <= tot <= 6.0, f"{ep_id}: pockets {len(pk)} / {tot:.1f}s"
        rep[ep_id]["pockets"] = f"{len(pk)} ({tot:.1f}s)"
    return rep


if __name__ == "__main__":
    import sys
    for k, v in verify(check_objects="--objects" in sys.argv).items():
        print(f"{k}: {v['shots']} shots | {v['chars']} chars | pockets={v['pockets']} | objects={v['unique_objects']} | hook: {v['hook']}")
