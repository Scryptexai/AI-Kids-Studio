"""
V12 remake audio: registers `src.knot_v12_scripts` (KT-K1..K3 V12) and runs `tools/prepare_v12_audio.main`, adapting
the VO cap so the PACED result (breaths + SFX pockets) lands <= 45.5 s.

The V9 tighten stage speeds speech up with atempo when the tightened VO exceeds `VO_CAP_S`; V12 lowers that cap per
episode until the paced mix fits, but never beyond MAX_TEMPO (1.16, the V9/V11 ceiling) — if that is not enough the script
must be shortened (the run fails with the measured numbers).

    .venv/bin/python tools/prepare_v12_batch.py [KT-K1 KT-K2 KT-K3]
Input: assets/audio/v9_vo/<EP>_vo.wav (raw TTS, 48 kHz mono).
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import src.knot_v12_scripts as v12  # noqa: E402  (registers KT-K1..K3 V12 into the V9 tables)
import src.knot_v13_scripts  # noqa: E402,F401  (registers KT-N1..N3 V13 lidi episodes too)
from tools import prepare_v9_audio as v9  # noqa: E402
from tools import prepare_v12_audio as pa  # noqa: E402

MAX_TEMPO = 1.16                 # same ceiling as the V9/V11 tighten stage; pockets keep it from sounding rushed
TARGET_S = 45.3


def natural_len(ep: str) -> float:
    tmp = pathlib.Path("/tmp") / f"{ep}_natural.wav"
    return v9.tighten_vo(v9.VO_DIR / f"{ep}_vo.wav", tmp, target_max_s=999.0, breath_s=0.12)


def run(ep: str) -> None:
    nat = natural_len(ep)
    cap = min(44.6, nat)
    for _ in range(5):
        v9.VO_CAP_S = cap
        v9.tighten_vo.__defaults__ = (cap, 0.12)              # default arg is bound at def time
        try:
            pa.main([ep])
            print(f"  [{ep}] natural speech {nat:.2f}s -> cap {cap:.2f}s (tempo x{max(1.0, nat / max(cap - 0.2, 1)):.3f})")
            return
        except AssertionError as exc:
            m = re.search(r"([\d.]+)s > 45.5s", str(exc))
            if not m:
                raise
            over = float(m.group(1)) - TARGET_S
            cap = min(cap, nat) - over - 0.05
            tempo = nat / (cap - 0.2)
            assert tempo <= MAX_TEMPO, f"{ep}: needs tempo x{tempo:.3f} > {MAX_TEMPO} — shorten the script"
            print(f"  [{ep}] paced {m.group(1)}s too long -> retry with VO cap {cap:.2f}s (tempo x{tempo:.3f})")
    raise SystemExit(f"{ep}: could not fit 45.5 s")


if __name__ == "__main__":
    for e in sys.argv[1:] or list(v12.V12_ORDER):
        run(e)
