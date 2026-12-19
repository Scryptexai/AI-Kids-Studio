# V14 — "BIMA ANAK KOS": format cerita relate (Knot Theory)

**Status:** pilot 3 episode (BK-E1..E3), menunggu review creator. **Belum dijadwalkan.**

## Kenapa ganti
- Semua video K1–K3 (3D) dan N1–N3 (lidi, Sains & Survival) mentok di ~1k views.
- Retensi, awareness dan attention lemah. Feedback creator (12-19):
  - "kualitasnya masih kurang bentuk nya juga vo nya yg terlalu ai"
  - "niche cerita harus di rubah lagi"

### Keputusan creator (ask_user, 12-19)
| Aspek | Keputusan |
|---|---|
| Niche | **Cerita pendek relate Indonesia**, tokoh tetap, konflik sehari-hari, twist lucu |
| Visual | **Engine sendiri**, semua di-upgrade: figure, props, set, animasi |
| VO | Gaya **bercerita santai** (seperti teman cerita), suara **voice-02** |

## Tokoh tetap (`src/lidi/toon.py`)
| ID | Tokoh | Ciri visual |
|---|---|---|
| `bima` | **Bima** (narator, anak kos) | Kaos oranye dengan logo petir, rambut jabrik |
| `dodi` | **Dodi** (teman sekos) | Gemuk, kacamata, kaos hijau, rambut keriting |
| `ibu` | **Ibu** (ibunya Bima) | Hijab magenta, daster garis biru |
| `pak_kos` | Pak Kos | Kumis, polo merah |
| `ojol` | Driver ojol | Jaket hijau, helm hijau |
| `sari` | Tetangga / teman | Rambut cepol, kaos ungu |

## Struktur episode (tiap episode 30–36 dtk, 17–19 shot)
1. **Cold open**:
   - Wajah plus gerakan sudah ada di frame 1. Contoh: kalender sobek, HP berdering.
   - Konflik disebut di kalimat pertama (di bawah 3 detik). Tidak ada intro, tidak ada "Oh, jadi …".
2. **Eskalasi**:
   - Tiap kalimat diilustrasikan literal dan diberi FX komik: onomatope (KRUCUK, TOK TOK, BUK), sound lines, keringat, awan hujan.
   - Ada jeda komedi 0,3–0,7 dtk berisi SFX (jangkrik, sad trombone, boing, ketukan).
3. **Twist** di sepertiga akhir:
   - E1: gajian lalu ayam geprek.
   - E2: driver ternyata di belakang.
   - E3: Ibu di jendela.
4. **Pemicu komentar** "Kalian tim A atau tim B?" dengan kartu polling **TIM A vs TIM B** dan tombol SUBSCRIBE putih.
5. **Loop**: kalimat terakhir diakhiri koma dan menyambung ke kalimat pertama.

## Teknis
- **Engine**: `src/lidi/toon.py` (tokoh), `src/lidi/sets.py` (set dan props), `src/knot_v14_story.py` (naskah dan shot), `src/knot_v14_director.py` (kamera, overlay, render).
- **Audio**: `tools/prepare_v14_audio.py`
  - Kompresi jeda hanya lembut: g' = 0,10 + 0,45 (g − 0,10), maksimal 0,32 dtk. Ritme asli narator dipertahankan; V9–V13 memotong semua jeda ke 0,08–0,12 dtk sehingga terdengar seperti mesin.
  - atempo ≤ 1,08.
  - Music bed petik ringan di-duck di bawah suara.
  - Mix -14 LUFS, -1,3 dBTP, 48 kHz stereo.
- **SFX**: `src/knot_sfx_v14.py`. Semua disintesis sendiri, tanpa risiko lisensi.
- **Lip-flap**: mulut tokoh yang sedang mengucapkan kalimat kutipan bergerak mengikuti envelope VO.
- **Caption**: `captions.py --max-width 0.63`, posisi y=0,715. Wajah tokoh diletakkan di atas y≈1250.
- **QA**: `python -m tools.v14_qa BK-E1`
  - short_qa: tidak ada black frame, tidak ada frozen span.
  - Format 1080x1920 @30 fps, 48 kHz stereo, -14 ±0,5 LUFS, durasi 20–37 dtk.
  - Minimal 15 shot dan 25 objek.
  - Wajib ada baris polling dan loop.
  - Phone-check 360 px.

## YPP (lihat `docs/KEPATUHAN_YPP_FACELESS_2026.md`)
- Cerita orisinal: naskah ditulis sendiri, tokoh sendiri, gambar dan suara disintesis engine sendiri.
- Tiap episode punya konflik, twist, pertanyaan dan deskripsi yang berbeda. Tidak ada template deskripsi yang identik.
- `madeForKids: false`. Komedi sehari-hari untuk remaja dan dewasa.

## Yang perlu dipantau setelah tayang
| Metrik | Target |
|---|---|
| Viewed vs swiped away | ≥ 70% |
| Past 3 detik | ≥ 70% |
| Rata-rata durasi tonton | ≥ 80% (loop menaikkan angka >100%) |
| Komentar "tim …" | Indikator awareness |

Kalau hook lemah: A/B **hanya** kalimat pembuka.
