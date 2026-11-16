"""Fix pass 10 for v151-kiriko-v3an.blend.

Decisive test for the skin opening. The sim shape key (AMP 10 mm,
R 50 mm, value 1.0 at peak) still leaves the skin hole at 2.4 mm.
Two suspects: (A) the cloth resists the shape key, (B) the body's
Surface Deform binding does not map the hole's edge to the sim's
anus region.
1. TEST A: cloth OFF on the sim, shape key forced to 1.0 -> measure
   the skin opening. If it opens (>= 15 mm), the cloth is the
   resistor -> soften the pelvis_rear cloth (tension/compression/
   shear 2.0) so the expansion survives, re-bake, verify.
   If it does NOT open, the binding is at fault -> re-bind the
   body's SurfaceDeform_pelvis_rear with the sim's key at 1.0,
   restore the driven value, re-bake, verify.
Writes fix10_v3an.json. Saves.
"""
import bpy, json, os
from collections import Counter
from mathutils import Vector

SRC = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v3an.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix10_v3an.json")
rep = {"source": SRC}
scene = bpy.context.scene
rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]
PELVIS_SIM = "Kiriko Mesh.pelvis_rear_sim"
sim = bpy.data.objects[PELVIS_SIM]
cmod = next(m for m in sim.modifiers if m.type == 'CLOTH')
axis = Vector((-0.0001, -0.2138, 0.9769)).normalized()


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
    return {"x_extent_m": round(max(xs) - min(xs), 4),
            "boundary_verts": len(near)}


# --- TEST A: cloth OFF, shape key forced to 1.0, frame 63 ------------
sk = sim.data.shape_keys.key_blocks["ANUS_TISSUE_OPEN"]
# remove the driver temporarily so we can force the value
ad = sim.data.shape_keys.animation_data
saved_driver = None
if ad:
    for fc in list(ad.drivers):
        if fc.data_path == 'key_blocks["ANUS_TISSUE_OPEN"].value':
            saved_driver = (fc.driver.expression,
                            [(v.name, v.targets[0].id.name if v.targets and v.targets[0].id else None,
                              v.targets[0].data_path if v.targets else None)
                             for v in fc.driver.variables])
            ad.drivers.remove(fc)
cmod.show_viewport = False
cmod.show_render = False
sk.value = 1.0
scene.frame_set(63)
bpy.context.view_layer.update()
rep["testA_cloth_off_key_1.0"] = skin_opening(63)
# control: cloth OFF, key 0.0
sk.value = 0.0
bpy.context.view_layer.update()
rep["testA_cloth_off_key_0.0"] = skin_opening(63)
# restore
cmod.show_viewport = True
cmod.show_render = True
if saved_driver is not None:
    drv = sk.driver_add("value").driver
    drv.type = 'SCRIPTED'
    var = drv.variables.new()
    var.name = "var"
    var.type = 'SINGLE_PROP'
    var.targets[0].id = rig
    var.targets[0].data_path = '["anus_relax"]'
    drv.expression = "var"
rep["testA_driver_restored"] = saved_driver is not None

# --- decide + apply ----------------------------------------------------
opened = rep["testA_cloth_off_key_1.0"]
opened_x = opened["x_extent_m"] if opened else 0.0
if opened_x >= 0.015:
    rep["diagnosis"] = "cloth resists the shape key; softening pelvis_rear cloth"
    s = cmod.settings
    s.tension_stiffness = 2.0
    s.compression_stiffness = 2.0
    s.shear_stiffness = 2.0
    rep["cloth_softened"] = {"tension": 2.0, "compression": 2.0, "shear": 2.0}
else:
    rep["diagnosis"] = ("binding does not map the hole edge to the sim anus "
                        "region; re-binding with the key at 1.0")
    # force the key to 1.0, re-bind the body's pelvis_rear Surface Deform,
    # then restore the driver (value back under driver control)
    sk.value = 1.0
    scene.frame_set(1)
    bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active = body
    body.select_set(True)
    sd = next(m for m in body.modifiers
              if m.type == 'SURFACE_DEFORM' and 'pelvis_rear' in m.name)
    try:
        bpy.ops.object.surfacedeform_unbind(modifier=sd.name)
    except Exception as e:
        rep["rebind_unbind_error"] = str(e)
    bpy.ops.object.surfacedeform_bind(modifier=sd.name)
    rep["rebound_pelvis_rear"] = bool(sd.is_bound)
    body.select_set(False)

# --- re-bake + verify ---------------------------------------------------
scene.frame_start = 1
scene.frame_end = 160
scene.frame_set(1)
bpy.context.view_layer.update()
bpy.ops.ptcache.bake_all(bake=True)
print("CLOTH_BAKE_ALL_DONE")
rep["bake_done"] = True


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


ver = {}
for f in (1, 63, 160):
    rc, rd = rim_centre(f)
    ac = anus_centroid_eval(f)
    ver["frame_%d" % f] = {
        "tube_rim_diameter_m": rd,
        "rim_to_anus_mm": round((rc - ac).length * 1000, 2) if ac else None,
        "skin_opening": skin_opening(f)}
rep["verify"] = ver

scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=SRC)
with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print("FIX10 DONE ->", SRC)
print("testA:", rep["testA_cloth_off_key_1.0"], "vs key0:", rep["testA_cloth_off_key_0.0"])
print("diagnosis:", rep["diagnosis"])
print("verify:", json.dumps(ver, indent=1)[:1200])
