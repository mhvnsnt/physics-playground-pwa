"""Fix pass 8 for v151-kiriko-v3an.blend.

Diagnostic + fix for the skin opening. Fix-7's sim shape key did not
open the skin (still 2.4 mm at peak) even though the key evaluates to
1.0. Hypothesis: the cloth solver treats the animated shape key as a
disturbance and pulls the sim back toward its bake-start rest shape.
1. DIAGNOSE: measure the SIM's evaluated anus-region X extent at f1
   vs f63 — if the sim expanded but the body did not, the binding is
   at fault; if the sim did not expand, the cloth is resisting.
2. FIX: set the sim cloth's rest_shape_key to ANUS_TISSUE_OPEN so the
   cloth's rest shape IS the expanded shape (no resistance). Re-bake.
3. VERIFY: skin opening (target >= 18 mm X at peak), rim tracking,
   rim diameters, driver eval. Writes fix8_v3an.json.
"""
import bpy, json, os
from collections import Counter
from mathutils import Vector

SRC = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v3an.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix8_v3an.json")
rep = {"source": SRC}
scene = bpy.context.scene
rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]
PELVIS_SIM = "Kiriko Mesh.pelvis_rear_sim"
sim = bpy.data.objects[PELVIS_SIM]
cmod = next(m for m in sim.modifiers if m.type == 'CLOTH')
s = cmod.settings

# --- 1. diagnose: sim's anus-region extent ---------------------------
axis = Vector((-0.0001, -0.2138, 0.9769)).normalized()
C = Vector((0.0, 0.0327, 0.9410))


def sim_anus_extent(frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eo = sim.evaluated_get(dg)
    # sim verts near the anus axis (within 15 mm radial, any axial)
    pts = []
    for v in eo.data.vertices:
        w = eo.matrix_world @ v.co
        rel = w - C
        radial = rel - axis * rel.dot(axis)
        if radial.length < 0.015:
            pts.append(w)
    if not pts:
        return None
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    return {"n": len(pts), "x_extent_m": round(max(xs) - min(xs), 4),
            "y_extent_m": round(max(ys) - min(ys), 4)}


rep["sim_anus_extent"] = {"f1": sim_anus_extent(1),
                          "f63": sim_anus_extent(63),
                          "f160": sim_anus_extent(160)}
# rest_shape_key availability
rep["cloth_has_rest_shape_key"] = hasattr(s, "rest_shape_key")
if hasattr(s, "rest_shape_key"):
    rep["cloth_rest_shape_key_before"] = (s.rest_shape_key.name
                                          if s.rest_shape_key else None)
    s.rest_shape_key = sim.data.shape_keys.key_blocks["ANUS_TISSUE_OPEN"]
    rep["cloth_rest_shape_key_after"] = s.rest_shape_key.name

# --- 2. re-bake --------------------------------------------------------
scene.frame_start = 1
scene.frame_end = 160
scene.frame_set(1)
bpy.context.view_layer.update()
bpy.ops.ptcache.bake_all(bake=True)
print("CLOTH_BAKE_ALL_DONE")
rep["bake_done"] = True

# --- 3. verify ---------------------------------------------------------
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
        "sim_anus_extent": sim_anus_extent(f)}
rep["verify"] = ver

scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=SRC)
with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print("FIX8 DONE ->", SRC)
print("sim extent before bake:", rep["sim_anus_extent"])
print("rest_shape_key:", rep.get("cloth_rest_shape_key_after"))
print("verify:", json.dumps(ver, indent=1)[:1500])
