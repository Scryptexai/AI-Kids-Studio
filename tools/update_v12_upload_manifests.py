"""
Zernio upload manifests for the V12-YPP remake of KT-K1..KT-K3 (the V11 posts of 12-05 were cancelled by run
47318570182). The SAME episode IDs are requeued with a new master (new sha256 => upload_zernio sends them again).

YPP rule 7 (docs/KEPATUHAN_YPP_FACELESS_2026.md §3): every description is written per episode — no shared closer,
an original-calculation paragraph ("hitungan kami"), episode-specific labels for the accuracy note / sources /
question, and hashtags taken from the episode's own tags.

  upload/<EP>.json             metadata
  upload/queue/<EP>.json       status=requested, approved=true, new revision (push triggers youtube-upload.yml)
  upload/provenance/<EP>.json  engine / entrypoint / sha256 / density QA
  upload/drive_manifest.json   episode entry

Needs output/qa/v12_batch_qa_summary.json (tools/v12_qa.py).

Usage: .venv/bin/python tools/update_v12_upload_manifests.py KT-K1=<drive_id> KT-K2=<drive_id> KT-K3=<drive_id>
       .venv/bin/python tools/update_v12_upload_manifests.py --preview      # print the descriptions only
"""

from __future__ import annotations

import importlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

v12 = importlib.import_module("src.knot_v12_scripts")
V9_EPISODES = importlib.import_module("src.knot_v9_scripts").V9_EPISODES

UPLOAD = ROOT / "upload"
REVISION = "v12_ypp_bentuk_jelas_jeda_sfx_45s_14lufs"

SLOTS = {   # 2 Shorts/day from 12-06 (decision 12-04)
    "KT-K1": ("PAGI_SHORT", "2026-12-06T08:00:00"),
    "KT-K2": ("MALAM_SHORT", "2026-12-06T20:30:00"),
    "KT-K3": ("PAGI_SHORT", "2026-12-07T08:00:00"),
}

# Per-episode wording (never shared between episodes).
DESC_STYLE = {
    "KT-K1": {
        "calc": "Hitungan kami (3 sumbu vs 2 sumbu, muatan sama): kerusakan per sumbu ~ beban^4, jadi total ~ W^4/n^3. "
                "(2/3)^3 = 0,30 — kerusakan jalan turun sekitar 70 % tanpa mengurangi muatan.",
        "acc": "Catatan akurasi",
        "acc_txt": "Hukum pangkat empat berasal dari uji jalan AASHO 1958. Studi modern menemukan pangkat 2 sampai 4 "
                   "tergantung struktur jalan, jadi '16 kali' adalah batas atas, bukan angka pasti.",
        "src": "Data & rujukan",
        "ask": "Polling kolom komentar",
        "close": "Video ini netral: kami hanya menghitung fisika jalannya. Keputusan kebijakannya ada di tanganmu — "
                 "tulis DUKUNG atau TUNDA, plus alasan paling kuatmu.",
    },
    "KT-K2": {
        "calc": "Cara kami menghitung jarak aman: di medan terbuka bunyi turun ~6 dB tiap jarak berlipat dua. "
                "Dari 100 dB di 10 m: 20 m = 94, 40 m = 88, ~56 m = 85 dB. Angka ini cocok dengan pengukuran "
                "lapangan 80-90 dB di 40 m. Di gang sempit, pantulan tembok membuatnya lebih jauh lagi.",
        "acc": "Yang belum pasti",
        "acc_txt": "Angka 55 m berlaku di lapangan terbuka tanpa pantulan. Di permukiman padat hasilnya bisa berbeda, "
                   "dan 100 dB itu diukur di 10 m, bukan tepat di depan corong speaker.",
        "src": "Sumber angka",
        "ask": "Pertanyaan untukmu",
        "close": "Kami tidak memihak penyelenggara maupun warga — bunyi tetap fisika. "
                 "Menurutmu aturan desibel cukup, atau perlu larangan? Ceritakan pengalaman di kampungmu.",
    },
    "KT-K3": {
        "calc": "Kenapa harus terus didinginkan? Sejam setelah reaktor padam, panas peluruhan masih ~1-1,5 % daya termal. "
                "Untuk unit Fukushima 2.381 MWt itu berarti ~25-35 MW — setara ~10 ribu pemanas air 3 kW yang menyala bersamaan, "
                "dan semuanya harus dibuang lewat air pendingin.",
        "acc": "Batas pengetahuan kami",
        "acc_txt": "Lokasi PLTN belum final dan perpresnya masih ditunggu. Angka panas peluruhan di atas adalah perkiraan "
                   "orde besaran untuk reaktor Fukushima, bukan data SMR yang akan dibangun.",
        "src": "Referensi teknis",
        "ask": "Diskusi",
        "close": "Episode ini menjelaskan teknik reaktornya saja, bukan rekomendasi politik. "
                 "Kalau kamu tinggal dekat lokasi kandidat, pilih SETUJU atau TOLAK dan sebutkan syaratmu.",
    },
}


def build_description_v12(ep_id: str, ep: dict) -> tuple[str, str]:
    st = DESC_STYLE[ep_id]
    shots = ep["shots"]
    texts = [s["text"].strip() for s in shots]
    b_idx = [i for i, s in enumerate(shots) if s.get("boundary")]
    c_idx = next(i for i, s in enumerate(shots) if s.get("closing"))
    hook = texts[0]
    body = " ".join(texts[:b_idx[0] if b_idx else c_idx])
    tags = "#Shorts " + " ".join("#" + t.replace(" ", "") for t in ep["tags"][1:6])
    desc = "\n\n".join(p for p in [
        body,
        st["calc"],
        f"{st['acc']}: {st['acc_txt']}",
        f"{st['src']}: {ep['reference']}",
        f"{st['ask']}: {ep['cta_question']}",
        st["close"],
        tags,
    ] if p)
    assert desc.startswith(hook) and len(desc) <= 5000
    assert "oh, jadi" not in desc.lower() and "oh jadi" not in desc.lower()
    return hook, desc


def main() -> None:
    if "--preview" in sys.argv:
        for ep_id in v12.V12_ORDER:
            print(f"===== {ep_id} | {V9_EPISODES[ep_id]['title']}\n{build_description_v12(ep_id, V9_EPISODES[ep_id])[1]}\n")
        return
    pairs = dict(a.split("=", 1) for a in sys.argv[1:])
    qa = {r["episode_id"]: r for r in json.loads((ROOT / "output/qa/v12_batch_qa_summary.json").read_text(encoding="utf-8"))}
    ledger = json.loads((UPLOAD / "published.json").read_text(encoding="utf-8"))
    taken = {v.get("scheduled_for") for k, v in ledger.items() if v.get("status") == "scheduled" and k not in pairs}
    dm_path = UPLOAD / "drive_manifest.json"
    dm = json.loads(dm_path.read_text(encoding="utf-8"))

    for ep_id, fid in pairs.items():
        ep = V9_EPISODES[ep_id]
        slot, when = SLOTS[ep_id]
        assert when not in taken, f"{when} already has a scheduled post"
        assert ledger.get(ep_id, {}).get("status") in (None, "cancelled"), f"{ep_id}: V11 post not cancelled in ledger"
        r = qa[ep_id]
        assert r.get("density_pass"), f"{ep_id} did not pass density QA"
        vid_name = f"{ep_id}_1080x1920_v12_master.mp4"
        dur = round(float(r["duration_s"]), 2)
        hook, desc = build_description_v12(ep_id, ep)
        assert len(ep["title"]) <= 100, ep["title"]

        meta = {
            "episode": ep_id, "slot_label": slot, "video": vid_name, "thumbnail": f"{ep_id}_thumbnail.jpg",
            "drive_file_id": fid, "size_bytes": r["bytes"], "sha256": r["sha256"], "title": ep["title"],
            "hook": hook, "description": desc, "tags": ep["tags"], "categoryId": "28", "visibility": "public",
            "madeForKids": False, "containsSyntheticMedia": False, "defaultLanguage": "id", "defaultAudioLanguage": "id",
            "first_comment": f"{ep['cta_question']} Jawab di komentar, alasanmu yang paling masuk akal kami sematkan.",
            "scheduledFor": when, "timezone": "Asia/Makassar",
            "render_provenance": {"engine": "ai-kids-studio-3d-cpp", "entrypoint": "src/knot_v12_director.py",
                                  "manifest": f"upload/provenance/{ep_id}.json"},
        }
        (UPLOAD / f"{ep_id}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        q = {"episode": ep_id, "status": "requested", "approved": True, "slot": slot, "scheduledFor": when,
             "timezone": "Asia/Makassar", "visibility": "public", "revision": REVISION, "master_sha256": r["sha256"],
             "note": "Remake V12-YPP; versi V11 (slot 12-05) sudah dibatalkan."}
        (UPLOAD / "queue" / f"{ep_id}.json").write_text(json.dumps(q, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        prov = {
            "episode": ep_id, "engine": "ai-kids-studio-3d-cpp", "entrypoint": "src/knot_v12_director.py",
            "scene_builders": "src/knot_v12_scenes.py", "models": "src/knot_v12_models.py", "script": "src/knot_v12_scripts.py",
            "skill_pipeline": ["cartoon-3d-short", "captions"], "video_filename": vid_name,
            "master_sha256": r["sha256"], "size_bytes": r["bytes"], "duration_seconds": dur, "resolution": "1080x1920",
            "fps": 30, "loudness_lufs": -14.0, "voice_id": "voice-00", "shots": r.get("shots"),
            "unique_3d_objects": r.get("unique_objects"), "density_qa": "tools/v9_density_qa.py:qa_episode",
            "camera_grammar": "src/knot_camera_grammar.py", "sfx_pockets": "src/knot_sfx_v12.py",
            "hook_formula": v12.HOOK_FORMULA[ep_id], "original_analysis": v12.ORIGINAL_ANALYSIS[ep_id],
            "ypp_variety_gate": "tools/ypp_variety_check.py", "drive_file_id": fid, "director_version": REVISION,
        }
        (UPLOAD / "provenance" / f"{ep_id}.json").write_text(json.dumps(prov, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        dm["episodes"][ep_id] = {
            "video": vid_name, "thumbnail": f"{ep_id}_thumbnail.jpg", "drive_file_id": fid, "size_bytes": r["bytes"],
            "sha256": r["sha256"], "duration_seconds": dur, "resolution": "1080x1920", "slot": slot,
            "scheduledFor": when, "timezone": "Asia/Makassar", "quality_revision": REVISION,
        }
        print(f"[UPDATED {ep_id}] {slot} {when} | fid={fid} | {r['bytes'] / 1e6:.2f} MB | {dur:.2f}s | "
              f"shots={r.get('shots')} objects={r.get('unique_objects')}")

    dm_path.write_text(json.dumps(dm, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
