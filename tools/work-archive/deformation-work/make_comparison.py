"""Side-by-side comparison: v2 contact frame vs v3 A contact frame.
Usage: python3 make_comparison.py
"""
from PIL import Image, ImageDraw
v2 = Image.open("/home/hatch/workspace/deformation-work/kiriko/v2_side/frames_front/frame_0021.png").convert("RGB")
v3 = Image.open("/home/hatch/workspace/deformation-work/kiriko/v3/test_a_contact.png").convert("RGB")
w = v2.width + v3.width + 20
h = max(v2.height, v3.height) + 30
out = Image.new("RGB", (w, h), (255, 255, 255))
out.paste(v2, (0, 30)); out.paste(v3, (v2.width + 20, 30))
d = ImageDraw.Draw(out)
d.text((10, 8), "v2 contact (broad cage)", fill=(0, 0, 0))
d.text((v2.width + 30, 8), "v3 A contact (narrow cage, 50 px down)", fill=(0, 0, 0))
out.save("/home/hatch/workspace/deformation-work/kiriko/v3/comparison_v2_vs_v3a.png")
print("saved comparison", out.size)
