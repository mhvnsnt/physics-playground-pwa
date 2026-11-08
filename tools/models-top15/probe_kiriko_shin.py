#!/usr/bin/env python3
"""Kiriko shin/foot diagnostic. NO RENDER. For lShin/rShin/lFoot/rFoot:
constraints, vertex-group weight stats, max (not mean) vertex displacement
when the bone rotates 0.35 rad on each axis."""
import json

import bpy

arm = bpy.data.objects.get("Kiriko")
mesh_ob = bpy.data.objects.get("Kiriko Mesh")
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="POSE")
pb = arm.pose.bones
for b in pb:
    for c in b.constraints:
        if c.type in ("IK", "COPY_TRANSFORMS", "COPY_LOCATION",
                      "COPY_ROTATION"):
            c.mute = True
mw = mesh_ob.matrix_world
out = {}
for name in ("lShin", "rShin", "lFoot", "rFoot", "lThighBend"):
    b = pb.get(name)
    grp = mesh_ob.vertex_groups.get(name)
    stats = {"bone_constraints": [(c.type, c.name, c.mute)
                                  for c in b.constraints] if b else "NO_BONE"}
    if grp is None:
        out[name] = {"error": "no vertex group", "constraints": stats}
        continue
    ws = [g.weight for v in mesh_ob.data.vertices for g in v.groups
          if g.group == grp.index]
    stats["n_verts"] = len(ws)
    stats["n_gt_0.1"] = sum(1 for w in ws if w > 0.1)
    stats["n_gt_0.01"] = sum(1 for w in ws if w > 0.01)
    stats["max_weight"] = round(max(ws), 3) if ws else 0
    idx = [v.index for v in mesh_ob.data.vertices for g in v.groups
           if g.group == grp.index and g.weight > 0.1]
    deps = bpy.context.evaluated_depsgraph_get()
    md = mesh_ob.evaluated_get(deps).data
    base = {i: (mw @ md.vertices[i].co) for i in idx}
    b.rotation_mode = "XYZ"
    res = {}
    for axis in range(3):
        b.rotation_euler = (0, 0, 0)
        b.rotation_euler[axis] = 0.35
        bpy.context.view_layer.update()
        md2 = mesh_ob.evaluated_get(
            bpy.context.evaluated_depsgraph_get()).data
        mx = 0.0
        for i in idx:
            p = mw @ md2.vertices[i].co
            d = (p - base[i]).length
            mx = max(mx, d)
        res["axis%d_max" % axis] = round(mx, 4)
    b.rotation_euler = (0, 0, 0)
    stats.update(res)
    out[name] = stats
print("KIRIKO_SHIN_DIAG " + json.dumps(out))
bpy.ops.object.mode_set(mode="OBJECT")
