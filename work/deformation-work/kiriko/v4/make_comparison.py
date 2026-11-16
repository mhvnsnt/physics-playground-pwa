"""Three-panel comparison: v2 contact vs v4 A contact vs v4 B contact."""
from PIL import Image, ImageDraw
v2 = Image.open("/home/hatch/workspace/deformation-work/kiriko/v2_side/frames_front/frame_0021.png").convert("RGB")
a = Image.open("/home/hatch/workspace/deformation-work/kiriko/v4/test_a_contact.png").convert("RGB")
b = Image.open("/home/hatch/workspace/deformation-work/kiriko/v4/test_b_contact.png").convert("RGB")
w = v2.width + a.width + b.width + 40
h = max(v2.height, a.height, b.height) + 30
out = Image.new("RGB", (w, h), (255, 255, 255))
out.paste(v2, (0, 30)); out.paste(a, (v2.width + 20, 30)); out.paste(b, (v2.width + a.width + 40, 30))
d = ImageDraw.Draw(out)
d.text((10, 8), "v2 contact (open patch)", fill=(0, 0, 0))
d.text((v2.width + 30, 8), "v4 A contact (closed cage, 50px down)", fill=(0, 0, 0))
d.text((v2.width + a.width + 50, 8), "v4 B contact (closed cage, belly)", fill=(0, 0, 0))
out.save("/home/hatch/workspace/deformation-work/kiriko/v4/comparison_v2_v4a_v4b.png")
print("saved", out.size)
