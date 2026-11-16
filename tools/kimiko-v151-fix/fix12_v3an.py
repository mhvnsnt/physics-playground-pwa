"""Fix pass 12 — DIAGNOSTIC ONLY (does not save) for v151-kiriko-v3an.blend.

The skin hole still does not open (2.9 mm at peak) even with the
tissue key at 1.0, weights 1.0, and a fresh bind. Isolate WHERE the
expansion is lost:
- Force the sim's ANUS_TISSUE_OPEN key to 0.0 vs 1.0 (driver removed
  temporarily, cloth ON, no re-bake — the key is live at mesh level)
  and measure BOTH the sim's anus-region radial extent AND the skin
  opening at f63. Also print the tissue key's driver state.
- If the sim expands but the skin does not -> the binding/weight is
  still the fault. If the sim does not expand -> the cloth/cache is
  eating the key (the baked cloth cache may be overriding the live
  shape key).
Writes fix12_v3an.json (diagnostic only).
"""
import bpy, json, os
from collections import Counter
from mathutils import Vector

SRC = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v3an.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix12_v3an.json")
rep = {"source": SRC, "diagnostic_only": True}
scene = bpy.context.scene
rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]
sim = bpy.data.objects["Kiriko Mesh.pelvis_rear_sim"]
axis = Vector((-0.0001, -0.2138, 0.9769)).normalized()

# --- driver state -------------------------------------------------------
sk = sim.data.shape_keys.key_blocks["ANUS_TISSUE_OPEN"]
ad = sim.data.shape_keys.animation_data
drv_info = {"value_at_load": sk.value, "has_driver": False}
if ad:
    for fc in ad.drivers:
        if fc.data_path == 'key_blocks["ANUS_TISSUE_OPEN"].value':
            drv_info["has_driver"] = True
            drv_info["expression"] = fc.driver.expression if fc.driver else None
            drv_info["variables"] = [
                (v.name, v.targets[0].id.name if v.targets and v.targets[0].id else None,
                 v.targets[0].data_path if v.targets else None)
                for v in fc.driver.variables] if fc.driver else []
rep["tissue_key_driver"] = drv_info
# values at f1/f63/f160 under the driver
vals = {}
for f in (1, 63, 160):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    vals[str(f)] = round(sk.value, 4)
rep["tissue_key_values_driven"] = vals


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


def sim_anus_extent(frame, rad=0.012):
    ac = anus_centroid_eval(frame)
    if ac is None:
        return None
    dg = bpy.context.evaluated_depsgraph_get()
    eo = sim.evaluated_get(dg)
    pts = []
    for v in eo.data.vertices:
        w = eo.matrix_world @ v.co
        rel = w - ac
        radial = rel - axis * rel.dot(axis)
        if radial.length < rad:
            pts.append(w)
    if not pts:
        return None
    xs = [p.x for p in pts]
    return {"n": len(pts), "x_extent_m": round(max(xs) - min(xs), 4)}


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
    return {"x_extent_m": round(max(xs) - min(xs), 4)}


# --- force the key 0 vs 1 (driver off), cloth ON, frame 63 -------------
if ad:
    for fc in list(ad.drivers):
        if fc.data_path == 'key_blocks["ANUS_TISSUE_OPEN"].value':
            ad.drivers.remove(fc)
for val, label in ((0.0, "key_0.0"), (1.0, "key_1.0")):
    sk.value = val
    scene.frame_set(63)
    bpy.context.view_layer.update()
    rep[label] = {"sim_anus_extent_12mm": sim_anus_extent(63),
                  "skin_opening": skin_opening(63)}
# restore the driver
drv = sk.driver_add("value").driver
drv.type = 'SCRIPTED'
var = drv.variables.new()
var.name = "var"
var.type = 'SINGLE_PROP'
var.targets[0].id = rig
var.targets[0].data_path = '["anus_relax"]'
drv.expression = "var"
rep["driver_restored"] = True

with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print("FIX12 DIAGNOSTIC DONE")
print("driver:", drv_info)
print("driven values:", vals)
print("key 0.0:", rep["key_0.0"])
print("key 1.0:", rep["key_1.0"])
