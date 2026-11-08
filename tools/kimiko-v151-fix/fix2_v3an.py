"""Fix pass 2 for v151-kiriko-v3an.blend.

1. PROBE the cloth caches (is_baked per sim) — the fix-1 save shrank
   160.8 MB -> 107.8 MB, so check whether the baked caches survived.
2. RE-PARENT tube/rings/bone-frame empties at the REST pose: the build
   parented at f160, so the anatomy sat ~5-6 cm off the anus (the hip's
   f160 displacement) at every frame. Temporarily clear the rig's
   action, re-parent via the operator, restore the action.
3. UNBIND + RE-BIND all 6 Surface Deforms at frame 1 (the proven
   build_motion_cloth.py order). Fix-1's bind reported is_bound=False.
4. RE-BAKE the cloth (ptcache.bake_all) if any cache is not baked.
5. VERIFY: tube rim vs anus centroid alignment (evaluated mesh, f1/63/160),
   rim diameters, driver eval, bone-frame offsets (constant AND equal to
   intended-minus-rest-pelvis-head), skin opening boundary-loop extent.
Writes fix2_v3an.json. Saves the blend.
"""
import bpy, json, os
from mathutils import Vector

SRC = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v3an.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix2_v3an.json")
rep = {"source": SRC}
scene = bpy.context.scene
rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]
SIMS = ["Kiriko Mesh.pelvis_rear_sim", "Kiriko Mesh.belly_sim",
        "Kiriko Mesh.breast_L_sim", "Kiriko Mesh.breast_R_sim",
        "Kiriko Mesh.thigh_L_sim", "Kiriko Mesh.thigh_R_sim"]

# --- 1. probe cloth caches -------------------------------------------
cache_state = {}
for name in SIMS:
    ob = bpy.data.objects.get(name)
    if ob is None:
        cache_state[name] = None
        continue
    mod = next((m for m in ob.modifiers if m.type == 'CLOTH'), None)
    if mod is None:
        cache_state[name] = "no cloth mod"
        continue
    pc = mod.point_cache
    cache_state[name] = {"is_baked": pc.is_baked,
                         "frame_start": pc.frame_start,
                         "frame_end": pc.frame_end,
                         "use_disk_cache": pc.use_disk_cache}
rep["cloth_cache_before"] = cache_state
rep["scene_frame_range"] = [scene.frame_start, scene.frame_end]

# --- relax signal, read once from the rig's fcurve -------------------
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
rep["relax_fcurve_found"] = relax_fc is not None

# --- 2. re-parent at the REST pose ------------------------------------
intended = {
    "ANUS_BONE_SacrumTip": (0.0, -0.0879, 0.9717),
    "ANUS_BONE_CoccyxTip": (0.0, -0.0799, 0.9417),
    "ANUS_BONE_Isch_L": (0.0356, -0.0522, 0.9326),
    "ANUS_BONE_Isch_R": (-0.0354, -0.0522, 0.9326),
    "ANUS_BONE_PubicSymph": (0.0, -0.0995, 0.9789),
    "ANUS_BONE_PerinealBody": (0.0, 0.005, 0.938),
}
saved_action = rig.animation_data.action if rig.animation_data else None
rig.animation_data.action = None
scene.frame_set(1)
bpy.context.view_layer.update()
# at rest the pelvis head should be at its rest position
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
        "world_after_rest": [round(v, 4) for v in ob.matrix_world.translation]}
rep["reparented_at_rest"] = reparented
# restore the action
rig.animation_data.action = saved_action
scene.frame_set(1)
bpy.context.view_layer.update()
# re-key the coccyx deflection from the saved relax values, in the new
# (rest) parent space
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
rep["coccyx_rekeyed_at_rest"] = True

# --- 3. unbind + re-bind surface deform at frame 1 --------------------
scene.frame_set(1)
bpy.context.view_layer.update()
bpy.context.view_layer.objects.active = body
body.select_set(True)
bind_results = {}
for m in list(body.modifiers):
    if m.type == 'SURFACE_DEFORM':
        try:
            bpy.ops.object.surfacedeform_unbind(modifier=m.name)
        except Exception as e:
            bind_results[m.name] = "unbind_error: %s" % e
        bpy.ops.object.surfacedeform_bind(modifier=m.name)
        bind_results[m.name] = bool(m.is_bound)
rep["surface_deform_rebound_at_f1"] = bind_results

# --- 4. re-bake cloth if any cache is not baked -----------------------
need_bake = any(isinstance(v, dict) and not v["is_baked"]
                for v in cache_state.values())
rep["bake_needed"] = need_bake
if need_bake:
    scene.frame_start = 1
    scene.frame_end = 160
    bpy.ops.ptcache.bake_all(bake=True)
    print("CLOTH_BAKE_DONE")
    cache_after = {}
    for name in SIMS:
        ob = bpy.data.objects.get(name)
        mod = next((m for m in ob.modifiers if m.type == 'CLOTH'), None)
        cache_after[name] = mod.point_cache.is_baked if mod else None
    rep["cloth_cache_after_bake"] = cache_after

# --- 5. verify ---------------------------------------------------------
dg = bpy.context.evaluated_depsgraph_get()


def eval_obj(name):
    return bpy.data.objects[name].evaluated_get(dg)


def rim_centre(ob_name, frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg2 = bpy.context.evaluated_depsgraph_get()
    eo = bpy.data.objects[ob_name].evaluated_get(dg2)
    vs = [eo.matrix_world @ v.co for v in eo.data.vertices[:16]]
    c = Vector((sum(v.x for v in vs) / len(vs),
                sum(v.y for v in vs) / len(vs),
                sum(v.z for v in vs) / len(vs)))
    xs = [v.x for v in vs]
    return c, round(max(xs) - min(xs), 4)


def anus_centroid_eval(frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg2 = bpy.context.evaluated_depsgraph_get()
    eo = body.evaluated_get(dg2)
    idx = eo.data.materials.find("AP_Anus-1")
    pts = []
    for p in eo.data.polygons:
        if p.material_index == idx:
            pts.append(eo.matrix_world @ p.center)
    if not pts:
        return None
    return Vector((sum(v.x for v in pts) / len(pts),
                   sum(v.y for v in pts) / len(pts),
                   sum(v.z for v in pts) / len(pts)))


ver = {}
for f in (1, 63, 160):
    rc, rd = rim_centre("ANUS_CanalTube", f)
    ac = anus_centroid_eval(f)
    ver["frame_%d" % f] = {
        "tube_rim_centre": [round(v, 4) for v in rc],
        "tube_rim_diameter_m": rd,
        "anus_centroid_eval": [round(v, 4) for v in ac] if ac else None,
        "rim_to_anus_mm": round((rc - ac).length * 1000, 2) if ac else None}
# skin opening: boundary edges of the evaluated body mesh near the anus
for f in (1, 63, 160):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    dg2 = bpy.context.evaluated_depsgraph_get()
    eo = body.evaluated_get(dg2)
    ac = anus_centroid_eval(f)
    if ac is None:
        ver["frame_%d" % f]["skin_opening_m"] = None
        continue
    from collections import Counter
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
    if near:
        xs = [v.x for v in near]
        ys = [v.y for v in near]
        ver["frame_%d" % f]["skin_opening_m"] = {
            "x_extent": round(max(xs) - min(xs), 4),
            "y_extent": round(max(ys) - min(ys), 4),
            "boundary_verts_near": len(near)}
    else:
        ver["frame_%d" % f]["skin_opening_m"] = None
# driver eval + bone frame offsets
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
print("FIX2 DONE ->", SRC)
print("cache before:", cache_state)
print("binds:", bind_results)
print("verify:", json.dumps(ver, indent=1)[:1500])
