#!/usr/bin/env python3
"""Confirmation probe (READ-ONLY, does not save).
1. Independent check of the glute-to-step distance at the closest frames,
   using the analytic world-bbox clamp distance (no BVH).
2. Reproduce the re-pivot agent's likely error: read the SAME glute indices
   from the MASKED evaluated mesh (18,727 verts, re-indexed) and compare
   the Z range with the correct eval-dup measurement.
3. Self-contact check: min distance glute verts <-> thigh verts.
4. Where the Z=1.005 verts sit in the rest pose (which part of the buttock).

Run: blender -b <repivot.blend> --python glute_confirm.py
Writes: glute_confirm_report.json next to this script.
"""
import bpy, json, os
import numpy as np
from mathutils import Vector

W = os.path.dirname(os.path.abspath(__file__))
BLEND = "/home/hatch/workspace/models-do-top15/out/v471-pond-v10-repivot.blend"
ACTION = "RETARGETED_TOP15_v471_pond_v10_sharefix_smooth_repivot"

bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = bpy.data.objects.get("tsuyu rig")
tsuyu = bpy.data.objects.get("tsuyu")
step = bpy.data.objects.get("Step_W1")
arm.data.pose_position = "POSE"
for owner, name in ((bpy.context.scene, "wiggle_enable"), (arm, "wiggle_enable")):
    if hasattr(owner, name):
        try:
            setattr(owner, name, False)
        except Exception:
            pass
arm.animation_data.action = bpy.data.actions.get(ACTION)

# eval dup without Mask modifiers
dup = tsuyu.copy()
dup.data = tsuyu.data
dup.name = "tsuyu_eval_dup"
bpy.context.collection.objects.link(dup)
for mod in list(dup.modifiers):
    if mod.type == 'MASK':
        dup.modifiers.remove(mod)
bpy.context.view_layer.update()

def world_bbox(ob):
    mw = ob.matrix_world
    pts = np.array([mw @ Vector(c) for c in ob.bound_box], dtype=float)
    return pts.min(0), pts.max(0)

step_min, step_max = world_bbox(step)
floor_z = float(world_bbox(bpy.data.objects.get("Floor_W1"))[1][2])
mw_t = tsuyu.matrix_world

me = tsuyu.data
kb0 = me.shape_keys.key_blocks[0]
basis = np.array([v.co for v in kb0.data], dtype=float)
sel = (basis[:, 2] >= 1.8) & (basis[:, 2] <= 2.4) & (basis[:, 1] < -0.15) & (np.abs(basis[:, 0]) < 0.4)
gidx = np.where(sel)[0]
# thigh verts: rest box Z 1.0-1.8, Y < -0.1 (posterior upper leg)
sel_th = (basis[:, 2] >= 1.0) & (basis[:, 2] <= 1.8) & (basis[:, 1] < -0.10) & (np.abs(basis[:, 0]) < 0.45)
tidx = np.where(sel_th)[0]
print("CONFIRM glute %d thigh %d" % (len(gidx), len(tidx)))

def eval_co(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    oe = obj.evaluated_get(dg)
    co = np.array([v.co for v in oe.data.vertices], dtype=float)
    return np.array([mw_t @ Vector(c) for c in co], dtype=float)

# (1) analytic bbox-clamp distance at the closest frames + a spread
print("CONFIRM (1) analytic bbox distance, glute vs step:")
analytic = {}
for f in (1868, 1902, 1955, 1980, 2005, 2057, 2084, 2103):
    bpy.context.scene.frame_set(f)
    co_w = eval_co(dup)
    g = co_w[gidx]
    cl = np.clip(g, step_min, step_max)
    d = np.linalg.norm(g - cl, axis=1)
    analytic[f] = {"min": float(d.min()), "median": float(np.median(d))}
    print("  f%d bbox-dist min %.4f median %.4f  gluteZ %.3f..%.3f" %
          (f, d.min(), np.median(d), g[:, 2].min(), g[:, 2].max()))

# (2) reproduce the mis-index error: same indices from the MASKED evaluated mesh
print("CONFIRM (2) same indices read from MASKED evaluated mesh (re-indexed):")
masked_z = {}
for f in (1868, 1902, 1955, 2084):
    bpy.context.scene.frame_set(f)
    co_w = eval_co(tsuyu)  # original object WITH Mask modifiers -> 18727 verts
    print("  f%d masked mesh verts: %d (orig 20911)" % (f, len(co_w)))
    g = co_w[gidx]  # WRONG indices on purpose (reproduces the trap)
    masked_z[f] = {"z_min": float(g[:, 2].min()), "z_max": float(g[:, 2].max()),
                   "z_med": float(np.median(g[:, 2]))}
    print("    mis-indexed glute Z %.3f..%.3f med %.3f" % (g[:, 2].min(), g[:, 2].max(), np.median(g[:, 2])))
    # correct ones for comparison
    co_d = eval_co(dup)
    gd = co_d[gidx]
    print("    correct glute Z      %.3f..%.3f med %.3f" % (gd[:, 2].min(), gd[:, 2].max(), np.median(gd[:, 2])))

# (3) self-contact: glute vs thigh min distance (KD-tree via scipy if present, else brute on subsample)
print("CONFIRM (3) glute<->thigh self-contact:")
try:
    from scipy.spatial import cKDTree
    have_scipy = True
except Exception as e:
    have_scipy = False
    print("  no scipy:", e)
self_contact = {}
for f in (1868, 1902, 1955, 2005, 2057, 2103):
    bpy.context.scene.frame_set(f)
    co_w = eval_co(dup)
    g = co_w[gidx]
    t = co_w[tidx]
    if have_scipy:
        tree = cKDTree(t)
        d, _ = tree.query(g, k=1)
        self_contact[f] = {"min": float(d.min()), "median": float(np.median(d)),
                           "n_lt_5mm": int((d < 0.005).sum()), "n_lt_20mm": int((d < 0.02).sum())}
    else:
        # brute force on a 1-in-4 subsample of glute verts
        gs = g[::4]
        dd = np.linalg.norm(gs[:, None, :] - t[None, :, :], axis=2).min(1)
        self_contact[f] = {"min": float(dd.min()), "median": float(np.median(dd)),
                           "n_lt_5mm": -1, "n_lt_20mm": -1}
    print("  f%d glute-thigh min %.4f med %.4f n<5mm %s n<20mm %s" %
          (f, self_contact[f]["min"], self_contact[f]["median"],
           self_contact[f]["n_lt_5mm"], self_contact[f]["n_lt_20mm"]))

# (4) which rest verts reach Z ~1.0 at f1902
bpy.context.scene.frame_set(1902)
co_w = eval_co(dup)
g = co_w[gidx]
top = np.argsort(g[:, 2])[-5:]
print("CONFIRM (4) highest glute verts at f1902:")
top_info = []
for i in top:
    vi = int(gidx[i])
    top_info.append({"vert": vi, "rest": [round(float(x), 3) for x in basis[vi]],
                     "world_z": round(float(g[i, 2]), 3),
                     "world": [round(float(x), 3) for x in g[i]]})
    print("  ", top_info[-1])
# and the lowest glute verts at f2086 (min Z frame)
bpy.context.scene.frame_set(2086)
co_w = eval_co(dup)
g = co_w[gidx]
bot = np.argsort(g[:, 2])[:5]
bot_info = []
print("CONFIRM lowest glute verts at f2086:")
for i in bot:
    vi = int(gidx[i])
    bot_info.append({"vert": vi, "rest": [round(float(x), 3) for x in basis[vi]],
                     "world_z": round(float(g[i, 2]), 3),
                     "world": [round(float(x), 3) for x in g[i]]})
    print("  ", bot_info[-1])

out = {"analytic_bbox_dist": analytic, "masked_misindexed_z": masked_z,
       "self_contact_glute_thigh": self_contact,
       "highest_glute_verts_f1902": top_info, "lowest_glute_verts_f2086": bot_info,
       "step_top_z": float(step_max[2]), "floor_z": float(floor_z)}
json.dump(out, open(os.path.join(W, "glute_confirm_report.json"), "w"), indent=2)
bpy.data.objects.remove(dup, do_unlink=True)
print("CONFIRM DONE -> glute_confirm_report.json")
