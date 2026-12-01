"""
V10 audio prep: registers KT-W1..W3 (`src.knot_v10_scripts`) into the V9 tables, then runs the unchanged V9 pipeline
(`tools/prepare_v9_audio.main`: VO tighten -> 48 kHz, clause/word timing, shot timings, Knot Theory mix at -14 LUFS,
word-pop captions).

    .venv/bin/python tools/prepare_v10_audio.py [KT-W1 KT-W2 KT-W3]
"""
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import src.knot_v10_scripts as v10  # noqa: E402  (registers KT-W1..W3 into the V9 tables)
import prepare_v9_audio as pa  # noqa: E402

if __name__ == "__main__":
    pa.main(sys.argv[1:] or list(v10.V10_ORDER))
