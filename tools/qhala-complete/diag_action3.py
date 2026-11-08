import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/qhala-complete-100/qhala_pass2_work.blend")
rig=bpy.data.objects['qhala_rig']
print("rig animation_data action:", rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None)
for bname in ['hips','head','bip_UpperArm_ik_target_l','bip_hip_ik_target_l']:
    pb=rig.pose.bones[bname]
    print(bname,"rot_mode",pb.rotation_mode,"loc",tuple(round(x,4) for x in pb.location),"rot_euler",tuple(round(x,4) for x in pb.rotation_euler))
    print("  constraints",[(c.type,c.name) for c in pb.constraints],"parent",pb.parent.name if pb.parent else None)
bpy.context.scene.frame_set(37)
for bname in ['hips','head','bip_UpperArm_ik_target_l']:
    pb=rig.pose.bones[bname]
    print("F37",bname,"loc",tuple(round(x,4) for x in pb.location),"rot_euler",tuple(round(x,4) for x in pb.rotation_euler),"matrix_basis_loc",tuple(round(x,4) for x in pb.matrix_basis.translation))
# shapekey values at 37
for oname, kbname in [('qhala_head','blink'),('qhala_head','smile')]:
    o=bpy.data.objects[oname]; kb=o.data.shape_keys.key_blocks[kbname]
    print("F37 sk",oname,kbname,kb.value)
