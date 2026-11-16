"""Check the chin is present in the v2 basis and report the numbers for
the final report. Loads basis_v2/basis.npz (mean head) + landmark_map.json
+ template_cam.json and prints:
- template z range (mesh bottom vs chin landmark)
- chin landmarks 152/148/176/377/400: mapped vertex z + pixel_dist
- lip (17) -> chin (152) distance in render pixels (v1: ~5.7 px; photo: ~24.8 px)
- neck stub length below the chin
Run: python3 check_chin.py   (from basis_v2/)
"""
import json, os
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
b = np.load(os.path.join(BASE, "basis.npz"))
mean = b["mean"].astype(np.float64).reshape(-1, 3)
lm = json.load(open(os.path.join(BASE, "landmark_map.json")))
cam = json.load(open(os.path.join(BASE, "template_cam.json")))
cx, cy, cz = cam["centre"]
ortho = cam["ortho_scale"]
W, H = cam["res"]

m = lm["map"]
print("template z range: %.4f .. %.4f (height %.4f)" %
      (mean[:, 2].min(), mean[:, 2].max(), mean[:, 2].max() - mean[:, 2].min()))
print("landmark map: median %.2f px, p95 %.2f px, max %.2f px" %
      (lm["median_pixel_dist"], lm["p95_pixel_dist"], lm["max_pixel_dist"]))
print()
print("chin landmarks (v1 pixel_dist was 35-43 px — mapped to the cut edge):")
chin_ok = True
for i in (152, 148, 176, 377, 400):
    v = m[str(i)]["vertex"]
    pd = m[str(i)]["pixel_dist"]
    print(f"  lm {i}: vertex {v} z={mean[v,2]:.4f} y={mean[v,1]:.4f} "
          f"pixel_dist={pd:.2f} region={m[str(i)]['region']}")
    if pd > 8:
        chin_ok = False
# lip -> chin in render pixels
lip_v = m["17"]["vertex"]
chin_v = m["152"]["vertex"]
lip_px = H / 2 - (mean[lip_v, 2] - cz) / ortho * H
chin_px = H / 2 - (mean[chin_v, 2] - cz) / ortho * H
print(f"\nlip (17) z={mean[lip_v,2]:.4f} -> chin (152) z={mean[chin_v,2]:.4f}")
print(f"lip->chin in render pixels: {chin_px - lip_px:.1f} px "
      f"(v1 template: 5.7 px; photo: ~24.8 px)")
# neck stub below the chin (front-centre verts below the chin vertex)
below = mean[(np.abs(mean[:, 0]) < 0.01) & (mean[:, 1] < cy)
             & (mean[:, 2] < mean[chin_v, 2])]
print(f"mesh bottom below chin: {mean[chin_v,2] - mean[:,2].min():.4f} m "
      f"({len(below)} front-centre verts below the chin vertex)")
print("\nCHIN PRESENT:", "YES" if chin_ok else "NO — chin landmarks still map badly")
