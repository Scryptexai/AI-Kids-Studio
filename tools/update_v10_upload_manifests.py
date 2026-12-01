"""
Writes Zernio upload manifests for the V10 Set B (cuaca ekstrem) Shorts KT-W1..KT-W3 after the masters are on Google
Drive (folder `1nBzSmuWbD_vbognbMZ4B9NQStpiuLcYn`, `anyone` reader). These fill NEW slots on 2026-12-04 (the queue
ended 12-03 20:30), so nothing is replaced or cancelled.

  upload/<EP>.json             metadata (hook-first description, accuracy note, A/B question, CTA)
  upload/queue/<EP>.json       status=requested, approved=true -> push triggers youtube-upload.yml
  upload/provenance/<EP>.json  engine / entrypoint / sha256 / density QA
  upload/drive_manifest.json   episode entry

Needs output/qa/v10_batch_qa_summary.json (written by tools/v10_qa.py).

Usage: .venv/bin/python tools/update_v10_upload_manifests.py KT-W1=<drive_id> KT-W2=<drive_id> KT-W3=<drive_id>
"""

from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from src.knot_v10_scripts import V10_EPISODES  # noqa: E402
from update_v9_upload_manifests import build_description  # noqa: E402

UPLOAD = ROOT / "upload"
REVISION = "v10_weather_set_b_45s_20plus_shots_50plus_objects_14lufs"

SLOTS = {
    "KT-W1": ("PAGI_SHORT", "2026-12-04T08:00:00"),
    "KT-W2": ("SIANG_SHORT", "2026-12-04T12:30:00"),
    "KT-W3": ("MALAM_SHORT", "2026-12-04T20:30:00"),
}


def main() -> None:
    pairs = dict(a.split("=", 1) for a in sys.argv[1:])
    qa = {r["episode_id"]: r for r in json.loads((ROOT / "output/qa/v10_batch_qa_summary.json").read_text(encoding="utf-8"))}
    ledger = json.loads((UPLOAD / "published.json").read_text(encoding="utf-8"))
    taken = {v.get("scheduled_for") for v in ledger.values() if v.get("status") == "scheduled"}
    dm_path = UPLOAD / "drive_manifest.json"
    dm = json.loads(dm_path.read_text(encoding="utf-8"))

    for ep_id, fid in pairs.items():
        ep = V10_EPISODES[ep_id]
        slot, when = SLOTS[ep_id]
        assert when not in taken, f"{when} already has a scheduled post"
        r = qa[ep_id]
        assert r.get("density_pass"), f"{ep_id} did not pass density QA"
        vid_name = f"{ep_id}_1080x1920_v10_master.mp4"
        dur = round(float(r["duration_s"]), 2)
        hook, desc = build_description(ep)
        assert len(ep["title"]) <= 100, ep["title"]

        meta = {
            "episode": ep_id, "slot_label": slot, "video": vid_name, "thumbnail": f"{ep_id}_thumbnail.jpg",
            "drive_file_id": fid, "size_bytes": r["bytes"], "sha256": r["sha256"], "title": ep["title"],
            "hook": hook, "description": desc, "tags": ep["tags"], "categoryId": "28", "visibility": "public",
            "madeForKids": False, "containsSyntheticMedia": False, "defaultLanguage": "id", "defaultAudioLanguage": "id",
            "first_comment": f"{ep['cta_question']} — Tulis jawabanmu di komentar & tekan tombol putih di bawah ya!",
            "scheduledFor": when, "timezone": "Asia/Makassar",
            "render_provenance": {"engine": "ai-kids-studio-3d-cpp", "entrypoint": "src/knot_v10_director.py",
                                  "manifest": f"upload/provenance/{ep_id}.json"},
        }
        (UPLOAD / f"{ep_id}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        q = {"episode": ep_id, "status": "requested", "approved": True, "slot": slot, "scheduledFor": when,
             "timezone": "Asia/Makassar", "visibility": "public", "revision": REVISION, "master_sha256": r["sha256"]}
        (UPLOAD / "queue" / f"{ep_id}.json").write_text(json.dumps(q, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        prov = {
            "episode": ep_id, "engine": "ai-kids-studio-3d-cpp", "entrypoint": "src/knot_v10_director.py",
            "scene_builders": "src/knot_v10_scenes.py", "script": "src/knot_v10_scripts.py",
            "skill_pipeline": ["cartoon-3d-short", "captions"], "video_filename": vid_name,
            "master_sha256": r["sha256"], "size_bytes": r["bytes"], "duration_seconds": dur, "resolution": "1080x1920",
            "fps": 30, "loudness_lufs": -14.0, "voice_id": "voice-00", "shots": r.get("shots"),
            "unique_3d_objects": r.get("unique_objects"), "density_qa": "tools/v9_density_qa.py:qa_episode",
            "camera_grammar": "src/knot_camera_grammar.py", "drive_file_id": fid, "director_version": REVISION,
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
