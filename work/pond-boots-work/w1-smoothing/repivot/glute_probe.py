#!/usr/bin/env python3
"""Glute-vs-step geometry probe (READ-ONLY, does not save).
Loads the repivot blend, evaluates glute-region verts across f1868-2103,
and measures the 3D distance to the Step_W1 mesh and to the floor plane.

KEY TRAP (documented by earlier agents): the 3 glTF Mask modifiers remove
2,184 verts, so the EVALUATED mesh has 18,727 verts with DIFFERENT indexing
than the original 20,911-vert mesh data. This probe therefore evaluates an
EVAL DUPLICATE with the Mask modifiers removed (same method as the pelvic
follow-up verification), so indices match the original mesh data.

Run: blender -b <repivot.blend> --python glute_probe.py
Writes: glute_probe_report.json next to this script.
"""
import bpy, json, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

W = os.path.dirname(os.path.abspath(__file__))
BLEND = "/home/hatch/workspace/models-do-top15/out/v471-pond-v10-repivot.blend"
ACTION = "RETARGETED_TOP15_v471_pond_v10_sharefix_smooth_repivot"
F_START, F_END = 1868, 2103

bpy.ops.wm.open_mainfile(filepath=BLEND)

arm = bpy.data.objects.get("tsuyu rig")
tsuyu = bpy.data.objects.get("tsuyu")
step = bpy.data.objects.get("Step_W1")
floor = bpy.data.objects.get("Floor_W1")
print("PROBE objects: arm=%s tsuyu=%s step=%s floor=%s" % (arm, tsuyu, step, floor))

arm.data.pose_position = "POSE"
for owner, name in ((bpy.context.scene, "wiggle_enable"), (arm, "wiggle_enable")):
    if hasattr(owner, name):
        try:
            setattr(owner, name, False)
            print("PROBE wiggle_enable=False on", getattr(owner, "name", "scene"))
        except Exception as e:
            print("PROBE wiggle disable failed", name, e)
arm.animation_data.action = bpy.data.actions.get(ACTION)
print("PROBE active action:", arm.animation_data.action.name if arm.animation_data.action else None)

# --- eval duplicate WITHOUT Mask modifiers (index-preserving) ---
dup = tsuyu.copy()
dup.data = tsuyu.data
dup.name = "tsuyu_eval_dup"
bpy.context.collection.objects.link(dup)
n_mask = 0
for mod in list(dup.modifiers):
    if mod.type == 'MASK':
        dup.modifiers.remove(mod)
        n_mask += 1
print("PROBE removed %d MASK modifiers from eval dup" % n_mask)
bpy.context.view_layer.update()

# --- static step/floor geometry (world) ---
def world_bbox(ob):
    mw = ob.matrix_world
    pts = np.array([mw @ Vector(c) for c in ob.bound_box], dtype=float)
    return pts.min(0), pts.max(0)

step_min, step_max = world_bbox(step)
floor_min, floor_max = world_bbox(floor)
print("PROBE step world bbox min %s max %s" % (step_min, step_max))
print("PROBE floor world bbox min %s max %s" % (floor_min, floor_max))
print("PROBE step scale %s rot %s loc %s" % (tuple(step.scale), tuple(step.rotation_euler), tuple(step.location)))
print("PROBE step modifiers: %s" % [(m.type, m.name) for m in step.modifiers])
print("PROBE floor modifiers: %s" % [(m.type, m.name) for m in floor.modifiers])

# step world matrix + inverse (BVH is in step-LOCAL space)
mw = step.matrix_world
mw_inv = mw.inverted()
# BVH of the step mesh (local space; static object)
dg0 = bpy.context.evaluated_depsgraph_get()
step_eval = step.evaluated_get(dg0)
bvh = BVHTree.FromObject(step_eval, dg0)
print("PROBE step BVH built")

# --- glute vertex selection (same rest-box as the re-pivot report) ---
me = tsuyu.data
kb0 = me.shape_keys.key_blocks[0]
basis = np.array([v.co for v in kb0.data], dtype=float)
sel = (basis[:, 2] >= 1.8) & (basis[:, 2] <= 2.4) & (basis[:, 1] < -0.15) & (np.abs(basis[:, 0]) < 0.4)
gidx = np.where(sel)[0]
print("PROBE glute verts selected: %d (re-pivot report: 1629)" % len(gidx))
print("PROBE dup vert count: %d (expect 20911)" % len(dup.data.vertices))

floor_z = float(floor_max[2])
step_top_z = float(step_max[2])

rows = []
mw_t = tsuyu.matrix_world
for f in range(F_START, F_END + 1):
    bpy.context.scene.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    obj_eval = dup.evaluated_get(dg)
    co = np.array([v.co for v in obj_eval.data.vertices], dtype=float)
    co_w = np.array([mw_t @ Vector(c) for c in co[gidx]], dtype=float)
    z = co_w[:, 2]
    # cheap vectorized approx: distance to step world bbox
    cl = np.clip(co_w, step_min, step_max)
    approx = np.linalg.norm(co_w - cl, axis=1)
    # BVH-refine the 60 closest candidates (BVH is in STEP-LOCAL space:
    # query points must be transformed into it; scale is (1,1,1) so the
    # returned distance is in world metres)
    cand = np.argsort(approx)[:60]
    dmin = float("inf")
    for i in cand:
        hit = bvh.find_nearest(mw_inv @ Vector(co_w[i]))
        if hit is not None:
            dmin = min(dmin, hit[3])
    inside_xy = ((co_w[:, 0] >= step_min[0]) & (co_w[:, 0] <= step_max[0]) &
                 (co_w[:, 1] >= step_min[1]) & (co_w[:, 1] <= step_max[1]))
    rows.append({
        "f": f,
        "z_min": float(z.min()), "z_max": float(z.max()), "z_med": float(np.median(z)),
        "d_min": float(dmin),
        "n_inside_xy": int(inside_xy.sum()),
        "z_gap_to_step_top": float(step_top_z - z.max()),
        "clearance_above_floor": float(z.min() - floor_z),
        "x_gap_to_step": float(step_min[0] - co_w[:, 0].min()),
        "x_min": float(co_w[:, 0].min()), "x_max": float(co_w[:, 0].max()),
        "y_min": float(co_w[:, 1].min()), "y_max": float(co_w[:, 1].max()),
    })
    if f % 30 == 0:
        print("PROBE f%d z %.3f..%.3f d_min %.4f inside_xy %d" %
              (f, z.min(), z.max(), dmin, inside_xy.sum()))

dmin = np.array([r["d_min"] for r in rows])
zmax = np.array([r["z_max"] for r in rows])
zmin = np.array([r["z_min"] for r in rows])
best = int(np.argmin(dmin))
print("PROBE OVERALL: min 3D dist to step %.4f m at f%d" % (dmin[best], rows[best]["f"]))
print("PROBE OVERALL: glute Z range %.3f..%.3f ; step top %.3f ; floor %.3f" %
      (zmin.min(), zmax.max(), step_top_z, floor_z))
print("PROBE frames with any glute vert inside step XY footprint: %d" %
      sum(1 for r in rows if r["n_inside_xy"] > 0))
print("PROBE median min-dist %.4f ; frames with d_min < 0.05: %d ; < 0.03: %d" %
      (float(np.median(dmin)), int((dmin < 0.05).sum()), int((dmin < 0.03).sum())))

# detail on the closest frame
f_best = rows[best]["f"]
bpy.context.scene.frame_set(f_best)
dg = bpy.context.evaluated_depsgraph_get()
obj_eval = dup.evaluated_get(dg)
co = np.array([v.co for v in obj_eval.data.vertices], dtype=float)
co_w = np.array([mw_t @ Vector(c) for c in co[gidx]], dtype=float)
cl = np.clip(co_w, step_min, step_max)
approx = np.linalg.norm(co_w - cl, axis=1)
cand = np.argsort(approx)[:15]
closest = []
for i in cand:
    hit = bvh.find_nearest(mw_inv @ Vector(co_w[i]))
    if hit is None:
        continue
    nearest_world = mw @ Vector(hit[0])
    closest.append({
        "vert": int(gidx[i]),
        "dist_m": float(hit[3]),
        "world": [round(float(x), 4) for x in co_w[i]],
        "nearest_on_step": [round(float(x), 4) for x in nearest_world],
    })
closest.sort(key=lambda c: c["dist_m"])
print("PROBE closest verts at f%d:" % f_best)
for c in closest[:10]:
    print("  ", c)

# GluteBulge / ThighBulge driver values at sampled frames
gl = {}
for kb_name in ("GluteBulge_L", "GluteBulge_R", "ThighBulge_L", "ThighBulge_R"):
    kb = me.shape_keys.key_blocks.get(kb_name)
    if kb is None:
        continue
    vals = {}
    for f in (1868, 1895, 1920, 1974, 1998, 2050, 2103):
        bpy.context.scene.frame_set(f)
        vals[f] = round(float(kb.value), 4)
    gl[kb_name] = vals
print("PROBE bulge values:", json.dumps(gl))

out = {
    "step_world_bbox_min": [float(x) for x in step_min],
    "step_world_bbox_max": [float(x) for x in step_max],
    "step_top_z": float(step_top_z),
    "floor_z": float(floor_z),
    "n_glute_verts": int(len(gidx)),
    "n_mask_removed_from_dup": int(n_mask),
    "min_dist_to_step_m": float(dmin.min()),
    "min_dist_frame": int(rows[best]["f"]),
    "min_dist_median": float(np.median(dmin)),
    "frames_d_min_lt_0.05": int((dmin < 0.05).sum()),
    "frames_d_min_lt_0.03": int((dmin < 0.03).sum()),
    "glute_z_min": float(zmin.min()),
    "glute_z_max": float(zmax.max()),
    "frames_inside_xy": int(sum(1 for r in rows if r["n_inside_xy"] > 0)),
    "closest_verts_at_best_frame": closest[:10],
    "bulge_values": gl,
    "per_frame": rows,
}
json.dump(out, open(os.path.join(W, "glute_probe_report.json"), "w"), indent=2)
bpy.data.objects.remove(dup, do_unlink=True)
print("PROBE DONE -> glute_probe_report.json")
