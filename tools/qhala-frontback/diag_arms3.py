import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/qhala-frontback-work/qhala_frontback.blend")
sc = bpy.context.scene
rig = bpy.data.objects['qhala_rig']
for fr in (1, 73):
    sc.frame_set(fr)
    print("FRAME", fr)
    for nm in ('bip_pelvis', 'bip_spine', 'bip_thigh_l', 'bip_knee_l', 'bip_foot_l', 'bip_hand_ik_l', 'bip_hand_ik_r', 'bip_UpperArm_ik_target_l', 'MCH-bip_UpperArm_ik_target_l'):
        pb = rig.pose.bones.get(nm)
        if pb:
            h = (rig.matrix_world @ pb.matrix).translation
            print(f"  {nm} loc=({pb.location.x:.3f},{pb.location.y:.3f},{pb.location.z:.3f}) world=({h.x:.3f},{h.y:.3f},{h.z:.3f})")
act = rig.animation_data.action
for layer in act.layers:
    for strip in layer.strips:
        try:
            bag = strip.channelbag()
        except Exception as e:
            print("BAG_ERR", e); continue
        for fc in bag.fcurves:
            dp = fc.data_path
            if 'hand_ik' in dp or 'UpperArm_ik_target' in dp:
                print("FC", dp, [(round(k.co[0]), round(k.co[1], 4)) for k in fc.keyframe_points])
print("DIAG3_DONE")
