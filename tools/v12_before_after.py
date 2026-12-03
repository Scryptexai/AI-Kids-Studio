"""
V12 evaluation sheet: V11 shot (left, as aired) vs the same subject rebuilt with the V12 model library (right).
Needs `python -m src.knot_v11_director KT-K1 --shots=t02,t05,t06` (and K2 t02,t06 / K3 t02,t06,t07,t14,t15) first.
-> output/qa/v12_before_after.jpg
"""

from __future__ import annotations

import math
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src import knot_v12_models as V  # noqa: E402
from src.renderer3d import SceneRenderer  # noqa: E402
from src.knot_v8_scenes import M  # noqa: E402
from tools.model_gallery import render_card  # noqa: E402

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
TW, TH = 270, 480

PI = math.pi
# (episode, shot index within the --shots sheet, caption, V12 builder, yaw, elev)
PAIRS = [
    ("KT-K1", 0, "ETLE: kamera tilang", lambda: M(V.etle_gantry(span=2.2), V.overloaded_truck(0.8, pos=(0.9, 0, 0.0))), 30, 15),
    ("KT-K1", 1, "jalan berlubang", lambda: M(V.pothole_road(w=2.6, d=1.6), V.overloaded_truck(0.8, pos=(1.4, 0, -0.35))), -25, 38),
    ("KT-K1", 2, "biaya perbaikan Rp41 T", lambda: V.money_pile(12), 30, 45),
    ("KT-K2", 0, "menara speaker", lambda: M(V.horeg_truck(), V.house_genteng(pos=(0.3, 0, -1.4))), 25, 14),
    ("KT-K2", 1, "telinga (batas aman)", lambda: V.ear(cut=True), 20, 8),
    ("KT-K3", 0, "kandidat lokasi PLTN", lambda: V.indonesia_map(highlight=("bangka", "belitung"), pins=((106.1, -2.2), (109.3, -0.03))), -10, 60),
    ("KT-K3", 1, "1 pelet = 1 ton batu bara", lambda: M(V.pellet_in_tweezers(s=2.2, pos=(1.3, 0, 0.8)), V.dump_truck_coal(pos=(0.3, 0, -0.6))), 30, 22),
    ("KT-K3", 2, "cincin api", lambda: V.indonesia_map(ring=True), -10, 60),
    ("KT-K3", 3, "generator cadangan", lambda: V.diesel_generator(), 35, 20),
    ("KT-K3", 4, "pompa berhenti", lambda: M(V.water_pump(spinning=0.0), V.diesel_generator(running=0.0, pos=(-0.2, 0, -0.9), s=0.8)), 35, 22),
]


def main() -> None:
    r = SceneRenderer(TW, TH, ssaa=1.3, shadow_res=1024)
    font = ImageFont.truetype(FONT, 17)
    big = ImageFont.truetype(FONT, 22)
    sheets = {}
    rows = []
    for ep, idx, cap, build, yaw, el in PAIRS:
        if ep not in sheets:
            sheets[ep] = Image.open(ROOT / f"output/qa/{ep}/v11_storyboard_50_sel.jpg").convert("RGB")
        sh = sheets[ep]
        tw = sh.width // 6
        before = sh.crop((idx * tw, 0, idx * tw + tw, sh.height - 26)).resize((TW, TH))
        after = render_card(build(), r, yaw_deg=yaw, elev_deg=el)
        row = Image.new("RGB", (TW * 2 + 6, TH + 30), (15, 23, 42))
        row.paste(before, (0, 30))
        row.paste(after, (TW + 6, 30))
        d = ImageDraw.Draw(row)
        d.text((8, 6), f"{ep} · {cap}", fill=(250, 204, 21), font=font)
        rows.append(row)
    cols = 5
    rw, rh = rows[0].size
    out = Image.new("RGB", (cols * (rw + 10), math.ceil(len(rows) / cols) * rh + 40), (2, 6, 23))
    d = ImageDraw.Draw(out)
    d.text((10, 8), "KIRI = V11 (tayang 5 Des)   ·   KANAN = V12 library bentuk jelas", fill=(255, 255, 255), font=big)
    for i, row in enumerate(rows):
        out.paste(row, ((i % cols) * (rw + 10), 40 + (i // cols) * rh))
    p = ROOT / "output/qa/v12_before_after.jpg"
    out.save(p, quality=88)
    print(p)


if __name__ == "__main__":
    main()
