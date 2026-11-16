"""Contact sheet of all Megami GLB meshes (front view only) to find the head."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os, json

d = os.path.join(os.path.dirname(__file__), "..", "raw_heads", "megami_parts")
summary = json.load(open(os.path.join(d, "_summary.json")))
names = [s["name"] for s in summary if s["name"] not in ("Cube", "Icosphere")]
names.sort()
cols, rows = 4, (len(names) + 3) // 4
fig, axes = plt.subplots(rows, cols, figsize=(12, 3.0 * rows))
for i, m in enumerate(names):
    z = np.load(os.path.join(d, m + ".npz"))
    v, f = z["verts"], z["faces"]
    c = (v.min(0) + v.max(0)) / 2
    v = v - c
    s = max(v.max(0) - v.min(0))
    v = v / s
    ax = axes[i // cols, i % cols]
    ax.triplot(v[:, 0], v[:, 2], f, lw=0.1, color="#3366cc")
    ax.set_aspect("equal")
    ax.set_title(f"{m} n={len(v)}", fontsize=9)
    ax.set_xlim(-0.6, 0.6); ax.set_ylim(-0.6, 0.6)
    ax.axis("off")
for j in range(len(names), rows * cols):
    axes[j // cols, j % cols].axis("off")
plt.tight_layout()
out = os.path.join(os.path.dirname(__file__), "..", "megami_parts_check.png")
plt.savefig(out, dpi=90)
print("wrote", out)
