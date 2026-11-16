"""Map the f63 groove-floor target to REST coords and check the base mesh
density there (is a clean ~11mm hole cut feasible?).

Target (from the column ray-march, f63, deepest hit = cleft floor):
  pixel 550 -> (0.0099, 0.2032, 0.8851)   [0.82 of the 500..560 groove]
  pixel 545 -> (0.0100, 0.1783, 0.8907)   [backup, a touch higher]
The shift is expressed in the pelvis-bone local frame (pose-consistent),
then mapped to rest coords via the bone rest matrix. The hole is cut on
the BASE mesh, so we check the base faces near the rest target.
"""
import bpy, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bmesh

OUT = "/home/hatch/workspace/kimiko-v151-fix/target_rest.json"
TARGETS = {"px550": Vector((0.0099, 0.2032, 0.8851)),
           "px545": Vector((0.0100, 0.1783, 0.8907))}
rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]
scene = bpy.context.scene
me = body.data
mw = body.matrix_world

def anus_centroid_world(frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eo = body.evaluated_get(dg)
    idx = eo.data.materials.find("AP_Anus-1")
    pts = [eo.matrix_world @ p.center for p in eo.data.polygons
           if p.material_index == idx]
    return Vector((sum(v.x for v in pts) / len(pts),
                   sum(v.y for v in pts) / len(pts),
                   sum(v.z for v in pts) / len(pts)))

# f63: bone-local shift for each target
scene.frame_set(63)
bpy.context.view_layer.update()
C63 = anus_centroid_world(63)
pb = rig.pose.bones["pelvis"]
bone63 = rig.matrix_world @ pb.matrix
rep = {"anus_f63_world": [round(v, 4) for v in C63]}
# rest pose: bone rest matrix + the anus rest position
saved = rig.animation_data.action if rig.animation_data and rig.animation_data.action else None
if saved:
    rig.animation_data.action = None
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='POSE')
bpy.ops.pose.select_all(action='SELECT')
bpy.ops.pose.transforms_clear()
bpy.ops.object.mode_set(mode='OBJECT')
scene.frame_set(1)
bpy.context.view_layer.update()
bone_rest = rig.matrix_world @ rig.pose.bones["pelvis"].matrix
# anus rest position (base mesh centroid of AP_Anus-1, world)
anus_idx = me.materials.find("AP_Anus-1")
af = [p for p in me.polygons if p.material_index == anus_idx]
C_rest = Vector((sum(p.center.x for p in af) / len(af),
                 sum(p.center.y for p in af) / len(af),
                 sum(p.center.z for p in af) / len(af)))
C_rest_w = mw @ C_rest
rep["anus_rest_world"] = [round(v, 4) for v in C_rest_w]

bm = bmesh.new()
bm.from_mesh(me)
bvh = BVHTree.FromBMesh(bm)
for name, tgt in TARGETS.items():
    D_bone = bone63.inverted().to_3x3() @ (tgt - C63)
    # rest-pose target = bone_rest @ (bone-local offset of the new anus)
    # bone-local offset of the new anus = bone63^-1 @ tgt (as a point)
    new_rest_w = bone_rest @ (bone63.inverted() @ tgt)
    new_rest_local = mw.inverted() @ new_rest_w
    loc, normal, index, dist = bvh.find_nearest(new_rest_local)
    f = me.polygons[index]
    vs = [me.vertices[i].co for i in f.vertices]
    mx = max((vs[i] - vs[j]).length for i in range(len(vs)) for j in range(i + 1, len(vs)))
    # faces within 5mm / 8mm of the rest target by CENTRE, and by VERTEX
    near_c5 = [p for p in me.polygons if (p.center - new_rest_local).length < 0.005]
    near_c8 = [p for p in me.polygons if (p.center - new_rest_local).length < 0.008]
    near_v8 = set()
    for v in me.vertices:
        if (v.co - new_rest_local).length < 0.008:
            for p in me.polygons:
                if v.index in p.vertices:
                    near_v8.add(p.index)
    rep[name] = {
        "target_f63_world": [round(v, 4) for v in tgt],
        "shift_bone_local_mm": round(D_bone.length * 1000, 1),
        "shift_bone_local_m": [round(v, 5) for v in D_bone],
        "new_rest_world": [round(v, 4) for v in new_rest_w],
        "new_rest_local": [round(v, 4) for v in new_rest_local],
        "closest_skin_dist_mm": round(dist * 1000, 2),
        "closest_face": index,
        "closest_face_material": me.materials[f.material_index].name,
        "closest_face_max_diag_mm": round(mx * 1000, 1),
        "faces_centre_within_5mm": len(near_c5),
        "faces_centre_within_8mm": len(near_c8),
        "faces_vertex_within_8mm": len(near_v8)}
    print(name, "shift bone mm:", rep[name]["shift_bone_local_mm"],
          "rest target:", [round(v, 4) for v in new_rest_local],
          "closest skin mm:", rep[name]["closest_skin_dist_mm"],
          "face diag mm:", rep[name]["closest_face_max_diag_mm"],
          "faces c5/c8/v8:", len(near_c5), len(near_c8), len(near_v8))

if saved:
    rig.animation_data.action = saved
scene.frame_set(1)
with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print(json.dumps(rep, indent=1))
