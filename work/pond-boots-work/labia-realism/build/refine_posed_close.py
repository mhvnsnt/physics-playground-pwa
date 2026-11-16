#!/usr/bin/env python3
"""Posed-space refinement for the f1868 gate (one iteration).
The Basis-space sculpt closes the rest gap (0.35/0.00 mm) but the W1 pose
(f1868, legs apart) leaves a 0.72/0.68 mm residual, mostly in posed y/z
(dy 0.37-0.50, dz 0.13-0.47) -- the armature deforms left/right verts
differently, so a Basis-space y/z alignment does not survive the pose.
Fix: compute the paired-midpoint correction in POSED space at f1868,
map it back to Basis space with the inverse spine rotation, add it to
the LabiaClose/AnusShut key data, re-measure both gates.
Loads the FOLLOWUP blend, saves it back (same path) + a JSON report.
Run: blender -b <followup.blend> --python refine_posed_close.py
"""
import bpy, json
import numpy as np
from mathutils import Matrix, Vector

W = "/home/hatch/workspace/pond-boots-work/labia-realism/build"
probe = json.load(open(W + "/probe_pond_pelvis.json"))
tsuyu_probe = probe["original_probe"]["meshes"]["tsuyu"]
tsuyu = bpy.data.objects.get("tsuyu")
arm = bpy.data.objects.get("tsuyu rig")
me = tsuyu.data
kb = me.shape_keys.key_blocks
kb_map = {k.name: k for k in kb}
basis = np.array([v.co for v in kb[0].data], dtype=float)
labia_idx = np.array([v["i"] for v in tsuyu_probe["PussySpread_deltas"]["verts"]])
anus_idx = np.array([v["i"] for v in tsuyu_probe["AnusSpread_deltas"]["verts"]])
V7_ACTION = "RETARGETED_TOP15_v471_pond_v10_sharefix_smooth"

dup = tsuyu.copy()
dup.data = tsuyu.data
dup.name = "tsuyu_eval_dup"
bpy.context.collection.objects.link(dup)
for mod in list(dup.modifiers):
    if mod.type == 'MASK':
        dup.modifiers.remove(mod)
bpy.context.view_layer.update()

ad = me.shape_keys.animation_data
if ad:
    for drv in ad.drivers:
        drv.mute = True
for k in kb:
    k.value = 0.0
kb_map["LabiaClose"].value = 1.0
kb_map["AnusShut"].value = 1.0
kb_map["LabiaMajoraBulge"].value = 1.0

def posed_coords(frame, pose_pos, action_name=None):
    arm.data.pose_position = pose_pos
    if action_name:
        arm.animation_data.action = bpy.data.actions.get(action_name)
    bpy.context.scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    obj_eval = dup.evaluated_get(dg)
    return np.array([v.co for v in obj_eval.data.vertices]) * 1000.0

def gap_detail_co(co, idx):
    bx = basis[idx, 0] * 1000.0
    maxx = np.abs(bx).max()
    mid = np.abs(bx) < 0.4 * maxx
    L = idx[mid & (bx < 0)]
    R = idx[mid & (bx > 0)]
    A = co[L]; B = co[R]
    d2 = ((A[:, None, :] - B[None, :, :]) ** 2).sum(-1)
    return float(np.median(np.sqrt(d2.min(1))))

# spine rotation at f1868 (pose vs rest), as the pelvic-region representative
arm.data.pose_position = "POSE"
arm.animation_data.action = bpy.data.actions.get(V7_ACTION)
bpy.context.scene.frame_set(1868)
dg = bpy.context.evaluated_depsgraph_get()
arm_eval = arm.evaluated_get(dg)
pb_spine = arm_eval.pose.bones.get("spine")
# pose matrix (armature space) vs rest matrix
M_pose = pb_spine.matrix
M_rest = arm.data.bones["spine"].matrix_local
R = (M_pose @ M_rest.inverted()).to_3x3()
Rinv = np.array(R.inverted())
print("REFINE spine R (pose vs rest) at f1868:\n", np.round(np.array(R), 3))

co1868 = posed_coords(1868, "POSE", V7_ACTION)
print("REFINE f1868 gate BEFORE: labia %.4f anus %.4f"
      % (gap_detail_co(co1868, labia_idx), gap_detail_co(co1868, anus_idx)))

# posed-space paired-midpoint correction, mapped back to Basis via Rinv
correction = {}  # vert idx -> Basis-space delta (metres)
for name, idx in (("LabiaClose", labia_idx), ("AnusShut", anus_idx)):
    bx = basis[idx, 0] * 1000.0
    maxx = np.abs(bx).max()
    mid = np.abs(bx) < 0.4 * maxx
    Lm = idx[mid & (bx < 0)]
    Rm = idx[mid & (bx > 0)]
    A = co1868[Lm]; B = co1868[Rm]
    d2 = ((A[:, None, :] - B[None, :, :]) ** 2).sum(-1)
    jL = d2.argmin(1)
    d2r = ((B[:, None, :] - A[None, :, :]) ** 2).sum(-1)
    jR = d2r.argmin(1)
    # posed-space correction: move each vert halfway to its nearest opposite
    dL = 0.5 * (B[jL] - A)
    dR = 0.5 * (A[jR] - B)
    # map back to Basis space with the inverse spine rotation (mm -> m)
    dL_b = np.array([Rinv @ (v / 1000.0) for v in dL])
    dR_b = np.array([Rinv @ (v / 1000.0) for v in dR])
    for k, v in enumerate(Lm):
        correction[int(v)] = dL_b[k]
    for k, v in enumerate(Rm):
        correction[int(v)] = dR_b[k]
    print("REFINE %s: |posed corr| med %.2f mm, |basis corr| med %.2f mm"
          % (name, float(np.median(np.linalg.norm(dL, axis=1))),
             float(np.median(np.linalg.norm(dL_b, axis=1)) * 1000.0)))

# add the correction to the sculpted key data (only midband verts have one)
labia_set = set(int(v) for v in labia_idx)
anus_set = set(int(v) for v in anus_idx)
for key_name, vset in (("LabiaClose", labia_set), ("AnusShut", anus_set)):
    key = kb_map[key_name]
    n = 0
    for i, d in correction.items():
        if i in vset:
            key.data[i].co = key.data[i].co + Vector((float(d[0]), float(d[1]), float(d[2])))
            n += 1
    print("REFINE applied %s correction to %d verts" % (key_name, n))

co1868b = posed_coords(1868, "POSE", V7_ACTION)
co_rest = posed_coords(1, "REST")
print("REFINE f1868 gate AFTER: labia %.4f anus %.4f"
      % (gap_detail_co(co1868b, labia_idx), gap_detail_co(co1868b, anus_idx)))
print("REFINE rest gate AFTER (Bulge=1): labia %.4f anus %.4f"
      % (gap_detail_co(co_rest, labia_idx), gap_detail_co(co_rest, anus_idx)))

json.dump({
    "f1868_before": {"labia": gap_detail_co(co1868, labia_idx),
                     "anus": gap_detail_co(co1868, anus_idx)},
    "f1868_after": {"labia": gap_detail_co(co1868b, labia_idx),
                    "anus": gap_detail_co(co1868b, anus_idx)},
    "rest_after": {"labia": gap_detail_co(co_rest, labia_idx),
                   "anus": gap_detail_co(co_rest, anus_idx)},
}, open(W + "/refine_posed_close_report.json", "w"), indent=2)
bpy.data.objects.remove(dup, do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print("REFINE DONE, saved", bpy.data.filepath)
