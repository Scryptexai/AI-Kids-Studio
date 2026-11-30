# Obby Sains — Pilot Konten Anak (cadangan pivot)

Status: **pilot, belum diunggah**. Disiapkan sambil menunggu data Short hook panas V8/V9 (H01–H08).

## Kapan pivot

Evaluasi sekitar **2026-12-05**, 72 jam setelah V9 terakhir (H08) tayang 12-02 12:30 WITA. Datanya ambil dari YouTube Studio → Shorts.
Pivot ke Obby Sains kalau **dua dari tiga** kondisi ini terjadi pada median H01–H08:

| Metrik | Batas "gagal" |
| :--- | :--- |
| Ditonton vs. digeser (viewed vs swiped) | < 60% |
| Rata-rata durasi ditonton (video 45 detik) | < 60% |
| Views per Short | < 2.000 |

Kalau hanya 1–2 video yang meledak, perbanyak topik sejenis (bukan pivot).

## Format

- Dunia "obby" (rintangan): blok melayang di atas lantai lava, avatar blocky generik (topi hijau, kaos oranye), koin, bendera checkpoint, confetti.
- **Tanpa nama, logo, atau UI Roblox** (merek dagang). Pakai istilah umum seperti "obby", "parkour", "lantai lava".
- Frame 1 = pilihan berbahaya + banner ≤ 5 kata. Detik 3–5 = **hitung mundur 3-2-1 di layar** (pengganti polling komentar, karena komentar mati di konten anak).
- Babak: pilih → gagal (lucu, bukan seram) → intip ke dalam (3D yang hanya bisa ditunjukkan animasi) → pilihan benar → checkpoint → contoh di rumah → **batas keamanan versi anak** → tepuk tangan → tombol putih → loop ke hook.
- Tetap 30–45 detik, ≥ 20 shot, ≥ 50 objek 3D, camera grammar V9, -14 LUFS, caption word-pop.
- Musik ceria (pluck pentatonic 112 BPM), bukan drone gelap Knot Theory.

## Konsekuensi "Made for Kids"

Konten ini menyasar anak, jadi wajib `madeForKids: true` (aturan COPPA/YouTube, jangan diakali). Akibatnya:

- komentar mati;
- iklan tidak dipersonalisasi, sehingga RPM jauh lebih rendah;
- tidak ada notifikasi lonceng dan mini-player.

Interaksi dipindah ke layar (hitung mundur, "tepuk tangan kalau benar").

## Pilot OB-P01 — "Lantai Lava! Lompat ke Besi atau Kayu?"

Topik: konduksi panas.
- **Besi:** atom rapat + elektron bebas, jadi panas cepat merambat.
- **Kayu:** sel berisi udara, jadi panas lambat merambat.
- **Contoh di rumah:** gagang panci dan sendok.
- **Batas keamanan:** di lava sungguhan, kayu pun terbakar.

Voice: `voice-01` (dipilih user, khusus konten anak).

| Item | Nilai |
| :--- | :--- |
| Shot / objek 3D | 23 / 75 |
| Durasi | 44,65 s |
| Loudness | -14,0 LUFS |
| Camera moves | 11 jenis, 6 ekstrem, 4 whip |
| Density QA | PASS (min on-screen 1,00) |

## Pipeline

```bash
.venv/bin/python -m src.obby_scripts --objects          # cek naskah, kamera, jumlah objek
.venv/bin/python tools/prepare_obby_audio.py            # VO tighten + jeda hitung mundur + mix anak + caption
.venv/bin/python -m src.obby_director OB-P01            # storyboard -> output/qa/OB-P01/obby_storyboard.jpg
.venv/bin/python -m src.obby_director OB-P01 --render   # master -> output/OB-P01_master.mp4
```

File:
- `src/obby_scripts.py`, `src/obby_scenes.py`, `src/obby_director.py`, `tools/prepare_obby_audio.py`
  - Mendaftarkan diri ke tabel V9, jadi mesin V9 dipakai apa adanya.
- `src/knot_v9_director.py` hanya mendapat hook `ARTISTS` untuk overlay per-episode.
- VO cadangan: `assets/audio/v9_vo/OB-P01_vo.flac`.

## Ide episode berikutnya

1. Pintu A atau B: mana yang aman saat petir? (rumah vs pohon)
2. Jembatan kertas: bentuk apa yang paling kuat? (lipatan dan segitiga)
3. Kalau kamu sekecil semut, jatuh dari lantai 10 selamat? (hambatan udara)
4. Lantai es vs pasir: kenapa mobil tergelincir? (gesekan)
5. Selamat dari banjir versi obby (arus 15 cm bisa menjatuhkan orang)
