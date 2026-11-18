#!/usr/bin/env python3
"""Blender 4.0.2 headless: import Kiriko.glb (origin/main bytes), extract
G8F face UV anchors + head/neck/teeth measurements for the Honeybebou
aesthetic assets. The mesh is used ONLY for G8F-standard UVs / scale /
topology — never as the likeness (her baked verts are a real person's
likeness, not neutral G8F default; see CHECKPOINT.md step-1 verdict).

Usage: xvfb-run -a env -u PYTHONPATH blender -b --python uv_anchors.py
Outputs: /tmp/honey-uv/UV-ANCHORS.json + uv-scatter.png
"""
import bpy, json, math, os, sys, mathutils

OUT = "/tmp/honey-uv"
os.makedirs(OUT, exist_ok=True)
GLB = "/tmp/kiriko-demesh.glb"  # de-meshopted copy of kiriko-main.glb (lossless decode)

# clean scene
bpy.ops.wm.read_factory_settings(use_empty=True)
try:
    bpy.ops.import_scene.gltf(filepath=GLB)
    print("IMPORT OK")
except Exception as e:
    print("IMPORT FAILED:", repr(e))
    sys.exit(2)

objs = {o.name: o for o in bpy.context.scene.objects}
print("OBJECTS:", sorted(objs.keys())[:50])
mesh_objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
print("MESH OBJECTS:", [(o.name, len(o.data.vertices), len(o.data.materials)) for o in mesh_objs])
arm = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE']
print("ARMATURES:", [(o.name, len(o.data.bones)) for o in arm])

g8f = None
for o in mesh_objs:
    if o.name == 'Kiriko Mesh' or (len(o.data.vertices) == 22913 and len(o.data.materials) == 21):
        g8f = o
        break
if g8f is None:
    # fallback: the mesh object whose materials include PHONE_Face
    for o in mesh_objs:
        if any((m and 'Face' in m.name) for m in o.data.materials):
            g8f = o
            break
if g8f is None:
    print("NO Genesis8Female mesh object")
    sys.exit(3)
print("G8F mesh:", g8f.name, "verts:", len(g8f.data.vertices),
      "mats:", [m.name if m else None for m in g8f.data.materials])

# bone world positions (armature at rest, object space == world if no transform)
bones = {}
if arm:
    a = arm[0]
    for b in a.data.bones:
        bones[b.name] = (a.matrix_world @ b.head_local).copy()
    print("BONES sample:", {k: [round(v, 3) for v in bones[k]] for k in
          ['head', 'neck', 'lEye', 'rEye', 'jaw'] if k in bones})

me = g8f.data
# per-vertex: position, material slot, UV (first UV layer)
uv_layer = me.uv_layers.active.data if me.uv_layers else None
print("UV layers:", [u.name for u in me.uv_layers])
# loop -> vertex UV map
loop_uv = {}
if uv_layer:
    for loop in me.loops:
        loop_uv.setdefault(loop.vertex_index, []).append(
            (uv_layer[loop.index].uv[0], uv_layer[loop.index].uv[1]))
# material per vertex: via polygons
vert_mat = {}
for poly in me.polygons:
    for vi in poly.vertices:
        vert_mat.setdefault(vi, set()).add(poly.material_index)
mat_names = [m.name if m else None for m in me.materials]

def vpos(v):
    return g8f.matrix_world @ v.co

def vuv(vi):
    uvs = loop_uv.get(vi, [])
    if not uvs:
        return None
    return (sum(u[0] for u in uvs) / len(uvs), sum(u[1] for u in uvs) / len(uvs))

# face zone = verts whose material is Face/Lips (by name)
face_mats = {i for i, n in enumerate(mat_names) if n and ('Face' in n or 'Lips' in n)}
face_verts = [vi for vi, ms in vert_mat.items() if ms & face_mats]
print("FACE-ZONE verts:", len(face_verts), "mats:", [mat_names[i] for i in sorted(face_mats)])
# teeth zone
teeth_mats = {i for i, n in enumerate(mat_names) if n and 'Teeth' in n}
teeth_verts = [vi for vi, ms in vert_mat.items() if ms & teeth_mats]
print("TEETH verts:", len(teeth_verts), "mats:", [mat_names[i] for i in sorted(teeth_mats)])
mouth_mats = {i for i, n in enumerate(mat_names) if n and 'Mouth' in n}
mouth_verts = [vi for vi, ms in vert_mat.items() if ms & mouth_mats]
print("MOUTH verts:", len(mouth_verts), "mats:", [mat_names[i] for i in sorted(mouth_mats)])

# face bounds (world)
fps = [vpos(me.vertices[vi]) for vi in face_verts]
mins = [min(p[i] for p in fps) for i in range(3)]
maxs = [max(p[i] for p in fps) for i in range(3)]
print("FACE bounds min:", [round(v, 3) for v in mins], "max:", [round(v, 3) for v in maxs])
# Blender coords after glTF import: Z up, front = -Y
# eye centers from bones
def nearest_face_vert(target, zmin=None, zmax=None, ymin=None, ymax=None):
    best, bd = None, 1e9
    for vi in face_verts:
        p = vpos(me.vertices[vi])
        if zmin is not None and not (zmin <= p.z <= zmax):
            continue
        if ymin is not None and not (ymin <= p.y <= ymax):
            continue
        d = (p - target).length
        if d < bd:
            bd, best = d, vi
    return best, bd

anchors = {}
if 'lEye' in bones and 'rEye' in bones:
    le, re_ = bones['lEye'], bones['rEye']
    # eye line z
    eye_z = (le.z + re_.z) / 2
    # nose tip: face vert with min Y (most forward, -Y is front) near center X,
    # z between eye_z-0.06 and eye_z-0.02 ... use geometric search instead:
    # among face verts with |x|<0.01 and z in [eye_z-0.09, eye_z-0.02], min Y
    cands = []
    for vi in face_verts:
        p = vpos(me.vertices[vi])
        if abs(p.x) < 0.012 and (eye_z - 0.10) < p.z < (eye_z - 0.015):
            cands.append((p.y, vi))
    cands.sort()
    if cands:
        nose_vi = cands[0][1]
        anchors['nose_tip'] = {'vert': nose_vi,
                               'pos': [round(v, 4) for v in vpos(me.vertices[nose_vi])],
                               'uv': vuv(nose_vi)}
    # eye centers: nearest face vert to each eye bone (projected forward a touch)
    for side, eb in (('L', le), ('R', re_)):
        tgt = eb.copy()
        tgt.y -= 0.01  # forward onto face surface
        vi, d = nearest_face_vert(tgt, zmin=eye_z - 0.02, zmax=eye_z + 0.02)
        anchors['eye_center_%s' % side] = {'vert': vi, 'dist': round(d, 4),
                                           'uv': vuv(vi) if vi is not None else None}
        # upper lid: face vert above eye center by ~0.008 z, same x
        vi2, d2 = nearest_face_vert(mathutils.Vector((eb.x, eb.y - 0.012, eb.z + 0.009)),
                                    zmin=eye_z, zmax=eye_z + 0.025)
        anchors['upper_lid_%s' % side] = {'vert': vi2, 'uv': vuv(vi2) if vi2 is not None else None}
        # lower lid: below eye center
        vi3, d3 = nearest_face_vert(mathutils.Vector((eb.x, eb.y - 0.012, eb.z - 0.011)),
                                    zmin=eye_z - 0.025, zmax=eye_z)
        anchors['lower_lid_%s' % side] = {'vert': vi3, 'uv': vuv(vi3) if vi3 is not None else None}
        # outer eye corner: x beyond eye bone by ~0.02
        sgn = 1 if side == 'L' else -1
        vi4, d4 = nearest_face_vert(mathutils.Vector((eb.x + sgn * 0.022, eb.y - 0.008, eb.z)),
                                    zmin=eye_z - 0.012, zmax=eye_z + 0.012)
        anchors['outer_eye_corner_%s' % side] = {'vert': vi4, 'uv': vuv(vi4) if vi4 is not None else None}
        # brow line: above eye by ~0.035 z (painted line sits above the brow)
        vi5, d5 = nearest_face_vert(mathutils.Vector((eb.x, eb.y - 0.006, eb.z + 0.038)),
                                    zmin=eye_z + 0.025, zmax=eye_z + 0.055)
        anchors['brow_line_%s' % side] = {'vert': vi5, 'uv': vuv(vi5) if vi5 is not None else None}
        # cheek dot: below-outer eye, z eye-0.045, x beyond eye by 0.03
        vi6, d6 = nearest_face_vert(mathutils.Vector((eb.x + sgn * 0.032, eb.y - 0.004, eb.z - 0.048)),
                                    zmin=eye_z - 0.06, zmax=eye_z - 0.035)
        anchors['cheek_dot_%s' % side] = {'vert': vi6, 'uv': vuv(vi6) if vi6 is not None else None}
    # mouth: jaw bone head approx mouth center
    if 'jaw' in bones:
        jw = bones['jaw']
        vi, d = nearest_face_vert(mathutils.Vector((0.0, jw.y - 0.01, jw.z)),
                                  zmin=jw.z - 0.02, zmax=jw.z + 0.02)
        anchors['mouth_center'] = {'vert': vi, 'uv': vuv(vi) if vi is not None else None}
        # upper lip: above mouth center
        vi, d = nearest_face_vert(mathutils.Vector((0.0, jw.y - 0.012, jw.z + 0.012)),
                                  zmin=jw.z, zmax=jw.z + 0.025)
        anchors['upper_lip_center'] = {'vert': vi, 'uv': vuv(vi) if vi is not None else None}
        # lower lip
        vi, d = nearest_face_vert(mathutils.Vector((0.0, jw.y - 0.012, jw.z - 0.012)),
                                  zmin=jw.z - 0.025, zmax=jw.z)
        anchors['lower_lip_center'] = {'vert': vi, 'uv': vuv(vi) if vi is not None else None}
        # mouth corners
        for side, sgn in (('L', 1), ('R', -1)):
            vi, d = nearest_face_vert(mathutils.Vector((sgn * 0.028, jw.y - 0.010, jw.z)),
                                      zmin=jw.z - 0.012, zmax=jw.z + 0.012)
            anchors['mouth_corner_%s' % side] = {'vert': vi, 'uv': vuv(vi) if vi is not None else None}
    # chin: lowest face vert near center
    cands = [(vpos(me.vertices[vi]).z, vi) for vi in face_verts
             if abs(vpos(me.vertices[vi]).x) < 0.01]
    cands.sort()
    if cands:
        cvi = cands[0][1]
        anchors['chin'] = {'vert': cvi, 'uv': vuv(cvi)}
    # forehead center: highest face vert near center x
    cands.sort(reverse=True)
    if cands:
        fvi = cands[0][1]
        anchors['forehead_top'] = {'vert': fvi, 'uv': vuv(fvi)}

# head / neck measurements (world, metres)
head_bone = bones.get('head')
neck_bone = bones.get('neck')
meas = {}
if head_bone:
    # head verts: face verts + all verts near head bone z range
    head_z = head_bone.z
    # approximate head radius: max horizontal distance from head-bone axis among face verts
    rs = []
    for vi in face_verts:
        p = vpos(me.vertices[vi])
        rs.append(((p.x - head_bone.x) ** 2 + (p.y - head_bone.y) ** 2) ** 0.5)
    meas['head_bone_pos'] = [round(v, 4) for v in head_bone]
    meas['face_max_radius_from_head_axis_m'] = round(max(rs), 4)
    meas['face_z_min_m'] = round(mins[2], 4)
    meas['face_z_max_m'] = round(maxs[2], 4)
if neck_bone:
    # neck radius: verts within z band neck_z +- 0.01, radius from neck axis
    nz = neck_bone.z
    rs = []
    for o in mesh_objs:
        if o is not g8f:
            continue
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            if abs(p.z - nz) < 0.012:
                rs.append(((p.x - neck_bone.x) ** 2 + (p.y - neck_bone.y) ** 2) ** 0.5)
    if rs:
        rs.sort()
        meas['neck_bone_pos'] = [round(v, 4) for v in neck_bone]
        meas['neck_radius_median_m'] = round(rs[len(rs) // 2], 4)
        meas['neck_radius_p90_m'] = round(rs[int(len(rs) * 0.9)], 4)
# teeth: front teeth positions
if teeth_verts:
    tps = [vpos(me.vertices[vi]) for vi in teeth_verts]
    tmins = [min(p[i] for p in tps) for i in range(3)]
    tmaxs = [max(p[i] for p in tps) for i in range(3)]
    meas['teeth_bounds_min_m'] = [round(v, 4) for v in tmins]
    meas['teeth_bounds_max_m'] = [round(v, 4) for v in tmaxs]
    # upper front teeth: highest z, most forward (-Y), center x
    up = sorted([p for p in tps if p.z > (tmins[2] + tmaxs[2]) / 2], key=lambda p: p.y)
    meas['teeth_upper_front_sample_m'] = [[round(v, 4) for v in p] for p in up[:6]]
    meas['teeth_count'] = len(teeth_verts)

# UV -> 1024px coords (glTF: V up; PIL image row 0 = top = V 1)
for k, a in anchors.items():
    if a.get('uv'):
        u, v = a['uv']
        a['uv'] = [round(u, 5), round(v, 5)]
        a['px1024'] = [round(u * 1024), round((1 - v) * 1024)]

out = {"source_glb": "Kiriko.glb origin/main sha256 69cbf08ed48e0aae081f981817acca0c47f37a54d3b18e3459b5c246f5dcc52b",
       "note": "UVs/topology/scale only (G8F standard). NOT a likeness base.",
       "face_bounds_m": {"min": [round(v, 4) for v in mins], "max": [round(v, 4) for v in maxs]},
       "bones_m": {k: [round(v, 4) for v in bones[k]] for k in
                   ['head', 'neck', 'lEye', 'rEye', 'jaw'] if k in bones},
       "anchors": anchors,
       "measurements_m": meas}
json.dump(out, open(os.path.join(OUT, "UV-ANCHORS.json"), "w"), indent=1)
print("ANCHORS:")
print(json.dumps(out, indent=1)[:4000])
print("WROTE", os.path.join(OUT, "UV-ANCHORS.json"))
