"""
V12 recognisability gate — render every hero model ALONE (no label in the image, 3/4 view, auto-framed)
and tile them into a contact sheet. Review rule: cover the caption strip; if you cannot name the object
from the picture at the small (phone) size, the model fails and must get more signature features.

Usage:
  .venv/bin/python tools/model_gallery.py                  -> output/qa/v12_model_gallery.jpg (+ _phone.jpg)
  .venv/bin/python tools/model_gallery.py ear water_pump   -> only those models
"""

from __future__ import annotations

import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.knot_v12_models import MODELS  # noqa: E402
from src.knot_v6_objects import _ground_xz  # noqa: E402
from src.renderer3d import FLAG_GROUND, Mesh, SceneRenderer, hex_rgb  # noqa: E402

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CARD = 420


def render_card(mesh: Mesh, r: SceneRenderer, yaw_deg: float = 35.0, elev_deg: float = 22.0) -> Image.Image:
    v = mesh.verts
    lo, hi = v.min(0), v.max(0)
    c = (lo + hi) * 0.5
    rad = float(np.linalg.norm(hi - lo)) * 0.5
    fov = 34.0
    dist = rad / math.sin(math.radians(fov * 0.5)) * 1.02
    yaw, el = math.radians(yaw_deg), math.radians(elev_deg)
    eye = (c[0] + dist * math.sin(yaw) * math.cos(el), c[1] + dist * math.sin(el), c[2] + dist * math.cos(yaw) * math.cos(el))
    g = _ground_xz(40.0, 40.0, hex_rgb("#D9DEE5"), flags=FLAG_GROUND).transformed(pos=(0.0, float(lo[1]) - 0.001, 0.0))
    img = r.render(Mesh.merge([mesh, g]), eye, tuple(map(float, c)), fov_x_deg=fov,
                   bg_top=(0.80, 0.84, 0.90), bg_bot=(0.93, 0.95, 0.97))
    return Image.fromarray(img)


def main(names: list[str]) -> None:
    keys = names or list(MODELS)
    r = SceneRenderer(CARD, CARD, ssaa=1.3, shadow_res=1024)
    font = ImageFont.truetype(FONT, 20)
    cards = []
    for k in keys:
        build, label = MODELS[k]
        mesh = build()
        im = render_card(mesh, r, yaw_deg=-35.0 if "map" in k or k in ("pothole_road",) else 35.0,
                         elev_deg=55.0 if "map" in k or k in ("pothole_road", "money_pile", "draft_document") else 20.0)
        card = Image.new("RGB", (CARD, CARD + 34), (15, 23, 42))
        card.paste(im, (0, 0))
        ImageDraw.Draw(card).text((10, CARD + 6), f"{k}  ({label}) · {len(mesh.tris)} tris", fill=(226, 232, 240), font=font)
        cards.append(card)
        print(f"  {k:<20} tris={len(mesh.tris):>6}")
    cols = 6
    rows = math.ceil(len(cards) / cols)
    sheet = Image.new("RGB", (cols * CARD, rows * (CARD + 34)), (15, 23, 42))
    for i, cd in enumerate(cards):
        sheet.paste(cd, ((i % cols) * CARD, (i // cols) * (CARD + 34)))
    out = ROOT / "output/qa" / ("v12_model_gallery.jpg" if not names else "v12_model_gallery_sel.jpg")
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=88)
    # phone-scale check: a hero filling ~35 % of a 360 px-wide phone frame is ~126 px — test at that size
    small = sheet.resize((sheet.width * 126 // CARD, sheet.height * 126 // CARD), Image.LANCZOS)
    small.save(out.with_name(out.stem + "_phone.jpg"), quality=90)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
