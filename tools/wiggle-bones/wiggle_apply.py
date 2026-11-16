import bpy, json, os
bpy.ops.preferences.addon_enable(module='wiggle_2')
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/rigify-finish-work/golden-thumbs-rigify-finished.blend")
rig=bpy.data.objects.get('rig') or next(o for o in bpy.data.objects if o.type=='ARMATURE')
print("rig:", rig.name, "pose bones:", len(rig.pose.bones))
bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='POSE')
set_ok=[]
for name in ['DEF-spine','DEF-spine.001','DEF-thigh.L','DEF-thigh.R']:
    pb=rig.pose.bones.get(name)
    if pb and hasattr(pb,'wiggle_tail'):
        pb.wiggle_tail=True; set_ok.append(name)
print("wiggle_tail set on:", set_ok)
# check scene wiggle collection exists
print("scene has wiggle:", hasattr(bpy.context.scene,'wiggle'))
bpy.ops.object.mode_set(mode='OBJECT')
out="/home/hatch/workspace/rigify-finish-work/wiggle_apply_result.json"
json.dump({"rig":rig.name,"wiggle_tail_set":set_ok,"scene_wiggle":hasattr(bpy.context.scene,'wiggle')}, open(out,'w'), indent=2)
print("WIGGLE_APPLY_DONE", set_ok)
