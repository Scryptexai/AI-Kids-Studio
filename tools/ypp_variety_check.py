"""
YPP variety gate (docs/KEPATUHAN_YPP_FACELESS_2026.md §3) — catches the "templated / mass-produced" look that the
Nov 2026 demonetisation wave targeted, BEFORE a batch is queued.

Compares each candidate episode against the last N published/scheduled videos (upload/published.json + upload/<EP>.json)
and against the other candidates:
  * title pattern   — shared title templates ("— Ini yang Terjadi", "Sengaja", "Kamu … —", "A atau B?")
  * title words     — Jaccard similarity of content words
  * skeleton        — the opening 2 words of each narration line (beat markers like "Kubu pro:", "Intinya:")
  * description     — similarity of the non-narration part (boilerplate)
  * stock phrases   — phrases allowed in at most 1 of any 3 consecutive videos

Usage: .venv/bin/python tools/ypp_variety_check.py KT-K1 KT-K2 KT-K3 [--history 10]
Candidate titles/descriptions come from upload/<EP>.json if present, else from the registered script STORY.
Exit code 1 on FAIL.
"""

from __future__ import annotations

import importlib
import importlib.util
import json
import pathlib
import re
import sys
from typing import Dict, List

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

TITLE_PATTERNS = {
    "ini_yang_terjadi": r"ini yang terjadi",
    "sengaja": r"\bsengaja\b",
    "kamu_dash": r"\bkamu\b.*[—-]",
    "x_atau_y": r"\batau\b.*\?",
    "bukan_x": r"\bbukan\b",
}
STOCK_PHRASES = ["kubu pro", "kubu kontra", "intinya", "siapa benar", "kita belah", "tekan tombol putih",
                 "ini yang terjadi", "batas akurasi"]
STOP = set("di ke dari yang dan atau ini itu ada untuk dengan kamu mu nya the a #shorts tidak bukan jadi".split())


def words(s: str) -> set:
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP and len(w) > 2}


def jacc(a: set, b: set) -> float:
    return len(a & b) / max(1, len(a | b))


def skeleton(lines: List[str]) -> List[str]:
    out = []
    for ln in lines:
        w = re.findall(r"[a-zA-Z]+:?", ln)
        out.append(" ".join(w[:2]).lower())
    return out


def load_history(n: int, exclude: set) -> List[Dict]:
    pub = json.loads((ROOT / "upload/published.json").read_text(encoding="utf-8"))
    rows = [v for v in pub.values() if v.get("status") in ("published", "scheduled") and v["episode"] not in exclude]
    rows.sort(key=lambda v: v.get("scheduled_for", ""))
    out = []
    for v in rows[-n:]:
        p = ROOT / f"upload/{v['episode']}.json"
        desc = json.loads(p.read_text(encoding="utf-8")).get("description", "") if p.exists() else ""
        out.append({"ep": v["episode"], "title": v["title"], "desc": desc, "lines": []})
    return out


def load_candidate(ep: str) -> Dict:
    lines: List[str] = []
    title = desc = ""
    try:
        importlib.import_module("src.knot_v11_scripts")  # registers V11
        if importlib.util.find_spec("src.knot_v12_scripts"):
            importlib.import_module("src.knot_v12_scripts")  # registers V12, overrides same ids
        from src.knot_v9_scripts import V9_EPISODES
        spec = V9_EPISODES.get(ep)
        if spec:
            lines = [sh["text"] for sh in spec["shots"]]
            title = spec.get("title", "")
    except Exception as exc:  # pragma: no cover
        print(f"  (script registry unavailable: {exc})")
    p = ROOT / f"upload/{ep}.json"
    if p.exists():
        d = json.loads(p.read_text(encoding="utf-8"))
        title = d.get("title", title)
        desc = d.get("description", "")
    return {"ep": ep, "title": title, "desc": desc, "lines": lines}


def tail_of(desc: str) -> str:
    """Description minus the narration paragraph (first block) = the boilerplate-prone part."""
    parts = desc.split("\n\n")
    return "\n\n".join(parts[1:])


def main(argv: List[str]) -> int:
    n = 10
    if "--history" in argv:
        i = argv.index("--history")
        n = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    cands = [load_candidate(e) for e in argv]
    hist = load_history(n, set(argv))
    fails, warns = [], []

    # 1. title patterns across history tail + candidates (any window of 5)
    seq = hist + cands
    for k, (name, rx) in enumerate(TITLE_PATTERNS.items()):
        for i in range(len(seq) - 4):
            win = seq[i:i + 5]
            hits = [v["ep"] for v in win if re.search(rx, v["title"].lower())]
            if len(hits) > 1 and any(c["ep"] in hits for c in cands):
                (fails if len(hits) > 2 else warns).append(f"title pattern '{name}' {len(hits)}x in 5: {hits}")
                break

    # 2. title word similarity
    for c in cands:
        for o in seq:
            if o["ep"] == c["ep"]:
                continue
            s = jacc(words(c["title"]), words(o["title"]))
            if s >= 0.35:
                fails.append(f"title {c['ep']} ~ {o['ep']} (jaccard {s:.2f})")

    # 3. skeleton similarity between candidates
    for i in range(len(cands)):
        for j in range(i + 1, len(cands)):
            a, b = skeleton(cands[i]["lines"]), skeleton(cands[j]["lines"])
            if a and b:
                shared = [x for x in a if x in b and x.endswith(":")]
                markers = sorted(set(shared))
                if len(markers) >= 2:
                    fails.append(f"skeleton {cands[i]['ep']} ~ {cands[j]['ep']} share beat markers {markers}")

    # 4. stock phrases: at most 1 of any 3 consecutive candidates (+ history tail)
    texts = [(v["ep"], (" ".join(v["lines"]) or v["desc"].split("\n\n")[0]).lower()) for v in (hist[-2:] + cands)]
    for ph in STOCK_PHRASES:
        for i in range(len(texts) - 2):
            hits = [ep for ep, t in texts[i:i + 3] if ph in t]
            if len(hits) > 1 and any(c["ep"] in hits for c in cands):
                fails.append(f"stock phrase '{ph}' in {hits}")
                break

    # 5. description boilerplate
    for c in cands:
        if not c["desc"]:
            warns.append(f"{c['ep']}: no description yet (run the manifest tool, then re-check)")
            continue
        for o in seq:
            if o["ep"] == c["ep"] or not o["desc"]:
                continue
            s = jacc(words(tail_of(c["desc"])), words(tail_of(o["desc"])))
            if s >= 0.45:
                fails.append(f"description tail {c['ep']} ~ {o['ep']} (jaccard {s:.2f})")
                break

    for w in warns:
        print("  WARN", w)
    for f in fails:
        print("  FAIL", f)
    print(f"[{'PASS' if not fails else 'FAIL'} ypp-variety] candidates={argv} history={len(hist)}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
