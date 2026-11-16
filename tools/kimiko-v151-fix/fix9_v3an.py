"""Fix pass 9 for v151-kiriko-v3an.blend.

Fix-8's diagnosis was buggy (it measured sim verts around the REST
anus axis, but the anus moves ~7 cm with the sway — so it found 0
verts at f63/f160). The real reason fix-7's field did not open the
skin: the sim patch is SPARSE near the anus (only 3 verts within
15 mm of the axis), so a 7.5 mm / 30 mm field only moved the sim's
surface there by ~2-4 mm — not enough to open the hole.

Fix: widen + strengthen the tissue field on the sim patch —
AMP 10 mm, radius 50 mm (at d=12 mm the sim moves ~7.6 mm outward,
enough to open the hole from ~8 mm to ~23 mm). Keep the cloth's
rest_shape_key = ANUS_TISSUE_OPEN so the solver does not fight it.
Re-bake. Verify with a CORRECTED diagnostic (sim extent around the
CURRENT anus centroid) + skin opening + rim tracking. Writes fix9_v3an.json.
"""
import bpy, json, os
from collections import Counter
from mathutils import Vector

SRC = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v3an.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix9_v3an.json")
rep = {"source": SRC}
scene = bpy.context.scene
rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]
PELVIS_SIM = "Kiriko Mesh.pelvis_rear_sim"
sim = bpy.data.objects[PELVIS_SIM]
axis = Vector((-0.0001, -0.2138, 0.9769)).normalized()
C = Vector((0.0, 0.0327, 0.9410))

# --- 1. rewrite the tissue field (AMP 10 mm, R 50 mm) -----------------
R = 0.050
AMP = 0.010
me = sim.data
sk = me.shape_keys.key_blocks["ANUS_TISSUE_OPEN"]
basis = me.shape_keys.key_blocks["Basis"]
moved = 0
for vi, v in enumerate(me.vertices):
    base = Vector(basis.data[vi].co)
    rel = base - C
    axial = rel.dot(axis)
    radial_vec = rel - axis * axial
    d = radial_vec.length
    if d < R and d > 1e-6:
        w = 1.0 - d / R
        sk.data[vi].co = base + radial_vec.normalized() * (AMP * w)
        moved += 1
    else:
        sk.data[vi].co = base
rep["sim_tissue_key"] = {"verts_moved": moved, "radius_m": R, "amp_m": AMP,
                         "of_verts": len(me.vertices)}
# confirm the rest shape key is still set
cmod = next(m for m in sim.modifiers if m.type == 'CLOTH')
rep["cloth_rest_shape_key"] = (cmod.settings.rest_shape_key.name
                               if cmod.settings.rest_shape_key else None)

# --- 2. re-bake ---------------------------------------------------------
scene.frame_start = 1
scene.frame_end = 160
scene.frame_set(1)
bpy.context.view_layer.update()
bpy.ops.ptcache.bake_all(bake=True)
print("CLOTH_BAKE_ALL_DONE")
rep["bake_done"] = True

# --- 3. verify (diagnostic corrected to the CURRENT anus) --------------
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


def sim_anus_extent(frame):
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
        if radial.length < 0.020:
            pts.append(w)
    if not pts:
        return None
    xs = [p.x for p in pts]
    return {"n": len(pts), "x_extent_m": round(max(xs) - min(xs), 4)}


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
print("FIX9 DONE ->", SRC)
print("tissue key:", rep["sim_tissue_key"])
print("verify:", json.dumps(ver, indent=1)[:1500])
