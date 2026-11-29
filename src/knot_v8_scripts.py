"""
Knot Theory V8 — HOT-topic storytelling Shorts (`src/knot_v8_scripts.py`)

V8 rules (docs/IDEAS_V8_STRATEGI_VIRAL.md, "Filter 5 Detik" + V8.1 hook library):
  1. Benda yang dikenal orang Indonesia (wajan, tabung melon, mobil, bendungan, sekolah).
  2. Bahaya / keanehan / mitos dalam 2 detik — and it is ALREADY ON SCREEN in frame 1
     (shot 1 = the danger moment, no channel banner; only a <= 5-word scroll-stopper).
  3. Payoff that only 3D can show (cutaway, slow-motion physics, "what if").
  4. 30-45 s (target <= 780 narration chars), 20+ shots minimum (not a target), 50+ distinct 3D objects.
  5. Comment trigger from personal experience / debate (A/B card), WHITE SUBSCRIBE button,
     and a LOOP ending: the last spoken line flows straight back into the hook.
  Inherited V7 story rules: protagonist / "kamu", stakes, rising tension, reveal, resolution,
  NO "Oh, jadi ...", accuracy boundary spoken naturally ("Tapi ...", boundary=True -> amber HUD badge).

Each story shot points at a V8 scene builder (`src/knot_v8_scenes.py`, key `scene`) sampled over an
animation window `p` (0..1), so one scene can carry several story beats with continuous motion.
"""

from __future__ import annotations

import re

from src.knot_v8_scenes import SCENE_META

V8_EPISODE_ORDER = ["KT-H01", "KT-H02", "KT-H03", "KT-H04", "KT-H05"]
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
    # KT-H01 — Minyak terbakar disiram air (protagonis: "kamu" di dapur)
    # =========================================================================================
    "KT-H01": {
        "hook_banner": 'JANGAN SIRAM AIR!',
        "sub": 'KESELAMATAN DAPUR',
        "accent": '#F97316',
        "bg": ((0.3, 0.16, 0.1), (0.78, 0.52, 0.36)),
        "title": 'Wajan Minyakmu Terbakar, Kamu Siram Air — Ini yang Terjadi Sedetik Kemudian #Shorts',
        "cta_question": 'Jujur, refleks pertamamu dulu apa? (CARI TUTUP PANCI vs CARI GELAS AIR)',
        "reference": 'NFPA — Cooking Fire Safety; US Fire Administration — Grease fire guidance; sifat fisika uap air (ekspansi ±1.700x).',
        "tags": ['Knot Theory', 'minyak terbakar', 'kebakaran dapur', 'jangan siram air', 'keselamatan rumah', 'fisika sehari-hari', 'edukasi sains', 'shorts indonesia'],
        "shots": [
            _S(scene='wok_fire', p=(0.0, 1.0), badge='WAJAN TERBAKAR!', ptr='GELAS AIR DI TANGANMU',
               text='Wajan minyakmu terbakar. Kamu siram air.'),
            _S(scene='fireball', p=(0.0, 0.45), badge='BUM!', ptr='BOLA API',
               text='Sedetik kemudian, bum!'),
            _S(scene='fireball', p=(0.45, 1.0), badge='SAMPAI LANGIT-LANGIT', ptr='API MENJILAT PLAFON',
               text='Bola api menyembur ke langit-langit.'),
            _S(scene='kitchen_wide', p=(0.0, 1.0), badge='KOK BISA?', ptr='AIR = PEMADAM?',
               text='Kok air malah memperparah api?'),
            _S(scene='wok_rewind', p=(0.0, 1.0), badge='MUNDUR 2 DETIK', ptr='WAJAN MENYALA',
               text='Kita mundur dua detik.'),
            _S(scene='oil_thermo', p=(0.0, 1.0), badge='LEBIH DARI 300°C', ptr='MINYAK SUPER PANAS',
               text='Minyak yang menyala ini lebih dari tiga ratus derajat.'),
            _S(scene='wok_cutaway', p=(0.0, 0.5), badge='AIR LEBIH BERAT', ptr='AIR TENGGELAM KE DASAR',
               text='Air lebih berat, ia tenggelam ke dasar wajan.'),
            _S(scene='wok_cutaway', p=(0.5, 1.0), badge='MENDIDIH SEKETIKA', ptr='GELEMBUNG UAP',
               text='Di sana, air langsung mendidih.'),
            _S(scene='steam_expand', p=(0.0, 1.0), badge='±1.700x LIPAT', ptr='SEGELAS AIR → UAP',
               text='Segelas air jadi uap, hampir dua ribu kali lipat.'),
            _S(scene='steam_column', p=(0.0, 0.5), badge='UAP MELESAT KE ATAS', ptr='TIANG UAP',
               text='Uap itu melesat ke atas,'),
            _S(scene='steam_column', p=(0.5, 1.0), badge='MINYAK JADI KABUT', ptr='JUTAAN TETES MINYAK',
               text='membawa jutaan tetes minyak menyala.'),
            _S(scene='fireball', p=(0.2, 1.0), badge='TERBAKAR SERENTAK', ptr='KABUT MINYAK MENYALA',
               text='Kabut minyak bertemu udara, terbakar serentak.'),
            _S(scene='kitchen_wide', p=(0.0, 1.0), badge='YANG BENAR?', ptr='KOMPOR MASIH MENYALA',
               text='Lalu apa yang benar?'),
            _S(scene='stove_knob', p=(0.0, 1.0), badge='1. MATIKAN KOMPOR', ptr='PUTAR KE OFF',
               text='Matikan kompor.'),
            _S(scene='lid_cover', p=(0.0, 0.6), badge='2. TUTUP WAJAN', ptr='TUTUP PANCI / LOYANG',
               text='Tutup wajan dengan tutup panci.'),
            _S(scene='lid_cover', p=(0.6, 1.0), badge='OKSIGEN HABIS', ptr='API PADAM',
               text='Api kehabisan oksigen, padam dalam detik.'),
            _S(scene='cooldown', p=(0.0, 1.0), badge='3. JANGAN DIINTIP', ptr='TUNGGU SAMPAI DINGIN',
               text='Jangan diintip sampai dingin.'),
            _S(scene='wall_fire', p=(0.0, 1.0), badge='API MENJALAR?', ptr='LEMARI IKUT TERBAKAR',
               text='Tapi kalau api sudah menjalar ke lemari,', boundary=True),
            _S(scene='evacuate', p=(0.0, 1.0), badge='KELUAR & TELEPON', ptr='PEMADAM KEBAKARAN',
               text='keluar, telepon pemadam kebakaran.', boundary=True),
            _S(scene='lid_cover', p=(0.85, 1.0), badge='DITUTUP, BUKAN DISIRAM', ptr='INGAT INI',
               text='Ingat: minyak terbakar ditutup, bukan disiram.', closing=True),
            _S(scene='poll', p=(0.0, 1.0), badge='KAMU PILIH MANA?', ptr='',
               text='Refleksmu dulu: cari tutup, atau cari air?'),
            _S(scene='cta', p=(0.0, 1.0), badge='TOMBOL PUTIH!', ptr='',
               text='Tekan tombol putih. Karena suatu hari nanti,'),
        ],
    },
    # =========================================================================================
    # KT-H02 — Bendungan yang sengaja dibiarkan kosong (Bendungan Ciawi, dry dam)
    # =========================================================================================
    "KT-H02": {
        "hook_banner": 'SENGAJA DIBIARKAN KOSONG',
        "sub": 'TEKNIK BENDUNGAN',
        "accent": '#38BDF8',
        "bg": ((0.2, 0.42, 0.7), (0.64, 0.8, 0.92)),
        "title": 'Bendungan Ini Sengaja Dibiarkan Kosong — dan Itu yang Melindungi Jakarta #Shorts',
        "cta_question": 'Penahan banjir mana yang lebih jenius? (BENDUNGAN KOSONG vs TEROWONGAN BANJIR)',
        "reference": 'Kementerian PUPR / Ditjen SDA — Bendungan Ciawi & Sukamahi (dry dam), kapasitas 6,05 juta m³, reduksi debit 111,75 m³/detik.',
        "tags": ['Knot Theory', 'bendungan ciawi', 'bendungan kering', 'dry dam', 'banjir jakarta', 'teknik sipil', 'edukasi sains', 'shorts indonesia'],
        "shots": [
            _S(scene='dry_basin', p=(0.0, 1.0), badge='KOSONG?!', ptr='BENDUNGAN TANPA AIR',
               text='Bendungan ini sengaja dibiarkan kosong.'),
            _S(scene='dry_basin_close', p=(0.0, 1.0), badge='TANPA DANAU', ptr='CUMA RUMPUT',
               text='Tak ada danau, cuma rumput.'),
            _S(scene='dry_basin', p=(0.3, 1.0), badge='RATUSAN MILIAR', ptr='TEMBOK BETON RAKSASA',
               text='Padahal biayanya ratusan miliar.'),
            _S(scene='ciawi_sign', p=(0.0, 1.0), badge='BENDUNGAN CIAWI', ptr='BOGOR, JAWA BARAT',
               text='Ini Bendungan Ciawi, di Bogor.'),
            _S(scene='mountain_clouds', p=(0.0, 1.0), badge='HUJAN DERAS!', ptr='PUNCAK, GEDE-PANGRANGO',
               text='Hujan deras di Puncak.'),
            _S(scene='river_flood', p=(0.0, 1.0), badge='CILIWUNG BENGKAK', ptr='MENUJU JAKARTA',
               text='Ciliwung bengkak, melaju ke Jakarta.'),
            _S(scene='full_dam', p=(0.0, 0.5), badge='BENDUNGAN BIASA', ptr='SUDAH PENUH AIR',
               text='Bendungan biasa sudah penuh,'),
            _S(scene='full_dam', p=(0.5, 1.0), badge='LEWAT BEGITU SAJA', ptr='AIR MELIMPAS',
               text='banjirnya lewat begitu saja.'),
            _S(scene='dam_cutaway', p=(0.0, 1.0), badge='CIAWI KOSONG', ptr='RUANG TAMPUNG KOSONG',
               text='Ciawi kosong, jadi ia bisa menelan banjir.'),
            _S(scene='conduit', p=(0.0, 0.45), badge='TEROWONGAN KECIL', ptr='LUBANG PENGATUR',
               text='Di dasarnya ada terowongan kecil.'),
            _S(scene='conduit', p=(0.4, 0.75), badge='MASUK DERAS', ptr='BANJIR MASUK',
               text='Air masuk deras,'),
            _S(scene='conduit', p=(0.7, 1.0), badge='KELUAR PELAN', ptr='ALIRAN DIBATASI',
               text='keluar pelan-pelan.'),
            _S(scene='basin_filling', p=(0.0, 1.0), badge='6 JUTA m³', ptr='6,05 JUTA METER KUBIK',
               text='Sisanya tertahan: enam juta meter kubik.'),
            _S(scene='downstream_calm', p=(0.0, 0.5), badge='ARUS KE JAKARTA', ptr='CILIWUNG HILIR',
               text='Arus ke Jakarta turun'),
            _S(scene='downstream_calm', p=(0.5, 1.0), badge='−111 m³/DETIK', ptr='DEBIT BANJIR DIPANGKAS',
               text='seratus sebelas meter kubik per detik.'),
            _S(scene='basin_drain', p=(0.0, 0.5), badge='DILEPAS PERLAHAN', ptr='SETELAH HUJAN REDA',
               text='Hujan reda, air dilepas perlahan,'),
            _S(scene='basin_drain', p=(0.5, 1.0), badge='KOSONG LAGI', ptr='SIAP BADAI BERIKUTNYA',
               text='lalu kosong lagi, menunggu badai berikutnya.'),
            _S(scene='jakarta_city', p=(0.0, 0.6), badge='TAK CUKUP SENDIRI', ptr='BANJIR JAKARTA',
               text='Tapi satu bendungan tak cukup untuk Jakarta.', boundary=True),
            _S(scene='jakarta_city', p=(0.4, 1.0), badge='SATU KEPINGAN (±12%)', ptr='+ KANAL & SUNGAI',
               text='Ia cuma satu kepingan, bersama kanal dan sungai.', boundary=True),
            _S(scene='dry_basin', p=(0.0, 0.6), badge='KOSONGNYA BEKERJA', ptr='SENJATA ANTI BANJIR',
               text='Lain kali lewat Ciawi saat hujan: kosongnya sedang bekerja.', closing=True),
            _S(scene='poll', p=(0.0, 1.0), badge='KAMU PILIH MANA?', ptr='',
               text='Lebih jenius: bendungan kosong, atau terowongan banjir?'),
            _S(scene='cta', p=(0.0, 1.0), badge='TOMBOL PUTIH!', ptr='',
               text='Tekan tombol putih. Karena di Bogor,'),
        ],
    },
    # =========================================================================================
    # KT-H03 — Elpiji bocor tidak naik, ia mengendap (protagonis: Pak Joko)
    # =========================================================================================
    "KT-H03": {
        "hook_banner": 'GAS BOCOR! JANGAN SENTUH!',
        "sub": 'KESELAMATAN RUMAH',
        "accent": '#22C55E',
        "bg": ((0.1, 0.16, 0.28), (0.4, 0.52, 0.66)),
        "title": 'Gas Elpiji Bocor Tidak Naik ke Atas — Ia Mengendap di Lantai, Menunggu Satu Percikan #Shorts',
        "cta_question": 'Tabung gas di rumahmu ada di mana? (DI DALAM LEMARI vs DI TEMPAT TERBUKA)',
        "reference": 'Pertamina — Panduan aman LPG (lepas regulator, pasang tutup pengaman, buka ventilasi); sifat propana/butana lebih berat dari udara.',
        "tags": ['Knot Theory', 'gas elpiji bocor', 'tabung melon', 'LPG', 'keselamatan rumah', 'kebakaran', 'edukasi sains', 'shorts indonesia'],
        "shots": [
            _S(scene='switch_reach', p=(0.0, 1.0), badge='BAU GAS!', ptr='TANGAN KE SAKLAR',
               text='Gas elpiji bocor tidak naik. Ia mengendap.'),
            _S(scene='door_enter', p=(0.0, 1.0), badge='PAK JOKO PULANG', ptr='BAU GAS MENYENGAT',
               text='Pak Joko mencium bau gas.'),
            _S(scene='switch_reach', p=(0.3, 0.9), badge='MAU NYALAKAN LAMPU', ptr='SAKLAR LAMPU',
               text='Tangannya meraih saklar lampu.'),
            _S(scene='switch_freeze', p=(0.0, 1.0), badge='BERHENTI!', ptr='JANGAN DITEKAN!',
               text='Berhenti!'),
            _S(scene='molecules', p=(0.0, 1.0), badge='PROPANA + BUTANA', ptr='MOLEKUL ELPIJI',
               text='Elpiji itu propana dan butana,'),
            _S(scene='balance', p=(0.0, 1.0), badge='LEBIH BERAT DARI UDARA', ptr='SAMPAI 2x LEBIH BERAT',
               text='sampai dua kali lebih berat dari udara.'),
            _S(scene='room_gas', p=(0.0, 0.4), badge='TIDAK KABUR KE ATAS', ptr='GAS TURUN',
               text='Ia tidak kabur lewat atap.'),
            _S(scene='room_gas', p=(0.4, 1.0), badge='MERAYAP DI LANTAI', ptr='LAPISAN GAS TAK TERLIHAT',
               text='Ia merayap di lantai, tak terlihat.'),
            _S(scene='under_bed', p=(0.0, 1.0), badge='SETINGGI MATA KAKI', ptr='KOLONG KASUR & MEJA',
               text='Mengisi kolong, setinggi mata kaki.'),
            _S(scene='switch_cutaway', p=(0.0, 1.0), badge='DI DALAM SAKLAR', ptr='PERCIKAN KONTAK LOGAM',
               text='Di dalam saklar, kontak logamnya memercik api kecil.'),
            _S(scene='spark_sources', p=(0.0, 1.0), badge='SUMBER PERCIKAN', ptr='COLOKAN & KIPAS ANGIN',
               text='Colokan dan kipas angin juga.'),
            _S(scene='room_flash', p=(0.0, 0.5), badge='SATU PERCIKAN...', ptr='CAMPURAN PAS',
               text='Satu percikan di campuran yang pas,'),
            _S(scene='room_flash', p=(0.5, 1.0), badge='MENYALA SERENTAK', ptr='SELURUH RUANGAN',
               text='seluruh ruangan bisa menyala sekaligus.'),
            _S(scene='switch_freeze', p=(0.0, 0.6), badge='1. JANGAN SENTUH SAKLAR', ptr='NYALAKAN / MATIKAN: JANGAN',
               text='Jadi jangan sentuh saklar apa pun.'),
            _S(scene='door_open', p=(0.0, 0.5), badge='2. BUKA PINTU & JENDELA', ptr='BUKA LEBAR',
               text='Buka pintu dan jendela,'),
            _S(scene='door_open', p=(0.5, 1.0), badge='MENGALIR LEWAT BAWAH', ptr='GAS KELUAR',
               text='gasnya mengalir keluar lewat bawah.'),
            _S(scene='regulator', p=(0.0, 1.0), badge='3. LEPAS REGULATOR', ptr='PASANG TUTUP PENGAMAN',
               text='Lepas regulator, pasang tutup pengaman.'),
            _S(scene='tank_outside', p=(0.0, 1.0), badge='4. BAWA KE LUAR', ptr='TEMPAT TERBUKA',
               text='Bawa tabung ke tempat terbuka.'),
            _S(scene='strong_smell', p=(0.0, 1.0), badge='BAU SANGAT MENYENGAT?', ptr='JANGAN BERTAHAN',
               text='Tapi kalau baunya sangat menyengat,', boundary=True),
            _S(scene='call_outside', p=(0.0, 1.0), badge='KELUAR DULU', ptr='TELEPON DARI LUAR',
               text='keluar dulu, telepon petugas dari luar.', boundary=True),
            _S(scene='switch_freeze', p=(0.6, 1.0), badge='TANGAN MENJAUH', ptr='INGAT INI',
               text='Bau gas? Tangan menjauh dari saklar.', closing=True),
            _S(scene='poll', p=(0.0, 1.0), badge='KAMU PILIH MANA?', ptr='',
               text='Tabung gasmu: di lemari, atau di luar?'),
            _S(scene='cta', p=(0.0, 1.0), badge='TOMBOL PUTIH!', ptr='',
               text='Tekan tombol putih. Dan ingat,'),
        ],
    },
    # =========================================================================================
    # KT-H04 — Sekolah yang tinggal atapnya (pesisir Demak: tanah turun, bukan laut naik)
    # =========================================================================================
    "KT-H04": {
        "hook_banner": 'TINGGAL ATAPNYA',
        "sub": 'TANAH TENGGELAM',
        "accent": '#FACC15',
        "bg": ((0.26, 0.4, 0.56), (0.7, 0.78, 0.84)),
        "title": 'Di Demak, Ada Sekolah yang Tinggal Atapnya — Bukan Laut yang Naik, Tanahnya yang Turun #Shorts',
        "cta_question": 'Mana yang lebih ampuh? (TEMBOK LAUT 575 KM vs STOP SEDOT AIR TANAH)',
        "reference": 'ANTARA / BOPPJ — Tanggul Laut Raksasa Pantura (±575 km, 15 segmen); studi penurunan tanah pesisir Semarang–Demak; laju kenaikan muka laut global ±3–4 mm/tahun.',
        "tags": ['Knot Theory', 'demak tenggelam', 'penurunan tanah', 'giant sea wall', 'tanggul laut', 'rob pantura', 'edukasi sains', 'shorts indonesia'],
        "shots": [
            _S(scene='school_roof', p=(0.0, 1.0), badge='SEKOLAH TENGGELAM', ptr='TINGGAL ATAPNYA',
               text='Di Demak, ada sekolah yang tinggal atapnya.'),
            _S(scene='school_window', p=(0.0, 1.0), badge='AIR SAMPAI JENDELA', ptr='JENDELA KELAS',
               text='Air laut sampai jendela kelas.'),
            _S(scene='boardwalk', p=(0.0, 1.0), badge='JEMBATAN KAYU', ptr='BEKAS JALAN DESA',
               text='Warga berjalan di jembatan kayu.'),
            _S(scene='sea_rise', p=(0.0, 1.0), badge='LAUT NAIK?', ptr='SEMUA MENGIRA BEGITU',
               text='Semua mengira laut naik.'),
            _S(scene='ruler_mm', p=(0.0, 1.0), badge='CUMA MILIMETER', ptr='±3–4 mm / TAHUN',
               text='Laut naik, cuma milimeter per tahun.'),
            _S(scene='ground_drop', p=(0.0, 0.5), badge='YANG TURUN: TANAHNYA', ptr='TANAH AMBLES',
               text='Yang turun jauh lebih cepat: tanahnya.'),
            _S(scene='ground_drop', p=(0.5, 1.0), badge='HINGGA ±10 CM / TAHUN', ptr='SEPULUH SENTI',
               text='Bisa sampai sepuluh senti setahun.'),
            _S(scene='soil_section', p=(0.0, 0.4), badge='KITA BELAH', ptr='LAPISAN TANAH',
               text='Kok bisa? Kita belah tanahnya.'),
            _S(scene='soil_section', p=(0.4, 1.0), badge='LUMPUR SEPERTI SPONS', ptr='LUMPUR MUDA PENUH AIR',
               text='Pesisirnya berdiri di atas lumpur penuh air.'),
            _S(scene='deep_wells', p=(0.0, 1.0), badge='SUMUR DALAM', ptr='AIR TANAH DISEDOT',
               text='Sumur dalam menyedot air tanahnya.'),
            _S(scene='compaction', p=(0.0, 0.6), badge='BUTIRAN MERAPAT', ptr='AIR KELUAR',
               text='Airnya keluar, butiran lumpur merapat.'),
            _S(scene='compaction', p=(0.6, 1.0), badge='PERMANEN', ptr='TAK BISA MENGEMBANG LAGI',
               text='Permanen.'),
            _S(scene='tide_flood', p=(0.0, 1.0), badge='ROB TIAP PASANG', ptr='AIR LAUT MASUK',
               text='Tanah turun, rob datang tiap pasang.'),
            _S(scene='house_raise', p=(0.0, 1.0), badge='DITINGGIKAN, TENGGELAM LAGI', ptr='LANTAI BARU',
               text='Rumah ditinggikan, tenggelam lagi.'),
            _S(scene='sea_wall', p=(0.0, 0.5), badge='TEMBOK LAUT RAKSASA', ptr='TANGGUL LAUT',
               text='Kini direncanakan tembok laut,'),
            _S(scene='java_map', p=(0.0, 1.0), badge='±575 KM', ptr='BANTEN → JAWA TIMUR',
               text='sepanjang lima ratus tujuh puluh lima kilometer.'),
            _S(scene='mangrove', p=(0.0, 1.0), badge='+ SABUK MANGROVE', ptr='PEREDAM OMBAK',
               text='Plus sabuk mangrove.'),
            _S(scene='wall_pump', p=(0.0, 0.5), badge='TEMBOK MENAHAN LAUT', ptr='HANYA LAUT',
               text='Tapi tembok hanya menahan laut.', boundary=True),
            _S(scene='wall_pump', p=(0.5, 1.0), badge='SUMUR TETAP MENYEDOT', ptr='TANAH TETAP TURUN',
               text='Selama air tanah disedot, tanah tetap turun.', boundary=True),
            _S(scene='school_roof', p=(0.3, 1.0), badge='TANAHNYA YANG TURUN', ptr='INGAT INI',
               text='Lain kali dengar laut naik, ingat: tanahnya yang turun.', closing=True),
            _S(scene='poll', p=(0.0, 1.0), badge='KAMU PILIH MANA?', ptr='',
               text='Lebih ampuh: tembok laut, atau stop sedot air tanah?'),
            _S(scene='cta', p=(0.0, 1.0), badge='TOMBOL PUTIH!', ptr='',
               text='Tekan tombol putih. Karena hari ini,'),
        ],
    },
    # =========================================================================================
    # KT-H05 — Mobil mogok di banjir: jangan distarter (water hammer) — protagonis: Andi
    # =========================================================================================
    "KT-H05": {
        "hook_banner": 'JANGAN DISTARTER!',
        "sub": 'MESIN MOBIL',
        "accent": '#EF4444',
        "bg": ((0.14, 0.22, 0.34), (0.46, 0.58, 0.7)),
        "title": 'Mobilmu Mogok di Banjir? Jangan Distarter — Ini yang Terjadi di Dalam Mesin #Shorts',
        "cta_question": 'Kamu pernah nekat terobos banjir? (PERNAH, AMAN vs PERNAH, MOGOK)',
        "reference": 'Prinsip mesin pembakaran dalam (air tidak dapat dimampatkan → hydrolock / water hammer); panduan kedalaman genangan aman di buku manual kendaraan.',
        "tags": ['Knot Theory', 'mobil mogok banjir', 'water hammer', 'hydrolock', 'mesin mobil', 'tips musim hujan', 'edukasi otomotif', 'shorts indonesia'],
        "shots": [
            _S(scene='car_flood', p=(0.0, 1.0), badge='MOGOK DI BANJIR', ptr='AIR SETINGGI BEMPER',
               text='Mobilmu mogok di banjir. Jangan distarter!'),
            _S(scene='car_flood', p=(0.4, 1.0), badge='ANDI TIDAK TAHU', ptr='ANDI DI BALIK SETIR',
               text='Andi tidak tahu itu.'),
            _S(scene='key_turn', p=(0.0, 1.0), badge='PUTAR KUNCI LAGI', ptr='KUNCI KONTAK',
               text='Ia putar kunci lagi.'),
            _S(scene='engine_crack', p=(0.0, 1.0), badge='KREK!', ptr='LOGAM PATAH',
               text='Krek! Logam patah di dalam mesin.'),
            _S(scene='engine_bay', p=(0.0, 1.0), badge='APA YANG TERJADI?', ptr='RUANG MESIN',
               text='Apa yang terjadi?'),
            _S(scene='intake', p=(0.0, 0.5), badge='LUBANG NAPAS MESIN', ptr='SALURAN UDARA RENDAH',
               text='Lubang napas mesin sering ada di depan, rendah.'),
            _S(scene='intake', p=(0.5, 1.0), badge='AIR TERISAP!', ptr='AIR MASUK',
               text='Saat menerobos, air ikut terisap.'),
            _S(scene='cylinder', p=(0.0, 0.4), badge='MASUK RUANG BAKAR', ptr='AIR DI ATAS PISTON',
               text='Masuk ke ruang bakar, di atas piston.'),
            _S(scene='compress_air', p=(0.0, 0.6), badge='NORMALNYA...', ptr='UDARA DIMAMPATKAN',
               text='Normalnya, piston memampatkan udara.'),
            _S(scene='compress_air', p=(0.6, 1.0), badge='UDARA BISA MENGECIL', ptr='UDARA MENGECIL',
               text='Udara bisa mengecil.'),
            _S(scene='cylinder', p=(0.4, 0.8), badge='AIR TIDAK BISA', ptr='TAK BISA DIMAMPATKAN',
               text='Air tidak bisa.'),
            _S(scene='cylinder', p=(0.8, 1.0), badge='SEPERTI MENABRAK BATU', ptr='PISTON TERHENTI',
               text='Piston menabrak air seperti menabrak batu.'),
            _S(scene='bent_rod', p=(0.0, 0.5), badge='TENAGA HARUS LARI', ptr='GAYA STARTER',
               text='Tenaganya harus lari ke suatu tempat:'),
            _S(scene='bent_rod', p=(0.5, 1.0), badge='BATANG PISTON BENGKOK', ptr='STANG SEHER BENGKOK',
               text='batang pistonnya bengkok.'),
            _S(scene='workshop', p=(0.0, 0.5), badge='WATER HAMMER', ptr='ISTILAH BENGKEL',
               text='Bengkel menyebutnya water hammer.'),
            _S(scene='workshop', p=(0.5, 1.0), badge='TURUN MESIN', ptr='DIBONGKAR TOTAL',
               text='Mesinnya harus dibongkar.'),
            _S(scene='car_flood', p=(0.0, 0.5), badge='CUKUP SATU HAL', ptr='JANGAN STARTER ULANG',
               text='Padahal cukup satu hal: jangan starter ulang.'),
            _S(scene='push_car', p=(0.0, 1.0), badge='DORONG KE TEMPAT KERING', ptr='DORONG, JANGAN STARTER',
               text='Dorong mobil ke tempat kering,'),
            _S(scene='tow_truck', p=(0.0, 1.0), badge='PANGGIL MONTIR', ptr='CEK BUSI & FILTER UDARA',
               text='lalu panggil montir.'),
            _S(scene='wading_depth', p=(0.0, 0.5), badge='TIAP MOBIL BEDA', ptr='TINGGI LUBANG NAPAS',
               text='Tapi tiap mobil beda tinggi lubang napasnya.', boundary=True),
            _S(scene='wading_depth', p=(0.5, 1.0), badge='CEK BUKU MANUAL', ptr='BATAS GENANGAN AMAN',
               text='Cek batasnya di buku manual.', boundary=True),
            _S(scene='u_turn', p=(0.0, 1.0), badge='PUTAR BALIK', ptr='AIR SEPARUH BAN',
               text='Lain kali air sampai separuh ban, putar balik.', closing=True),
            _S(scene='poll', p=(0.0, 1.0), badge='KAMU PILIH MANA?', ptr='',
               text='Kamu pernah nekat: aman, atau mogok?'),
            _S(scene='cta', p=(0.0, 1.0), badge='TOMBOL PUTIH!', ptr='',
               text='Tekan tombol putih. Karena musim hujan ini,'),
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
        })
    ep = {k: v for k, v in st.items() if k != "shots"}
    ep["episode_id"] = ep_id
    ep["shots"] = shots
    ep["story_version"] = "v8_hot_hooks"
    return ep


V8_EPISODES: dict[str, dict] = {ep: _build_episode(ep) for ep in V8_EPISODE_ORDER}


def full_narration_text(ep_id: str) -> str:
    return " ".join(s["text"].strip() for s in V8_EPISODES[ep_id]["shots"])


def verify_scripts(check_objects: bool = False) -> dict[str, dict]:
    report = {}
    for ep_id in V8_EPISODE_ORDER:
        ep = V8_EPISODES[ep_id]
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
        uniq = None
        if check_objects:
            from src.knot_v8_scenes import episode_object_ids
            uniq = len(episode_object_ids(ep_id))
            assert uniq >= MIN_OBJECTS, f"{ep_id}: {uniq} unique objects < {MIN_OBJECTS}"
        report[ep_id] = {"shots": len(shots), "chars": len(txt), "hook": hook, "unique_objects": uniq}
    return report


if __name__ == "__main__":
    import sys
    for k, v in verify_scripts(check_objects="--objects" in sys.argv).items():
        print(f"{k}: {v['shots']} shots | {v['chars']} chars | objects={v['unique_objects']} | hook: {v['hook']}")
