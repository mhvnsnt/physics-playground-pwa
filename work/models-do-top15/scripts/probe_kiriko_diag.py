#!/usr/bin/env python3
"""Kiriko pose-override diagnostic. NO RENDER. Prints NLA/action state for
armature 'Kiriko', constraints+drivers on lShldrBend, then rotates it on
axis 0 with NLA muted and reports mesh displacement."""
import json

import bpy

arm = bpy.data.objects.get("Kiriko")
mesh_ob = bpy.data.objects.get("Kiriko Mesh")
info = {"arm_action": None, "nla_tracks": [], "bone": {}}
ad = arm.animation_data
if ad:
    info["arm_action"] = ad.action.name if ad.action else None
    if ad.nla_tracks:
        for t in ad.nla_tracks:
            info["nla_tracks"].append(
                (t.name, t.mute, [(s.name, s.mute, s.action.name if s.action else None)
                                  for s in t.strips]))
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="POSE")
pb = arm.pose.bones
b = pb["lShldrBend"]
info["bone"]["constraints"] = [(c.type, c.name, getattr(c, "mute", None))
                               for c in b.constraints]
info["bone"]["rotation_mode"] = b.rotation_mode
if arm.animation_data:
    info["bone"]["drivers"] = [
        d.data_path for d in arm.animation_data.drivers
        if "lShldrBend" in d.data_path]
print("KIRIKO_DIAG " + json.dumps(info))
# now mute NLA, clear action, rotate, measure
if ad:
    ad.action = None
    for t in ad.nla_tracks:
        t.mute = True
for bb in pb:
    for c in bb.constraints:
        if c.type == "IK":
            c.mute = True
mw = mesh_ob.matrix_world
grp = mesh_ob.vertex_groups.get("lShldrBend")
idx_w = {}
for v in mesh_ob.data.vertices:
    for g in v.groups:
        if g.group == grp.index and g.weight > 0.1:
            idx_w[v.index] = max(idx_w.get(v.index, 0), g.weight)


def mean_pos():
    deps = bpy.context.evaluated_depsgraph_get()
    md = mesh_ob.evaluated_get(deps).data
    tot = [0.0, 0.0, 0.0]
    wsum = 0.0
    for i, w in idx_w.items():
        p = mw @ md.vertices[i].co
        for k in range(3):
            tot[k] += p[k] * w
        wsum += w
    return [t / wsum for t in tot] if wsum else [0, 0, 0]


base = mean_pos()
b.rotation_mode = "XYZ"
res = {}
for axis in range(3):
    for sign in (1, -1):
        b.rotation_euler = (0, 0, 0)
        b.rotation_euler[axis] = sign * 0.35
        bpy.context.view_layer.update()
        p = mean_pos()
        res["axis%d%s" % (axis, "+" if sign > 0 else "-")] = [
            round(p[k] - base[k], 4) for k in range(3)]
b.rotation_euler = (0, 0, 0)
print("KIRIKO_DIAG_ROT " + json.dumps(res))
bpy.ops.object.mode_set(mode="OBJECT")
