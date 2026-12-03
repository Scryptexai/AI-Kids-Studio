# Standar V12 — "Bentuk Jelas" + "Jeda Bernapas"

Status: **wajib untuk semua produksi Knot Theory setelah batch V11** (V11 KT-K1..K3 tetap tayang 5 Des 2026).
Sumber: evaluasi user terhadap V11 (3 Des 2026):

> "ada beberapa detail dan bentuk yg tidak sesuai, tidak dapat dimengerti itu apa … narator terus bicara tanpa
> henti, harusnya ada sound effect di sela-selanya … yang paling krusial adalah bentuk dari semua component itu
> perlu diperjelas lagi, bukan hanya bentuk kubus, segitiga dll"

---

## 1. Evaluasi V11 (terukur)

### 1a. Audio — narator tanpa jeda

| Episode | Durasi VO | Porsi bicara | Jeda ≥ 0,3 s | Jeda terpanjang | Kata/detik |
|---|---|---|---|---|---|
| KT-K1 | 44,4 s | **90 %** | **0** | 0,14 s | 2,57 |
| KT-K2 | 44,4 s | **88 %** | **0** | 0,22 s | 2,23 |
| KT-K3 | 45,0 s | **91 %** | **0** | 0,11 s | 2,40 |

Penyebab: `tighten_vo` memotong semua jeda TTS jadi 0,08–0,12 s agar naskah ~730 karakter muat 45 s.
SFX V11 hanya "tick" 0,36 s di setiap cut — **di bawah suara narator**, jadi tidak pernah terdengar sebagai jeda.

### 1b. Visual — objek yang tidak terbaca (audit storyboard 360 px)

| Shot | Maksudnya | Yang terlihat di V11 | Akar masalah |
|---|---|---|---|
| K1 t02 | kamera tilang ETLE | tiang + garis laser merah, kamera tak terlihat | kamera = kotak kecil, tanpa lensa/kap |
| K1 t05 | jalan berlubang | jalan hitam dengan titik cyan | lubang = titik glow, bukan cekungan |
| K1 t06 | biaya Rp41 T | kubus hijau | **metafora abstrak** (uang = kubus) |
| K1 t07 | 10 % kecelakaan | deretan balok abu-abu kecil | truk terlalu kecil, tanpa detail |
| K1 t13–t15 | beban sumbu, ×16, +46 % | kubah kuning, balok, batang putih | angka diwakili bentuk abstrak |
| K2 t02 | menara speaker | kotak dengan titik lampu | speaker tanpa kerucut/corong |
| K2 t05 | pedagang & kru | kotak warna + payung | gerobak tanpa ciri |
| K2 t06 | telinga | gumpalan krem + sisir pink | telinga dari primitif, siluet salah |
| K2 t10–t12 | skala desibel, ×10, ×100.000 | penggaris sisir, kubus, kubus merah besar | **metafora abstrak** |
| K3 t02, t07, t18 | peta kandidat lokasi / cincin api / Babel | elips hijau acak | pulau digambar asal, bukan garis pantai |
| K3 t06 | 1 pelet = 1 ton batu bara | batang krem vs gumpalan hitam | pelet tanpa konteks skala |
| K3 t10 | mahal & molor | crane kecil + kotak | tak ada objek "uang/waktu" |
| K3 t14–t15 | generator & pompa | kotak kuning | generator = kotak polos |
| K3 t17, t21 | pendingin pasif | kotak cyan + pipa | sistem abstrak |
| K3 t19–t20 | lokasi/teknologi belum final, perpres | meja + kertas | dokumen tanpa ciri |

**Akar masalah (4):**
1. **Engine cuma punya kotak, silinder, bola, tabung.** Tidak bisa membuat kerucut speaker, rumah pompa, garis pantai, telinga.
2. **Metafora abstrak** — kubus untuk uang/energi/kerusakan. Penonton harus menebak.
3. **Model tanpa "ciri pengenal"** — generator = kotak kuning; speaker = kotak bertitik.
4. **Hero terlalu kecil / backdrop gelap** di beberapa shot (t07, t14, peta).

---

## 2. Aturan V12 — Bentuk Jelas

1. **Tes 1 detik tanpa label:** setiap objek hero harus bisa disebut namanya dari gambar 360 px (kecil, seperti di HP)
   **tanpa** callout. Label hanya menegaskan, bukan menjelaskan.
2. **Minimal 3 ciri pengenal per model** (contoh di library):
   - speaker = kerucut abu + dust cap + karet surround + corong tweeter + siku besi
   - generator = radiator berkisi + knalpot + panel kontrol + mesin + skid
   - pompa = motor bersirip + rumah keong + pipa berflens
   - telinga = lingkar helix + antihelix + concha + cuping + lubang telinga
3. **Dilarang kubus/bola polos untuk besaran.** Pakai benda nyata:
   uang → tumpukan uang kertas merah; kerusakan → aspal retak/berlubang; energi bunyi → genteng/kaca bergetar,
   speaker memompa; waktu → jam pasir/jam; aturan → dokumen + stempel; skala kecil → pinset + koin pembanding.
4. **Peta pakai garis pantai asli** (`indonesia_map`, `COAST` lon/lat) + pin lokasi; cincin api = garis + gunung.
5. **Angka:** digit 7-segmen (`seven_seg`) di samping objek nyata, bukan menggantikan objek.
6. **Komposisi:** hero mengisi ≥ 35 % tinggi frame; maks. 1 hero + 2 pendukung per shot; latar kontras
   (jangan objek gelap di panggung gelap).
7. **Model baru wajib lolos galeri** (`tools/model_gallery.py`): dirender sendirian, tanpa label, di ukuran
   kecil. Kalau reviewer tidak bisa menyebut namanya → tambah ciri pengenal, render ulang.

### Library V12 (`src/knot_v12_models.py`) — 27 model, semua lolos galeri

Kendaraan: `overloaded_truck` (karung goni + tali pengikat), `dump_truck_coal`, `horeg_truck`, `truck_cab`, `chassis`, `wheel` (ban bertapak + velg).
Audio: `speaker_cabinet`, `speaker_wall`, `sound_level_meter` (layar angka), `ear` (+ potongan gendang telinga).
Uang: `banknote`, `money_bundle`, `money_pile`, `coin`.
Energi/nuklir: `diesel_generator`, `water_pump`, `radiation_sign`, `waste_cask`, `fuel_pellet`, `pellet_in_tweezers`,
`cooling_tower`, `nuclear_plant`, `location_pin`, `indonesia_map` (+ `ring=True`, `highlight=`, `pins=`).
Jalan: `etle_gantry` (kamera + kap + lampu IR + flash), `pothole_road` (cekungan + bibir pecah + air keruh + retakan).
Props: `hourglass`, `draft_document` (stempel merah, kotak tanda tangan kosong), `thermometer`, `beam_balance`, `house_genteng` (genteng bisa bergetar).

Primitif baru (`src/knot_shapes.py`): `lathe` (putar profil → kerucut, mangkuk, menara), `extrude` (poligon → siluet,
tanda), `slab` (poligon datar → pulau, genangan), `torus`, `rbox`, `grille`, `smooth_closed`, `ring_poly`.

---

## 3. Aturan V12 — Jeda Bernapas + SFX

1. **Jeda kalimat ≥ 0,22 s, jeda antar-shot ≥ 0,24 s** (bukan 0,08–0,12 s).
2. **5–8 "kantong SFX" per video**, masing-masing 0,3–0,9 s tanpa suara narator, total 3,5–6 s.
   Kantong diletakkan **setelah** kalimat yang ia tegaskan; SFX-nya **tentang gambar**, bukan efek generik.
3. Penempatan baku:

| Beat | Contoh kalimat | SFX | Kantong |
|---|---|---|---|
| Hook (wajib) | "135 desibel. Gentengmu ikut bergetar." | `bass_drop` / `rumble` / `air_brake` | 0,6–0,8 s |
| Konflik | "Warga terbelah. Siapa benar?" | `crowd` / `riser` | 0,4–0,6 s |
| Angka kunci | "Aman: 85 desibel, delapan jam." | `ding` / `cash` | 0,4 s |
| Korban jiwa | "Agustus lalu, tiga nyawa melayang." | `soft_boom` (hormat, pelan) | 0,8 s |
| Sebelum twist | "Desibel bukan skala biasa." | `riser` | 0,6–0,7 s |
| Twist/reveal | "Seratus ribu kali." | `impact` | 0,6 s |
| Bukti fisik | "Genteng beresonansi." / "Tsunami merendam generatornya." | `tile_rattle` / `water_rush` / `power_down` | 0,6–0,8 s |
| Polling | "Larang total, atau atur desibel?" | `pop` | 0,3 s |

   22 SFX tersedia (`src/knot_sfx_v12.py`): impact, soft_boom, whoosh, riser, ding, pop, tick_tock, stamp,
   air_brake, truck_horn, asphalt_crack, cash, shutter, bass_drop, tile_rattle, crowd, rumble, water_rush,
   power_down, alarm, geiger, cool_water. Semua disintesis sendiri (orisinal, aman lisensi).
4. **Musik latar naik saat narator diam** (ducking dibalik), turun lagi saat bicara.
5. **Whoosh hanya di cut whip**, bukan di setiap cut (V11 terlalu ramai dan tenggelam).
6. **Anggaran naskah:** karena ~8–9 s dipakai untuk jeda + kantong, naskah V12 **≤ 600 karakter**
   (V11: 665–754). Kalimat ≤ 30 karakter tetap berlaku.
7. **Gate otomatis** (`tools/prepare_v12_audio.py`): 5–8 kantong, total 3,5–6 s, durasi ≤ 45,5 s,
   porsi bicara ≤ 82 %, -14,0 LUFS, true peak ≤ -1,2 dBTP.

Demo pada narasi V11 (tanpa memendekkan naskah, jadi > 45 s — hanya untuk didengar):

| Episode | Porsi bicara | Jeda ≥ 0,3 s | Kantong SFX |
|---|---|---|---|
| KT-K2 sebelum | 83 % | 0 | 0 |
| KT-K2 sesudah | **70 %** | **9** | 9 (5,3 s) |
| KT-K3 sebelum | 86 % | 0 | 0 |
| KT-K3 sesudah | **71 %** | **7** | 8 (4,7 s) |

File (juga disalin ke `docs/v12/`): `KT-K2_SEBELUM_v11.mp3` vs `KT-K2_SESUDAH_v12_jeda_sfx.mp3` (dan KT-K3). Galeri model: `docs/v12/v12_model_gallery.jpg`; perbandingan: `docs/v12/v12_before_after.jpg`.

---

## 4. Alur produksi V12

1. Naskah ≤ 600 karakter; setiap shot boleh punya `sfx=("key", detik)`; 5–8 kantong.
2. Scene builder **memakai library V12**; objek baru → tambahkan ke `knot_v12_models.MODELS` →
   `tools/model_gallery.py` → review tanpa label → baru dipakai.
3. TTS → `tools/prepare_v12_audio.py EP...` (tighten → pace → mix → caption).
4. Storyboard → review "tes 1 detik" per shot → render → `short_qa.py` + phone check 360 px.
5. Lembar evaluasi: `tools/v12_before_after.py` (perbandingan V11 vs V12).
