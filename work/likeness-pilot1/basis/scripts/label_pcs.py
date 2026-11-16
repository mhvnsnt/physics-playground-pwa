"""Label PCA components by measuring which face regions move most at +1 sigma.
Anchors are found from the template geometry itself (nose tip, eye discs,
mouth, ears, chin), not guessed. Prints a per-PC region table."""
import numpy as np, json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
b = np.load(os.path.join(BASE, "basis.npz"))
mean = b["mean"].astype(np.float64).reshape(-1, 3)
comps = b["components"].astype(np.float64)
std = b["std"].astype(np.float64)
faces = b["faces"]

c = (mean.min(0) + mean.max(0)) / 2
h = mean.max(0)[2] - mean.min(0)[2]

def band(z0, z1):
    return (mean[:, 2] > c[2] + z0 * h) & (mean[:, 2] < c[2] + z1 * h)

# --- anchors from geometry ---
# nose tip: most forward (-Y) vert near midline in the mid-face band
m = band(-0.08, 0.08) & (np.abs(mean[:, 0] - c[0]) < 0.02)
nose_tip = mean[m][np.argmin(mean[m][:, 1])]
# eye centres: the eye sockets are concave cups, not holes (no boundary loops).
# Take the centroid of verts in a box around each socket's expected position
# (from the template's front view: discs at x +/-0.033, z ~+0.02..0.15 above
# centre, front surface).
eb = mean[(mean[:, 2] > c[2] + 0.00 * h) & (mean[:, 2] < c[2] + 0.16 * h)
          & (mean[:, 1] < c[1] - 0.02)
          & (np.abs(mean[:, 0] - c[0]) > 0.018)
          & (np.abs(mean[:, 0] - c[0]) < 0.048)]
eye_l_c = eb[eb[:, 0] < c[0]].mean(axis=0)
eye_r_c = eb[eb[:, 0] > c[0]].mean(axis=0)
# mouth centre: most forward vert near midline in the lower-face band
m = band(-0.28, -0.12) & (np.abs(mean[:, 0] - c[0]) < 0.015)
mouth_c = mean[m][np.argmin(mean[m][:, 1])]
# chin: lowest vert near midline on the FRONT half (back-half lowest verts
# are the neck stub, not the chin)
m = (np.abs(mean[:, 0] - c[0]) < 0.01) & (mean[:, 1] < c[1])
chin = mean[m][np.argmin(mean[m][:, 2])]
# ears: most lateral verts in the mid band
m = band(-0.05, 0.15)
ear_l = mean[m][np.argmin(mean[m][:, 0])]
ear_r = mean[m][np.argmax(mean[m][:, 0])]
# brow: above the eyes
brow_l = np.array([eye_l_c[0], eye_l_c[1] + 0.005, eye_l_c[2] + 0.03])
brow_r = np.array([eye_r_c[0], eye_r_c[1] + 0.005, eye_r_c[2] + 0.03])
forehead = np.array([c[0], c[1] - 0.06, c[2] + 0.32 * h])
skull_back = np.array([c[0], c[1] + 0.07, c[2] + 0.15 * h])
cheek_l = np.array([c[0] - 0.05, c[1] - 0.05, c[2] - 0.05 * h])
cheek_r = np.array([c[0] + 0.05, c[1] - 0.05, c[2] - 0.05 * h])
jaw_l = np.array([c[0] - 0.045, c[1] - 0.03, c[2] - 0.22 * h])
jaw_r = np.array([c[0] + 0.045, c[1] - 0.03, c[2] - 0.22 * h])

anchors = {"nose": nose_tip, "eye_L": eye_l_c, "eye_R": eye_r_c,
           "brow_L": brow_l, "brow_R": brow_r, "mouth": mouth_c,
           "chin": chin, "ear_L": ear_l, "ear_R": ear_r,
           "forehead": forehead, "skull_back": skull_back,
           "cheek_L": cheek_l, "cheek_R": cheek_r,
           "jaw_L": jaw_l, "jaw_R": jaw_r}
print("anchors (template units):")
for k, v in anchors.items():
    print(f"  {k}: {np.round(v, 4)}")
R = 0.16 * h  # region radius
regions = {}
for k, a in anchors.items():
    regions[k] = np.linalg.norm(mean - a, axis=1) < R
# merge symmetric pairs for the table
pairs = [("nose", ["nose"]), ("eyes", ["eye_L", "eye_R"]),
         ("brows", ["brow_L", "brow_R"]), ("mouth", ["mouth"]),
         ("chin", ["chin"]), ("ears", ["ear_L", "ear_R"]),
         ("forehead", ["forehead"]), ("skull_back", ["skull_back"]),
         ("cheeks", ["cheek_L", "cheek_R"]), ("jaw", ["jaw_L", "jaw_R"])]
table = []
for i in range(len(std)):
    d = (comps[i].reshape(-1, 3) * std[i])  # +1 sigma displacement per vertex
    mag = np.linalg.norm(d, axis=1)
    row = {}
    for name, keys in pairs:
        sel = np.zeros(len(mean), dtype=bool)
        for k in keys:
            sel |= regions[k]
        row[name] = float(mag[sel].mean())
    # dominant direction at the top region
    top = max(row, key=row.get)
    table.append({"pc": i + 1, "regions": {k: round(v, 5) for k, v in row.items()},
                  "top_region": top})
    srt = sorted(row.items(), key=lambda kv: -kv[1])[:3]
    print(f"PC{i+1}: " + ", ".join(f"{k}={v:.4f}" for k, v in srt))
with open(os.path.join(BASE, "pca_labels.json"), "w") as f:
    json.dump({"anchors": {k: [round(float(x), 4) for x in v] for k, v in anchors.items()},
               "table": table}, f, indent=1)
print("wrote pca_labels.json")
