"""
Zernio upload manifests for V13 Sains & Survival (lidi sinematik 2D): KT-N1..KT-N3.

Same contract as tools/update_v12_upload_manifests.py (YPP rule 7: per-episode description with its own calculation
paragraph, labels, question and hashtags), but provenance points at the 2D lidi engine and QA comes from
src/knot_v13_director.qa_density + short_qa (tools/render_v9_batch.run_qa_single -> output/qa/<EP>/v9_result.json).

Usage: .venv/bin/python -m tools.update_v13_upload_manifests            # write upload/<EP>.json, queue, provenance, drive manifest
       .venv/bin/python -m tools.update_v13_upload_manifests --preview  # print descriptions only
"""
from __future__ import annotations

import hashlib
import importlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

v13 = importlib.import_module("src.knot_v13_scripts")
V9_EPISODES = importlib.import_module("src.knot_v9_scripts").V9_EPISODES

UPLOAD = ROOT / "upload"
REVISION = "v13_lidi_sinematik_sains_survival_45s_14lufs"

DRIVE = json.loads((UPLOAD / "drive_v13_preview.json").read_text(encoding="utf-8"))["files"]

SLOTS = {   # 2 Shorts/day; approved by the creator 12-09 ("jadwalkan")
    "KT-N1": ("PAGI_SHORT", "2026-12-10T08:00:00"),
    "KT-N2": ("MALAM_SHORT", "2026-12-10T20:30:00"),
    "KT-N3": ("PAGI_SHORT", "2026-12-11T08:00:00"),
}

DESC_STYLE = {
    "KT-N1": {
        "calc": "Hitungan kami: 100 km/jam = 100.000 m / 3.600 s = 27,8 m per detik. Terpejam 4 detik = 111 meter "
                "tanpa ada yang memegang setir — lebih panjang dari lapangan sepak bola standar (105 m). "
                "Korlantas memakai contoh serupa: 3 detik di 96 km/jam = keluar jalur sekitar 100 m.",
        "acc": "Batas hitungan",
        "acc_txt": "Angka 111 m mengasumsikan kecepatan tetap dan jalan lurus. Di dunia nyata mobil bisa melambat, "
                   "berbelok, atau menabrak lebih cepat; durasi microsleep pun berbeda-beda tiap orang.",
        "src": "Rujukan keselamatan",
        "ask": "Kamu yang memutuskan",
        "close": "Kantuk bukan soal niat, tapi soal otak yang butuh tidur. Pilih jawabanmu di komentar dan ceritakan "
                 "trik paling ampuh yang pernah menyelamatkanmu saat perjalanan malam.",
    },
    "KT-N2": {
        "calc": "Perkiraan kami (orde besaran): penumpang 60 kg melaju 60 km/jam = 16,7 m/s. Tanpa sabuk ia baru "
                "berhenti saat menghantam sandaran depan, kira-kira dalam 15 cm. Perlambatan a = v²/2d ≈ 930 m/s² "
                "(~95 g), gaya ≈ 56 kN ≈ 5,7 ton-gaya. Dengan sabuk, tubuh ikut melambat bersama mobil dalam ±65 cm, "
                "sehingga gayanya kira-kira tinggal seperempat.",
        "acc": "Perlu dicatat",
        "acc_txt": "Ini perhitungan sederhana, bukan hasil uji tabrak. Jarak henti sebenarnya bergantung pada jok, "
                   "posisi duduk, dan arah benturan; angka 5 ton menunjukkan skala, bukan nilai pasti.",
        "src": "Dasar hukum & fisika",
        "ask": "Jujur saja",
        "close": "Sabuk belakang memang belum diwajibkan undang-undang, tapi hukum gerak berlaku untuk semua kursi. "
                 "Jawab jujur di komentar, lalu tag teman yang paling sering duduk di belakang.",
    },
    "KT-N3": {
        "calc": "Hitungan energi percikan: tubuh manusia menyimpan muatan seperti kapasitor sekitar 150 pF. "
                "Pada ±15.000 volt, E = ½·C·V² ≈ 17 milijoule. Uap bensin bisa menyala dengan energi minimum "
                "sekitar 0,2 mJ — percikan dari tubuhmu kira-kira 80 kali lebih besar dari yang dibutuhkan.",
        "acc": "Konteks penting",
        "acc_txt": "Tegangan statis tubuh bervariasi (bergantung kelembapan, bahan baju, dan jok). Data kebakaran "
                   "berasal dari catatan Petroleum Equipment Institute di AS; HP tetap sebaiknya tidak dipakai di "
                   "SPBU karena membuat lengah.",
        "src": "Sumber data",
        "ask": "Tebak dulu",
        "close": "Mitos HP di SPBU sudah beredar puluhan tahun, padahal kebiasaan masuk-keluar mobil saat mengisi "
                 "jauh lebih jarang dibahas. Tulis jawabanmu dan kebiasaanmu saat isi bensin.",
    },
}


def sha256_file(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_description(ep_id: str, ep: dict) -> tuple[str, str]:
    st = DESC_STYLE[ep_id]
    shots = ep["shots"]
    texts = [s["text"].strip() for s in shots]
    b_idx = [i for i, s in enumerate(shots) if s.get("boundary")]
    c_idx = next(i for i, s in enumerate(shots) if s.get("closing"))
    hook = texts[0]
    body = " ".join(texts[:b_idx[0] if b_idx else c_idx])
    tags = "#Shorts " + " ".join("#" + t.replace(" ", "") for t in ep["tags"][1:6])
    desc = "\n\n".join(p for p in [
        body, st["calc"], f"{st['acc']}: {st['acc_txt']}", f"{st['src']}: {ep['reference']}",
        f"{st['ask']}: {ep['cta_question']}", st["close"], tags,
    ] if p)
    assert desc.startswith(hook) and len(desc) <= 5000
    assert "oh, jadi" not in desc.lower() and "oh jadi" not in desc.lower()
    return hook, desc


def main() -> None:
    if "--preview" in sys.argv:
        for ep_id in v13.V13_ORDER:
            print(f"===== {ep_id} | {V9_EPISODES[ep_id]['title']}\n{build_description(ep_id, V9_EPISODES[ep_id])[1]}\n")
        return
    from src.knot_v13_director import qa_density
    ledger = json.loads((UPLOAD / "published.json").read_text(encoding="utf-8"))
    taken = {v.get("scheduled_for") for k, v in ledger.items() if v.get("status") == "scheduled" and k not in SLOTS}
    dm_path = UPLOAD / "drive_manifest.json"
    dm = json.loads(dm_path.read_text(encoding="utf-8"))

    for ep_id in v13.V13_ORDER:
        ep = V9_EPISODES[ep_id]
        slot, when = SLOTS[ep_id]
        assert when not in taken, f"{when} already has a scheduled post"
        assert ep_id not in ledger, f"{ep_id} already in ledger"
        mp4 = ROOT / "output" / f"{ep_id}_master.mp4"
        qa = json.loads((ROOT / "output/qa" / ep_id / "v9_result.json").read_text(encoding="utf-8"))
        sha, size = sha256_file(mp4), mp4.stat().st_size
        assert sha == qa["sha256"], f"{ep_id}: master changed since short_qa"
        assert size == DRIVE[ep_id]["bytes"], f"{ep_id}: Drive copy size {DRIVE[ep_id]['bytes']} != local {size}"
        dens = qa_density(ep_id)
        assert dens["pass"], f"{ep_id} density QA failed: {dens['fails']}"
        fid = DRIVE[ep_id]["video"]
        vid_name = f"{ep_id}_1080x1920_v13_master.mp4"
        dur = round(float(qa["duration_s"]), 2)
        hook, desc = build_description(ep_id, ep)
        assert len(ep["title"]) <= 100, ep["title"]

        meta = {
            "episode": ep_id, "slot_label": slot, "video": vid_name, "thumbnail": f"{ep_id}_thumbnail.jpg",
            "drive_file_id": fid, "size_bytes": size, "sha256": sha, "title": ep["title"],
            "hook": hook, "description": desc, "tags": ep["tags"], "categoryId": "28", "visibility": "public",
            "madeForKids": False, "containsSyntheticMedia": False, "defaultLanguage": "id", "defaultAudioLanguage": "id",
            "first_comment": f"{ep['cta_question']} Pilih A atau B di komentar — alasan paling masuk akal kami sematkan.",
            "scheduledFor": when, "timezone": "Asia/Makassar",
            "render_provenance": {"engine": "ai-kids-studio-lidi-2d", "entrypoint": "src/knot_v13_director.py",
                                  "manifest": f"upload/provenance/{ep_id}.json"},
        }
        (UPLOAD / f"{ep_id}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        q = {"episode": ep_id, "status": "requested", "approved": True, "slot": slot, "scheduledFor": when,
             "timezone": "Asia/Makassar", "visibility": "public", "revision": REVISION, "master_sha256": sha,
             "note": "V13 Sains & Survival (lidi sinematik) — disetujui kreator 12-09 setelah preview Drive."}
        (UPLOAD / "queue" / f"{ep_id}.json").write_text(json.dumps(q, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        prov = {
            "episode": ep_id, "engine": "ai-kids-studio-lidi-2d", "entrypoint": "src/knot_v13_director.py",
            "scene_builders": "src/knot_v13_scenes.py", "drawing_lib": "src/lidi/", "script": "src/knot_v13_scripts.py",
            "skill_pipeline": ["captions"], "video_filename": vid_name, "master_sha256": sha, "size_bytes": size,
            "duration_seconds": dur, "resolution": "1080x1920", "fps": 30, "loudness_lufs": -14.0, "voice_id": "voice-00",
            "shots": dens["shots"], "unique_objects": dens["unique_objects"],
            "density_qa": "src/knot_v13_director.py:qa_density", "camera_grammar": "src/knot_v13_director.py:cam2d",
            "sfx_pockets": "src/knot_sfx_v12.py", "hook_formula": v13.HOOK_FORMULA[ep_id],
            "original_analysis": v13.ORIGINAL_ANALYSIS[ep_id], "ypp_variety_gate": "tools/ypp_variety_check.py",
            "drive_file_id": fid, "director_version": REVISION,
        }
        (UPLOAD / "provenance" / f"{ep_id}.json").write_text(json.dumps(prov, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        dm["episodes"][ep_id] = {
            "video": vid_name, "thumbnail": f"{ep_id}_thumbnail.jpg", "drive_file_id": fid, "size_bytes": size,
            "sha256": sha, "duration_seconds": dur, "resolution": "1080x1920", "slot": slot,
            "scheduledFor": when, "timezone": "Asia/Makassar", "quality_revision": REVISION,
        }
        print(f"[UPDATED {ep_id}] {slot} {when} | fid={fid} | {size / 1e6:.2f} MB | {dur:.2f}s | "
              f"shots={dens['shots']} objects={dens['unique_objects']}")
    dm_path.write_text(json.dumps(dm, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
