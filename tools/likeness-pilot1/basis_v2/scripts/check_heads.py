"""Contact-sheet visual check of extracted heads: front (X-Z) + side (Y-Z)
projections from the raw NPZs, one row per model. No Blender needed."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os, glob

d = os.path.join(os.path.dirname(__file__), "..", "raw_heads")
models = ["Daldri", "Adri", "Kimiko", "Pond", "Qhala", "Jessy", "Laezel", "Megami"]
fig, axes = plt.subplots(len(models), 2, figsize=(8, 3.2 * len(models)))
for i, m in enumerate(models):
    z = np.load(os.path.join(d, m + "_head.npz"))
    v, f = z["verts"], z["faces"]
    # centre on bbox centre, keep aspect (same scale both views)
    c = (v.min(0) + v.max(0)) / 2
    v = v - c
    s = max(v.max(0) - v.min(0))
    v = v / s
    for j, (ax, (a, b, ttl)) in enumerate([(axes[i, 0], (0, 2, "front X-Z")),
                                           (axes[i, 1], (1, 2, "side Y-Z"))]):
        ax.triplot(v[:, a], v[:, b], f, lw=0.15, color="#3366cc")
        ax.set_aspect("equal")
        ax.set_title(f"{m} {ttl}  n={len(v)}", fontsize=10)
        ax.set_xlim(-0.6, 0.6); ax.set_ylim(-0.6, 0.6)
        ax.axis("off")
plt.tight_layout()
out = os.path.join(os.path.dirname(__file__), "..", "head_cuts_check.png")
plt.savefig(out, dpi=90)
print("wrote", out)
for m in models:
    z = np.load(os.path.join(d, m + "_head.npz"))
    v = z["verts"]
    bb = v.max(0) - v.min(0)
    print(f"{m}: verts={len(v)} size x={bb[0]:.3f} y={bb[1]:.3f} z={bb[2]:.3f} "
          f"ratios h/w={bb[2]/bb[0]:.2f} d/w={bb[1]/bb[0]:.2f}")
