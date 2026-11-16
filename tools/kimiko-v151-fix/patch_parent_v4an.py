"""Patch the v4an rings/rim parenting with Blender's own parent_set
operator (keep_transform), which computes the bone parent inverse
correctly. The manual mpi formula (pb.inverted() @ ob.matrix_world)
left a spurious -174.4mm (= pelvis bone length) Z shift in the rings'/
rim's matrix_world in every v4an run, so the rim rendered as a white
object floating at pixel ~640 in the thigh gap instead of at the verge
~551. The verts are baked at the REST anus position (C_NEW_local); at
f1 the correct world matrix is T(pelvis f1 - pelvis rest) so the verts
render at rest + pose offset = the correct f1 anus position. We set
that matrix first (unparented), then parent with keep_transform so the
operator preserves it and the rings ride the pelvis correctly after.
Run: blender -t 2 --background <v4an.blend> --python patch_parent_v4an.py
Saves in place (v4an is the working file; v3an is untouched).
"""
import bpy, json
from mathutils import Vector

SRC = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v4an.blend"
OUT = "/home/hatch/workspace/kimiko-v151-fix/patch_parent_v4an.json"
rig = bpy.data.objects["Kiriko"]
scene = bpy.context.scene
rep = {}

# pelvis rest vs f1 world translation -> pose offset at f1
pb = rig.pose.bones["pelvis"]
rest_loc = (rig.matrix_world @ pb.bone.matrix_local).translation.copy()
scene.frame_set(1)
bpy.context.view_layer.update()
f1_loc = (rig.matrix_world @ pb.matrix).translation.copy()
pose_off = f1_loc - rest_loc
rep["pelvis_rest_world"] = [round(v, 4) for v in rest_loc]
rep["pelvis_f1_world"] = [round(v, 4) for v in f1_loc]
rep["pose_offset_f1"] = [round(v, 4) for v in pose_off]
print("POSE OFFSET f1:", [round(v, 4) for v in pose_off])

for nm in ("ANUS_IAS_Ring", "ANUS_EAS_Ring", "ANUS_RimTorus"):
    ob = bpy.data.objects.get(nm)
    if ob is None:
        rep[nm] = "MISSING"
        continue
    # 1. unparent; put the object at the desired f1 world matrix
    #    T(pose offset) so its rest-baked verts land on the f1 anus.
    ob.parent = None
    bpy.context.view_layer.update()
    ob.location = pose_off
    ob.rotation_euler = (0.0, 0.0, 0.0)
    ob.scale = (1.0, 1.0, 1.0)
    bpy.context.view_layer.update()
    mw_before = ob.matrix_world.translation.copy()
    # 2. parent to the pelvis bone with keep_transform (operator does
    #    the parent inverse correctly). parent_set parents the SELECTED
    #    objects to the ACTIVE object, using the armature's active bone
    #    for type='BONE' — so the ARMATURE must be active (not the ring).
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='POSE')
    rig.data.bones.active = rig.data.bones["pelvis"]
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    r = bpy.ops.object.parent_set(type='BONE', keep_transform=True)
    bpy.context.view_layer.update()
    mw_after = ob.matrix_world.translation.copy()
    rep[nm] = {
        "parent_set": str(r),
        "parent_type": ob.parent_type,
        "parent_bone": ob.parent_bone,
        "matrix_world_loc_f1": [round(v, 4) for v in mw_after],
        "matrix_world_loc_before_parent": [round(v, 4) for v in mw_before],
        "kept_transform": (mw_after - mw_before).length < 1e-6,
    }
    print(nm, "parent_set:", r, "mw f1:", [round(v, 4) for v in mw_after])

# verify: evaluated centroids + matrix_world at f1 and f63
for f in (1, 63):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for nm in ("ANUS_IAS_Ring", "ANUS_EAS_Ring", "ANUS_RimTorus", "ANUS_CanalTube"):
        ob = bpy.data.objects[nm]
        eo = ob.evaluated_get(dg)
        pts = [eo.matrix_world @ v.co for v in eo.data.vertices]
        c = Vector((sum(p.x for p in pts) / len(pts),
                    sum(p.y for p in pts) / len(pts),
                    sum(p.z for p in pts) / len(pts)))
        rep.setdefault(f"f{f}", {})[nm] = {
            "centroid_world": [round(v, 4) for v in c],
            "matrix_world_loc": [round(v, 4) for v in ob.matrix_world.translation],
        }

bpy.ops.wm.save_mainfile()
rep["saved"] = SRC
with open(OUT, "w") as fh:
    json.dump(rep, fh, indent=1)
print("PATCH DONE")
print(json.dumps(rep, indent=1))
