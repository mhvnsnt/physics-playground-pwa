"""Build live-menu-fixed-motion.mp4 from rendered frames only.
Segments (10 fps, 720x720, label bar burned in):
  Kiriko textured AUTHORED_LIFE motion (existing seq frames)
  Jessy textured AUTHORED motion (new blend sequence, looped x2)
  Lae'zel REAL clip motion (existing seq frames) — labelled CLAY phone copy
No stills, no T-pose page screenshots. Frames are rendered images, not photos.
"""
import os, glob
from PIL import Image, ImageDraw, ImageFont

W = os.path.expanduser("~/workspace/live-menu-fixed-demo/work")
FR = os.path.join(W, "video_frames")
os.makedirs(FR, exist_ok=True)

def font(sz, bold=False):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def lab(im, text, accent=(34, 197, 94)):
    im = im.convert("RGB").resize((720, 720), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 720 - 64, 720, 720], fill=(0, 0, 0))
    d.rectangle([0, 720 - 64, 720, 720 - 60], fill=accent)
    d.text((16, 720 - 52), text, font=font(30, bold=True), fill=(255, 255, 255))
    return im

def fit_square(path):
    """Centre-crop to square (keeps character framing from the render)."""
    im = Image.open(path).convert("RGB")
    s = min(im.size)
    x = (im.width - s) // 2
    y = (im.height - s) // 2
    return im.crop((x, y, x + s, y + s))

out = []
# Kiriko: existing authored motion frames 1..91 step 3 (31 frames)
k = sorted(glob.glob(os.path.expanduser("~/workspace/fullbody-demos/kiriko/frame_*.png")))
print("kiriko frames", len(k))
for p in k:
    out.append(lab(fit_square(p), "Kiriko - TEXTURED - AUTHORED"))
# Jessy: new blend sequence x2 (14 frames)
j = sorted(glob.glob(os.path.join(W, "jessy_seq", "jessy_*.png")))
print("jessy frames", len(j))
for _ in range(2):
    for p in j:
        out.append(lab(fit_square(p), "Jessy 2.0 - TEXTURED - AUTHORED"))
# Lae'zel: existing real-clip seq frames (labelled clay)
l = sorted(glob.glob(os.path.expanduser("~/workspace/fullbody-demos/laezel/seq/f*.png")))
print("laezel frames", len(l))
for p in l:
    out.append(lab(fit_square(p), "Lae'zel - CLAY phone copy - REAL clip", accent=(245, 158, 11)))

for i, im in enumerate(out):
    im.save(os.path.join(FR, f"v_{i:04d}.png"))
print("video frames", len(out), "->", FR)
