# Rencana Konten Desember 2026 (V10 →)

Disusun 1 Des 2026.

## Posisi sekarang

- **Antrean Knot Theory habis 12-03 20:30 WITA** (S16). Mulai 12-04 belum ada slot terisi.
- **12-05 adalah hari keputusan pivot.** Datanya dari H01–H08 di YouTube Studio → Shorts. Kriterianya ada di `docs/OBBY_SAINS_PILOT.md`.
- Pilot anak OB-P01 sudah jadi, tapi belum diunggah.

## Keputusan (1 Des 2026)

1. **V10 = Set B, "Cuaca ekstrem".**
   - Isinya 3 Short untuk **12-04 08:00 / 12:30 / 20:30 WITA**.
   - Dengan V10, total menjadi 11 Short hook sebelum keputusan pivot.
2. **Kalau pivot, Obby Sains diunggah di channel Knot Theory** (pilihan user).
   - Setiap video Obby wajib `madeForKids: true` per video. Video Knot Theory lain tetap `madeForKids: false`.
   - Pemisahan dilakukan lewat playlist "Obby Sains" dan thumbnail/judul yang jelas untuk anak.

## Pembaruan 4 Des 2026 — ritme 2 Short/hari + remake V12-YPP

- **Ritme baru (keputusan user 12-04): 2 Short/hari, 08:00 + 20:30 WITA.** Slot 12:30 dihapus mulai 12-06.
  - Alasannya: aturan monetisasi Jul–Nov 2026 menilai di level channel. Unggahan massal dengan kerangka sama berisiko
    dicap "generic/repetitive". Lihat `docs/KEPATUHAN_YPP_FACELESS_2026.md`.
- **V11 KT-K1..K3 (slot 12-05) dibatalkan** lewat run `47318570182`. Slot 12-05 sengaja kosong.
- **Remake V12-YPP** (model mudah dikenali, 6–8 jeda SFX, satu hitungan orisinal per episode, judul & deskripsi unik,
  lolos `tools/ypp_variety_check.py`):

| ID | Slot WITA | Topik | Hitungan orisinal |
| :--- | :--- | :--- | :--- |
| KT-K1 | 12-06 08:00 | Zero ODOL 2027 | 3 sumbu vs 2 sumbu, muatan sama → kerusakan turun ±70% |
| KT-K2 | 12-06 20:30 | Sound horeg 135 dB | 100 dB di 10 m → 85 dB baru di ±55 m (lapangan terbuka) |
| KT-K3 | 12-07 08:00 | PLTN pertama 2032 | Panas peluruhan sejam setelah padam ±25–35 MW |

- Mulai 12-07 20:30 slot dipakai sesuai keputusan pivot (Jalur A atau B di bawah). Setiap batch wajib lolos gerbang
  variasi YPP sebelum masuk antrean.

## Fase 1 — V10 Set B (format V9: camera grammar, 30–45 detik, bahaya di frame 1, loop, pemicu komentar)

Latar berita:
- BMKG memperingatkan hujan lebat, petir, angin kencang, dan bibit siklon untuk 1–7 Des.
- DIY dilanda pohon tumbang di puluhan titik dan banjir Gajahwong pada 30 Nov.

| ID | Slot WITA | Hook (≤ 8 kata) | Payoff 3D |
| :--- | :--- | :--- | :--- |
| KT-W1 | 12-04 08:00 | "Hujan petir. Kamu berteduh di bawah pohon." | Sambaran samping (side flash) dan arus yang menyebar di tanah (tegangan langkah). Posisi aman: jongkok, kaki rapat, jauhi pohon tinggi, masuk bangunan atau mobil. |
| KT-W2 | 12-04 12:30 | "Genangan biasa. Ada kabel putus di dalamnya." | Cincin tegangan di air. Langkah lebar berarti beda tegangan antar kaki. Seret kaki rapat atau lompat dua kaki menjauh. Jangan menolong dengan tangan kosong; telepon PLN 123. |
| KT-W3 | 12-04 20:30 | "Pohon besar ini roboh tanpa ditebang." | Tajuk menangkap angin seperti layar, tanah basah melepas cengkeraman akar, torsi menjungkalkan pohon. Tanda pohon rawan: miring, akar terangkat, batang berongga. Jangan berteduh atau parkir di bawahnya. |

## Fase 2 — setelah keputusan 12-05

### Jalur A: tidak pivot

- **12-07 → 12-17:** 2 Short/hari (08:00 + 20:30), diproduksi 4 per batch.
  - Komposisi per hari: 1 hook panas + 1 dari topik dengan retensi terbaik di H01–K3.
  - Kerangka naskah, formula hook, dan pola judul wajib berbeda antar episode berurutan.
- **Seri Nataru, 12-18 → 01-03:**
  - rem blong di turunan (brake fade);
  - kapal miring (efek permukaan bebas);
  - larangan HP di SPBU (listrik statis);
  - microsleep di tol;
  - ban kurang angin;
  - sabuk pengaman belakang;
  - kembang api tahun baru.
- **Long video, 1 per minggu:** satu cerita besar (misalnya Giant Sea Wall 575 km), dirakit dari aset Short.

### Jalur B: pivot

- Knot Theory turun ke 1 Short/hari (topik terbaik).
- Obby Sains 1–2 per hari di channel yang sama, dengan `madeForKids: true`.
  - Mulai dari OB-P01, lalu OB-02 sampai OB-06 (lihat `docs/OBBY_SAINS_PILOT.md`).
- Ukur dengan metrik yang sama setelah 7 hari.
