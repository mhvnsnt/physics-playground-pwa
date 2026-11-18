#!/usr/bin/env python3
"""Honeybebou tongue texture for the NEW model (Lane 3's tongue mesh).
Green on top, pink at edges/underside — measured from the source reel.
Layout assumption (documented for Lane 3 to confirm against their mesh):
the texture is a flat dorsal/ventral map — top half = tongue top (green),
bottom half = underside (pink), left/right edges = rim (amber transition).
If Lane 3's tongue UVs differ, this file is the COLOR SPEC + swatches;
remap is a UV operation, not a re-measure.
Colors (MEASURED-COLORS.json): green base #0D5506, bright #83C064,
rim amber #B9721B. Pink edge: STUDY says pink at edges; the rim measured
amber in-frame (green->pink transition under light) — texture uses amber
transition + salmon-pink outer rim (#E88A7A, APPROX, flagged).
Out: honeybebou_tongue_texture.png (1024x1024) + TONGUE-TEXTURE-SPEC.json
"""
import json, os
from PIL import Image, ImageDraw, ImageFilter

WORK = os.path.expanduser("~/workspace/_honeybebou-newmodel-20261117/model")
pal = json.load(open(os.path.join(WORK, "MEASURED-COLORS.json")))["canonical_palette"]

def hx(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))

S = 1024
img = Image.new("RGB", (S, S), hx(pal["tongue_green_base"]))
d = ImageDraw.Draw(img)
# bright green center streak (dorsal midline, glossy wet look)
d.ellipse([S * 0.30, S * 0.06, S * 0.70, S * 0.52], fill=hx(pal["tongue_green_bright"]))
d.ellipse([S * 0.38, S * 0.10, S * 0.62, S * 0.44], fill=(0x9A, 0xD9, 0x7A))
# amber rim transition band (sides + tip)
for x0, y0, x1, y1 in [(0, S * 0.10, S * 0.16, S * 0.60), (S * 0.84, S * 0.10, S, S * 0.60),
                       (S * 0.20, S * 0.52, S * 0.80, S * 0.68)]:
    d.ellipse([x0, y0, x1, y1], fill=hx(pal["tongue_rim_amber"]))
# pink underside (bottom half) + pink outer rim
d.rectangle([0, S * 0.68, S, S], fill=(0xE8, 0x8A, 0x7A))
d.ellipse([S * 0.10, S * 0.60, S * 0.90, S * 0.78], fill=(0xE8, 0x8A, 0x7A))
img = img.filter(ImageFilter.GaussianBlur(18))
# gloss highlight streak (wet tongue)
gl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
gd = ImageDraw.Draw(gl)
gd.ellipse([S * 0.44, S * 0.08, S * 0.56, S * 0.46], fill=(255, 255, 255, 70))
gl = gl.filter(ImageFilter.GaussianBlur(12))
img = Image.alpha_composite(img.convert("RGBA"), gl).convert("RGB")
img.save(os.path.join(WORK, "honeybebou_tongue_texture.png"))
print("tongue texture saved")

# swatch strip for the spec
sw = Image.new("RGB", (1024, 128), "white")
sd = ImageDraw.Draw(sw)
chips = [("green base (measured)", pal["tongue_green_base"]),
         ("green bright (measured)", pal["tongue_green_bright"]),
         ("rim amber (measured)", pal["tongue_rim_amber"]),
         ("pink edge (APPROX)", "#E88A7A")]
for i, (label, c) in enumerate(chips):
    x0 = i * 256
    sd.rectangle([x0 + 8, 8, x0 + 120, 88], fill=hx(c), outline="black")
    sd.text((x0 + 8, 96), label, fill="black")
    sd.text((x0 + 130, 30), c, fill="black")
sw.save(os.path.join(WORK, "honeybebou_tongue_swatches.png"))
print("swatches saved")

spec = {
    "for": "Lane 3 (tongue biology) — texture for the NEW model's tongue mesh",
    "file": "honeybebou_tongue_texture.png, 1024x1024 RGB",
    "layout_assumption": "flat dorsal/ventral map: top half = tongue top (green), "
                         "bottom half = underside (pink), sides/tip = amber rim. "
                         "Lane 3 CONFIRMS against their tongue mesh UVs; if the UVs "
                         "differ, remap — do not re-measure.",
    "colors": {"green_base": pal["tongue_green_base"],
               "green_bright": pal["tongue_green_bright"],
               "rim_amber": pal["tongue_rim_amber"],
               "pink_edge_APPROX": "#E88A7A"},
    "measured_evidence": "green base/bright + rim amber from reel key frames f0/36/108/144 "
                         "(MEASURED-COLORS.json, tongue green_px 116k-159k/frame, "
                         "tip_y 1803-1946). Pink edge per STUDY.md ('pink at the edges "
                         "and underneath') — the in-frame rim reads amber (#B9721B), "
                         "the pink is the outer rim/underside; #E88A7A is APPROX.",
    "adri_note": "ADRI'S TONGUE STAYS PINK — this texture is for the NEW model only.",
}
json.dump(spec, open(os.path.join(WORK, "TONGUE-TEXTURE-SPEC.json"), "w"), indent=1)
print("spec saved")
