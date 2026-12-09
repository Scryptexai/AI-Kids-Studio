"""Contact sheet of Lidi Sinematik poses + props (visual check at phone size).

    .venv/bin/python -m tools.lidi_gallery   -> output/qa/lidi/gallery.jpg
"""
from __future__ import annotations

import pathlib

import numpy as np
from PIL import Image

from src.lidi import props as pr
from src.lidi.core import H, W, Pen, cam_matrix, dust, gradient, light_cone, post
from src.lidi.figure import POSES, stickman

ROOT = pathlib.Path(__file__).resolve().parents[1]


def frame(fn, t=0.5):
    img = gradient((10, 14, 30), (34, 40, 64)).copy()
    P = Pen(img, cam_matrix(1.0, 0, (540, 960)))
    fn(P, t)
    dust(P.img, t)
    return post(P.finish())


def poses(P, t):
    names = list(POSES)
    for i, n in enumerate(names[:12]):
        x, y = 140 + (i % 4) * 270, 620 + (i // 4) * 480
        stickman(P, x, y, n, s=0.9, mood=["neutral", "happy", "worried", "shock", "think", "sleep"][i % 6])
        P.text(x, y + 40, n, 30)


def road_scene(P, t):
    pr.moon(P, 860, 420)
    pr.stars(P, t)
    pr.hills(P, 1060)
    pr.ground(P, 1060)
    pr.road(P, 1080, 170, t, 600)
    pr.guard_rail(P, 1030, t, 600)
    pr.street_lamp(P, 200, 1060)
    light_cone(P, (278, 560), 260, 1180)
    c = pr.car(P, 560, 1210, 1.0, t=t, spin=20)
    stickman(P, c["front_seat"][0], c["front_seat"][1], "doze", s=0.62, anchor="hip", mood="sleep")
    pr.zzz(P, 640, 990, t)
    pr.truck_rear(P, 900, 1230, 0.6)
    pr.sign_board(P, 820, 700, ["REST AREA", "KM 57"], "rambu", w=330, post=0)
    pr.gauge(P, 220, 760, 110, 100, 160, "100")


def spbu(P, t):
    pr.canopy(P, 420)
    pr.ground(P, 1240, (60, 60, 64))
    f = pr.fuel_pump(P, 240, 1240)
    c = pr.car(P, 700, 1240, 1.0, col=(80, 120, 200), facing=-1, door_open=0.6)
    pr.nozzle(P, f["hose_root"], (560, 1110))
    stickman(P, 470, 1240, "touch", s=1.0, mood="worried")
    pr.vapor(P, 600, 1080, 1.0, t)
    pr.spark(P, (520, 1050), (575, 1100), t)
    pr.charges(P, 470, 1050, 90, t)
    pr.flame(P, 880, 900, 0.8, t)
    pr.no_phone_sign(P, 880, 620, 80)


def misc(P, t):
    pr.brain(P, 260, 520, 1.0, 0.5)
    pr.eye(P, 760, 500, 1.2, 0.7)
    pr.coffee(P, 200, 1000, 1.0, t)
    pr.stopwatch(P, 520, 900, 110, 0.4, label="4 DETIK")
    pr.clock(P, 860, 900, 100, 2, 0)
    pr.elephant(P, 330, 1450, 0.8)
    pr.weight(P, 820, 1450, 0.9, "5 TON")
    pr.law_book(P, 820, 1250, 0.5)
    pr.film_strip(P, 540, 1650, 0.8)


def interior(P, t):
    pr.ground(P, 1300, (40, 40, 48))
    pr.dashboard(P, 640, 900)
    pr.car_seat(P, 420, 1200)
    sm = stickman(P, 430, 1110, "sit", s=1.0, anchor="hip", mood="worried")
    pr.seatbelt(P, (sm["neck"][0] + 10, sm["neck"][1] + 10), (sm["hip"][0] + 30, sm["hip"][1] + 10), (sm["hip"][0] - 40, sm["hip"][1]))
    pr.steering(P, 620, 930)
    pr.pedal(P, 760, 1260, 1.0, "REM", "rem")
    pr.football_field(P, 80, 1000, 1700)
    pr.tape(P, 120, 960, 1520, "111 m")


def main():
    out = ROOT / "output/qa/lidi"
    out.mkdir(parents=True, exist_ok=True)
    tiles = [frame(f) for f in (poses, road_scene, spbu, misc, interior)]
    tw, th = 360, 640
    sheet = Image.new("RGB", (tw * len(tiles), th), (0, 0, 0))
    for i, im in enumerate(tiles):
        sheet.paste(Image.fromarray(im).resize((tw, th), Image.LANCZOS), (i * tw, 0))
    sheet.save(out / "gallery.jpg", quality=90)
    Image.fromarray(tiles[1]).save(out / "road_full.jpg", quality=90)
    print(out / "gallery.jpg")


if __name__ == "__main__":
    _ = (np, W, H)
    main()
