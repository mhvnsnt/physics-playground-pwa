"""Fix pass 14 for v151-kiriko-v3an.blend.

Fix-13's free+re-bake proved the shape key IS now in the simulation,
but the skin only opened 2.9 -> 4.0 mm at peak: the cloth is eating
~85% of the tissue expansion (the rest_shape_key does not make the
rest shape animate with the key, so the cloth pulls the sim back
toward the unexpanded shape). Two changes:
1. Soften the pelvis_rear cloth (tension/compression/shear 10/10/5
   -> 2.0) so it resists the expansion less.
2. Strengthen the tissue field (AMP 10 -> 18 mm, R 50 mm) so that
   even partial delivery opens the hole toward the 23 mm target.
Then free + bake from scratch, RE-MEASURE the sag (the fresh bake
changed it — rim-to-anus regressed to 9.5/15.4 mm), re-key the
tube/rings/proxy offsets, and verify. Writes fix14_v3an.json. Saves.
"""
import bpy, json, os
from collections import Counter
from mathutils import Vector

SRC = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v3an.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix14_v3an.json")
rep = {"source": SRC}
scene = bpy.context.scene
rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]
PELVIS_SIM = "Kiriko Mesh.pelvis_rear_sim"
sim = bpy.data.objects[PELVIS_SIM]
axis = Vector((-0.0001, -0.2138, 0.9769)).normalized()
C = Vector((0.0, 0.0327, 0.9410))

# --- 1. strengthen the tissue field ------------------------------------
R = 0.050
AMP = 0.018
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
rep["sim_tissue_key"] = {"verts_moved": moved, "radius_m": R, "amp_m": AMP}

# --- 2. soften the pelvis_rear cloth ------------------------------------
cmod = next(m for m in sim.modifiers if m.type == 'CLOTH')
s = cmod.settings
s.tension_stiffness = 2.0
s.compression_stiffness = 2.0
s.shear_stiffness = 2.0
rep["cloth_softened"] = {"tension": 2.0, "compression": 2.0, "shear": 2.0}

# --- 3. free + bake from scratch -----------------------------------------
bpy.ops.ptcache.free_bake_all()
scene.frame_start = 1
scene.frame_end = 160
scene.frame_set(1)
bpy.context.view_layer.update()
bpy.ops.ptcache.bake_all(bake=True)
print("CLOTH_BAKE_ALL_DONE")
rep["bake_done"] = True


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


# --- 4. re-measure sag + re-key offsets ----------------------------------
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

# --- 5. verify -------------------------------------------------------------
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
print("FIX14 DONE ->", SRC)
print("sag mm:", rep["sag_mm"])
print("verify:", json.dumps(ver, indent=1)[:1200])
