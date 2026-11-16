import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/qhala-complete-100/qhala_pass2_work.blend")
rig=bpy.data.objects['qhala_rig']
for act in bpy.data.actions:
    print("ACTION",act.name,"fcurves",len(act.fcurves))
    for fc in act.fcurves[:20]:
        print("  ",fc.data_path, fc.array_index, [(kp.co[0],round(kp.co[1],4)) for kp in fc.keyframe_points])
for bname in ['hips','head','bip_UpperArm_ik_target_l','bip_hip_ik_target_l']:
    pb=rig.pose.bones[bname]
    print(bname,"rot_mode",pb.rotation_mode,"loc",tuple(round(x,4) for x in pb.location),"rot_euler",tuple(round(x,4) for x in pb.rotation_euler),"rot_quat",tuple(round(x,4) for x in pb.rotation_quaternion))
    print("  constraints",[(c.type,c.name) for c in pb.constraints])
    print("  parent",pb.parent.name if pb.parent else None)
# evaluate at 37
bpy.context.scene.frame_set(37)
for bname in ['hips','head','bip_UpperArm_ik_target_l']:
    pb=rig.pose.bones[bname]
    print("F37",bname,"loc",tuple(round(x,4) for x in pb.location),"rot_euler",tuple(round(x,4) for x in pb.rotation_euler))
# mesh displacement: evaluated depsgraph
import math
dg=bpy.context.evaluated_depsgraph_get()
body=bpy.data.objects['qhala_body'].evaluated_get(dg)
print("F37 body evaluated verts sample", [tuple(round(c,3) for c in body.data.vertices[i].co) for i in [0,1000,5000]])
bpy.context.scene.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
body=bpy.data.objects['qhala_body'].evaluated_get(dg)
print("F1 body evaluated verts sample", [tuple(round(c,3) for c in body.data.vertices[i].co) for i in [0,1000,5000]])
