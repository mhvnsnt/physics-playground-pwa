"""Fix pass 7 for v151-kiriko-v3an.blend.

Fix-6 defects:
1. SAG BASE POLLUTED. The sag keyframes were keyed on top of fix-5's
   (wrong) keyframed location, leaving a constant 32.6 mm Y offset.
   The tube/rings/proxy are mesh objects at the origin — their true
   base location is (0,0,0). Clear their location actions, reset to
   (0,0,0), re-key location = sag[f] directly.
2. COLLISION STILL DOES NOT PUSH THE CLOTH (skin opening 2.4 mm at
   peak after two bakes with live colliders, unhidden, 5 mm shell).
   Fallback that does not depend on the solver: a radial tissue
   displacement shape key on the pelvis_rear SIM patch itself
   (construction geometry, not the body), driven by anus_relax. For
   each sim vert within 30 mm of the anus, displace radially outward
   (perpendicular to the canal axis) by up to 7.5 mm at the hole's
   edge, tapering to 0 at 30 mm — the tissue's response to the
   sphincter dilation, computed from the measured 23 mm target. The
   skin follows the sim via the proven Surface Deform.

Then re-bake and verify: rim-to-anus (<3 mm), rim diameters, skin
opening (target >= 18 mm X at peak), driver eval. Writes fix7_v3an.json.
"""
import bpy, json, os
from collections import Counter
from mathutils import Vector

SRC = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v3an.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix7_v3an.json")
rep = {"source": SRC}
scene = bpy.context.scene
rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]
PELVIS_SIM = "Kiriko Mesh.pelvis_rear_sim"
sim = bpy.data.objects[PELVIS_SIM]

# --- 1. sag re-key from a clean (0,0,0) base ---------------------------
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

# --- 2. radial tissue displacement shape key on the sim patch ---------
axis = Vector((-0.0001, -0.2138, 0.9769)).normalized()
C = Vector((0.0, 0.0327, 0.9410))
R = 0.030   # 30 mm influence radius around the anus
AMP = 0.0075  # 7.5 mm outward at the hole's edge (8 mm -> 23 mm opening)
me = sim.data
# sim mesh verts are in body-local (rest) coords, same frame as C/axis
sim.shape_key_add(name="Basis", from_mix=False)
sk = sim.shape_key_add(name="ANUS_TISSUE_OPEN", from_mix=False)
moved = 0
for vi, v in enumerate(me.vertices):
    rel = Vector(v.co) - C
    axial = rel.dot(axis)
    radial_vec = rel - axis * axial
    d = radial_vec.length
    if d < R and d > 1e-6:
        w = 1.0 - d / R
        disp = radial_vec.normalized() * (AMP * w)
        sk.data[vi].co = Vector(v.co) + disp
        moved += 1
rep["sim_tissue_key"] = {"verts_moved": moved, "radius_m": R, "amp_m": AMP,
                         "of_verts": len(me.vertices)}
# driver: ANUS_TISSUE_OPEN <- rig["anus_relax"]
drv = sk.driver_add("value").driver
drv.type = 'SCRIPTED'
var = drv.variables.new()
var.name = "var"
var.type = 'SINGLE_PROP'
var.targets[0].id = rig
var.targets[0].data_path = '["anus_relax"]'
drv.expression = "var"

# --- 3. re-bake ---------------------------------------------------------
scene.frame_start = 1
scene.frame_end = 160
scene.frame_set(1)
bpy.context.view_layer.update()
bpy.ops.ptcache.bake_all(bake=True)
print("CLOTH_BAKE_ALL_DONE")
rep["bake_done"] = True

# --- 4. verify ----------------------------------------------------------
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
        "tube_rim_centre": [round(v, 4) for v in rc],
        "tube_rim_diameter_m": rd,
        "anus_centroid_eval": [round(v, 4) for v in ac] if ac else None,
        "rim_to_anus_mm": round((rc - ac).length * 1000, 2) if ac else None,
        "skin_opening": skin_opening(f),
        "sim_tissue_open": round(
            sim.data.shape_keys.key_blocks["ANUS_TISSUE_OPEN"].value, 4)}
drv2 = {}
for f in (1, 63, 160):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    drv2[str(f)] = {
        "anus_relax": round(rig["anus_relax"], 4),
        "tube_open": round(bpy.data.objects["ANUS_CanalTube"].data.shape_keys.key_blocks["ANUS_OPEN"].value, 4)}
ver["driver_eval"] = drv2
rep["verify"] = ver

scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=SRC)
with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print("FIX7 DONE ->", SRC)
print("sim tissue key:", rep["sim_tissue_key"])
print("verify:", json.dumps(ver, indent=1)[:1800])
