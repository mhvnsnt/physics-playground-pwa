"""Fix pass 16 for v151-kiriko-v3an.blend.

Fix-15's lattice was misplaced: lattice control points live in
[-(n-1)/2, +(n-1)/2] (for 4x4x4: -1.5..+1.5), NOT [0,1]. My
location/scale assumed [0,1], so the lattice was a 270 mm cube
centred 45 mm off the anus and only 3 of 64 points moved. Fix:
location = C (the anus centroid), scale = 0.03 (so +/-1.5 units =
+/-45 mm), giving a 90 mm cube centred on C with 16 points moving.
Remove the old lattice + modifier, rebuild correctly, re-drive,
re-parent (+ sag keyframes copied from the tube), verify.
Writes fix16_v3an.json. Saves.
"""
import bpy, json, os
from collections import Counter
from mathutils import Vector

SRC = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v3an.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix16_v3an.json")
rep = {"source": SRC}
scene = bpy.context.scene
rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]
C = Vector((0.0, 0.0327, 0.9410))
axis = Vector((-0.0001, -0.2138, 0.9769)).normalized()

# --- remove the old lattice + modifier --------------------------------
for m in list(body.modifiers):
    if m.type == 'LATTICE':
        body.modifiers.remove(m)
old = bpy.data.objects.get("ANUS_Lattice")
if old is not None:
    bpy.data.objects.remove(old, do_unlink=True)
    rep["old_lattice_removed"] = True
old_data = bpy.data.lattices.get("ANUS_Lattice")
if old_data is not None and old_data.users == 0:
    bpy.data.lattices.remove(old_data)

# --- rebuild: location = C, scale = 0.03 (points -1.5..+1.5) ----------
HALF = 0.045
UNIT = HALF / 1.5  # 0.03 m per lattice unit
lat_data = bpy.data.lattices.new("ANUS_Lattice")
lat_data.points_u = 4
lat_data.points_v = 4
lat_data.points_w = 4
lat = bpy.data.objects.new("ANUS_Lattice", lat_data)
bpy.context.collection.objects.link(lat)
lat.location = C
lat.scale = (UNIT, UNIT, UNIT)
lat.hide_render = True
bpy.context.view_layer.update()
# sanity: the lattice corners should be C +/- HALF
corner = lat.matrix_world @ Vector((-1.5, -1.5, -1.5))
rep["lattice_corner_world"] = [round(v, 4) for v in corner]
rep["lattice_centre_world"] = [round(v, 4) for v in lat.matrix_world.translation]
AMP_L = 0.014
R_L = HALF
lat.shape_key_add(name="Basis", from_mix=False)
sk = lat.shape_key_add(name="ANUS_OPEN", from_mix=False)
moved = 0
for i, pt in enumerate(lat_data.points):
    w = lat.matrix_world @ Vector(pt.co)
    rel = w - C
    axial = rel.dot(axis)
    radial_vec = rel - axis * axial
    d = radial_vec.length
    if d < R_L and d > 1e-6:
        disp_world = radial_vec.normalized() * (AMP_L * (1.0 - d / R_L))
        disp_local = lat.matrix_world.inverted().to_3x3() @ disp_world
        sk.data[i].co = Vector(pt.co) + disp_local
        moved += 1
    else:
        sk.data[i].co = Vector(pt.co)
rep["lattice"] = {"points": len(lat_data.points), "moved": moved,
                  "half_size_m": HALF, "amp_m": AMP_L, "unit_m": UNIT}
drv = sk.driver_add("value").driver
drv.type = 'SCRIPTED'
var = drv.variables.new()
var.name = "var"
var.type = 'SINGLE_PROP'
var.targets[0].id = rig
var.targets[0].data_path = '["anus_relax"]'
drv.expression = "var"

# --- Lattice modifier on the body (end of the stack) -------------------
mod = body.modifiers.new("ANUS_Lattice", 'LATTICE')
mod.object = lat
mod.strength = 1.0
rep["lattice_modifier_index"] = body.modifiers.find("ANUS_Lattice")

# --- parent to the pelvis bone at rest + sag keyframes -----------------
saved_action = rig.animation_data.action if rig.animation_data else None
rig.data.pose_position = 'REST'
scene.frame_set(1)
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
lat.select_set(True)
bpy.context.view_layer.objects.active = lat
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
rig.data.bones.active = rig.data.bones["pelvis"]
bpy.ops.object.parent_set(type='BONE')
bpy.context.view_layer.update()
rep["lattice_parented"] = lat.parent_bone
rig.data.pose_position = 'POSE'
rig.animation_data.action = saved_action
tube = bpy.data.objects["ANUS_CanalTube"]
lat_base = lat.location.copy()
if tube.animation_data and tube.animation_data.action:
    taction = tube.animation_data.action
    for layer in taction.layers:
        for strip in layer.strips:
            cb = getattr(strip, "channelbag", None)
            if cb is None:
                continue
            for slot in list(taction.slots):
                try:
                    bag = cb(slot)
                except Exception:
                    continue
                if bag is None:
                    continue
                for fc in bag.fcurves:
                    if fc.data_path.startswith("location"):
                        idx = fc.array_index
                        for kp in fc.keyframe_points:
                            lat.location[idx] = lat_base[idx] + kp.co.y
                            lat.keyframe_insert(data_path="location",
                                                frame=kp.co.x, index=idx)
    rep["lattice_sag_keyframes_copied"] = True
    lat.location = lat_base
scene.frame_set(1)
bpy.context.view_layer.update()

# --- verify ---------------------------------------------------------------
def anus_centroid_eval(frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eo = body.evaluated_get(dg)
    idx = eo.data.materials.find("AP_Anus-1")
    pts = [eo.matrix_world @ p.center for p in eo.data.polygons
           if p.material_index == idx]
    if not pts:
        return None
    return Vector((sum(v.x for v in pts) / len(pts),
                   sum(v.y for v in pts) / len(pts),
                   sum(v.z for v in pts) / len(pts)))


def rim_centre(frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eo = bpy.data.objects["ANUS_CanalTube"].evaluated_get(dg)
    vs = [eo.matrix_world @ v.co for v in eo.data.vertices[:16]]
    c = Vector((sum(v.x for v in vs) / len(vs),
                sum(v.y for v in vs) / len(vs),
                sum(v.z for v in vs) / len(vs)))
    xs = [v.x for v in vs]
    return c, round(max(xs) - min(xs), 4)


def skin_opening(frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eo = body.evaluated_get(dg)
    ac = anus_centroid_eval(frame)
    if ac is None:
        return None
    ec = Counter()
    for p in eo.data.polygons:
        vs = list(p.vertices)
        for a, b in zip(vs, vs[1:] + vs[:1]):
            ec[(min(a, b), max(a, b))] += 1
    edge_verts = set()
    for (a, b), c in ec.items():
        if c == 1:
            edge_verts.add(a)
            edge_verts.add(b)
    near = [eo.matrix_world @ eo.data.vertices[i].co for i in edge_verts
            if (eo.matrix_world @ eo.data.vertices[i].co - ac).length < 0.03]
    if not near:
        return None
    xs = [v.x for v in near]
    ys = [v.y for v in near]
    return {"x_extent_m": round(max(xs) - min(xs), 4),
            "y_extent_m": round(max(ys) - min(ys), 4),
            "boundary_verts": len(near)}


ver = {}
for f in (1, 63, 160):
    rc, rd = rim_centre(f)
    ac = anus_centroid_eval(f)
    ver["frame_%d" % f] = {
        "tube_rim_diameter_m": rd,
        "rim_to_anus_mm": round((rc - ac).length * 1000, 2) if ac else None,
        "skin_opening": skin_opening(f),
        "lattice_open": round(
            lat.data.shape_keys.key_blocks["ANUS_OPEN"].value, 4)}
rep["verify"] = ver

scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=SRC)
with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print("FIX16 DONE ->", SRC)
print("lattice:", rep["lattice"])
print("corner:", rep["lattice_corner_world"], "centre:", rep["lattice_centre_world"])
print("verify:", json.dumps(ver, indent=1)[:1200])
