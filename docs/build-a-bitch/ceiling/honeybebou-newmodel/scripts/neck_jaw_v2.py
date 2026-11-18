#!/usr/bin/env python3
"""CORRECTED neck/jaw measurement (v2). NECK-JAW.json v1 is WRONG by ~6-7 cm
in z: it read EDIT bones (arm.data.bones head_local = GLB rest pose), but
the imported armature's POSE bones sit ~5-7 cm lower (pose head z 1.5789
vs edit 1.6333; clearing the KirikoIdle action does NOT change it — the
import itself poses the bones). The RENDER uses the pose/evaluated mesh,
so all placements must come from POSE bones + the EVALUATED mesh.
Ground truth check: markers in the render put eyes at z~1.61, lips at
z~1.55 (NECK-JAW v1 claimed 1.683 / 1.6195).
"""
import bpy, json, os
OUT = os.path.expanduser("~/workspace/_honeybebou-newmodel-20261117/model")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/tmp/kiriko-demesh.glb")
arm = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE'][0]
km = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name == 'Kiriko Mesh'][0]
bpy.context.view_layer.update()

want = ['neckLower', 'neckUpper', 'lowerJaw', 'LipUpperMiddle', 'LipLowerMiddle',
        'lLipCorner', 'rLipCorner', 'lEyelidUpper', 'rEyelidUpper',
        'lEyelidLower', 'rEyelidLower', 'tongue01', 'tongue02', 'tongue03',
        'tongue04', 'head', 'lEye', 'rEye', 'Chin', 'BelowJaw']
bones = {}
for name in want:
    pb = arm.pose.bones.get(name)
    if pb is not None:
        bones[name] = [round(v, 4) for v in (arm.matrix_world @ pb.head)]
out = {"bones_m_pose": bones, "note": "POSE bones + evaluated mesh; v1 used edit bones (rest) and is ~6-7cm too high in z"}
print("POSE BONES:", json.dumps(bones, indent=1))

# evaluated mesh verts (what the render actually shows)
dg = bpy.context.evaluated_depsgraph_get()
ev = km.evaluated_get(dg)
me = ev.to_mesh()
mw = ev.matrix_world
verts = [mw @ v.co for v in me.vertices]
print("EVAL MESH: n=%d z range %.4f..%.4f  y range %.4f..%.4f"
      % (len(verts), min(v.z for v in verts), max(v.z for v in verts),
         min(v.y for v in verts), max(v.y for v in verts)))

# neck radius at the TRUE (pose) neckLower / neckUpper z
for nb in ('neckLower', 'neckUpper'):
    if nb not in bones:
        continue
    nz = bones[nb][2]
    rs = []
    for p in verts:
        if abs(p.z - nz) < 0.012:
            rs.append(((p.x - bones[nb][0]) ** 2 + (p.y - bones[nb][1]) ** 2) ** 0.5)
    rs.sort()
    out["neck_radius_%s_m" % nb] = {"median": round(rs[len(rs)//2], 4),
                                    "p90": round(rs[int(len(rs)*0.9)], 4),
                                    "n": len(rs), "z": round(nz, 4)}
    print("NECK", nb, out["neck_radius_%s_m" % nb])

# head radius bands from the evaluated mesh (axis x=0, y=head bone y)
hy = bones['head'][1] if 'head' in bones else 0.0175
for zlo, zhi, tag in ((1.66, 1.74, "crown"), (1.57, 1.66, "eye_line"),
                      (1.52, 1.57, "jaw"), (1.48, 1.52, "neck_top")):
    rs = []
    for p in verts:
        if zlo <= p.z < zhi:
            rs.append(((p.x) ** 2 + (p.y - hy) ** 2) ** 0.5)
    if rs:
        rs.sort()
        out["head_radius_%s_m" % tag] = {"p95": round(rs[int(len(rs)*0.95)], 4),
                                         "max": round(rs[-1], 4), "n": len(rs)}
        print("HEAD", tag, out["head_radius_%s_m" % tag])

# mouth width / center from lip-corner POSE bones
if 'lLipCorner' in bones and 'rLipCorner' in bones:
    import mathutils
    l = mathutils.Vector(bones['lLipCorner']); r = mathutils.Vector(bones['rLipCorner'])
    out["mouth_width_m"] = round((l - r).length, 4)
    out["mouth_center_m"] = [round(v, 4) for v in (l + r) / 2]
    print("MOUTH width", out["mouth_width_m"], "center", out["mouth_center_m"])
# face extents (evaluated mesh, head region z>1.45)
face = [p for p in verts if p.z > 1.45]
out["face_z_range_m"] = [round(min(p.z for p in face), 4), round(max(p.z for p in face), 4)]
out["face_front_y_m"] = round(min(p.y for p in face), 4)
print("FACE z", out["face_z_range_m"], "front y", out["face_front_y_m"])
ev.to_mesh_clear()
json.dump(out, open(os.path.join(OUT, "NECK-JAW-v2.json"), "w"), indent=1)
print("WROTE NECK-JAW-v2.json")
