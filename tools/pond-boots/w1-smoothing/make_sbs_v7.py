#!/usr/bin/env python3
"""Side-by-sides for the v7 roll fix: source vs v7 render, v6 vs v7 render."""
from PIL import Image
import os

D = "/home/hatch/workspace/pond-boots-work/w1-smoothing"
SRC = {"1867": "src_w1/src_0001.png", "1985": "src_w1/src_0002.png",
       "2041": "src_w1/src_0003.png"}
V7 = {"1867": "roll_probe7/frame_1868.png", "1985": "roll_probe7/frame_1986.png",
      "2041": "roll_probe7/frame_2042.png"}
V6 = {"1867": "roll_probe6/frame_1867.png", "1985": "roll_probe6/frame_1985.png",
      "2041": "roll_probe6/frame_2041.png"}
OUT = os.path.join(D, "sbs_src_render")


def join(paths, out_path):
    ims = [Image.open(os.path.join(D, p)).convert("RGB") for p in paths]
    w = sum(im.width for im in ims) + 8 * (len(ims) - 1)
    h = max(im.height for im in ims)
    canvas = Image.new("RGB", (w, h), (255, 255, 255))
    x = 0
    for im in ims:
        canvas.paste(im, (x, 0))
        x += im.width + 8
    canvas.save(out_path)
    print("wrote", out_path, canvas.size)


for f in ("1867", "1985", "2041"):
    join([SRC[f], V7[f]], os.path.join(OUT, "sbs_v7_%s.png" % f))
    join([V6[f], V7[f]], os.path.join(OUT, "sbs_v6v7_%s.png" % f))
