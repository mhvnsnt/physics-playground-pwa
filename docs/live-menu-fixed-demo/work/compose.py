"""Build live-menu-fixed.png (1080 wide phone screen) from rendered frames.
Crops each panel to its character content, adds honest labels. No fake textures:
panels are the actual rendered frames, only cropped/resized."""
import os
from PIL import Image, ImageDraw, ImageFont

W = os.path.expanduser("~/workspace/live-menu-fixed-demo/work")
OUT = os.path.expanduser("~/workspace/live-menu-fixed-demo/live-menu-fixed.png")

def font(sz, bold=False):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def content_crop(im, thresh=45, pad=12):
    """Crop to pixels differing from the corner background colour."""
    import numpy as np
    a = np.asarray(im.convert("RGB"), dtype=int)
    bg = a[0, 0]
    mask = (np.abs(a - bg).sum(axis=2) > thresh)
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return im
    x0, x1 = max(0, xs.min() - pad), min(im.width, xs.max() + pad)
    y0, y1 = max(0, ys.min() - pad), min(im.height, ys.max() + pad)
    # keep full width of character, avoid degenerate crops
    if x1 - x0 < 40 or y1 - y0 < 40:
        return im
    return im.crop((x0, y0, x1, y1))

def panel(path, w, h, label_lines, accent=(34, 197, 94), thresh=45):
    im = Image.open(path).convert("RGB")
    im = content_crop(im, thresh=thresh)
    # fit into w x h preserving aspect, on dark card
    card = Image.new("RGB", (w, h), (24, 24, 28))
    scale = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
    im2 = im.resize((nw, nh), Image.LANCZOS)
    card.paste(im2, ((w - nw) // 2, (h - nh) // 2))
    d = ImageDraw.Draw(card)
    # label bar at bottom
    bar_h = 30 * len(label_lines) + 16
    d.rectangle([0, h - bar_h, w, h], fill=(0, 0, 0))
    d.rectangle([0, h - bar_h, w, h - bar_h + 3], fill=accent)
    y = h - bar_h + 10
    for i, line in enumerate(label_lines):
        d.text((12, y), line, font=font(26, bold=(i == 0)), fill=(255, 255, 255) if i == 0 else (220, 220, 220))
        y += 30
    return card

def main():
    kiriko = os.path.expanduser("~/workspace/fullbody-demos/kiriko/frame_0031.png")
    jessy = os.path.join(W, "jessy_seq", "jessy_02.png")
    qhala = os.path.join(W, "qhala_pass1.png")
    laezel = os.path.join(W, "laezel_textured.png")
    assert os.path.exists(kiriko), kiriko
    assert os.path.exists(jessy), jessy
    assert os.path.exists(qhala), qhala
    assert os.path.exists(laezel), laezel

    PW, GAP, MX = 1080, 16, 24
    H = 1920
    img = Image.new("RGB", (PW, H), (10, 10, 14))
    d = ImageDraw.Draw(img)
    d.text((MX, 28), "LIVE MENU — FIXED", font=font(44, bold=True), fill=(255, 255, 255))
    d.text((MX, 84), "Textured + moving. Not clay T-poses.", font=font(30), fill=(180, 220, 180))
    d.text((MX, 124), "Private demo only — rendered frames, labels honest.", font=font(24), fill=(160, 160, 160))
    y = 168
    half_w = (PW - 2 * MX - GAP) // 2
    # Top: Kiriko + Jessy side by side, tall panels
    p1 = panel(kiriko, half_w, 640, ["Kiriko — TEXTURED", "Pose B mid-motion, arm up", "Clip: AUTHORED_LIFE"])
    p2 = panel(jessy, half_w, 640, ["Jessy 2.0 — TEXTURED", "Pose B wave, arm up", "Clip: AUTHORED (blend)"])
    img.paste(p1, (MX, y)); img.paste(p2, (MX + half_w + GAP, y))
    y += 640 + GAP
    # Bottom: Lae'zel + Qhala
    p3 = panel(laezel, half_w, 640, ["Lae'zel — TEXTURED FRAME", "Single frame, original .blend", "Motion clip below is CLAY*"], accent=(245, 158, 11), thresh=20)
    p4 = panel(qhala, half_w, 640, ["Qhala — TEXTURED", "Pass 1 first showcase", "New file, replaces 'No model'"])
    img.paste(p3, (MX, y)); img.paste(p4, (MX + half_w + GAP, y))
    y += 640 + GAP
    d.text((MX, y), "* Lae'zel: the still frame above is textured from her", font=font(24), fill=(255, 200, 120))
    d.text((MX, y + 30), "original .blend. Her motion video is the clay phone", font=font(24), fill=(255, 200, 120))
    d.text((MX, y + 60), "copy — not presented as textured. T-pose only as a", font=font(24), fill=(255, 200, 120))
    d.text((MX, y + 90), "first showcase, with texture/eyes on. Then motion.", font=font(24), fill=(255, 200, 120))
    d.text((MX, y + 140), "Tap a character to play her motion clip.", font=font(26, bold=True), fill=(255, 255, 255))
    img.save(OUT)
    print("SAVED", OUT, img.size)

if __name__ == "__main__":
    main()
