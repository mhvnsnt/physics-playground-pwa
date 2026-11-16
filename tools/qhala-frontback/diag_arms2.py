import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/qhala-frontback-work/qhala_frontback.blend")
sc = bpy.context.scene
sc.frame_set(73)
rig = bpy.data.objects['qhala_rig']
print("ARM_CUSTOM_PROPS:")
for k in rig.keys():
    if k.startswith('_'): continue
    try: print(" ", k, "=", rig[k])
    except Exception as e: print(" ", k, "ERR", e)
for pb in rig.pose.bones:
    for k in pb.keys():
        if k.startswith('_'): continue
        if 'IK' in k or 'FK' in k or 'ik' in k.lower():
            print("BONE_PROP", pb.name, k, "=", pb[k])
# ORG constraint influences
for nm in ('ORG-bip_UpperArm_l', 'ORG-bip_lowerArm_l', 'ORG-bip_hand_l'):
    pb = rig.pose.bones.get(nm)
    if pb:
        for c in pb.constraints:
            print("ORG_CONS", nm, c.type, "influence", round(c.influence, 3), "target", c.target.name if getattr(c, 'target', None) else None, "sub", getattr(c, 'subtarget', ''))
# layered action fcurves (Blender 5.x)
act = rig.animation_data.action
print("ACTION", act.name if act else None)
if act:
    for layer in act.layers:
        for strip in layer.strips:
            ch = strip.channelbag if hasattr(strip, 'channelbag') else None
            if ch is None: continue
            for fc in ch.fcurves:
                dp = fc.data_path
                if any(s in dp for s in ('hand_ik', 'UpperArm_ik_target', 'IK_FK', 'ik_fk', 'pole', 'elbow')):
                    vals = [(round(k.co[0]), round(k.co[1], 4)) for k in fc.keyframe_points]
                    print("FC", dp, vals)
# reference body points at frame 73
from mathutils import Vector
for nm in ('bip_pelvis', 'bip_spine', 'bip_thigh_l', 'bip_knee_l', 'bip_foot_l', 'bip_collar_l', 'DEF-bip_hand_l', 'bip_hand_ik_l'):
    pb = rig.pose.bones.get(nm)
    if pb:
        h = (rig.matrix_world @ pb.matrix).translation
        print(f"REF {nm} loc=({pb.location.x:.3f},{pb.location.y:.3f},{pb.location.z:.3f}) world=({h.x:.3f},{h.y:.3f},{h.z:.3f})")
# pole target candidates
for pb in rig.pose.bones:
    if 'pole' in pb.name.lower() or 'elbow' in pb.name.lower():
        h = (rig.matrix_world @ pb.matrix).translation
        print("POLE?", pb.name, f"({h.x:.3f},{h.y:.3f},{h.z:.3f})")
print("DIAG2_DONE")
