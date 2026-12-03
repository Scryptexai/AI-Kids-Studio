# Riset V11: Hook yang lebih tajam + topik pro-kontra

Disusun awal Des 2026. Tujuannya menaikkan *viewed vs swiped* dan kecepatan komentar untuk batch setelah V10 (mulai 12-05).

## 1. Temuan pola hook (riset 2026)

| # | Temuan | Sumber | Dampak ke format kita |
|---|---|---|---|
| 1 | Penonton memutuskan tonton/geser dalam **~1 detik**, bukan 3. Optimalkan **frame pertama**: visual, teks, dan suara harus menyampaikan janji yang sama sekaligus. Teks 3–7 kata di sepertiga atas. | vidiq.com/blog/post/viral-video-hooks-youtube-shorts | Banner frame-1 tetap, tapi isinya harus **konflik/angka**, bukan judul topik. VO dimulai tanpa jeda (sudah). |
| 2 | Shorts terbaik menahan **70–90%** penonton (*viewed vs swiped*); di bawah 50% berarti hook gagal. | vidiq (riset Paddy Galloway), biolinky.co | Target V11: ≥70%. |
| 3 | Hook **pernyataan skenario** mengalahkan hook pertanyaan **≥3x** (2.421 hook terukur). Pertanyaan murni lebih lemah daripada **klaim + pertanyaan**. | clipspeed.ai, fluxnote.io (500 video 1M+ views) | Jangan buka dengan "Tahukah kamu…?". Buka dengan klaim atau skenario, lalu tanya di akhir. |
| 4 | Di YouTube Shorts, hook **padat informasi** (angka spesifik, entitas spesifik, listicle) paling unggul. | fluxnote.io | Pakai angka yang mengejutkan: "16 kali", "135 desibel". |
| 5 | Hook **kontra-klaim** (lawan kepercayaan umum) memicu komentar "itu salah!", sinyal berbobot tinggi. **Syarat:** argumennya harus kuat. Klaim lemah memicu dislike dan "Tidak tertarik". | blitzcutai.com, faceless.so | Setiap klaim diberi bukti visual 3D + *Batas Akurasi*. |
| 6 | Format **A vs B / debat** paling mudah memancing komentar karena penonton tinggal memilih kubu. Pertanyaan **biner** menurunkan hambatan berkomentar hampir ke nol. | flowshorts.app, shortzly.com | Poll akhir kita sudah biner. V11 menjadikan **seluruh cerita** dua kubu. |
| 7 | **Kecepatan komentar** di 60 menit pertama menentukan dorongan ke tier berikutnya. | clipspeed.ai | Pin komentar pertama berisi pilihan kubu (sudah via `first_comment`). |
| 8 | **Loop**: akhiri dengan kalimat yang jawabannya adalah kalimat pertama. | vidiq, biolinky | Pertahankan loop "Karena …," → hook. |

### Formula hook V11 (≤48 karakter VO, banner ≤5 kata)

1. **Angka-Kontra:** `[angka kecil yang wajar] → [angka besar yang tak terduga]`
   Contoh: "Muatan dua kali lipat. Jalan rusak 16 kali."
2. **Skenario-Konflik:** `[kamu / situasi nyata] + [dua kubu]`
   Contoh: "135 desibel. Gentengmu ikut bergetar."
3. **Klaim-Tanya:** `[klaim yang dipercaya banyak orang] + [pertanyaan menantang]`
   Contoh: "Reaktor nuklir di negeri gempa. Setuju?"

Larangan: "Tahukah kamu", "Oh, jadi …", pembukaan pelan, judul topik sebagai hook.

### Struktur cerita pro-kontra (≈23–25 shot, 40–45 detik)

| Detik | Beat | Isi |
|---|---|---|
| 0–3 | HOOK | Angka/konflik di frame 1, aksi sudah berjalan. |
| 3–8 | TARUHAN | Kenapa ini ramai sekarang (berita, aturan, tanggal). |
| 8–18 | KUBU PRO | 2–3 argumen terkuat, masing-masing divisualkan 3D. |
| 18–28 | KUBU KONTRA | 2–3 argumen terkuat, sama adilnya. |
| 28–36 | FAKTA YANG DILEWATKAN KEDUA KUBU | *Twist* fisika/teknik yang mengubah cara melihat masalah. |
| 36–40 | BATAS AKURASI | Apa yang belum pasti / bergantung kondisi. |
| 40–45 | POLL + LOOP | "Kamu kubu mana?" A vs B, lalu kalimat loop. |

**Pagar etika (wajib):**
- Kedua kubu disajikan **sama kuat**, dengan alasan terbaiknya, bukan versi lemahnya.
- Tanpa nama politisi, tanpa partai, tanpa vonis agama. Fatwa hanya boleh disebut sebagai fakta berita, tanpa penilaian.
- **Tidak** menyentuh demo/politik praktis November 2026.
- Angka harus bisa dirujuk; korban jiwa disebut dengan hormat, tanpa sensasi.
- Narator boleh menyimpulkan **fakta teknik**, tapi keputusan kebijakan diserahkan ke penonton (poll).

## 2. Shortlist topik pro-kontra (sedang ramai dan punya sudut teknik)

| Kode | Topik | Kenapa ramai sekarang | Hook draf | Banner | Poll |
|---|---|---|---|---|---|
| **P1** | Zero ODOL (truk kelebihan muatan) | Berlaku tanpa toleransi **1 Jan 2027**. ETLE mencatat 47.361 kasus kelebihan muatan, 84,3% di atas 20% JBI (Sep–Okt 2026). | "Muatan dua kali lipat. Jalan rusak 16 kali." | 2X BERAT, 16X RUSAK | DUKUNG ZERO ODOL vs TUNDA DULU |
| **P2** | Sound horeg | Raperda Jember, aksi pemilik sound 16 Nov, 3 korban jiwa terkait karnaval Agustus 2026, Kota Malang melarang. | "135 desibel. Gentengmu ikut bergetar." | 135 DESIBEL DEPAN RUMAH | LARANG TOTAL vs ATUR DESIBEL |
| **P3** | PLTN pertama Indonesia | 30 Nov 2026: Babel dan Kalbar jadi lokasi paling ideal; target 2×250 MW SMR pada 2032. | "Reaktor nuklir di negeri gempa. Setuju?" | NUKLIR DI NEGERI GEMPA? | SETUJU vs TOLAK |
| **P4** | Mobil listrik terobos banjir | Musim hujan; anggapan "IP67 berarti kebal banjir". | "Mobil listrik terobos banjir. Aman, katanya." | KEBAL BANJIR? | LISTRIK vs BENSIN |
| **P5** | BBM campur etanol (E10) | Target mandatori E10 pada 2027, lalu E20. | "Bensinmu akan dicampur alkohol. Mesin aman?" | BENSIN CAMPUR ALKOHOL | SETUJU vs TOLAK |

### P1 — Zero ODOL
- **Pro:**
  - *Fourth power law* (AASHO Road Test): kerusakan jalan ∝ (beban gandar)⁴. Dua kali beban berarti 16× rusak; 10% kelebihan berarti +46%.
  - Umur jalan 20 tahun bisa tinggal 7 tahun (ACEA SAG 23).
  - ODOL menyumbang 10,5% kecelakaan (Bappenas); biaya perbaikan jalan ~Rp 41–42 T/tahun.
  - Rem kepanasan (brake fade) dan titik guling lebih tinggi.
- **Kontra:**
  - Ongkos sopir ~Rp 200 ribu sekali jalan "harus bawa penuh".
  - Denda hanya menyasar sopir, bukan pemilik barang.
  - Muatan dibatasi berarti ritase dan solar bertambah, dan harga barang bisa naik.
  - Truk bisa beralih ke jalan arteri.
- **Twist:** fisika menghukum gandar, bukan sopir. Truk legal pun merusak jalan ribuan kali lebih parah daripada mobil. Jadi yang menentukan adalah *beban per gandar*; solusinya bisa berupa gandar tambahan (tridem), bukan sekadar truk lebih banyak.
- **Batas akurasi:** eksponen 4 berasal dari uji 1950-an. Studi modern memberi 2,3–3,8, tergantung perkerasan.
- **Visual 3D:** truk berjungkit di jembatan timbang, aspal retak berlipat, grafik 1→16, kampas rem membara, gandar ekstra yang membagi beban.
- **Sumber:** bisnis.com 14 Okt 2026; kompas.com 21 Jun 2025; traffictechnologytoday.com (fourth power law); cnnindonesia.com 16 Feb 2026.

### P2 — Sound horeg
- **Pro:**
  - Hiburan rakyat dan budaya karnaval.
  - Nafkah ribuan pelaku usaha sound system.
  - Komunitas meminta *diatur*, bukan dilarang total.
- **Kontra:**
  - 120–135 dB, sementara batas aman 85 dB untuk 8 jam (WHO/THT).
  - Getaran frekuensi rendah merontokkan genteng dan kaca.
  - Jalan utama ditutup; 3 korban jiwa terkait karnaval Agustus 2026.
- **Twist:** desibel itu logaritmik. Setiap +10 dB berarti 10× energi, jadi 135 dB adalah ~100.000× energi 85 dB. Waktu aman terpotong separuh setiap +3 dB: 85 dB aman 8 jam, 100 dB hanya 15 menit, di atas 115 dB kurang dari 30 detik. Bass panjang gelombangnya ~3–7 m, sehingga menembus dinding dan membuat genteng beresonansi.
- **Batas akurasi:** tingkat bahaya bergantung jarak. Kajian MUI Jember mengukur >100 dB pada 10 m, ~95 dB pada 15–25 m, dan 80–90 dB pada 40 m.
- **Visual 3D:** truk sound berjalan, cincin gelombang, genteng bergetar lalu jatuh, telinga dalam (sel rambut koklea rebah), meter dB, penggaris jarak.
- **Sumber:** umm.ac.id 2 Sep 2026; beritabersatu.com 12 Nov 2026; mui.or.id 10 Sep 2026.

### P3 — PLTN
- **Pro:**
  - Listrik 24 jam, nol emisi saat beroperasi.
  - SMR 250 MW dengan pendinginan pasif.
  - Konsumsi listrik per kapita baru ~1.500 kWh, seperempat negara maju.
- **Kontra:**
  - Gempa/tsunami (Fukushima).
  - Limbah radioaktif.
  - Biaya ~USD 3,8 miliar/unit dengan pembangunan 4–5 tahun.
- **Twist:** di Fukushima, reaktor otomatis mati saat gempa. Bencananya datang karena tsunami merendam **generator cadangan pompa pendingin**. Desain pasif (sirkulasi alami) tidak butuh pompa, dan lokasi Babel termasuk zona gempa relatif rendah.
- **Batas akurasi:** lokasi dan teknologi belum ditetapkan; Perpres NEPIO belum terbit.
- **Visual 3D:** peta zona gempa, teras reaktor, batang kendali turun, generator terendam, panah konveksi pasif.
- **Sumber:** money.kompas.com 2 Des 2026; mediakampung.com 15 Okt 2026; idnfinancials.com 4 Mar 2026.

### P4 — Mobil listrik terobos banjir
- **Pro:** tanpa intake udara, jadi tak ada *water hammer*; baterai IP67; BMS memutus arus.
- **Kontra:**
  - Modul 12 V, ECU, dan sensor tidak setangguh IP67.
  - Air rob/asin memicu korosi yang muncul berminggu-minggu kemudian.
  - Ganti baterai 40–50% harga mobil.
- **Twist:** IP67 diuji di air **diam**, 1 m, selama 30 menit. Banjir punya arus, ombak dari kendaraan lain, dan lumpur.
- **Sumber:** inilah.com 28 Jan 2026 (ITB); otomotif.kompas.com 24 Jan 2026.

### P5 — Etanol E10
- **Pro:** oktan etanol 100+ sehingga anti-ngelitik; emisi CO turun; impor bensin berkurang.
- **Kontra:**
  - Higroskopis (menyerap air); karet dan seal mesin lama.
  - Energi per liter lebih rendah, E10 sekitar 3% lebih boros.
  - Bersaing dengan pangan (tebu, singkong, jagung).
- **Twist:** mesin injeksi 2010+ umumnya sudah kompatibel E10 (ITB). Yang perlu diwaspadai adalah tangki yang lama tak terpakai, tempat terjadinya pemisahan fase air.
- **Sumber:** antaranews 28 Sep 2026; cnnindonesia 21 Jul 2026; umm.ac.id 15 Nov 2025.

### Dikecualikan
- Demo dan pemakzulan Nov 2026: politik praktis, berisiko tinggi, tidak ada sudut teknik.
- Program makan gratis (MBG): sangat politis.
- Karhutla: bisa nanti sebagai topik keselamatan (asap/PM2.5), bukan pro-kontra.

## 3. Rekomendasi

**Paket V11 (12-05):** P1 ODOL (08:00), P2 Sound horeg (12:30), P3 PLTN (20:30).
- Ketiganya punya angka hook kuat (16×, 135 dB, 2032), konflik dua kubu yang nyata, dan visual 3D yang khas.
- Uji hook: P1 = Angka-Kontra, P2 = Skenario-Konflik, P3 = Klaim-Tanya. Bandingkan *viewed vs swiped* ketiganya untuk menentukan formula batch berikutnya.
