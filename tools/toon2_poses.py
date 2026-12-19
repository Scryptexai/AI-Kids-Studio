"""Pose test strip for toon2 (`tools/toon2_poses.py OUT.jpg who pose pose ...`)."""
import sys
import numpy as np
from PIL import Image
from src.lidi.core import Pen, Registry
from src.lidi import toon as T1, toon2 as T2

who, poses = sys.argv[2], sys.argv[3:]
ims = []
for i, pose in enumerate(poses):
    P = Pen(np.full((1100, 700, 3), 236, np.uint8), np.array([[1, 0, 0], [0, 1, 0]], float), Registry())
    T2.toon(P, 350, 1000, T1.CAST[who], pose, "happy", 2.2, 1 if i % 2 == 0 else -1, look_at=(0.3, 0))
    P.text(350, 60, pose, 40, (20, 20, 20))
    ims.append(Image.fromarray(P.finish()))
out = Image.new("RGB", (700 * len(ims), 1100))
for k, im in enumerate(ims):
    out.paste(im, (700 * k, 0))
out.resize((350 * len(ims), 550)).save(sys.argv[1], quality=88)
