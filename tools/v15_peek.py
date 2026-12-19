"""Full-size frame peeks for V15 shots (`tools/v15_peek.py OUT.jpg 18@0.7 11@0.9 ...`). Uses real timings if present."""
import json
import pathlib
import sys

from PIL import Image

from src.knot_v15_director import StoryFrame, nominal

import os
ep = os.environ.get("EP", "BK-01")
tp = pathlib.Path("output/v15_timings") / f"{ep}_timings.json"
tim = json.loads(tp.read_text())["shots"] if tp.exists() else nominal(ep)
sf = StoryFrame(ep)
ims = []
for a in sys.argv[2:]:
    i, u = a.split("@")
    i, u = int(i) - 1, float(u)
    s = tim[i]
    t = s["start_s"] + u * (s["end_s"] - s["start_s"])
    ims.append(sf.frame(i, t, s["start_s"], s["end_s"], len(tim), 0).resize((540, 960)))
sh = Image.new("RGB", (540 * len(ims), 960))
for k, im in enumerate(ims):
    sh.paste(im, (540 * k, 0))
sh.save(sys.argv[1], quality=85)
