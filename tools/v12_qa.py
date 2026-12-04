"""
V12 QA gate for the KT-K1..K3 remake (registers the V12 episodes before importing any V9 module):
  1. `short_qa.py` black / frozen-span gate on output/<EP>_master.mp4   (skipped with --density-only)
  2. illustration-density gate (`tools/v9_density_qa.qa_episode`: >=20 shots, >=50 objects, on-screen ratio)
Writes output/qa/v12_density_qa.json and (full run) output/qa/v12_batch_qa_summary.json.

    .venv/bin/python tools/v12_qa.py [KT-K1 ...] [--density-only]
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import src.knot_v12_scripts as v11  # noqa: E402  (must precede every V9 import)
import src.knot_v6_director as director  # noqa: E402
import v9_density_qa as dq  # noqa: E402
from render_v9_batch import run_qa_single  # noqa: E402
from src.renderer3d import SceneRenderer  # noqa: E402


def main() -> None:
    eps = [a for a in sys.argv[1:] if not a.startswith("--")] or list(v11.V12_ORDER)
    density_only = "--density-only" in sys.argv
    director.N_STATES = 4
    renderer = SceneRenderer(out_w=1080, out_h=1920, ssaa=0.4, shadow_res=256)
    dens, ok = [], True
    for ep in eps:
        r = dq.qa_episode(ep, renderer)
        dens.append(r)
        ok &= r["pass"]
        bad = [(s["shot"], s["onscreen_ratio"]) for s in r["per_shot"] if s["onscreen_ratio"] < dq.ONSCREEN_MIN]
        print(f"[{'PASS' if r['pass'] else 'FAIL'} density {ep}] shots={r['shots']} unique_objects={r['unique_objects']} "
              f"min_onscreen={r['min_onscreen_ratio']:.2f} mean_coverage={r['mean_coverage']:.2f} {r['fails']} low={bad}", flush=True)
    (ROOT / "output/qa/v12_density_qa.json").write_text(json.dumps(dens, indent=2), encoding="utf-8")
    if density_only or not ok:
        sys.exit(0 if ok else 1)
    results = []
    for ep, d in zip(eps, dens):
        r = run_qa_single(ep)
        r.update({"shots": d["shots"], "unique_objects": d["unique_objects"], "density_pass": d["pass"]})
        results.append(r)
    (ROOT / "output/qa/v12_batch_qa_summary.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"ALL {len(results)} V12 EPISODES QA-PASSED", flush=True)


if __name__ == "__main__":
    main()
