"""
Knot Theory V11 — pro/kontra hot-hook Shorts (`src/knot_v11_scripts.py`)

Research: `docs/RISET_HOOK_PRO_KONTRA_V11.md`. Same gate as V9/V10 (danger in frame 1, <= 5-word banner, 30-45 s,
20+ shots, 50+ distinct 3D objects, spoken accuracy boundary, closing line, A/B poll, WHITE SUBSCRIBE + loop line,
no "Oh, jadi"), plus the V11 pro/kontra structure with a NEUTRAL narrator:

  HOOK (0-3 s) -> TARUHAN (3-8 s) -> PRO, 2-3 arguments (8-18 s) -> KONTRA, equally strong (18-28 s)
  -> engineering TWIST (28-36 s) -> boundary (36-40 s) -> closing + binary poll + loop (40-45 s)

The narrator only concludes the engineering fact; the policy choice is left to the poll. Ethics guardrails: no
politicians/parties, no religious verdicts, no practical politics, sourceable numbers, deaths handled respectfully.

  KT-K1 Zero ODOL       hook formula Angka-Kontra       "Muatan dua kali lipat. Jalan rusak 16 kali."
  KT-K2 Sound horeg     hook formula Skenario-Konflik   "135 desibel. Gentengmu ikut bergetar."
  KT-K3 PLTN            hook formula Klaim-Tanya        "Reaktor nuklir di negeri gempa. Setuju?"

Registers into the V9 tables (`knot_v9_scripts.STORY` / `V9_EPISODES`). Import this module BEFORE
`src.knot_v9_director`.
"""

from __future__ import annotations

import src.knot_v11_scenes  # noqa: F401  (registers KT-K1..K3 builders + SCENE_META)
import src.knot_v9_scripts as v9s

V11_ORDER = ["KT-K1", "KT-K2", "KT-K3"]
HOOK_FORMULA = {"KT-K1": "Angka-Kontra", "KT-K2": "Skenario-Konflik", "KT-K3": "Klaim-Tanya"}

_S = dict

STORY: dict[str, dict] = {
    # =========================================================================================
    # KT-K1 — Zero ODOL: hukum pangkat empat
    # =========================================================================================
    "KT-K1": {
        "hook_banner": "2X BERAT, 16X RUSAK",
        "sub": "PRO-KONTRA ODOL",
        "accent": "#F59E0B",
        "bg": ((0.07, 0.05, 0.03), (0.42, 0.32, 0.18)),
        "title": "Truk ODOL: Muatan 2x Lipat, Jalan Rusak 16x — Kamu Dukung Zero ODOL? #Shorts",
        "cta_question": "Zero ODOL berlaku 1 Januari 2027, kamu pilih mana? (DUKUNG ZERO ODOL vs TUNDA DULU)",
        "reference": ("AASHO Road Test 1958-1960 (hukum pangkat empat beban gandar); Korlantas ETLE HUB 11 Sep-8 Okt 2026 "
                      "(47.361 truk kelebihan muatan); Kemenhub — kebijakan Zero ODOL 1 Januari 2027; Bappenas — kontribusi "
                      "ODOL pada kecelakaan; estimasi biaya perbaikan jalan ±Rp41 triliun/tahun."),
        "tags": ["Knot Theory", "ODOL", "zero ODOL", "truk ODOL", "jalan rusak", "pro kontra", "teknik sipil", "edukasi sains", "shorts indonesia"],
        "shots": [
            _S(scene="truck_hook", badge="MUATAN 2X LIPAT", ptr="TRUK ODOL", cam="hero_low",
               text="Muatan dua kali lipat. Jalan rusak 16 kali."),
            _S(scene="etle_gantry", badge="47 RIBU TRUK", ptr="KAMERA ETLE", cam="pov", whip=True,
               text="Sebulan: 47 ribu truk kelebihan muatan."),
            _S(scene="deadline", badge="1 JANUARI 2027", ptr="TANPA TOLERANSI", cam="crane_down",
               text="Mulai 2027, tanpa toleransi."),
            _S(scene="versus", badge="SIAPA YANG BENAR?", ptr="PRO vs KONTRA", cam="dutch",
               text="Sopir protes. Siapa benar?"),
            _S(scene="road_damage", badge="PRO: JALAN HANCUR", ptr="JALAN BERLUBANG", cam="top_down", whip=True,
               text="Kubu pro: jalan cepat hancur."),
            _S(scene="repair_cost", badge="Rp41 TRILIUN/TAHUN", ptr="BIAYA PERBAIKAN", cam="orbit",
               text="Perbaikannya 41 triliun setahun."),
            _S(scene="accident_share", badge="±10% KECELAKAAN", ptr="TERKAIT ODOL", cam="push_in",
               text="Sepersepuluh kecelakaan terkait ODOL."),
            _S(scene="driver_ticket", badge="KONTRA: SOPIR DITILANG", ptr="SOPIR", cam="track", whip=True,
               text="Kubu kontra: sopir ditilang, pemilik aman."),
            _S(scene="driver_wage", badge="±Rp200 RIBU SEKALI JALAN", ptr="UPAH SOPIR", cam="macro",
               text="Upah sopir cuma dua ratus ribu."),
            _S(scene="more_trucks", badge="TRUK HARUS DITAMBAH", ptr="MUATAN DIBAGI", cam="crane_up",
               text="Muatan dikurangi, truk ditambah."),
            _S(scene="price_up", badge="HARGA IKUT NAIK?", ptr="HARGA BARANG", cam="dutch",
               text="Harga barang bisa naik."),
            _S(scene="road_cut", badge="KITA BELAH JALANNYA", ptr="LAPISAN JALAN", cam="pull_reveal", whip=True,
               text="Kita belah jalannya."),
            _S(scene="axle_press", badge="BEBAN PER SUMBU", ptr="SUMBU RODA", cam="macro",
               text="Perusaknya: beban tiap sumbu."),
            _S(scene="power_law", badge="HUKUM PANGKAT EMPAT", ptr="2X BEBAN = 16X RUSAK", cam="orbit",
               text="Beban dua kali, rusak enam belas kali."),
            _S(scene="ten_percent", badge="+10% BEBAN = +46%", ptr="KERUSAKAN", cam="push_in",
               text="Lebih 10 persen? Rusak naik 46 persen."),
            _S(scene="tridem", badge="LEBIH BANYAK SUMBU", ptr="TIGA SUMBU", cam="track",
               text="Tambah sumbu, jalan lebih awet."),
            _S(scene="axle_not_driver", badge="SUMBU, BUKAN SOPIR", ptr="YANG DIHUKUM FISIKA", cam="hero_low",
               text="Fisika menghukum sumbu, bukan sopir."),
            _S(scene="boundary", badge="DATA UJI 1958", ptr="UJI JALAN AASHO", cam="crane_down",
               text="Tapi itu data uji tahun lima puluhan.", boundary=True),
            _S(scene="boundary", p=(0.5, 1.0), badge="PANGKAT 2 SAMPAI 4", ptr="STUDI MODERN", cam="top_down",
               text="Studi baru: pangkatnya dua sampai empat.", boundary=True),
            _S(scene="versus", p=(0.6, 1.0), badge="SIAPA MENANGGUNG?", ptr="INTINYA", cam="crane_up",
               text="Intinya: siapa menanggung biayanya?", closing=True),
            _S(scene="poll", badge="KAMU PILIH MANA?", ptr="", cam="stage",
               text="Zero ODOL: dukung atau tunda?"),
            _S(scene="cta", badge="TOMBOL PUTIH!", ptr="", cam="stage",
               text="Tekan tombol putih. Karena di jalanmu,"),
        ],
    },
    # =========================================================================================
    # KT-K2 — Sound horeg: desibel itu logaritmik
    # =========================================================================================
    "KT-K2": {
        "hook_banner": "135 DESIBEL DEPAN RUMAH",
        "sub": "PRO-KONTRA SOUND HOREG",
        "accent": "#F472B6",
        "bg": ((0.07, 0.03, 0.08), (0.36, 0.18, 0.4)),
        "title": "Sound Horeg 135 Desibel di Depan Rumah — Larang Total atau Atur Desibel? #Shorts",
        "cta_question": "Sound horeg sebaiknya bagaimana? (LARANG TOTAL vs ATUR DESIBEL)",
        "reference": ("NIOSH/WHO — batas paparan bising 85 dBA selama 8 jam, laju tukar 3 dB; pengukuran MUI Jember (>100 dB "
                      "di 10 m, 80-90 dB di 40 m); SE Bersama Jatim 6 Agustus 2025 (batas karnaval 85 dBA); SE Wali Kota "
                      "Malang 22/2026; kebijakan Kota Batu (toleransi 100 dB); pemberitaan Agustus 2026."),
        "tags": ["Knot Theory", "sound horeg", "desibel", "kebisingan", "karnaval", "pro kontra", "fisika bunyi", "edukasi sains", "shorts indonesia"],
        "shots": [
            _S(scene="horeg_hook", badge="135 DESIBEL", ptr="GENTENGMU", cam="crash_zoom",
               text="135 desibel. Gentengmu ikut bergetar."),
            _S(scene="window_buzz", badge="KACA BERDENGUNG", ptr="JENDELA", cam="macro", whip=True,
               text="Kaca jendela berdengung."),
            _S(scene="tower_tall", badge="SETINGGI RUMAH", ptr="MENARA SPEAKER", cam="hero_low",
               text="Menara speaker setinggi rumah."),
            _S(scene="versus", badge="SIAPA YANG BENAR?", ptr="PRO vs KONTRA", cam="dutch",
               text="Warga terbelah. Siapa benar?"),
            _S(scene="crowd_dance", badge="PRO: HIBURAN RAKYAT", ptr="WARGA BERJOGET", cam="crane_down", whip=True,
               text="Kubu pro: hiburan rakyat murah."),
            _S(scene="economy", badge="ADA YANG CARI MAKAN", ptr="PEDAGANG & KRU", cam="track",
               text="Kru dan pedagang hidup dari sini."),
            _S(scene="ear_cut", badge="KONTRA: TELINGA", ptr="GENDANG TELINGA", cam="pull_reveal", whip=True,
               text="Kubu kontra: telinga punya batas."),
            _S(scene="db_meter", badge="AMAN: 85 dB, 8 JAM", ptr="BATAS AMAN", cam="push_in",
               text="Aman: 85 desibel, delapan jam."),
            _S(scene="gapura_hit", badge="3 NYAWA DI KARNAVAL", ptr="GAPURA", cam="hero_low",
               text="Agustus lalu, tiga nyawa melayang."),
            _S(scene="city_rules", badge="MALANG vs BATU", ptr="ATURAN BERBEDA", cam="top_down",
               text="Malang melarang, Batu membatasi."),
            _S(scene="log_ruler", badge="BUKAN SKALA BIASA", ptr="SKALA DESIBEL", cam="pull_reveal", whip=True,
               text="Tapi desibel bukan skala biasa."),
            _S(scene="energy_x10", badge="+10 dB = 10X ENERGI", ptr="ENERGI BUNYI", cam="crane_up",
               text="Naik 10 desibel, energi sepuluh kali."),
            _S(scene="energy_100k", badge="100.000X LIPAT", ptr="135 vs 85 dB", cam="orbit",
               text="135 lawan 85? Seratus ribu kali."),
            _S(scene="halving", badge="+3 dB = SEPARUH WAKTU", ptr="WAKTU AMAN", cam="macro",
               text="Naik tiga desibel, waktu aman separuh."),
            _S(scene="safe_15", badge="100 dB = 15 MENIT", ptr="WAKTU AMAN", cam="push_in",
               text="100 desibel? Aman cuma 15 menit."),
            _S(scene="bass_wave", badge="BASS 3-7 METER", ptr="PANJANG GELOMBANG", cam="track",
               text="Gelombang bass tiga sampai tujuh meter,"),
            _S(scene="tile_resonance", badge="GENTENG BERESONANSI", ptr="GENTENG", cam="dutch",
               text="seukuran rumah. Genteng beresonansi."),
            _S(scene="distance", badge="JARAK MENENTUKAN", ptr="JARAK DARI SPEAKER", cam="crane_down",
               text="Tapi jarak menentukan.", boundary=True),
            _S(scene="distance", p=(0.5, 1.0), badge="10 m vs 40 m", ptr="TURUN DRASTIS", cam="top_down",
               text="Di 10 meter lewat 100, di 40 meter sekitar 85.", boundary=True),
            _S(scene="versus", p=(0.6, 1.0), badge="BERAPA DESIBEL?", ptr="INTINYA", cam="crane_up",
               text="Intinya: berapa desibel, seberapa dekat?", closing=True),
            _S(scene="poll", badge="KAMU PILIH MANA?", ptr="", cam="stage",
               text="Larang total, atau atur desibel?"),
            _S(scene="cta", badge="TOMBOL PUTIH!", ptr="", cam="stage",
               text="Tekan tombol putih. Karena malam ini,"),
        ],
    },
    # =========================================================================================
    # KT-K3 — PLTN di negeri gempa
    # =========================================================================================
    "KT-K3": {
        "hook_banner": "NUKLIR DI NEGERI GEMPA?",
        "sub": "PRO-KONTRA PLTN",
        "accent": "#22D3EE",
        "bg": ((0.03, 0.06, 0.09), (0.16, 0.34, 0.42)),
        "title": "Reaktor Nuklir di Negeri Gempa — Yang Gagal di Fukushima Bukan Reaktornya #Shorts",
        "cta_question": "PLTN pertama di Indonesia, kamu? (SETUJU vs TOLAK)",
        "reference": ("IAEA & laporan NAIIC — kronologi Fukushima Daiichi 2011 (reaktor shutdown otomatis, tsunami merendam "
                      "generator diesel cadangan); NEI — satu pelet uranium ≈ satu ton batu bara; Kompas 2 Des 2026 — rencana "
                      "SMR 2x250 MW mulai 2032, kandidat Babel & Kalbar, perpres NEPIO belum terbit."),
        "tags": ["Knot Theory", "PLTN", "nuklir", "reaktor nuklir", "Fukushima", "pro kontra", "energi", "edukasi sains", "shorts indonesia"],
        "shots": [
            _S(scene="reactor_quake", badge="NUKLIR + GEMPA?", ptr="REAKTOR NUKLIR", cam="dutch",
               text="Reaktor nuklir di negeri gempa. Setuju?"),
            _S(scene="plan_map", badge="RENCANA 2032", ptr="KANDIDAT LOKASI", cam="crane_down", whip=True,
               text="PLTN pertama direncanakan 2032."),
            _S(scene="versus", badge="SOLUSI ATAU BOM WAKTU?", ptr="PRO vs KONTRA", cam="push_in",
               text="Solusi, atau bom waktu?"),
            _S(scene="coal_plant", badge="PRO: GANTI BATU BARA", ptr="PLTU BATU BARA", cam="crane_up", whip=True,
               text="Kubu pro: ganti batu bara."),
            _S(scene="zero_carbon", badge="NYARIS NOL EMISI", ptr="TANPA ASAP KARBON", cam="orbit",
               text="Nyaris tanpa emisi karbon."),
            _S(scene="fuel_pellet", badge="1 PELET = 1 TON", ptr="PELET URANIUM", cam="macro",
               text="Satu pelet setara satu ton batu bara."),
            _S(scene="ring_of_fire", badge="KONTRA: CINCIN API", ptr="JALUR GEMPA", cam="top_down", whip=True,
               text="Kubu kontra: kita di cincin api."),
            _S(scene="tsunami", badge="FUKUSHIMA 2011", ptr="TSUNAMI", cam="crash_zoom",
               text="Fukushima 2011: gempa, lalu tsunami."),
            _S(scene="waste_cask", badge="LIMBAH RIBUAN TAHUN", ptr="LIMBAH RADIOAKTIF", cam="push_in",
               text="Limbahnya radioaktif ribuan tahun."),
            _S(scene="cost_delay", badge="MAHAL & MOLOR", ptr="BIAYA PROYEK", cam="orbit",
               text="Mahal, dan sering molor."),
            _S(scene="reactor_cut", badge="APA YANG GAGAL?", ptr="DALAM REAKTOR", cam="pull_reveal", whip=True,
               text="Apa yang sebenarnya gagal?"),
            _S(scene="scram", badge="MATI OTOMATIS", ptr="BATANG KENDALI", cam="macro",
               text="Saat gempa, reaktor mati otomatis."),
            _S(scene="decay_heat", badge="MASIH PANAS", ptr="PANAS SISA", cam="crane_up",
               text="Tapi bahan bakar tetap panas."),
            _S(scene="pumps", badge="POMPA BUTUH LISTRIK", ptr="GENERATOR CADANGAN", cam="track",
               text="Pompanya butuh generator cadangan."),
            _S(scene="gen_flood", badge="GENERATOR TERENDAM", ptr="POMPA BERHENTI", cam="hero_low",
               text="Tsunami merendam generatornya."),
            _S(scene="overheat", badge="INTI KEPANASAN", ptr="BAHAN BAKAR", cam="push_in",
               text="Pompa berhenti, inti kepanasan."),
            _S(scene="passive_cool", badge="TANPA POMPA", ptr="PENDINGIN PASIF", cam="crane_up",
               text="Desain baru: dingin tanpa pompa."),
            _S(scene="babel_low", badge="BABEL: GEMPA RENDAH", ptr="BANGKA BELITUNG", cam="top_down",
               text="Babel juga zona gempa rendah."),
            _S(scene="boundary", badge="BELUM FINAL", ptr="LOKASI & TEKNOLOGI", cam="crane_down",
               text="Tapi lokasi dan teknologinya belum final.", boundary=True),
            _S(scene="boundary", p=(0.5, 1.0), badge="PERPRES DITUNGGU", ptr="LEMBAGA PELAKSANA", cam="dutch",
               text="Perpres lembaganya pun belum terbit.", boundary=True),
            _S(scene="passive_cool", p=(0.6, 1.0), badge="PENDINGIN TETAP JALAN", ptr="INTINYA", cam="orbit",
               text="Kuncinya: pendingin jalan saat listrik padam.", closing=True),
            _S(scene="poll", badge="KAMU PILIH MANA?", ptr="", cam="stage",
               text="PLTN pertama: setuju atau tolak?"),
            _S(scene="cta", badge="TOMBOL PUTIH!", ptr="", cam="stage",
               text="Tekan tombol putih. Sekali lagi,"),
        ],
    },
}


def _register() -> None:
    for ep_id in V11_ORDER:
        v9s.STORY[ep_id] = STORY[ep_id]
        ep = v9s._build_episode(ep_id)
        ep["story_version"] = "v11_prokontra"
        ep["hook_formula"] = HOOK_FORMULA[ep_id]
        v9s.V9_EPISODES[ep_id] = ep
    for ep_id in V11_ORDER:
        if ep_id not in v9s.V9_EPISODE_ORDER:
            v9s.V9_EPISODE_ORDER.append(ep_id)


_register()
V11_EPISODES = {ep: v9s.V9_EPISODES[ep] for ep in V11_ORDER}


def verify(check_objects: bool = False) -> dict:
    """Run the V9 script gate (shots, chars, banned phrases, hook, boundary, closing, poll + CTA, camera plan)."""
    saved = list(v9s.V9_EPISODE_ORDER)
    v9s.V9_EPISODE_ORDER[:] = V11_ORDER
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
