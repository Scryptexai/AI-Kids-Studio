"""
Knot Theory V12 director entry point (`src/knot_v12_director.py`) — the KT-K1..K3 remake.

Registers the V12 scripts/scenes (`src.knot_v12_scripts`) into the V9 tables, then reuses the unchanged V9 director
(camera grammar, HUD, captions, thumbnail, render info).

    .venv/bin/python -m src.knot_v12_director KT-K1 [KT-K2 ...] [--at=0.5] [--shots=t01,t05]   # storyboard
    .venv/bin/python -m src.knot_v12_director KT-K1 --render                                    # master mp4
"""
from __future__ import annotations

import importlib
import pathlib
import sys

importlib.import_module("src.knot_v12_scripts")  # must precede knot_v9_director: registers the V12 KT-K1..K3
import src.knot_v6_director as v6
import src.knot_v9_director as v9d

ROOT = pathlib.Path(__file__).resolve().parents[1]


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--render" in sys.argv:
        for ep in args:
            print(v9d.render_v9_episode(ep, ROOT))
        sys.exit(0)
    v6.N_STATES = 2
    at, only = 0.5, None
    for a in sys.argv[1:]:
        if a.startswith("--at="):
            at = float(a.split("=", 1)[1])
        if a.startswith("--shots="):
            only = a.split("=", 1)[1].split(",")
    for ep in args:
        suffix = "" if at == 0.5 and not only else f"_{int(at * 100)}" + ("_sel" if only else "")
        print(v9d.render_storyboard(ep, ROOT, ROOT / "output/qa" / ep / f"v12_storyboard{suffix}.jpg", at=at, shots_only=only))
