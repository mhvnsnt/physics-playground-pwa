"""Three-panel comparison: v2 contact vs v3 A contact vs v3 B contact."""
from PIL import Image, ImageDraw
v2 = Image.open("/home/hatch/workspace/deformation-work/kiriko/v2_side/frames_front/frame_0021.png").convert("RGB")
a = Image.open("/home/hatch/workspace/deformation-work/kiriko/v3/test_a_contact.png").convert("RGB")
b = Image.open("/home/hatch/workspace/deformation-work/kiriko/v3/test_b_contact.png").convert("RGB")
w = v2.width + a.width + b.width + 40
h = max(v2.height, a.height, b.height) + 30
out = Image.new("RGB", (w, h), (255, 255, 255))
out.paste(v2, (0, 30)); out.paste(a, (v2.width + 20, 30)); out.paste(b, (v2.width + a.width + 40, 30))
d = ImageDraw.Draw(out)
d.text((10, 8), "v2 contact (broad cage)", fill=(0, 0, 0))
d.text((v2.width + 30, 8), "v3 A contact (50 px down)", fill=(0, 0, 0))
d.text((v2.width + a.width + 50, 8), "v3 B contact (belly centre)", fill=(0, 0, 0))
out.save("/home/hatch/workspace/deformation-work/kiriko/v3/comparison_v2_v3a_v3b.png")
print("saved", out.size)
