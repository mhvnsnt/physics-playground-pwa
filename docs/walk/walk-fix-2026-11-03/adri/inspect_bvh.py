import bpy, sys
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/walk-fix-2026-11-03/adri/adri_work.blend")
print("ARMS", [(o.name, o.type) for o in bpy.data.objects if o.type=='ARMATURE'])
adri = [o for o in bpy.data.objects if o.type=='ARMATURE' and 'Adri' in o.name][0]
print("ADRI_ARM", adri.name, len(adri.data.bones))
fk=[b.name for b in adri.data.bones if '_fk.' in b.name or b.name in ('hips','torso','chest','neck','head')]
print("FK", fk)
bpy.ops.import_anim.bvh(filepath="/home/hatch/workspace/walk-fix-2026-11-03/open-pack/07_01.bvh")
print("ARMS_AFTER", [(o.name, o.type) for o in bpy.data.objects if o.type=='ARMATURE'])
bvh=[o for o in bpy.data.objects if o.type=='ARMATURE' and o is not adri][0]
print("BVH_ARM", bvh.name, [b.name for b in bvh.data.bones])
print("BVH_ACTION", bvh.animation_data.action.name if bvh.animation_data and bvh.animation_data.action else None)
sc=bpy.context.scene
print("FRAME_RANGE", sc.frame_start, sc.frame_end)
for f in (1,2,30,60):
    sc.frame_set(f)
    print("FRAME", f, "BVH_Hips_loc", tuple(round(v,3) for v in bvh.pose.bones['Hips'].location), "BVH_Hips_rot", tuple(round(v,3) for v in bvh.pose.bones['Hips'].rotation_euler))
    print("  LUpLeg rot", tuple(round(v,3) for v in bvh.pose.bones['LeftUpLeg'].rotation_euler), "LArm rot", tuple(round(v,3) for v in bvh.pose.bones['LeftArm'].rotation_euler))
