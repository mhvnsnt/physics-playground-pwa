"""Fix + verify pass for v151-kiriko-v3an.blend.

1. DIAGNOSE the bone parenting: dump pelvis bone matrix + tube/empty
   world positions at f1/f160 (the build's rigidity check showed the
   locators ~17 cm low at f1 — one pelvis-bone length — so the
   matrix_parent_inverse was computed from a stale matrix_world).
2. RE-PARENT tube/rings/empties to the pelvis bone with the operator
   (bpy.ops.object.parent_set type='BONE'), which computes the inverse
   the way the UI does, with view-layer updates so matrix_world is fresh.
   Verify each object sits at its intended world position afterwards.
3. RE-BIND all 6 Surface Deform modifiers (the face cut changed the
   subdivided vert count 81650 -> 81628, so the old binding is stale).
4. DIAGNOSE the anus_relax fcurve (list its keyframe points) and
   re-verify the ring/tube dilation from the EVALUATED depsgraph mesh
   (the build measured raw mesh verts, which ignore shape keys).
5. Re-save the blend. Writes fix_v3an.json.
"""
import bpy, json, os
from mathutils import Vector

SRC = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v3an.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix_v3an.json")
rep = {"source": SRC}
scene = bpy.context.scene
rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]

# --- 1. diagnose ------------------------------------------------------
def bone_mat(frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    pb = rig.pose.bones["pelvis"]
    m = rig.matrix_world @ pb.matrix
    return m

diag = {}
for f in (1, 160):
    m = bone_mat(f)
    diag["pelvis_matrix_f%d" % f] = {
        "translation": [round(v, 4) for v in m.translation],
        "rot_euler": [round(v, 4) for v in m.to_euler()]}
    diag["pelvis_head_world_f%d" % f] = [
        round(v, 4) for v in (rig.matrix_world @ rig.pose.bones["pelvis"].head)]
for name in ("ANUS_CanalTube", "ANUS_EAS_Ring",
             "ANUS_BONE_SacrumTip", "ANUS_BONE_CoccyxTip"):
    ob = bpy.data.objects.get(name)
    if ob is None:
        diag[name] = None
        continue
    pos = {}
    for f in (1, 160):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        pos[str(f)] = [round(v, 4) for v in ob.matrix_world.translation]
    diag[name] = pos
rep["diagnosis_before"] = diag

# --- 2. re-parent with the operator -----------------------------------
# intended world positions (from build_anus.json, the measured frame)
intended = {
    "ANUS_BONE_SacrumTip": (0.0, -0.0879, 0.9717),
    "ANUS_BONE_CoccyxTip": (0.0, -0.0799, 0.9417),
    "ANUS_BONE_Isch_L": (0.0356, -0.0522, 0.9326),
    "ANUS_BONE_Isch_R": (-0.0354, -0.0522, 0.9326),
    "ANUS_BONE_PubicSymph": (0.0, -0.0995, 0.9789),
    "ANUS_BONE_PerinealBody": (0.0, 0.005, 0.938),
}
# work at frame 160 (the frame the build was parented at) so the relative
# motion is measured from a known state
scene.frame_set(160)
bpy.context.view_layer.update()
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
    # clear the old parent first (keep transform), then re-parent via operator
    ob.parent = None
    bpy.context.view_layer.update()
    if name in intended:
        # empties: reset to the intended world position (they may have drifted)
        ob.location = intended[name]
        bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    # make 'pelvis' the active bone, then bone-parent
    rig.data.bones.active = rig.data.bones["pelvis"]
    bpy.ops.object.parent_set(type='BONE')
    bpy.context.view_layer.update()
    reparented[name] = {
        "parent_bone": ob.parent_bone,
        "world_after": [round(v, 4) for v in ob.matrix_world.translation]}
rep["reparented"] = reparented
# the coccyx deflection keyframes were keyed on the old (wrong) parent
# space — re-key them now from the corrected local base
coc = bpy.data.objects["ANUS_BONE_CoccyxTip"]
pb_mat = rig.matrix_world @ rig.pose.bones["pelvis"].matrix
rear_local = (pb_mat.inverted().to_3x3() @ Vector((0, 1, 0))).normalized()
# read the relax signal back from the rig's fcurve
v2 = bpy.data.actions.get("RETARGETED_TOP15_v151_kiriko_v2")
relax_fc = None
if v2 is not None:
    for layer in v2.layers:
        for strip in layer.strips:
            cb = getattr(strip, "channelbag", None)
            if cb is None:
                continue
            for slot in list(v2.slots):
                try:
                    bag = cb(slot)
                except Exception:
                    continue
                if bag is None:
                    continue
                for fc in bag.fcurves:
                    if fc.data_path == '["anus_relax"]':
                        relax_fc = fc
relax_keys = []
if relax_fc is not None:
    relax_keys = [(round(k.co.x), round(k.co.y, 4))
                  for k in relax_fc.keyframe_points]
rep["anus_relax_fcurve_keys"] = relax_keys
rep["anus_relax_n_keys"] = len(relax_keys)
# re-key the coccyx deflection from the fcurve values
if relax_fc is not None:
    # remove the empty's old location animation entirely
    if coc.animation_data and coc.animation_data.action:
        act = coc.animation_data.action
        coc.animation_data.action = None
        bpy.data.actions.remove(act)
    base_loc = coc.location.copy()
    for f in range(1, 161, 10):
        v = relax_fc.evaluate(f)
        coc.location = base_loc + rear_local * (0.003 * v)
        coc.keyframe_insert(data_path="location", frame=f)
    coc.location = base_loc
    rep["coccyx_rekeyed"] = True

# --- 3. re-bind surface deform ---------------------------------------
bpy.context.view_layer.objects.active = body
body.select_set(True)
bind_results = {}
for m in body.modifiers:
    if m.type == 'SURFACE_DEFORM':
        bpy.ops.object.surfacedeform_bind(modifier=m.name)
        bind_results[m.name] = m.is_bound
rep["surface_deform_rebound"] = bind_results

# --- 4. verify dilation from the EVALUATED mesh -----------------------
def eval_rim_diameter(ob, frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eo = ob.evaluated_get(dg)
    vs = [eo.matrix_world @ v.co for v in eo.data.vertices[:16]]
    xs = [v.x for v in vs]
    return round(max(xs) - min(xs), 4)

tube = bpy.data.objects["ANUS_CanalTube"]
ias = bpy.data.objects["ANUS_IAS_Ring"]
eas = bpy.data.objects["ANUS_EAS_Ring"]
ver = {}
for label, ob in (("tube_rim", tube), ("ias_outer", ias), ("eas_outer", eas)):
    ver[label] = {"f1": eval_rim_diameter(ob, 1),
                  "f63_peak": eval_rim_diameter(ob, 63),
                  "f160": eval_rim_diameter(ob, 160)}
# driver eval at rest/peak/end
drv = {}
for f in (1, 63, 160):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    drv[str(f)] = {
        "anus_relax": round(rig["anus_relax"], 4),
        "tube_open": round(tube.data.shape_keys.key_blocks["ANUS_OPEN"].value, 4),
        "ias_open": round(ias.data.shape_keys.key_blocks["ANUS_OPEN"].value, 4),
        "eas_open": round(eas.data.shape_keys.key_blocks["ANUS_OPEN"].value, 4)}
ver["driver_eval"] = drv
# bone frame rigidity after the re-parent (offsets from pelvis head)
frame_check = {}
for f in (1, 63, 160):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    ph = rig.matrix_world @ rig.pose.bones["pelvis"].head
    frame_check[str(f)] = {}
    for name in intended:
        e = bpy.data.objects[name]
        frame_check[str(f)][name] = [round(v, 4) for v in
                                     (e.matrix_world.translation - ph)]
ver["bone_frame_offsets_from_pelvis_m"] = frame_check
rep["verify"] = ver

scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=SRC)
with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print("FIX DONE ->", SRC)
print("relax keys:", relax_keys[:6], "... n=", len(relax_keys))
print("rim diameters:", ver)
print("driver eval:", drv)
print("re-bound:", bind_results)
