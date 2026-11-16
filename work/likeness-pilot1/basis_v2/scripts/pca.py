"""PCA over the wrapped heads (numpy only). Writes basis.npz + variance table,
and renders mean +/-2 sigma front views per component for labelling."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os, json

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = ["Daldri", "Adri", "Kimiko", "Pond", "Jessy", "Laezel", "Megami",
          "Astra", "Scarlett", "BuildABod", "Conduit", "Chunli", "Melanie",
          "Kasumi"]  # Qhala excluded: cobra hood corrupts the wrap
X = []
for m in MODELS:
    z = np.load(os.path.join(BASE, "wrapped", m + "_wrapped.npz"))
    X.append(z["verts"].astype(np.float64).ravel())
X = np.stack(X)  # (14, 63564)
faces = np.load(os.path.join(BASE, "wrapped", "Kimiko_wrapped.npz"))["faces"]
mean_full = X.mean(axis=0)
# v2 note: the template's neck band below the chin is now ~5 cm (Kimiko's
# cut ends at neck_z-0.10, chin ~6.5 cm above it), not ~5 mm as in v1, so
# the other heads' neck stubs DO have verts to land on. Neck variance will
# show up in the PCA; check pca_labels.json — if a component is
# neck-dominated, a pass-2 neck mask (pin verts below chin_z-0.008 to the
# mean) is the fix. PCA runs on all verts for now.
mean = mean_full
Xc = X - mean
# economy SVD: Xc = U S Vt ; components = Vt rows
U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
var = (S ** 2) / (len(MODELS) - 1)
total = var.sum()
var_exp = var / total
ncomp = len(MODELS) - 1  # 13
active = np.ones(len(mean) // 3, dtype=bool)
np.savez_compressed(os.path.join(BASE, "basis.npz"),
                    mean=mean.astype(np.float32),
                    components=Vt[:ncomp].astype(np.float32),
                    std=(S[:ncomp] / np.sqrt(len(MODELS) - 1)).astype(np.float32),
                    var_explained=var_exp[:ncomp].astype(np.float32),
                    models=np.array(MODELS), faces=faces,
                    active_mask=active)
print(f"heads={len(MODELS)} verts={len(mean)//3} components={ncomp}")
for i in range(ncomp):
    print(f"PC{i+1}: var={var_exp[i]*100:.1f}% cum={var_exp[:i+1].sum()*100:.1f}%")
with open(os.path.join(BASE, "pca_table.json"), "w") as f:
    json.dump({"models": MODELS, "n_verts": int(len(mean) // 3),
               "components": [{"pc": i + 1,
                               "var_explained_pct": round(float(var_exp[i]) * 100, 2),
                               "cum_var_pct": round(float(var_exp[:i + 1].sum()) * 100, 2),
                               "std": round(float(S[i] / np.sqrt(len(MODELS) - 1)), 5)}
                              for i in range(ncomp)]}, f, indent=1)

# +/-2 sigma front views per component
mean3 = mean.reshape(-1, 3)
fig, axes = plt.subplots(ncomp, 3, figsize=(9, 2.6 * ncomp))
for i in range(ncomp):
    comp = Vt[i].reshape(-1, 3)
    sd = S[i] / np.sqrt(len(MODELS) - 1)
    for j, (sgn, ttl) in enumerate([(-2, "-2sd"), (0, "mean"), (2, "+2sd")]):
        v = mean3 + sgn * sd * comp
        c = (v.min(0) + v.max(0)) / 2
        v2 = (v - c)
        v2 = v2 / max(v2.max(0) - v2.min(0))
        ax = axes[i, j]
        ax.triplot(v2[:, 0], v2[:, 2], faces, lw=0.1, color="#3366cc")
        ax.set_aspect("equal")
        ax.set_title(f"PC{i+1} {ttl}", fontsize=9)
        ax.set_xlim(-0.6, 0.6); ax.set_ylim(-0.6, 0.6)
        ax.axis("off")
plt.tight_layout()
plt.savefig(os.path.join(BASE, "pca_components.png"), dpi=70)
print("wrote basis.npz + pca_components.png")
