"""
Writes Zernio upload manifests for the V9 camera-grammar Shorts (KT-H06..KT-H08) after the masters are on Google
Drive (folder `1nBzSmuWbD_vbognbMZ4B9NQStpiuLcYn`, `anyone` reader), and swaps them into the slots of the LAST
three V5 Shorts that still contain the "Oh, jadi" line (KT-R04..KT-R06):

  upload/<EP>.json             metadata (hook-first description, accuracy note, A/B question, CTA)
  upload/queue/<EP>.json       status=requested, approved=true -> push triggers youtube-upload.yml
  upload/provenance/<EP>.json  engine / entrypoint / sha256 / density QA
  upload/drive_manifest.json   episode entry
  upload/cancel/<OLD>.json     cancel request for the replaced V5 Zernio post (different episode ID, so the
                               same-ID auto-supersede cannot remove it) -> processed by `--cancel-queue`
  upload/queue/<OLD>.json      status=replaced (never re-sent)

Usage: .venv/bin/python tools/update_v9_upload_manifests.py KT-H06=<drive_id> KT-H07=<drive_id> KT-H08=<drive_id>
"""

from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.knot_v9_scripts import V9_EPISODES  # noqa: E402

UPLOAD = ROOT / "upload"
REVISION = "v9_camera_grammar_45s_20plus_shots_80plus_objects_14lufs"
HASHTAGS = "#KnotTheory #Keselamatan #SainsSehariHari #CaraKerja #Shorts"

# new episode -> (slot label, scheduledFor WITA, replaced V5 episode)
SLOTS = {
    "KT-H06": ("MALAM_SHORT", "2026-12-01T20:30:00", "KT-R04"),
    "KT-H07": ("PAGI_SHORT", "2026-12-02T08:00:00", "KT-R05"),
    "KT-H08": ("SIANG_SHORT", "2026-12-02T12:30:00", "KT-R06"),
}


def build_description(ep: dict) -> tuple[str, str]:
    shots = ep["shots"]
    texts = [s["text"].strip() for s in shots]
    b_idx = [i for i, s in enumerate(shots) if s.get("boundary")]
    c_idx = next(i for i, s in enumerate(shots) if s.get("closing"))
    hook = texts[0]
    body = " ".join(texts[:b_idx[0] if b_idx else c_idx])
    b_txt = " ".join(texts[b_idx[0]:b_idx[-1] + 1]) if b_idx else ""
    if b_txt.startswith("Tapi "):
        b_txt = b_txt[5:6].upper() + b_txt[6:]
    desc = "\n\n".join(p for p in [
        body,
        f"Batas akurasi: {b_txt}" if b_txt else "",
        texts[c_idx],
        f"Referensi: {ep['reference']}",
        f"Pertanyaan diskusi: {ep['cta_question']}",
        "Tekan tombol putih di bawah agar mendapatkan hal-hal yang gak disangka setiap hari!",
        HASHTAGS,
    ] if p)
    assert desc.startswith(hook)
    assert "oh, jadi" not in desc.lower() and "oh jadi" not in desc.lower()
    return hook, desc


def main() -> None:
    pairs = dict(a.split("=", 1) for a in sys.argv[1:])
    qa = {r["episode_id"]: r for r in json.loads((ROOT / "output/qa/v9_batch_qa_summary.json").read_text(encoding="utf-8"))}
    ledger = json.loads((UPLOAD / "published.json").read_text(encoding="utf-8"))
    dm_path = UPLOAD / "drive_manifest.json"
    dm = json.loads(dm_path.read_text(encoding="utf-8"))
    (UPLOAD / "cancel").mkdir(exist_ok=True)

    for ep_id, fid in pairs.items():
        ep = V9_EPISODES[ep_id]
        slot, when, old_ep = SLOTS[ep_id]
        r = qa[ep_id]
        assert r.get("density_pass"), f"{ep_id} did not pass density QA"
        vid_name = f"{ep_id}_1080x1920_v9_master.mp4"
        dur = round(float(r["duration_s"]), 2)
        hook, desc = build_description(ep)
        assert len(ep["title"]) <= 100, ep["title"]

        meta = {
            "episode": ep_id, "slot_label": slot, "video": vid_name, "thumbnail": f"{ep_id}_thumbnail.jpg",
            "drive_file_id": fid, "size_bytes": r["bytes"], "sha256": r["sha256"], "title": ep["title"],
            "hook": hook, "description": desc, "tags": ep["tags"], "categoryId": "28", "visibility": "public",
            "madeForKids": False, "containsSyntheticMedia": False, "defaultLanguage": "id", "defaultAudioLanguage": "id",
            "first_comment": f"{ep['cta_question']} — Tulis jawabanmu di komentar & tekan tombol putih di bawah ya!",
            "scheduledFor": when, "timezone": "Asia/Makassar", "replaces": old_ep,
            "render_provenance": {"engine": "ai-kids-studio-3d-cpp", "entrypoint": "src/knot_v9_director.py",
                                  "manifest": f"upload/provenance/{ep_id}.json"},
        }
        (UPLOAD / f"{ep_id}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        q = {"episode": ep_id, "status": "requested", "approved": True, "slot": slot, "scheduledFor": when,
             "timezone": "Asia/Makassar", "visibility": "public", "revision": REVISION, "master_sha256": r["sha256"]}
        (UPLOAD / "queue" / f"{ep_id}.json").write_text(json.dumps(q, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        prov = {
            "episode": ep_id, "engine": "ai-kids-studio-3d-cpp", "entrypoint": "src/knot_v9_director.py",
            "scene_builders": "src/knot_v9_scenes.py", "script": "src/knot_v9_scripts.py",
            "skill_pipeline": ["cartoon-3d-short", "captions"], "video_filename": vid_name,
            "master_sha256": r["sha256"], "size_bytes": r["bytes"], "duration_seconds": dur, "resolution": "1080x1920",
            "fps": 30, "loudness_lufs": -14.0, "voice_id": "voice-00", "shots": r.get("shots"),
            "unique_3d_objects": r.get("unique_objects"), "density_qa": "tools/v9_density_qa.py", "camera_grammar": "src/knot_camera_grammar.py",
            "drive_file_id": fid, "replaces_episode": old_ep, "director_version": REVISION,
        }
        (UPLOAD / "provenance" / f"{ep_id}.json").write_text(json.dumps(prov, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        dm["episodes"][ep_id] = {
            "video": vid_name, "thumbnail": f"{ep_id}_thumbnail.jpg", "drive_file_id": fid, "size_bytes": r["bytes"],
            "sha256": r["sha256"], "duration_seconds": dur, "resolution": "1080x1920", "slot": slot,
            "scheduledFor": when, "timezone": "Asia/Makassar", "quality_revision": REVISION,
        }

        old = ledger.get(old_ep) or {}
        assert old.get("scheduled_for") == when, f"{old_ep} slot {old.get('scheduled_for')} != {when}"
        cancel = {"episode": old_ep, "post_id": old["post_id"], "status": "requested", "approved": True,
                  "scheduled_for": when, "replaced_by": ep_id,
                  "reason": "V5 Short memuat kalimat 'Oh, jadi'; slot diganti Short V9 (hook panas 45 detik + sinematografi kamera baru)."}
        (UPLOAD / "cancel" / f"{old_ep}.json").write_text(json.dumps(cancel, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        oq_p = UPLOAD / "queue" / f"{old_ep}.json"
        if oq_p.exists():
            oq = json.loads(oq_p.read_text(encoding="utf-8"))
            oq.update({"status": "replaced", "replaced_by": ep_id})
            oq_p.write_text(json.dumps(oq, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[UPDATED {ep_id}] {slot} {when} replaces {old_ep} ({old['post_id']}) | fid={fid} | "
              f"{r['bytes'] / 1e6:.2f} MB | {dur:.2f}s | shots={r.get('shots')} objects={r.get('unique_objects')}")

    dm_path.write_text(json.dumps(dm, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
