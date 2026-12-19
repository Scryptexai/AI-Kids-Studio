"""Character sheet: old toon vs toon2 (`tools/toon2_sheet.py`)."""
import sys
import numpy as np
from PIL import Image
from src.lidi.core import Pen, Registry
from src.lidi import toon as T1, toon2 as T2

def frame(fn):
    P = Pen(np.full((1920, 1080, 3), 236, np.uint8), np.array([[1, 0, 0], [0, 1, 0]], float), Registry())
    fn(P)
    return Image.fromarray(P.finish())

def cast_row(mod, mood="neutral", pose="stand"):
    def f(P):
        for i, who in enumerate(("bima", "dodi", "sari", "ibu")):
            x = 140 + i * 265
            mod.toon(P, x, 900, T1.CAST[who], pose, mood, 1.55, 1 if i % 2 == 0 else -1, look_at=(0.3, 0), oid=who)
        for i, (m, p) in enumerate((("happy", "wave_a"), ("shock", "shock"), ("cry", "worried"), ("angry", "point"))):
            x = 140 + i * 265
            mod.toon(P, x, 1800, T1.CAST[("bima", "dodi", "sari", "ibu")[i]], p, m, 1.55, 1, look_at=(0.2, 0))
    return f

def faces(mod):
    def f(P):
        moods = ["neutral", "happy", "laugh", "shock", "sad", "cry", "angry", "tired", "smirk", "worried", "embarrassed", "think"]
        for i, m in enumerate(moods):
            x, y = 180 + (i % 3) * 360, 300 + (i // 3) * 440
            hx, hy = T1.head_hip(x, y, 2.4)
            mod.toon(P, hx, hy, T1.CAST["bima" if i % 2 == 0 else "sari"], "stand", m, 2.4, 1, anchor="hip", look_at=(0.2, 0), talk=0.0)
            P.text(x, y + 190, m, 36, (20, 20, 20))
    return f

out = Image.new("RGB", (2160 * 2, 1920), (0, 0, 0))
out.paste(frame(cast_row(T1)), (0, 0)); out.paste(frame(cast_row(T2)), (1080, 0))
out.paste(frame(faces(T1)), (2160, 0)); out.paste(frame(faces(T2)), (3240, 0))
out.resize((2160, 960)).save(sys.argv[1], quality=88)
