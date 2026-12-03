"""
V11 audio prep: registers KT-K1..K3 (`src.knot_v11_scripts`) into the V9 tables, then runs the unchanged V9 pipeline
(`tools/prepare_v9_audio.main`: VO tighten -> 48 kHz, clause/word timing, shot timings, Knot Theory mix at -14 LUFS,
word-pop captions).

    .venv/bin/python tools/prepare_v11_audio.py [KT-K1 KT-K2 KT-K3]
"""
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import src.knot_v11_scripts as v11  # noqa: E402  (registers KT-K1..K3 into the V9 tables)
import prepare_v9_audio as pa  # noqa: E402

if __name__ == "__main__":
    pa.main(sys.argv[1:] or list(v11.V11_ORDER))
