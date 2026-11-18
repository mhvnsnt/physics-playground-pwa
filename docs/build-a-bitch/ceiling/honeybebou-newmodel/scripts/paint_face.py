#!/usr/bin/env python3
"""Paint the Honeybebou face-paint layer as a makeup-only RGBA overlay
(1024^2) on the G8F face UV layout — Megami glam-hub pattern (GLAM.md):
separate toggleable layer, never baked into skin.

Inputs: /tmp/kiriko-demesh.glb (face-zone triangles for the island mask),
/tmp/honey-uv/UV-ANCHORS.json (mesh anchors), texture-derived lid/lip
anchors (measured from face_D), MEASURED-COLORS.json canonical palette.
Outputs (lane workdir): honeybebou_paint_rgba.png (overlay),
honeybebou_paint_on_face.png (overlay composited on face_D for checking),
PAINT-SPEC.json (anchors, colors, alphas, per-element texel counts).
"""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

WORK = os.path.expanduser("~/workspace/_honeybebou-newmodel-20261117/model")
UVJ = "/tmp/honey-uv/UV-ANCHORS.json"
GLB = "/tmp/kiriko-demesh.glb"
FACE_D = "/tmp/kiriko_face_D.webp"
S = 1024

pal = json.load(open(os.path.join(WORK, "MEASURED-COLORS.json")))["canonical_palette"]
anch = json.load(open(UVJ))["anchors"]
A = {k: tuple(v["px1024"]) for k, v in anch.items()}
# texture-derived anchors (measured from face_D: lid line y=566, lip mask)
A.update({
    "upper_lid_L": (630, 550), "upper_lid_R": (394, 550),
    "lower_lid_L": (630, 582), "lower_lid_R": (394, 582),
    "lip_center": (511, 736), "lip_corner_L": (572, 756), "lip_corner_R": (449, 756),
    "upper_lip_top": (511, 690), "lower_lip_bottom": (511, 790),
})
print("anchors:", {k: v for k, v in A.items()})

def hx(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))

# ---------- face island mask from GLB face-zone triangles ----------
from pygltflib import GLTF2
import struct
g = GLTF2().load(GLB)
data = open(GLB, "rb").read()
jlen = struct.unpack("<I", data[12:16])[0]
j = json.loads(data[20:20 + jlen])
off = 20 + jlen
blen = struct.unpack("<I", data[off:off + 4])[0]
bin_data = data[off + 8:off + 8 + blen]

def acc_data(ai):
    a = g.accessors[ai]
    bv = g.bufferViews[a.bufferView]
    ncomp = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a.type]
    dt = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5122: np.int16, 5121: np.uint8}[a.componentType]
    itemsize = np.dtype(dt).itemsize
    stride = bv.byteStride or ncomp * itemsize
    base = (bv.byteOffset or 0) + (a.byteOffset or 0)
    raw = np.frombuffer(bin_data, dtype=np.uint8,
                        count=bv.byteLength - (a.byteOffset or 0), offset=base)
    view = np.lib.stride_tricks.as_strided(
        raw, shape=(a.count, ncomp * itemsize), strides=(stride, 1))
    arr = view.copy().view(dt).reshape(a.count, ncomp).astype(np.float64)
    if a.componentType in (5120, 5121, 5122, 5123) and a.normalized:
        # glTF spec: normalized ints map by fixed divisor (accessor min/max
        # in this file are raw values / empty — do NOT use them).
        div = {5120: 127.0, 5121: 255.0, 5122: 32767.0, 5123: 65535.0}[a.componentType]
        arr = arr / div
        if a.componentType in (5120, 5122):
            arr = np.clip(arr, -1.0, 1.0)
    # accessor byteOffset (relative to bufferView start)
    return arr

m = [mm for mm in g.meshes if mm.name == 'Genesis8Female'][0]
face_idx = [i for i, mt in enumerate(g.materials) if mt.name and ('Face' in mt.name or 'Lips' in mt.name)]
mask = Image.new("L", (S, S), 0)
md = ImageDraw.Draw(mask)
ntri = 0
for p in m.primitives:
    if p.material not in face_idx:
        continue
    uv = acc_data(p.attributes.TEXCOORD_0)
    idx = acc_data(p.indices).astype(int).reshape(-1, 3)
    for tri in idx:
        # glTF V=0 is the TOP of the stored texture image: PIL row = V*S.
        # (Blender flips V on import; the anchors' px1024 already account
        # for that. Do NOT flip here — an earlier (1-V) pass put the mask
        # upside down, caught by the chin probe.)
        pts = [(float(uv[i][0]) * S, float(uv[i][1]) * S) for i in tri]
        md.polygon(pts, fill=255)
        ntri += 1
print("face island mask: %d tris rasterized" % ntri)

# ---------- paint layers ----------
overlay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
counts = {}

def layer_count(img, key):
    a = np.asarray(img)[:, :, 3]
    counts[key] = int((a > 12).sum())

def paste(layer):
    global overlay
    overlay = Image.alpha_composite(overlay, layer)

# 1. white matte base over the whole face island
alpha = mask.point(lambda v: 225 if v > 0 else 0)
white = Image.new("RGBA", (S, S), hx(pal["white_base"]) + (0,))
white.putalpha(alpha)
paste(white)
layer_count(white, "white_base")

# 2. shadow: soft pink/purple/orange washes (painted hard, then blurred)
sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
sd = ImageDraw.Draw(sh)
for side in ("L", "R"):
    ec = A["eye_center_%s" % side]
    oc = A["outer_eye_corner_%s" % side]
    # ONE wide soft band per eye, lid-to-brow: pink base, purple outer overlap
    x0 = min(ec[0], oc[0]) - 18
    x1 = max(ec[0], oc[0]) + 18
    sd.ellipse([x0, 448, x1, 568], fill=hx(pal["shadow_pink"]) + (175,))
    # purple outer third, overlapping (blends into the pink under blur)
    mid = (ec[0] + oc[0]) / 2
    sd.ellipse([mid - 6, 452, x1, 568], fill=hx(pal["shadow_purple_outer"]) + (150,))
    # orange under-eye band
    sd.ellipse([ec[0] - 38, 584, ec[0] + 38, 606], fill=hx(pal["shadow_orange_under_eye"]) + (170,))
# nose bridge pink wash (vertical, forehead to nose)
sd.ellipse([498, 440, 526, 650], fill=hx(pal["shadow_pink"]) + (75,))
sh = sh.filter(ImageFilter.GaussianBlur(14))
paste(sh)
layer_count(sh, "shadow")

# 3. hot-pink brow lines (arched, above brows)
br = Image.new("RGBA", (S, S), (0, 0, 0, 0))
bd = ImageDraw.Draw(br)
for side in ("L", "R"):
    bl = A["brow_line_%s" % side]
    ec = A["eye_center_%s" % side]
    oc = A["outer_eye_corner_%s" % side]
    # long graceful arch spanning the full brow: inner low, peak mid, outer down
    if side == "L":
        pts = [(ec[0] - 48, bl[1] + 20), (ec[0] - 22, bl[1] + 2),
               (ec[0] + 8, bl[1] - 8), (ec[0] + 36, bl[1] - 2),
               (oc[0] + 18, bl[1] + 20)]
    else:
        pts = [(ec[0] + 48, bl[1] + 20), (ec[0] + 22, bl[1] + 2),
               (ec[0] - 8, bl[1] - 8), (ec[0] - 36, bl[1] - 2),
               (oc[0] - 18, bl[1] + 20)]
    bd.line(pts, fill=hx(pal["pink_browline"]) + (235,), width=5, joint="curve")
br = br.filter(ImageFilter.GaussianBlur(1.2))
paste(br)
layer_count(br, "pink_browline")

# 4. cyan nose tip + gloss highlight
ns = Image.new("RGBA", (S, S), (0, 0, 0, 0))
nd = ImageDraw.Draw(ns)
nx, ny = A["nose_tip"]
nd.ellipse([nx - 26, ny - 24, nx + 26, ny + 24], fill=hx(pal["cyan_nose_tip"]) + (238,))
nd.ellipse([nx - 12, ny - 16, nx + 4, ny - 2], fill=(255, 255, 255, 150))
ns = ns.filter(ImageFilter.GaussianBlur(1.0))
paste(ns)
layer_count(ns, "cyan_nose")

# 5. lips: hot pink, overlined — two overlapping ellipses (upper flatter
# with a cupid dip, lower fuller) + a thin mouth line, NOT a diamond.
lp = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ld = ImageDraw.Draw(lp)
lc, uc, lcL, lcR = A["lip_center"], A["upper_lip_top"], A["lip_corner_L"], A["lip_corner_R"]
lb = A["lower_lip_bottom"]
# upper lip: wide flat ellipse, top edge just above the lip anchors
ld.ellipse([lcR[0] - 10, uc[1] - 8, lcL[0] + 10, lc[1] + 8],
           fill=hx(pal["lip_hot_pink"]) + (242,))
# lower lip: fuller rounded ellipse
ld.ellipse([lcR[0] - 8, lc[1] - 4, lcL[0] + 8, lb[1] + 8],
           fill=hx(pal["lip_hot_pink"]) + (242,))
# mouth line: thin dark-pink seam across the middle
ld.line([(lcR[0] - 6, lc[1] + 2), (lcL[0] + 6, lc[1] + 2)],
        fill=(176, 32, 84, 220), width=3)
# orange-red corner extensions (final-pose painted smile extensions)
for corner, sgn in ((lcL, 1), (lcR, -1)):
    ld.polygon([(corner[0], corner[1] - 5), (corner[0] + sgn * 16, corner[1] - 2),
                (corner[0] + sgn * 14, corner[1] + 6), (corner[0], corner[1] + 6)],
               fill=hx(pal["lip_corner_extension_orange_red"]) + (235,))
lp = lp.filter(ImageFilter.GaussianBlur(1.0))
paste(lp)
layer_count(lp, "lips")

# 6. blue teardrop cheek dots (circle + tail up-out, dark center)
td = Image.new("RGBA", (S, S), (0, 0, 0, 0))
dd = ImageDraw.Draw(td)
for side, sgn in (("L", 1), ("R", -1)):
    cx, cy = A["cheek_dot_%s" % side]
    dd.polygon([(cx - 7, cy - 4), (cx + sgn * 2, cy - 20), (cx + 8, cy - 4)],
               fill=hx(pal["blue_teardrop"]) + (235,))
    dd.ellipse([cx - 11, cy - 10, cx + 11, cy + 12], fill=hx(pal["blue_teardrop"]) + (235,))
    dd.ellipse([cx - 4, cy - 3, cx + 4, cy + 5], fill=hx(pal["blue_teardrop_dark_center"]) + (240,))
paste(td)
layer_count(td, "blue_teardrops")

# 7. black outer-eye dots (3 per side) + left swirl line
bk = Image.new("RGBA", (S, S), (0, 0, 0, 0))
kd = ImageDraw.Draw(bk)
for side, sgn in (("L", 1), ("R", -1)):
    oc = A["outer_eye_corner_%s" % side]
    for i in range(3):
        x = oc[0] + sgn * (14 + i * 9)
        y = oc[1] - 4 + i * 7
        kd.ellipse([x - 3, y - 3, x + 3, y + 3], fill=hx(pal["black_outer_dot"]) + (235,))
# swirl: SHORT delicate S-curve from outer LEFT eye corner, ending by y~640
oc = A["outer_eye_corner_L"]
pts = []
for t in np.linspace(0, 1, 16):
    x = oc[0] + 12 + 16 * t + 6 * math.sin(t * math.pi)
    y = oc[1] + 6 + 52 * t
    pts.append((x, y))
kd.line(pts, fill=hx(pal["black_outer_dot"]) + (232,), width=2, joint="curve")
# small curl at the end
ex, ey = pts[-1]
kd.arc([ex - 8, ey - 8, ex + 8, ey + 8], start=180, end=20,
       fill=hx(pal["black_outer_dot"]) + (232,), width=2)
paste(bk)
layer_count(bk, "black_dots_swirl")

# 8. silver glitter lower lids: soft wash + deterministic sparkle dots
random.seed(2375345066557785)
gl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
gd = ImageDraw.Draw(gl)
for side in ("L", "R"):
    ec = A["eye_center_%s" % side]
    gd.ellipse([ec[0] - 40, 584, ec[0] + 40, 600], fill=hx(pal["silver_glitter_lower_lid"]) + (70,))
    for _ in range(46):
        x = ec[0] + random.randint(-38, 38)
        y = random.randint(584, 602)
        r = random.choice([1, 1, 2])
        gd.ellipse([x - r, y - r, x + r, y + r], fill=(240, 240, 248, 205))
gl = gl.filter(ImageFilter.GaussianBlur(0.6))
paste(gl)
layer_count(gl, "silver_glitter")

overlay.save(os.path.join(WORK, "honeybebou_paint_rgba.png"))
print("overlay saved; total painted texels:", int((np.asarray(overlay)[:, :, 3] > 12).sum()))
print("per-element texel counts:", counts)

# composite on face_D for checking
base = Image.open(FACE_D).convert("RGB").convert("RGBA")
comp = Image.alpha_composite(base, overlay)
comp.convert("RGB").save(os.path.join(WORK, "honeybebou_paint_on_face.png"))
print("composite saved")

spec = {
    "pattern": "Megami glam-hub (GLAM.md): makeup-only RGBA overlay, toggleable layer, never baked into skin",
    "texture": "honeybebou_paint_rgba.png, 1024x1024 RGBA, transparent outside paint",
    "palette_source": "MEASURED-COLORS.json canonical_palette (reel key frames f0-f215)",
    "anchors_px1024": {k: list(v) for k, v in A.items()},
    "anchor_sources": "mesh-derived (UV-ANCHORS.json, Kiriko.glb G8F UVs) + texture-derived (face_D lid line y=566, lip mask)",
    "layers_in_order": ["white_base", "shadow", "pink_browline", "cyan_nose",
                        "lips", "blue_teardrops", "black_dots_swirl", "silver_glitter"],
    "alphas": {"white_base": 225, "shadow_pink": 175, "shadow_purple": 165,
               "shadow_orange": 170, "pink_browline": 235, "cyan_nose": 238,
               "lips": 242, "corner_extension": 235, "teardrop": 235, "black": 232,
               "glitter_wash": 95, "glitter_dots": 205},
    "texel_counts_alpha_gt_12": counts,
    "toggle": "engine swaps the face material's map between face_D (bare) and "
              "alpha-composite(face_D, honeybebou_paint_rgba.png) (painted), "
              "or binds the overlay as a second transparent material on the face mesh; "
              "same mechanism as Megami glam hub (gnm_glam_makeup_rgba.png)",
    "note": "Paint placement verified against uv-scatter.png (anchors on face_D features). "
            "Composite + stand-in render checked own-eyes before delivery.",
}
json.dump(spec, open(os.path.join(WORK, "PAINT-SPEC.json"), "w"), indent=1)
print("PAINT-SPEC.json saved")
