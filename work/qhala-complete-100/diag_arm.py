import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/qhala-complete-100/qhala_pass2_work.blend")
rig=bpy.data.objects['qhala_rig']
bpy.context.scene.frame_set(37)
for b in ['bip_UpperArm_ik_target_l','bip_UpperArm_ik_target_r','head','hips']:
    pb=rig.pose.bones[b]; print("F37",b,tuple(round(x,3) for x in pb.location),tuple(round(x,3) for x in pb.rotation_euler))
