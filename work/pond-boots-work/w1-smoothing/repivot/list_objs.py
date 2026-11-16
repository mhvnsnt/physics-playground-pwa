import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/models-do-top15/out/v471-pond-v10-repivot-elbow.blend")
print("OBJECTS:", sorted(o.name for o in bpy.data.objects if o.type in ("MESH", "ARMATURE")))
print("ACTIONS:", sorted(a.name for a in bpy.data.actions))
print("ACTIVE ACTION:", bpy.data.objects.get("tsuyu rig").animation_data.action.name if bpy.data.objects.get("tsuyu rig") and bpy.data.objects.get("tsuyu rig").animation_data else None)
