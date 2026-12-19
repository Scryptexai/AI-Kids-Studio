# FORMAT V15 — "Bima Anak Kos" cerita utuh 2–3 menit

Pengganti V14 (pilot 30–45 dtk dibatalkan, dinilai "AI slop": cerita gantung, loop/poll gimmick).

## Aturan inti
| Aspek | V15 |
|---|---|
| Durasi | 2:30–2:55 (batas Shorts 3:00; QA gagal jika > 179,5 dtk) |
| Format | Vertikal 1080x1920, 30 fps, 48 kHz stereo, -14 LUFS, TP ≤ -1 dBTP |
| Cerita | Satu arc utuh per episode: hook → janji/keinginan → usaha → gagal → komplikasi → klimaks → resolusi → pelajaran → penutup hangat (callback) |
| Larangan | Cliffhanger, "bersambung", loop line, poll "Tim A/B", kalimat "Oh, jadi…" |
| Suara | Multi-voice: Bima/narator `voice-02`, Dodi `voice-03`, Sari `voice-04`, Ibu `voice-05` (Bapak & penumpang: audisi saat dibuat) |
| Visual | Engine lidi in-house, ilustrasi literal tiap kalimat (≥ 40 shot, ≥ 50 objek dikenali, shot ≤ 7 dtk) |
| Audio | Bed 104 bpm (kocak) → crossfade ke bed hangat 82 bpm di klimaks emosional; SFX di jeda antar-kalimat |
| Overlay | Pill judul seri+episode 0–3,5 dtk; caption word-pop `--max-width 0.63`; SUBSCRIBE putih hanya di shot terakhir |

## Pipeline
1. Naskah `docs/naskah_v15/<EP>_*.md` (kode baris N/B/D/S/I).
2. VO per karakter → `assets/audio/v15_vo/<EP>_{nar_a,nar_b,bima_dlg,ibu,dodi,sari}.mp3`.
3. Shot list `src/knot_v15_story.py` (`EPISODES[<EP>]`), set/objek di `src/lidi/sets_v15.py`, SFX `src/knot_sfx_v15.py`.
4. `PYTHONPATH=. .venv/bin/python tools/prepare_v15_audio.py <EP>` → potong per baris, timing, mix, caption, SRT.
5. `.venv/bin/python -m src.knot_v15_director <EP> --board` (review) lalu `--render` (sekuensial).
6. `.venv/bin/python -m tools.v15_qa <EP>` + cek 360 px (`output/qa/<EP>/v15_phone_check.jpg`).
7. Upload preview ke Drive → user review → baru dijadwalkan.

## Kepatuhan YPP
Cerita orisinal, deskripsi berbeda per episode, tidak ada template berulang (lihat `docs/KEPATUHAN_YPP_FACELESS_2026.md` §3).
