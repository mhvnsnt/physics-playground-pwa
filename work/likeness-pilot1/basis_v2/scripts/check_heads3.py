"""Visual check sheet for the extra roster heads."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os

d = os.path.join(os.path.dirname(__file__), "..", "raw_heads")
models = ["Rahkasa", "Astra", "Scarlett", "Roku", "BuildABod",
          "Conduit", "Chunli", "Melanie", "Kasumi"]
fig, axes = plt.subplots(len(models), 2, figsize=(8, 3.2 * len(models)))
for i, m in enumerate(models):
    z = np.load(os.path.join(d, m + "_head.npz"))
    v, f = z["verts"], z["faces"]
    c = (v.min(0) + v.max(0)) / 2
    v = v - c
    s = max(v.max(0) - v.min(0))
    v = v / s
    for ax, (a, b, ttl) in [(axes[i, 0], (0, 2, "front X-Z")),
                            (axes[i, 1], (1, 2, "side Y-Z"))]:
        ax.triplot(v[:, a], v[:, b], f, lw=0.15, color="#3366cc")
        ax.set_aspect("equal")
        ax.set_title(f"{m} {ttl}  n={len(v)}", fontsize=10)
        ax.set_xlim(-0.6, 0.6); ax.set_ylim(-0.6, 0.6)
        ax.axis("off")
plt.tight_layout()
out = os.path.join(os.path.dirname(__file__), "..", "head_cuts_check3.png")
plt.savefig(out, dpi=90)
print("wrote", out)
