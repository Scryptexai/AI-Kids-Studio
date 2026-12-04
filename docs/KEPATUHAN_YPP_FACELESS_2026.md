# Kepatuhan YouTube Partner Program (YPP) untuk channel faceless — riset & audit Knot Theory

Riset: awal Desember 2026. Sumber utama: halaman resmi YouTube Help (*Channel monetization policies*, *Advertiser-friendly
content guidelines*, *Disclosing use of GenAI content*, *Shorts monetization policies*, *Changes to the YPP*), YouTube Blog,
TechCrunch, plus rekap gelombang demonetisasi November 2026. Ini **bukan nasihat hukum**; kebijakan bisa berubah.

---

## 1. Yang benar-benar berlaku sekarang

### 1a. Faceless dan AI **tidak dilarang**
- Tidak ada aturan wajib tampil wajah. YouTube: channel yang memakai AI "tetap memenuhi syarat monetisasi".
- Yang dinilai **channel secara keseluruhan**: reviewer menonton beberapa video berturut-turut, ditambah judul, thumbnail,
  deskripsi, video terpopuler dan terbaru. Kalau videonya terasa bisa saling ditukar, **seluruh channel** kehilangan monetisasi.

### 1b. Tiga kategori "tidak boleh dimonetisasi" (dipecah 16 Juli 2026)

| Kategori | Yang kena | Relevansi untuk Knot Theory |
|---|---|---|
| **Generic or repetitive** | terlihat dibuat dari template; "AI-generated content made with generic or unoriginal templates giving the impression of mass production"; storyline sama dengan hasil sama | **RISIKO UTAMA** (lihat audit §2) |
| **Unsatisfying or off-putting** | formula manipulatif emosi; tema mengganggu (kekerasan, kehilangan) berulang tanpa narasi; klip AI dirangkai untuk mengejutkan; bencana palsu realistis | risiko sedang: formula "bahaya di frame 1" + topik bencana/korban |
| **AI persona di topik sensitif** | persona AI yang tampil sebagai pakar memberi saran **kesehatan, hukum, keuangan, politik** | risiko rendah, tapi K1–K3 menyentuh kebijakan publik dan kesehatan pendengaran |
| *Reused content* (aturan lama) | membacakan teks berita/situs yang bukan tulisan sendiri; kompilasi | rendah: naskah ditulis sendiri, sumber dikutip |

Yang **diizinkan** secara eksplisit: intro dan outro yang sama "selama isi utamanya berbeda"; seri dengan karakter tetap
"selama setiap video punya alur, fokus, atau konsep yang berbeda"; AI untuk menyunting naskah atau membuat visual unik.
Kalimat kuncinya: *"the final product must still demonstrate your creative vision"*.

### 1c. Gelombang demonetisasi 16–28 November 2026
- Sekitar 65 balasan publik TeamYouTube: alasan **generic/repetitive 33 kali**, **unsatisfying/off-putting ~25 kali**,
  reused 2 kali. Banding hampir semua ditolak, termasuk channel animasi buatan tangan yang formatnya seragam.
- Satu jaringan kehilangan 14 channel dalam sehari, semuanya dibuat dengan **mesin video otomatis yang sama**.
- Kasus ALS Cyborg (dipulihkan 27 Nov): diduga terpicu **13 video dalam seminggu dengan deskripsi hampir identik + suara sintetis**.
- Ada laporan saldo AdSense bulan sebelumnya ditarik (klaim kreator; belum dikonfirmasi YouTube).
- Banding: 21 hari setelah suspensi; video banding unlisted < 5 menit yang **menunjukkan proses produksi**; gagal → tunggu 90 hari.

### 1d. Label AI (*AI use* di YouTube Studio → Attributes)
- Wajib hanya untuk konten **realistis**: orang nyata seolah berkata/berbuat sesuatu, rekaman peristiwa nyata diubah,
  adegan realistis yang tidak terjadi, atau musik AI sebagai fokus.
- **Tidak wajib**: animasi atau visual yang jelas tidak nyata (termasuk "animasi rudal AI dalam video animasi penuh"),
  bantuan AI untuk naskah, thumbnail, atau caption.
- Label **tidak** menurunkan jangkauan atau monetisasi. Yang dihukum adalah **tidak melabeli** konten yang realistis.

### 1e. Iklan per video (ikon kuning)
- *Sensitive events*: membahas korban jiwa atau tragedi boleh dimonetisasi **asal tidak eksploitatif atau meremehkan**.
  Memakai kata kunci tragedi untuk mendongkrak trafik → tanpa iklan.
- Gambar grafis (darah, jasad) di thumbnail atau 7 detik pertama → iklan terbatas atau tidak ada.

### 1f. ⚠️ Perubahan ekonomi Shorts mulai **1 Februari 2027**
- Bagi hasil iklan Shorts (Creator Pool) **hanya** untuk channel dengan **≥ 10 juta qualified Shorts views per 90 hari**.
  Di bawah itu: tetap di YPP, tetap dapat dari video panjang, tetapi **Rp0 dari Shorts** bulan itu.
- Syarat masuk YPP untuk **pendaftar baru** naik: 1.000 subscriber + **8.000 jam tayang/365 hari** atau
  **20 juta Shorts views/90 hari** (sebelumnya 4.000 jam / 10 juta).
- Semua partner wajib menerima modul ketentuan baru di Studio paling lambat **31 Januari 2027**.

---

## 2. Audit Knot Theory terhadap kebijakan di atas

| # | Temuan | Bukti | Risiko |
|---|---|---|---|
| A1 | **Pola judul seragam** | 6 dari 8 judul H01–H08: "…Kamu … — **Ini yang Terjadi** (di Dalam) …"; seri R/S: "… Sengaja …" | **Tinggi** — reviewer memeriksa judul |
| A2 | **Kerangka naskah identik dalam satu batch** | K1–K3 semuanya: hook → "Siapa benar?" → "Kubu pro:" → "Kubu kontra:" → "Kita belah…" → batas akurasi → "Intinya:" → "A, atau B?" → "Tekan tombol putih. Karena …," | **Tinggi** — "templated storylines" |
| A3 | **Deskripsi berboilerplate** | penutup tombol putih + 5 hashtag yang sama di semua video; struktur deskripsi seragam | Sedang (mirip pola kasus ALS) |
| A4 | **Volume tinggi** | 3–4 video/hari dari mesin yang sama | Sedang–tinggi — terbaca "mass-produced" |
| A5 | **Panggung polling & CTA sama persis** | `poll_stage` dua plinth + `cta_stage` di setiap video sejak V8 | Rendah (intro/outro sama diizinkan **jika isinya berbeda**) |
| A6 | **Formula "bahaya di frame 1"** | setiap hook dibuka dengan ancaman; banyak topik bencana/korban | Sedang (*off-putting*) — aman selama naratif, edukatif, tidak grafis |
| A7 | **Topik kebijakan** | ODOL, horeg, PLTN = kebijakan publik; horeg = kesehatan pendengaran | Rendah — sikap netral, tanpa persona pakar, tanpa saran; **jangan** tambah "dokter/ahli AI" |
| A8 | **Label AI** | animasi 3D jelas tidak realistis, VO TTS bukan klon suara orang nyata | Tidak wajib; boleh "No" |
| A9 | **Aset orisinal** | model 3D, SFX, musik latar disintesis sendiri; naskah sendiri; sumber dikutip | **Kekuatan** — tidak ada reused content |
| A10 | **Bukti proses** | riwayat git: riset, naskah, storyboard, QA per video | **Kekuatan** — bahan video banding |

Kesimpulan: kontennya **orisinal** (aset, naskah, riset). Risikonya ada di **keseragaman yang terlihat**: judul, kerangka
naskah, deskripsi, dan volume. Itu persis sinyal yang diburu gelombang November.

---

## 3. Aturan V12-YPP (berlaku mulai remake K1–K3)

1. **Satu video = satu pertanyaan + satu analisis orisinal Knot Theory.** Setiap naskah wajib punya **"hitungan/analisis
   kami"** yang tidak bisa didapat dengan sekali googling (mis. menghitung jarak aman horeg dari 100 dB @ 10 m dengan hukum
   −6 dB per penggandaan jarak; menghitung kerusakan per sumbu untuk konfigurasi truk nyata).
2. **Kerangka naskah bervariasi.** Dalam satu batch tidak boleh ada dua video dengan urutan beat yang sama. Pilih dari:
   *cerita tokoh* (sopir, warga, operator), *uji mitos*, *eksperimen pikiran*, *hitung mundur*, *perbandingan A vs B*,
   *investigasi kegagalan*.
3. **Kata pembuka/penutup bergilir.** Frasa "Kubu pro/kontra", "Intinya", "Ini yang terjadi", dan "Tekan tombol putih" dilarang
   muncul di lebih dari 1 dari 3 video berturut-turut. CTA cukup satu baris yang **berbeda** per video.
4. **Judul:** maksimal 1 dari 5 judul berturut-turut memakai pola yang sama ("— Ini yang Terjadi", "Sengaja", "Kamu … —").
   Tool `tools/ypp_variety_check.py` memeriksa kemiripan judul, kerangka, dan deskripsi terhadap 10 video terakhir.
5. **Deskripsi ditulis per video**: paragraf analisis sendiri (bukan salinan narasi), sumber, pertanyaan diskusi.
   Penutup boleh sama tapi pendek; hashtag 2 tetap (#KnotTheory #Shorts) + 2–3 spesifik topik.
6. **Visual khas per topik**: set dan model dari library V12 yang berbeda per video. Panggung polling dan CTA boleh tetap
   (outro sama diizinkan), tetapi warna, kamera, dan objek di plinth sesuai topik.
7. **Tragedi:** tanpa gambar grafis, tanpa korban dalam visual, nada hormat (`soft_boom`), tidak di thumbnail.
8. **Tanpa persona pakar.** Narator = pencerita/penjelas, bukan "dokter/ahli hukum". Tidak memberi saran kebijakan,
   keuangan, atau medis; hanya fakta bersumber + polling.
9. **Label AI**: "No" (animasi tidak realistis). Ubah ke "Yes" bila suatu saat memakai visual fotorealistis tempat/peristiwa nyata.
10. **Arsip bukti proses** tetap di repo (riset → naskah → storyboard → QA) untuk video banding bila diperlukan.

## 4. Keputusan yang perlu diambil pemilik channel
- **Frekuensi**: 3–4/hari dari satu mesin = sinyal *mass-produced*. Rekomendasi: **1–2 Short/hari + 1 video panjang/minggu**,
  dengan usaha per video lebih tinggi (standar V12 memang lebih berat per video).
- **Strategi pasca-1 Feb 2027**: kecuali channel realistis menembus 10 juta Shorts views/90 hari (± 110 ribu views per hari),
  pendapatan iklan akan datang dari **video panjang**. Rencana Path A ("1 Long per minggu") sebaiknya dinaikkan prioritasnya.
- **Pivot Obby (anak-anak)**: konsep "karakter di rintangan yang sama, hasil sama" persis contoh terlarang
  ("characters put in the same situation over and over again with the same outcome"). Setiap episode harus punya alur dan
  konsep berbeda, dan konten *made for kids* memang beriklan terbatas.
