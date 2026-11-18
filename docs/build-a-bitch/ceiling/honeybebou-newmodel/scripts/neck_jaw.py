#!/usr/bin/env python3
"""Blender 4.0.2 headless: neck/jaw/tongue bone positions + neck radius from
Kiriko.glb (de-meshopted). G8F bone names: neckLower/neckUpper, lowerJaw,
LipUpperMiddle, LipLowerMiddle, lLipCorner/rLipCorner, tongue01-04.
"""
import bpy, json, os
OUT = "/tmp/honey-uv"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/tmp/kiriko-demesh.glb")
arm = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE'][0]
g8f = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name == 'Kiriko Mesh'][0]
bones = {}
for b in arm.data.bones:
    bones[b.name] = (arm.matrix_world @ b.head_local)
want = ['neckLower', 'neckUpper', 'lowerJaw', 'LipUpperMiddle', 'LipLowerMiddle',
        'lLipCorner', 'rLipCorner', 'lEyelidUpper', 'rEyelidUpper',
        'lEyelidLower', 'rEyelidLower', 'tongue01', 'tongue02', 'tongue03',
        'tongue04', 'head', 'lEye', 'rEye', 'Chin', 'BelowJaw']
out = {"bones_m": {k: [round(v, 4) for v in bones[k]] for k in want if k in bones}}
print("BONES:", json.dumps(out, indent=1))
# neck radius at neckLower z and neckUpper z
for nb in ('neckLower', 'neckUpper'):
    if nb not in bones:
        continue
    nz = bones[nb].z
    rs = []
    for v in g8f.data.vertices:
        p = g8f.matrix_world @ v.co
        if abs(p.z - nz) < 0.012:
            rs.append(((p.x - bones[nb].x) ** 2 + (p.y - bones[nb].y) ** 2) ** 0.5)
    rs.sort()
    out["neck_radius_%s_m" % nb] = {"median": round(rs[len(rs)//2], 4),
                                    "p90": round(rs[int(len(rs)*0.9)], 4),
                                    "n": len(rs), "z": round(nz, 4)}
# head radius at several heights (for hair shell): max horizontal distance
# from head axis among ALL g8f verts in z bands
for zlo, zhi, tag in ((1.70, 1.80, "crown"), (1.63, 1.70, "eye_line"),
                      (1.58, 1.63, "jaw"), (1.55, 1.58, "neck_top")):
    rs = []
    for v in g8f.data.vertices:
        p = g8f.matrix_world @ v.co
        if zlo <= p.z < zhi:
            rs.append(((p.x) ** 2 + (p.y - 0.0175) ** 2) ** 0.5)
    if rs:
        rs.sort()
        out["head_radius_%s_m" % tag] = {"p95": round(rs[int(len(rs)*0.95)], 4),
                                         "max": round(rs[-1], 4), "n": len(rs)}
# mouth width from lip corner bones
if 'lLipCorner' in bones and 'rLipCorner' in bones:
    out["mouth_width_m"] = round((bones['lLipCorner'] - bones['rLipCorner']).length, 4)
    out["mouth_center_m"] = [round(v, 4) for v in (bones['lLipCorner'] + bones['rLipCorner']) / 2]
json.dump(out, open(os.path.join(OUT, "NECK-JAW.json"), "w"), indent=1)
print("WROTE NECK-JAW.json")
