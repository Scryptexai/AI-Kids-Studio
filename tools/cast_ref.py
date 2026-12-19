"""Clean toon2 cast reference image for AI thumbnail prompts (`tools/cast_ref.py OUT.png`)."""
import sys
import numpy as np
from PIL import Image
from src.lidi.core import Pen, Registry
from src.lidi import toon as T1, toon2 as T2

P = Pen(np.full((1100, 1600, 3), 245, np.uint8), np.array([[1, 0, 0], [0, 1, 0]], float), Registry())
for i, (who, pose, mood) in enumerate((("bima", "stand", "happy"), ("dodi", "point", "laugh"), ("sari", "arms_cross", "smirk"), ("ibu", "stand", "happy"))):
    T2.toon(P, 210 + i * 390, 1040, T1.CAST[who], pose, mood, 2.3, 1 if i < 2 else -1, look_at=(0.2, 0))
Image.fromarray(P.finish()).save(sys.argv[1])
