"""Overlay a red marker at the projected poke point on a front-view still.
Usage: python3 mark_front.py <in_png> <out_png> <x_px> <y_px> <label>
"""
import sys
from PIL import Image, ImageDraw
inp, out, x, y, label = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
im = Image.open(inp).convert("RGB")
d = ImageDraw.Draw(im)
r = 14
d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 0, 0), width=4)
d.line([x - 22, y, x + 22, y], fill=(255, 0, 0), width=3)
d.line([x, y - 22, x, y + 22], fill=(255, 0, 0), width=3)
d.text((x + 20, y - 30), label, fill=(255, 0, 0))
im.save(out)
print("marked", out, x, y)
