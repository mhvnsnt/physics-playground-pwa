"""Fix pass 3 for v151-kiriko-v3an.blend.

1. RE-PARENT at the TRUE REST pose. Fix-2 parented at the f1 pose
   (clearing the action does not reset pose-bone transforms), leaving a
   constant ~60 mm offset between the tube and the anus. This pass sets
   rig.data.pose_position = 'REST', re-parents via the operator, then
   restores 'POSE' + the action. The tube must track the anus to <2 mm.
2. RE-BAKE the pelvis_rear cloth only (ptcache.bake on that sim) so the
   dilating EAS ring — now a Collision object — pushes the skin open.
   The old cache was baked before the rings existed, so the skin opening
   narrowed at peak (2.4 mm) instead of opening.
3. VERIFY: rim-to-anus distance, rim diameters, skin opening boundary
   loop, bone-frame offsets, driver eval. Writes fix3_v3an.json. Saves.
"""
import bpy, json, os
from collections import Counter
from mathutils import Vector

SRC = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v3an.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix3_v3an.json")
rep = {"source": SRC}
scene = bpy.context.scene
rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]
PELVIS_SIM = "Kiriko Mesh.pelvis_rear_sim"

# --- relax values (for the coccyx re-key) ----------------------------
v2 = bpy.data.actions.get("RETARGETED_TOP15_v151_kiriko_v2")


def find_fcurve(act, data_path):
    for layer in act.layers:
        for strip in layer.strips:
            cb = getattr(strip, "channelbag", None)
            if cb is None:
                continue
            for slot in list(act.slots):
                try:
                    bag = cb(slot)
                except Exception:
                    continue
                if bag is None:
                    continue
                for fc in bag.fcurves:
                    if fc.data_path == data_path:
                        return fc
    return None


relax_fc = find_fcurve(v2, '["anus_relax"]')
relax_vals = {f: relax_fc.evaluate(f) for f in range(1, 161)} if relax_fc else {}

# --- 1. re-parent at the TRUE REST pose -------------------------------
intended = {
    "ANUS_BONE_SacrumTip": (0.0, -0.0879, 0.9717),
    "ANUS_BONE_CoccyxTip": (0.0, -0.0799, 0.9417),
    "ANUS_BONE_Isch_L": (0.0356, -0.0522, 0.9326),
    "ANUS_BONE_Isch_R": (-0.0354, -0.0522, 0.9326),
    "ANUS_BONE_PubicSymph": (0.0, -0.0995, 0.9789),
    "ANUS_BONE_PerinealBody": (0.0, 0.005, 0.938),
}
saved_action = rig.animation_data.action if rig.animation_data else None
rig.data.pose_position = 'REST'
scene.frame_set(1)
bpy.context.view_layer.update()
rest_pelvis_head = rig.matrix_world @ rig.pose.bones["pelvis"].head
rep["rest_pelvis_head"] = [round(v, 4) for v in rest_pelvis_head]
bpy.ops.object.select_all(action='DESELECT')
reparented = {}
for name in ("ANUS_CanalTube", "ANUS_IAS_Ring", "ANUS_EAS_Ring",
             "ANUS_BONE_SacrumTip", "ANUS_BONE_CoccyxTip",
             "ANUS_BONE_Isch_L", "ANUS_BONE_Isch_R",
             "ANUS_BONE_PubicSymph", "ANUS_BONE_PerinealBody"):
    ob = bpy.data.objects.get(name)
    if ob is None:
        reparented[name] = "MISSING"
        continue
    ob.parent = None
    bpy.context.view_layer.update()
    if name in intended:
        ob.location = intended[name]
        bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    rig.data.bones.active = rig.data.bones["pelvis"]
    bpy.ops.object.parent_set(type='BONE')
    bpy.context.view_layer.update()
    reparented[name] = {
        "parent_bone": ob.parent_bone,
        "world_at_rest": [round(v, 4) for v in ob.matrix_world.translation]}
rep["reparented_at_true_rest"] = reparented
rig.data.pose_position = 'POSE'
rig.animation_data.action = saved_action
scene.frame_set(1)
bpy.context.view_layer.update()
# re-key the coccyx deflection in the new (rest) parent space
coc = bpy.data.objects["ANUS_BONE_CoccyxTip"]
if coc.animation_data and coc.animation_data.action:
    act = coc.animation_data.action
    coc.animation_data.action = None
    bpy.data.actions.remove(act)
pb_mat = rig.matrix_world @ rig.pose.bones["pelvis"].matrix
rear_local = (pb_mat.inverted().to_3x3() @ Vector((0, 1, 0))).normalized()
base_loc = coc.location.copy()
for f in range(1, 161, 10):
    coc.location = base_loc + rear_local * (0.003 * relax_vals.get(f, 0.0))
    coc.keyframe_insert(data_path="location", frame=f)
coc.location = base_loc
rep["coccyx_rekeyed_at_true_rest"] = True

# --- 2. re-bake the cloth (proven bake_all call) ----------------------
# ptcache.bake (single object) fails its poll in background mode; the
# proven build_motion_cloth.py call is bake_all. It re-bakes all 6 sims;
# only pelvis_rear is near the rings, the other 5 re-bake identically.
scene.frame_start = 1
scene.frame_end = 160
scene.frame_set(1)
bpy.context.view_layer.update()
sim = bpy.data.objects[PELVIS_SIM]
mod = next(m for m in sim.modifiers if m.type == 'CLOTH')
rep["pelvis_rear_cache_before"] = mod.point_cache.is_baked
bpy.ops.ptcache.bake_all(bake=True)
print("CLOTH_BAKE_ALL_DONE")
rep["pelvis_rear_cache_after"] = mod.point_cache.is_baked

# --- 3. verify ---------------------------------------------------------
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
        "skin_opening": skin_opening(f)}
drv = {}
for f in (1, 63, 160):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    drv[str(f)] = {
        "anus_relax": round(rig["anus_relax"], 4),
        "tube_open": round(bpy.data.objects["ANUS_CanalTube"].data.shape_keys.key_blocks["ANUS_OPEN"].value, 4)}
ver["driver_eval"] = drv
frame_check = {}
for f in (1, 63, 160):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    ph = rig.matrix_world @ rig.pose.bones["pelvis"].head
    frame_check[str(f)] = {n: [round(v, 4) for v in
                               (bpy.data.objects[n].matrix_world.translation - ph)]
                           for n in intended}
ver["bone_frame_offsets_from_pelvis_m"] = frame_check
rep["verify"] = ver

scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=SRC)
with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print("FIX3 DONE ->", SRC)
print("rest pelvis head:", rep["rest_pelvis_head"])
print("verify:", json.dumps(ver, indent=1)[:1800])
