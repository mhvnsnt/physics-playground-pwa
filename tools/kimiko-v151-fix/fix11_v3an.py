"""Fix pass 11 for v151-kiriko-v3an.blend.

Root cause found by fix-10 Test A: the body's hole does NOT follow
the sim at all (1.4 mm vs 1.3 mm with the tissue key on/off, cloth
off). The hole's edge verts almost certainly have ~0 weight in the
body's "pelvis_rear" vertex group (weight = 1-(d/rad)^2 from the patch
centre; the anus sits near the patch edge), so the Surface Deform
ignores them. Fix-10's re-bind also FAILED (is_bound=False) because
it bound with the sim's key forced to 1.0 (expanded sim too far from
the body), leaving the modifier unbound and the rim-to-anus at 13.8 mm.

1. DIAGNOSE: read the pelvis_rear group weights at the anus verts.
2. FIX: set weight 1.0 for body verts within 15 mm of the anus
   centroid (hole edge + verge) so the hole follows the sim.
3. RE-BIND SurfaceDeform_pelvis_rear at frame 1, sim at rest
   (the proven fix-2 conditions). Verify is_bound=True.
4. RE-MEASURE the sag curve and re-key the tube/rings/proxy offsets
   (base (0,0,0), direct vector) — the unbound state corrupted the
   previous sag.
5. RE-BAKE and verify: rim-to-anus (<3 mm), rim diameters, skin
   opening (target >= 18 mm X at peak), driver eval.
Writes fix11_v3an.json. Saves.
"""
import bpy, json, os
from collections import Counter
from mathutils import Vector

SRC = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v3an.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix11_v3an.json")
rep = {"source": SRC}
scene = bpy.context.scene
rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]
PELVIS_SIM = "Kiriko Mesh.pelvis_rear_sim"
sim = bpy.data.objects[PELVIS_SIM]
C = Vector((0.0, 0.0327, 0.9410))

# --- 1. diagnose weights at the anus ------------------------------------
vg = body.vertex_groups.get("pelvis_rear")
anus_idx = body.data.materials.find("AP_Anus-1")
anus_verts = set()
for p in body.data.polygons:
    if p.material_index == anus_idx:
        anus_verts.update(p.vertices)
weights = {}
for i in anus_verts:
    try:
        weights[i] = round(vg.weight(i), 3)
    except RuntimeError:
        weights[i] = None
rep["pelvis_rear_weight_at_anus"] = {
    "n_anus_verts": len(anus_verts),
    "min": min(w for w in weights.values() if w is not None),
    "max": max(w for w in weights.values() if w is not None),
    "mean": round(sum(w for w in weights.values() if w is not None) / len(weights), 3)}
# also the weight at the hole's edge (verts near C within 15 mm)
mw = body.matrix_world
near = [i for i, v in enumerate(body.data.vertices)
        if (mw @ v.co - C).length < 0.015]
near_w = []
for i in near:
    try:
        near_w.append(vg.weight(i))
    except RuntimeError:
        pass
rep["pelvis_rear_weight_within_15mm"] = {
    "n": len(near),
    "mean": round(sum(near_w) / len(near_w), 3) if near_w else None,
    "min": round(min(near_w), 3) if near_w else None}

# --- 2. set weight 1.0 within 15 mm of the anus -------------------------
vg.add(near, 1.0, "REPLACE")
rep["weights_set_to_1.0"] = len(near)

# --- 3. re-bind at frame 1, sim at rest ---------------------------------
scene.frame_set(1)
bpy.context.view_layer.update()
bpy.context.view_layer.objects.active = body
body.select_set(True)
sd = next(m for m in body.modifiers
          if m.type == 'SURFACE_DEFORM' and 'pelvis_rear' in m.name)
try:
    bpy.ops.object.surfacedeform_unbind(modifier=sd.name)
except Exception as e:
    rep["unbind_note"] = str(e)
bpy.ops.object.surfacedeform_bind(modifier=sd.name)
rep["rebound_pelvis_rear"] = bool(sd.is_bound)
body.select_set(False)

# --- 4. re-measure sag + re-key offsets ---------------------------------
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


rest_anus = Vector((0.0, 0.0327, 0.9410))
rest_pelvis_head = Vector((0.0001, -0.0055, 1.1158))
sag = {}
for f in range(1, 161):
    ac = anus_centroid_eval(f)
    scene.frame_set(f)
    bpy.context.view_layer.update()
    ph = rig.matrix_world @ rig.pose.bones["pelvis"].head
    sag[f] = ac - (rest_anus + (ph - rest_pelvis_head))
rep["sag_mm"] = {"f1": [round(v * 1000, 1) for v in sag[1]],
                 "f63": [round(v * 1000, 1) for v in sag[63]],
                 "f160": [round(v * 1000, 1) for v in sag[160]]}
key_frames = sorted(set(list(range(1, 161, 5)) + [63, 160]))
for name in ("ANUS_CanalTube", "ANUS_IAS_Ring", "ANUS_EAS_Ring", "ANUS_CollisionProxy"):
    ob = bpy.data.objects[name]
    if ob.animation_data and ob.animation_data.action:
        act = ob.animation_data.action
        ob.animation_data.action = None
        bpy.data.actions.remove(act)
    ob.location = (0.0, 0.0, 0.0)
    for f in key_frames:
        ob.location = sag[f]
        ob.keyframe_insert(data_path="location", frame=f)
    ob.location = sag[1]
rep["sag_keyframes_per_object"] = len(key_frames)

# --- 5. re-bake + verify --------------------------------------------------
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
print("FIX11 DONE ->", SRC)
print("weights at anus:", rep["pelvis_rear_weight_at_anus"])
print("weights within 15mm:", rep["pelvis_rear_weight_within_15mm"])
print("rebound:", rep["rebound_pelvis_rear"])
print("sag mm:", rep["sag_mm"])
print("verify:", json.dumps(ver, indent=1)[:1200])
