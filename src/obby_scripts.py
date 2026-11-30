"""
Obby Sains — kids-content pilot on the Knot Theory V9 engine (`src/obby_scripts.py`)

Pivot candidate (see chat 2026-11-30): same 3D renderer + camera grammar, but a blocky "obby" (obstacle course)
game look for kids 6-12. Differences from the V8/V9 Knot Theory rules:
  - audience = kids -> YouTube `madeForKids: true` (comments off), so the A/B *comment* poll is replaced by an
    on-screen 3-2-1 CHOICE COUNTDOWN right after the hook (interaction without comments)
  - generic blocky avatar + obby props only: no Roblox name / logo / UI anywhere (trademark)
  - safety boundary is spoken in kid language ("lava sungguhan ... jangan pernah dekati api")
  - still: danger/choice in frame 1, <= 5-word banner, 20+ shots, 50+ 3D objects, loop line into the hook

Episode OB-P01 "Lantai Lava: Besi atau Kayu?" — heat conduction (metal: packed atoms + free electrons -> fast;
wood: air-filled cells -> slow), real-life link (pan handle, spoon), real-lava safety boundary.

Registers itself into the V9 tables (`knot_v9_scripts.STORY` / `V9_EPISODES`, `knot_v9_scenes.SCENE_META`) so the
V9 audio prep, director, density QA and phone check run unchanged. Import this module BEFORE `knot_v9_director`.
"""

from __future__ import annotations

import re

import src.obby_scenes  # noqa: F401  (registers OB-P01 builders + SCENE_META)
import src.knot_v9_scripts as v9s
from src.knot_camera_grammar import validate_cam_plan

OBBY_ORDER = ["OB-P01"]
MIN_SHOTS = 20
MIN_OBJECTS = 50
MAX_CHARS = 800
BANNED = ("oh, jadi", "oh jadi", "roblox", "di video ini", "halo semua", "batas akurasi")

_S = dict

STORY = {
    "OB-P01": {
        "hook_banner": "BESI ATAU KAYU?",
        "sub": "OBBY SAINS",
        "accent": "#FACC15",
        "bg": ((0.30, 0.52, 0.95), (0.98, 0.78, 0.55)),
        "title": "Lantai Lava! Lompat ke Besi atau Kayu? | Obby Sains",
        "cta_question": "Kamu pilih apa? (BESI vs KAYU)",
        "reference": "Konduksi panas: logam (kisi atom rapat + elektron bebas) vs kayu (sel berisi udara). "
                     "Konduktivitas termal: baja ~50 W/mK, kayu ~0,12 W/mK, udara ~0,026 W/mK.",
        "tags": ["obby sains", "sains anak", "lantai lava", "eksperimen sains", "belajar sains", "konduksi panas",
                 "animasi edukasi", "shorts anak"],
        "shots": [
            _S(scene="lava_choice", badge="BESI ATAU KAYU?", ptr="", cam="hero_low",
               text="Lantainya lava! Lompat ke besi, atau kayu?"),
            _S(scene="countdown", badge="PILIH SEKARANG!", ptr="", cam="push_in",
               text="Pilih sekarang! Tiga, dua, satu!"),
            _S(scene="jump_metal", badge="LOMPAT KE BESI", ptr="PIJAKAN BESI", cam="track", whip=True,
               text="Kamu lompat ke besi."),
            _S(scene="metal_hot", badge="ADUH, PANAS!", ptr="BESI MEMBARA", cam="crash_zoom",
               text="Aduh! Panas, panas, panas!"),
            _S(scene="feet_steam", badge="SEPATU BERASAP", ptr="SOL SEPATU", cam="macro",
               text="Sepatumu sampai berasap!"),
            _S(scene="jump_back", badge="BALIK LAGI!", ptr="TEMPAT AMAN", cam="crane_up",
               text="Cepat, lompat balik!"),
            _S(scene="why_metal", badge="KENAPA?", ptr="BESI CEPAT PANAS", cam="dutch",
               text="Kenapa besi cepat panas?"),
            _S(scene="metal_zoom", badge="INTIP KE DALAM BESI", ptr="KACA PEMBESAR", cam="pull_reveal", whip=True,
               text="Ayo intip ke dalam besi."),
            _S(scene="atoms_rows", badge="BUTIRAN RAPAT", ptr="ATOM BESI", cam="macro",
               text="Butiran kecilnya berbaris rapat."),
            _S(scene="heat_pass", badge="BAWAH KENA PANAS", ptr="MULAI BERGOYANG", cam="track",
               text="Yang bawah kena panas, langsung bergoyang."),
            _S(scene="chain", badge="MENULAR KE ATAS", ptr="TABRAK TETANGGA", cam="orbit",
               text="Goyangannya menular ke atas."),
            _S(scene="electrons", badge="ELEKTRON NGEBUT", ptr="ELEKTRON BEBAS", cam="push_in",
               text="Elektron kecil ikut membawa panas."),
            _S(scene="wood_zoom", badge="SEKARANG KAYU", ptr="KAYU DIBELAH", cam="pull_reveal", whip=True,
               text="Sekarang, intip kayu."),
            _S(scene="wood_cells", badge="LORONG BERISI UDARA", ptr="RONGGA UDARA", cam="macro",
               text="Kayu penuh lorong kecil berisi udara."),
            _S(scene="air_slow", badge="UDARA LAMBAT", ptr="PANAS MERAYAP", cam="orbit",
               text="Udara lambat menghantar panas."),
            _S(scene="jump_wood", badge="LOMPAT KE KAYU", ptr="TETAP ADEM", cam="hero_low",
               text="Jadi kamu lompat ke kayu. Aman!"),
            _S(scene="checkpoint", badge="CHECKPOINT!", ptr="BENDERA CHECKPOINT", cam="crane_up",
               text="Checkpoint! Kamu lolos!"),
            _S(scene="pan_kitchen", badge="DI DAPUR JUGA", ptr="GAGANG KAYU", cam="orbit", whip=True,
               text="Makanya gagang panci dari kayu atau plastik."),
            _S(scene="spoon_soup", badge="SENDOK DI SUP", ptr="SENDOK BESI PANAS", cam="macro",
               text="Sendok besi cepat panas, sendok kayu tetap adem."),
            _S(scene="real_lava", badge="INGAT!", ptr="KAYU PUN TERBAKAR", cam="top_down", boundary=True,
               text="Tapi di lava sungguhan, kayu pun terbakar!"),
            _S(scene="safety", badge="JAGA JARAK", ptr="JANGAN DEKAT-DEKAT", cam="crane_down", boundary=True,
               text="Jangan pernah dekati api atau lava sungguhan, ya."),
            _S(scene="applause", badge="KAMU HEBAT!", ptr="", cam="stage", closing=True,
               text="Tadi pilih kayu? Tepuk tangan!"),
            _S(scene="cta", badge="LEVEL BERIKUTNYA", ptr="", cam="stage",
               text="Tekan tombol putih. Karena di level berikutnya,"),
        ],
    },
}


def _register() -> None:
    for ep_id in OBBY_ORDER:
        v9s.STORY[ep_id] = STORY[ep_id]
        ep = v9s._build_episode(ep_id)
        ep["story_version"] = "obby_pilot_v1"
        ep["made_for_kids"] = True
        v9s.V9_EPISODES[ep_id] = ep


_register()
OBBY_EPISODES = {ep: v9s.V9_EPISODES[ep] for ep in OBBY_ORDER}


def full_text(ep_id: str) -> str:
    return " ".join(s["text"].strip() for s in OBBY_EPISODES[ep_id]["shots"])


def verify(check_objects: bool = False) -> dict:
    out = {}
    for ep_id in OBBY_ORDER:
        ep = OBBY_EPISODES[ep_id]
        shots = ep["shots"]
        txt = full_text(ep_id)
        bad = [b for b in BANNED if b in txt.lower() or b in ep["title"].lower()]
        assert not bad, f"{ep_id}: banned {bad}"
        assert len(shots) >= MIN_SHOTS, f"{ep_id}: {len(shots)} shots"
        assert len(txt) <= MAX_CHARS, f"{ep_id}: {len(txt)} chars"
        assert len(ep["hook_banner"].split()) <= 5
        assert re.search(r"[.!?]$", shots[0]["text"])
        assert shots[1]["recipe"] == "countdown_choice", "choice countdown must follow the hook"
        assert any(s["boundary"] for s in shots) and sum(s["closing"] for s in shots) == 1
        assert shots[-1]["recipe"] == "cta_white_stage" and shots[-1]["text"].rstrip().endswith(",")
        cam = validate_cam_plan(ep_id, shots)
        uniq = None
        if check_objects:
            from src.knot_v9_scenes import episode_object_ids
            uniq = len(episode_object_ids(ep_id))
            assert uniq >= MIN_OBJECTS, f"{ep_id}: {uniq} objects"
        out[ep_id] = {"shots": len(shots), "chars": len(txt), "objects": uniq, "cam": cam}
    return out


if __name__ == "__main__":
    import sys
    for k, v in verify("--objects" in sys.argv).items():
        print(k, v)
