"""
Knot Theory V9 — HOT-hook Shorts with the cinematic Camera Grammar (`src/knot_v9_scripts.py`)

Same story rules as V8 (`src/knot_v8_scripts.py`): danger on screen in frame 1, <= 5-word scroll-stopper,
30-45 s, 20+ shots minimum, 50+ distinct 3D objects, protagonist "kamu", rising tension, reveal, fix,
spoken accuracy boundary, A/B comment trigger, WHITE SUBSCRIBE button, loop line back into the hook,
NO "Oh, jadi".

V9 adds an explicit camera move per shot (`cam=`, see `src/knot_camera_grammar.py`), optional `whip=True`
whip-pan entries and `cam_anchor` (protagonist object id) for over-the-shoulder shots.

Episodes (replace the remaining V5 "Oh, jadi" Shorts KT-R04/R05/R06):
  KT-H06 Longsor: hujan semalam, lereng retak (air pori menghilangkan gesekan; 4 tanda; evakuasi)
  KT-H07 HP dicas di bawah bantal (panas terkurung -> separator menyusut -> thermal runaway)
  KT-H08 Mobil tercebur: jangan pecahkan kaca depan (laminasi vs tempered; sabuk-kaca-anak-keluar)
"""

from __future__ import annotations

import re

from src.knot_camera_grammar import validate_cam_plan
from src.knot_v9_scenes import SCENE_META

V9_EPISODE_ORDER = ["KT-H06", "KT-H07", "KT-H08"]
MIN_SHOTS = 20          # minimum, not a target
MIN_OBJECTS = 50
HOOK_MAX_CHARS = 48
MAX_CHARS = 800         # ~45 s after VO tightening
BANNER_MAX_WORDS = 5
BANNED_PHRASES = (
    "oh, jadi", "oh jadi", "tahukah kamu", "pernahkah kamu", "di video ini", "mari kita", "batas akurasi",
    "halo semua", "kali ini kita",
)

_S = dict

STORY: dict[str, dict] = {
    # =========================================================================================
    # KT-H06 — Longsor: hujan semalam, lereng di atas rumahmu retak (lereng generik, tanpa lokasi korban)
    # =========================================================================================
    "KT-H06": {
        "hook_banner": "LERENG MULAI RETAK!",
        "sub": "WASPADA LONGSOR",
        "accent": "#F59E0B",
        "bg": ((0.2, 0.24, 0.3), (0.62, 0.68, 0.74)),
        "title": "Hujan Semalam, Lereng di Atas Rumahmu Retak — Ini yang Terjadi di Dalam Tanah #Shorts",
        "cta_question": "Di dekat rumahmu ada lereng? (ADA, PERNAH LIHAT RETAK vs AMAN, TANAH DATAR)",
        "reference": "BNPB & PVMBG (Badan Geologi) — panduan kesiapsiagaan gerakan tanah; prinsip tegangan efektif / tekanan air pori (mekanika tanah).",
        "tags": ["Knot Theory", "longsor", "tanda tanda longsor", "musim hujan", "gerakan tanah", "mitigasi bencana", "edukasi sains", "shorts indonesia"],
        "shots": [
            _S(scene="slope_crack", p=(0.0, 1.0), badge="LERENG RETAK!", ptr="RETAKAN DI ATAS RUMAH", cam="hero_low",
               text="Hujan semalam. Lereng di atas rumahmu retak."),
            _S(scene="crack_close", p=(0.0, 1.0), badge="MAKIN LEBAR", ptr="RETAKAN MELEBAR", cam="macro", whip=True,
               text="Pagi ini, retakannya melebar."),
            _S(scene="slope_calm", p=(0.0, 1.0), badge="BERTAHUN-TAHUN DIAM", ptr="LERENG YANG SAMA", cam="crane_down",
               text="Bertahun-tahun, ia diam."),
            _S(scene="rain_night", p=(0.0, 1.0), badge="SATU MALAM HUJAN", ptr="HUJAN DERAS", cam="dutch",
               text="Kenapa sekarang bergerak?"),
            _S(scene="soil_cut", p=(0.0, 1.0), badge="KITA BELAH TANAHNYA", ptr="LAPISAN TANAH", cam="pull_reveal", whip=True,
               text="Kita belah tanahnya."),
            _S(scene="grains", p=(0.0, 0.5), badge="BUTIRAN SALING KUNCI", ptr="GESEKAN ANTARBUTIR", cam="macro",
               text="Butiran tanah saling mengunci."),
            _S(scene="grains", p=(0.5, 1.0), badge="SEDIKIT AIR = LENGKET", ptr="AIR TIPIS MEREKATKAN", cam="orbit",
               text="Sedikit air malah merekatkannya."),
            _S(scene="pores_fill", p=(0.0, 1.0), badge="PORI PENUH AIR", ptr="AIR HUJAN MERESAP", cam="push_in",
               text="Tapi hujan deras mengisi semua pori."),
            _S(scene="grains_push", p=(0.0, 1.0), badge="AIR MENDORONG", ptr="TEKANAN AIR PORI", cam="macro",
               text="Air mendorong butiran saling menjauh."),
            _S(scene="weight_scale", p=(0.0, 1.0), badge="GESEKAN MELEMAH", ptr="TANAH MAKIN BERAT", cam="track",
               text="Gesekan hilang. Tanah makin berat."),
            _S(scene="slip_plane", p=(0.0, 1.0), badge="BIDANG GELINCIR", ptr="LAPISAN LICIN", cam="crane_up",
               text="Satu lapisan jadi bidang gelincir."),
            _S(scene="slide", p=(0.0, 1.0), badge="MELUNCUR!", ptr="LERENG AMBRUK", cam="crash_zoom", whip=True,
               text="Lereng pun meluncur, dalam detik."),
            _S(scene="signs_intro", p=(0.0, 1.0), badge="LERENG MEMBERI TANDA", ptr="PERHATIKAN INI", cam="top_down",
               text="Untungnya, lereng memberi tanda."),
            _S(scene="sign_crack", p=(0.0, 1.0), badge="1. RETAKAN BARU", ptr="TANAH & TEMBOK RETAK", cam="macro",
               text="Satu: retakan baru."),
            _S(scene="sign_spring", p=(0.0, 1.0), badge="2. MATA AIR KERUH", ptr="AIR KERUH DI KAKI LERENG", cam="hero_low",
               text="Dua: mata air keruh."),
            _S(scene="sign_tilt", p=(0.0, 1.0), badge="3. POHON & TIANG MIRING", ptr="TIANG MIRING", cam="dutch",
               text="Tiga: pohon dan tiang miring."),
            _S(scene="sign_door", p=(0.0, 1.0), badge="4. PINTU MACET", ptr="KUSEN BERUBAH BENTUK", cam="ots", cam_anchor="family_father",
               text="Empat: pintu tiba-tiba macet."),
            _S(scene="evac_start", p=(0.0, 1.0), badge="JANGAN TUNGGU REDA", ptr="SATU TANDA = KELUAR", cam="pov", whip=True,
               text="Satu tanda saat hujan? Jangan tunggu reda."),
            _S(scene="evac_route", p=(0.0, 1.0), badge="MENJAUH DARI JALUR", ptr="KE TANAH STABIL", cam="top_down",
               text="Ajak keluarga menjauh dari jalur lereng."),
            _S(scene="bpbd_check", p=(0.0, 0.5), badge="BELUM TENTU LONGSOR", ptr="RETAK BISA DARI HAL LAIN", cam="orbit",
               text="Tapi retak tak selalu berarti longsor.", boundary=True),
            _S(scene="bpbd_check", p=(0.5, 1.0), badge="LAPOR BPBD", ptr="PETUGAS MEMERIKSA", cam="track",
               text="Minta BPBD memeriksanya.", boundary=True),
            _S(scene="slope_crack", p=(0.6, 1.0), badge="KAMU BERGERAK DULUAN", ptr="INGAT INI", cam="crane_up",
               text="Ingat: lereng memberi tanda, kamu bergerak duluan.", closing=True),
            _S(scene="poll", p=(0.0, 1.0), badge="KAMU PILIH MANA?", ptr="", cam="stage",
               text="Di dekat rumahmu ada lereng?"),
            _S(scene="cta", p=(0.0, 1.0), badge="TOMBOL PUTIH!", ptr="", cam="stage",
               text="Tekan tombol putih. Karena malam ini hujan lagi,"),
        ],
    },
    # =========================================================================================
    # KT-H07 — HP dicas di bawah bantal (thermal runaway sel litium-ion)
    # =========================================================================================
    "KT-H07": {
        "hook_banner": "JANGAN DI BAWAH BANTAL!",
        "sub": "BAHAYA BATERAI",
        "accent": "#EF4444",
        "bg": ((0.06, 0.07, 0.16), (0.3, 0.32, 0.5)),
        "title": "HP-mu Dicas di Bawah Bantal, Kamu Tertidur — Ini yang Terjadi di Dalam Baterainya #Shorts",
        "cta_question": "Jujur, kamu biasa ngecas HP di mana? (DI KASUR / BANTAL vs DI MEJA)",
        "reference": "CPSC & UL Standards — lithium-ion battery safety; Battery University — thermal runaway; panduan keselamatan pengisian daya produsen ponsel.",
        "tags": ["Knot Theory", "hp meledak", "baterai lithium", "ngecas hp", "thermal runaway", "keselamatan rumah", "edukasi sains", "shorts indonesia"],
        "shots": [
            _S(scene="pillow_phone", p=(0.0, 1.0), badge="DI BAWAH BANTAL", ptr="HP SEDANG DICAS", cam="push_in",
               text="HP-mu dicas di bawah bantal. Kamu tertidur."),
            _S(scene="pillow_heat", p=(0.0, 1.0), badge="JAM 2 PAGI", ptr="BANTAL MULAI HANGAT", cam="top_down", whip=True,
               text="Jam dua pagi, bantal menghangat."),
            _S(scene="phone_desk", p=(0.0, 1.0), badge="NGECAS = PANAS", ptr="BATERAI & CHIP PENGISI", cam="orbit",
               text="Mengisi daya menghasilkan panas."),
            _S(scene="heat_escape", p=(0.0, 1.0), badge="PANAS LEPAS KE UDARA", ptr="UDARA MENDINGINKAN", cam="crane_up",
               text="Biasanya panas lepas ke udara."),
            _S(scene="pillow_trap", p=(0.0, 1.0), badge="BANTAL = SELIMUT PANAS", ptr="PANAS TERKURUNG", cam="macro",
               text="Tapi bantal adalah selimut panas."),
            _S(scene="thermo_rise", p=(0.0, 1.0), badge="SUHU TERUS NAIK", ptr="TERMOMETER", cam="hero_low",
               text="Panas terkurung, suhu naik terus."),
            _S(scene="battery_cut", p=(0.0, 1.0), badge="KITA BELAH BATERAINYA", ptr="SEL LITIUM-ION", cam="pull_reveal", whip=True,
               text="Kita belah baterainya."),
            _S(scene="layers", p=(0.0, 1.0), badge="ANODA & KATODA", ptr="LAPISAN BERJAJAR", cam="track",
               text="Anoda dan katoda berjajar rapat."),
            _S(scene="separator", p=(0.0, 1.0), badge="LEBIH TIPIS DARI RAMBUT", ptr="PEMISAH (SEPARATOR)", cam="macro",
               text="Pemisahnya lebih tipis dari rambut."),
            _S(scene="electrolyte", p=(0.0, 1.0), badge="CAIRAN MUDAH TERBAKAR", ptr="ELEKTROLIT", cam="orbit",
               text="Semua terendam cairan mudah terbakar."),
            _S(scene="separator_shrink", p=(0.0, 1.0), badge="PEMISAH MENYUSUT", ptr="CELAH MENGECIL", cam="push_in",
               text="Kepanasan, pemisah itu menyusut."),
            _S(scene="short_spark", p=(0.0, 1.0), badge="KORSLETING!", ptr="KUTUB BERTEMU", cam="crash_zoom", whip=True,
               text="Kutub bertemu. Korsleting!"),
            _S(scene="runaway_chain", p=(0.0, 1.0), badge="REAKSI BERANTAI", ptr="PANAS → KORSLETING → PANAS", cam="track",
               text="Panas memicu korsleting baru."),
            _S(scene="swell", p=(0.0, 1.0), badge="BATERAI MENGGEMBUNG", ptr="SEL GEMBUNG", cam="hero_low",
               text="Baterai menggembung,"),
            _S(scene="vent_fire", p=(0.0, 1.0), badge="GAS & API", ptr="GAS MENYEMBUR", cam="dutch",
               text="menyembur gas, lalu menyala."),
            _S(scene="bed_smoke", p=(0.0, 1.0), badge="DI BAWAH KEPALAMU", ptr="ASAP DARI BANTAL", cam="crane_down",
               text="Tepat di bawah kepalamu."),
            _S(scene="fix_table", p=(0.0, 1.0), badge="1. CAS DI MEJA", ptr="PERMUKAAN KERAS", cam="orbit", whip=True,
               text="Yang benar: cas di meja."),
            _S(scene="fix_clear", p=(0.0, 1.0), badge="2. JAUHKAN DARI KASUR", ptr="BANTAL, KASUR, SELIMUT", cam="top_down",
               text="Jauhkan dari bantal dan kasur."),
            _S(scene="fix_charger", p=(0.0, 1.0), badge="3. CHARGER LAYAK", ptr="CHARGER & KABEL BAGUS", cam="macro",
               text="Pakai charger dan kabel yang layak."),
            _S(scene="protect_chip", p=(0.0, 1.0), badge="ADA PELINDUNG SUHU", ptr="CHIP PELINDUNG", cam="pull_reveal",
               text="Tapi HP modern punya pelindung suhu.", boundary=True),
            _S(scene="risk_factors", p=(0.0, 1.0), badge="RISIKO NAIK JIKA…", ptr="CHARGER ABAL-ABAL / GEMBUNG", cam="track",
               text="Risiko naik bila charger abal-abal atau baterai gembung.", boundary=True),
            _S(scene="fix_table", p=(0.6, 1.0), badge="HP BUTUH BERNAPAS", ptr="INGAT INI", cam="crane_up",
               text="Ingat: HP yang dicas butuh bernapas.", closing=True),
            _S(scene="poll", p=(0.0, 1.0), badge="KAMU PILIH MANA?", ptr="", cam="stage",
               text="Jujur, kamu biasa ngecas di mana?"),
            _S(scene="cta", p=(0.0, 1.0), badge="TOMBOL PUTIH!", ptr="", cam="stage",
               text="Tekan tombol putih. Karena malam ini,"),
        ],
    },
    # =========================================================================================
    # KT-H08 — Mobil tercebur: jangan pecahkan kaca depan (kaca laminasi vs tempered)
    # =========================================================================================
    "KT-H08": {
        "hook_banner": "JANGAN KACA DEPAN!",
        "sub": "SELAMAT DARI MOBIL",
        "accent": "#22D3EE",
        "bg": ((0.04, 0.16, 0.24), (0.3, 0.55, 0.66)),
        "title": "Mobilmu Tercebur, Jangan Pecahkan Kaca Depan — Ini Jalan Keluar yang Benar #Shorts",
        "cta_question": "Kamu tahu kaca samping mobilmu jenis apa? (TAHU, SUDAH CEK vs BELUM PERNAH CEK)",
        "reference": "NHTSA & ANSI Z26.1 — automotive safety glazing (laminated vs tempered); Univ. of Manitoba (G. Giesbrecht) — vehicle submersion escape: Seatbelt, Window, Children, Out.",
        "tags": ["Knot Theory", "mobil tercebur", "kaca mobil", "kaca tempered", "kaca laminasi", "keselamatan berkendara", "edukasi sains", "shorts indonesia"],
        "shots": [
            _S(scene="car_plunge", p=(0.0, 1.0), badge="MOBIL TERCEBUR!", ptr="AIR MASUK", cam="hero_low",
               text="Mobilmu tercebur. Jangan pecahkan kaca depan."),
            _S(scene="cabin_water", p=(0.0, 1.0), badge="AIR NAIK", ptr="AIR DI KAKIMU", cam="pov", whip=True,
               text="Air naik di kakimu."),
            _S(scene="door_pressure", p=(0.0, 1.0), badge="PINTU TERKUNCI AIR", ptr="TEKANAN AIR DARI LUAR", cam="track",
               text="Pintu tak terbuka, air menekannya."),
            _S(scene="hit_windshield", p=(0.0, 1.0), badge="PUKUL KACA DEPAN?", ptr="KACA DEPAN", cam="ots", cam_anchor="driver_kamu",
               text="Refleksmu: pukul kaca depan."),
            _S(scene="windshield_crack", p=(0.0, 1.0), badge="RETAK, TAPI UTUH", ptr="RETAK SARANG LABA-LABA", cam="macro", whip=True,
               text="Retak, tapi tidak pecah."),
            _S(scene="windshield_cut", p=(0.0, 1.0), badge="KENAPA BANDEL?", ptr="KACA DEPAN DIBELAH", cam="pull_reveal",
               text="Kenapa sebandel itu?"),
            _S(scene="laminated_layers", p=(0.0, 1.0), badge="KACA LAMINASI", ptr="KACA BERLAPIS", cam="orbit",
               text="Kaca depan adalah kaca laminasi."),
            _S(scene="laminated_explode", p=(0.0, 1.0), badge="KACA + PLASTIK + KACA", ptr="LAPISAN PLASTIK PVB", cam="macro",
               text="Dua kaca, plastik lengket di tengah."),
            _S(scene="pvb_hold", p=(0.0, 1.0), badge="SERPIHAN DITAHAN", ptr="PLASTIK MENAHAN BELING", cam="push_in",
               text="Plastik itu menahan semua serpihan."),
            _S(scene="crash_contrast", p=(0.0, 1.0), badge="TABRAKAN: BAGUS", ptr="TIDAK TERLEMPAR", cam="track",
               text="Bagus saat tabrakan, buruk untuk keluar."),
            _S(scene="side_glass", p=(0.0, 1.0), badge="KACA SAMPING: TEMPERED", ptr="KACA SAMPING", cam="crane_down", whip=True,
               text="Kaca samping berbeda: tempered."),
            _S(scene="stress_layers", p=(0.0, 1.0), badge="TEGANGAN TERKUNCI", ptr="LUAR DITEKAN, DALAM DITARIK", cam="macro",
               text="Luarnya ditekan, intinya ditarik."),
            _S(scene="corner_hit", p=(0.0, 1.0), badge="PUKUL SUDUTNYA", ptr="TITIK TAJAM DI SUDUT", cam="crash_zoom",
               text="Titik tajam di sudut, seluruh kaca rontok."),
            _S(scene="granules", p=(0.0, 1.0), badge="BUTIRAN KECIL", ptr="TIDAK SETAJAM BELING", cam="top_down",
               text="Jadi butiran kecil, tak setajam beling."),
            _S(scene="step_belt", p=(0.0, 1.0), badge="1. LEPAS SABUK", ptr="TOMBOL SABUK", cam="macro", whip=True,
               text="Urutannya: lepas sabuk pengaman."),
            _S(scene="step_window", p=(0.0, 1.0), badge="2. KACA SAMPING", ptr="BUKA / PECAHKAN SUDUTNYA", cam="ots", cam_anchor="driver_kamu",
               text="Buka atau pecahkan kaca samping."),
            _S(scene="step_kids", p=(0.0, 1.0), badge="3. ANAK DULUAN", ptr="ANAK KELUAR DULU", cam="hero_low",
               text="Keluarkan anak dulu, lalu kamu."),
            _S(scene="glass_hammer", p=(0.0, 1.0), badge="PEMECAH KACA", ptr="SIMPAN DI DEKAT KURSI", cam="orbit",
               text="Simpan pemecah kaca dekat kursimu."),
            _S(scene="laminated_side", p=(0.0, 1.0), badge="ADA YANG LAMINASI", ptr="KACA SAMPING LAMINASI", cam="pull_reveal",
               text="Tapi sebagian mobil baru berkaca samping laminasi.", boundary=True),
            _S(scene="glass_label", p=(0.0, 1.0), badge="CEK LABEL KACA", ptr="TULISAN KECIL DI POJOK", cam="macro",
               text="Cek tulisan kecil di pojok kacamu.", boundary=True),
            _S(scene="escape_side", p=(0.0, 1.0), badge="KELUAR LEWAT SAMPING", ptr="INGAT INI", cam="crane_up",
               text="Ingat: keluar lewat samping.", closing=True),
            _S(scene="poll", p=(0.0, 1.0), badge="KAMU PILIH MANA?", ptr="", cam="stage",
               text="Kaca samping mobilmu jenis apa?"),
            _S(scene="cta", p=(0.0, 1.0), badge="TOMBOL PUTIH!", ptr="", cam="stage",
               text="Tekan tombol putih. Karena kalau suatu saat,"),
        ],
    },
}


def _build_episode(ep_id: str) -> dict:
    st = STORY[ep_id]
    meta = SCENE_META[ep_id]
    shots = []
    for k, s in enumerate(st["shots"]):
        m = meta[s["scene"]]
        shots.append({
            "id": f"t{k + 1:02d}",
            "scene": s["scene"],
            "p_range": list(s.get("p", (0.0, 1.0))),
            "recipe": m["recipe"],
            "Badge": s["badge"],
            "text": s["text"],
            "ptr": (tuple(m["ptr"]), s["ptr"]) if s["ptr"] else (tuple(m["ptr"]), ""),
            "objects": list(m["hero"]),
            "boundary": bool(s.get("boundary", False)),
            "closing": bool(s.get("closing", False)),
            "cam": s.get("cam", "push_in"),
            "whip": bool(s.get("whip", False)),
            "cam_anchor": s.get("cam_anchor"),
        })
    ep = {k: v for k, v in st.items() if k != "shots"}
    ep["episode_id"] = ep_id
    ep["shots"] = shots
    ep["story_version"] = "v9_camera_grammar"
    return ep


V9_EPISODES: dict[str, dict] = {ep: _build_episode(ep) for ep in V9_EPISODE_ORDER}


def full_narration_text(ep_id: str) -> str:
    return " ".join(s["text"].strip() for s in V9_EPISODES[ep_id]["shots"])


def verify_scripts(check_objects: bool = False) -> dict[str, dict]:
    report = {}
    for ep_id in V9_EPISODE_ORDER:
        ep = V9_EPISODES[ep_id]
        shots = ep["shots"]
        txt = full_narration_text(ep_id)
        low = txt.lower()
        banned = [b for b in BANNED_PHRASES if b in low]
        hook = shots[0]["text"]
        assert len(shots) >= MIN_SHOTS, f"{ep_id}: {len(shots)} shots < minimum {MIN_SHOTS}"
        assert len(txt) <= MAX_CHARS, f"{ep_id}: {len(txt)} chars > {MAX_CHARS}"
        assert not banned, f"{ep_id}: banned phrase(s) {banned}"
        assert len(hook) <= HOOK_MAX_CHARS and re.search(r"[.!?]$", hook), f"{ep_id}: hook too long / incomplete: {hook!r}"
        assert len(ep["hook_banner"].split()) <= BANNER_MAX_WORDS, f"{ep_id}: banner > {BANNER_MAX_WORDS} words"
        assert any(s["boundary"] for s in shots), f"{ep_id}: missing accuracy-boundary shots"
        assert sum(s["closing"] for s in shots) == 1, f"{ep_id}: needs exactly one closing line"
        assert shots[-1]["recipe"] == "cta_white_stage" and shots[-2]["recipe"] == "ab_poll_stage"
        assert shots[-1]["text"].rstrip().endswith(","), f"{ep_id}: loop line must flow into the hook"
        cam = validate_cam_plan(ep_id, shots)
        uniq = None
        if check_objects:
            from src.knot_v9_scenes import episode_object_ids
            uniq = len(episode_object_ids(ep_id))
            assert uniq >= MIN_OBJECTS, f"{ep_id}: {uniq} unique objects < {MIN_OBJECTS}"
        report[ep_id] = {"shots": len(shots), "chars": len(txt), "hook": hook, "unique_objects": uniq, "cam": cam}
    return report


if __name__ == "__main__":
    import sys
    for k, v in verify_scripts(check_objects="--objects" in sys.argv).items():
        c = v["cam"]
        print(f"{k}: {v['shots']} shots | {v['chars']} chars | objects={v['unique_objects']} | cam moves={c['distinct_moves']} "
              f"extreme={c['extreme_shots']} whips={c['whips']} | hook: {v['hook']}")
