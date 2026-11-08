"""Is the template's chin actually there? Measure lower-face geometry:
crown/eye/nose/mouth/chin z-levels in the template, in the raw Kimiko head,
and in the aligned identity landmarks. Check the bottom edge of the mesh."""
import json, numpy as np, os, glob
BASE = os.path.expanduser("~/workspace/likeness-pilot1")
b = np.load(f"{BASE}/basis/basis.npz")
V = b["mean"].astype(float).reshape(-1, 3); F = b["faces"]
lmap = json.load(open(f"{BASE}/basis/landmark_map.json"))["map"]
cam = json.load(open(f"{BASE}/basis/template_cam.json"))
cx, cy, cz = cam["centre"]; ortho = cam["ortho_scale"]; Wd, Hd = cam["res"]
def py_of(z): return Hd/2 - (z-cz)/ortho*Hd
def px_of(x): return (x-cx)/ortho*Wd + Wd/2
vidx = np.array([lmap[str(i)]["vertex"] for i in range(468)])
T = V[vidx]
print("template mesh z range: %.4f .. %.4f  height %.4f" % (V[:, 2].min(), V[:, 2].max(), V[:, 2].max()-V[:, 2].min()))
print("template mesh x range: %.4f .. %.4f  y(depth) range: %.4f .. %.4f" % (
    V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max()))
for name, i in [("crown(topmost vert)", None), ("eye L outer 33", 33), ("eye R outer 263", 263),
                ("nose tip 1", 1), ("upper lip top 0", 0), ("mouth corner L 61", 61),
                ("lower lip bottom 17", 17), ("lower lip bottom 87", 87),
                ("chin bottom 152", 152), ("chin L 148", 148), ("chin R 377", 377)]:
    if i is None:
        print(f"  {name}: z={V[:,2].max():.4f} py={py_of(V[:,2].max()):.1f}")
    else:
        print(f"  {name}: z={T[i,2]:.4f} py={py_of(T[i,2]):.1f} px={px_of(T[i,0]):.1f}")
# verts below the lower lip: how many, how far below?
lip_z = T[17, 2]
below = V[:, 2] < lip_z
print("verts below lower-lip-bottom z (%.4f): %d / %d  (%.1f%%)" % (lip_z, below.sum(), len(V), 100*below.mean()))
print("  lowest verts z: %.4f (%.1f px below lip)" % (V[:, 2].min(), py_of(V[:, 2].min())-py_of(lip_z)))
# bottom edge: is it a flat cut plane? histogram of the lowest 200 verts' z
zs = np.sort(V[:, 2])[:300]
print("lowest 300 verts z: min %.4f p50 %.4f max %.4f" % (zs.min(), np.median(zs), zs.max()))
# boundary edges of the mesh (edges used by exactly 1 face) — where are they?
from collections import defaultdict
ef = defaultdict(list)
for fi, f in enumerate(F):
    for a, bb in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
        ef[(min(a, bb), max(a, bb))].append(fi)
bnd = [e for e, fl in ef.items() if len(fl) == 1]
bv = sorted(set(v for e in bnd for v in e))
print("boundary edges: %d  boundary verts: %d" % (len(bnd), len(bv)))
print("boundary vert z: min %.4f max %.4f median %.4f" % (V[bv, 2].min(), V[bv, 2].max(), np.median(V[bv, 2])))
lo_bnd = [v for v in bv if V[v, 2] < lip_z + 0.005]
print("boundary verts at/below lip level: %d, z range %.4f..%.4f, x range %.4f..%.4f" % (
    len(lo_bnd), V[lo_bnd, 2].min() if lo_bnd else 0, V[lo_bnd, 2].max() if lo_bnd else 0,
    V[lo_bnd, 0].min() if lo_bnd else 0, V[lo_bnd, 0].max() if lo_bnd else 0))
# raw Kimiko head: the file on disk is ALREADY the cut head (same z range).
z = np.load(f"{BASE}/basis/raw_heads/Kimiko_head.npz")
vv = z["verts"].astype(float).reshape(-1, 3)
print("raw Kimiko_head.npz: z range %.4f..%.4f height %.4f n=%d" % (
    vv[:, 2].min(), vv[:, 2].max(), vv[:, 2].max()-vv[:, 2].min(), len(vv)))
print("raw_heads dir:", sorted(os.listdir(f"{BASE}/basis/raw_heads"))[:30])
# identity landmarks (aligned Pa_px from inspect_jaw): lower lip vs chin, in px
import sys
sys.path.insert(0, os.path.expanduser("~/workspace/likeness-pilot1/diag"))
exec(open(os.path.expanduser("~/workspace/likeness-pilot1/diag/inspect_jaw.py")).read().split("# Face width")[0].split('jaw = ')[0])
print("IDENTITY (aligned Pa_px): lower lip 17 y=%.1f  chin 152 y=%.1f  diff=%.1f px" % (
    Pa_px[17, 1], Pa_px[152, 1], Pa_px[152, 1]-Pa_px[17, 1]))
print("TEMPLATE (Tpy):        lower lip 17 y=%.1f  chin-vert 152 y=%.1f  diff=%.1f px" % (
    Tpy[17], Tpy[152], Tpy[152]-Tpy[17]))
print("IDENTITY: eye 33 y=%.1f chin 152 y=%.1f eye-to-chin=%.1f px; face width px=%.1f" % (
    Pa_px[33, 1], Pa_px[152, 1], Pa_px[152, 1]-Pa_px[33, 1], Tpx.max()-Tpx.min()))
print("TEMPLATE: eye 33 y=%.1f chin-vert 152 y=%.1f eye-to-chin=%.1f px" % (
    Tpy[33], Tpy[152], Tpy[152]-Tpy[33]))
# Daldri wrapped head: same cut?
for m in ("Daldri", "Kimiko", "Adri"):
    z = np.load(f"{BASE}/basis/wrapped/{m}_wrapped.npz")
    vv = z["verts"].astype(float).reshape(-1, 3)
    print(f"wrapped {m}: z range %.4f..%.4f height %.4f" % (vv[:, 2].min(), vv[:, 2].max(), vv[:, 2].max()-vv[:, 2].min()))
