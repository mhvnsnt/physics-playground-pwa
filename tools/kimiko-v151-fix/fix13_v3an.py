"""Fix pass 13 for v151-kiriko-v3an.blend.

Fix-12 proved the tissue shape key has NO effect on the evaluated
sim (key 0.0 vs 1.0 identical) — because the BAKED cloth cache
overrides the live mesh input, including shape keys. The re-bakes in
fix-7/9/11 apparently did not re-simulate (or did not capture the
key). This pass FREES all baked caches first, then re-bakes from
scratch, so the solver simulates the shape-keyed mesh.
1. Free all point caches (free_bake_all), confirm is_baked=False.
2. Bake all from scratch (bake_all).
3. Verify: skin opening (target >= 18 mm X at peak), rim tracking,
   rim diameters, driver eval. Writes fix13_v3an.json. Saves.
"""
import bpy, json, os
from collections import Counter
from mathutils import Vector

SRC = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v3an.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix13_v3an.json")
rep = {"source": SRC}
scene = bpy.context.scene
rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]
SIMS = ["Kiriko Mesh.pelvis_rear_sim", "Kiriko Mesh.belly_sim",
        "Kiriko Mesh.breast_L_sim", "Kiriko Mesh.breast_R_sim",
        "Kiriko Mesh.thigh_L_sim", "Kiriko Mesh.thigh_R_sim"]


def cache_states():
    out = {}
    for name in SIMS:
        ob = bpy.data.objects.get(name)
        mod = next((m for m in ob.modifiers if m.type == 'CLOTH'), None)
        out[name] = mod.point_cache.is_baked if mod else None
    return out


rep["cache_before_free"] = cache_states()
bpy.ops.ptcache.free_bake_all()
rep["cache_after_free"] = cache_states()
print("CACHES_FREED")

scene.frame_start = 1
scene.frame_end = 160
scene.frame_set(1)
bpy.context.view_layer.update()
bpy.ops.ptcache.bake_all(bake=True)
print("CLOTH_BAKE_ALL_DONE")
rep["cache_after_bake"] = cache_states()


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
        "skin_opening": skin_opening(f)}
rep["verify"] = ver

scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=SRC)
with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print("FIX13 DONE ->", SRC)
print("cache after bake:", rep["cache_after_bake"])
print("verify:", json.dumps(ver, indent=1)[:1200])
