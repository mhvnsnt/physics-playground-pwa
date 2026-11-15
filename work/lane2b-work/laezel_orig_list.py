import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/real-model-demo-v2/_laezel/Lae'zel.blend")
print("ORIG_OBJECTS", len(bpy.data.objects), flush=True)
for o in bpy.data.objects:
    extra = ""
    if o.type == 'ARMATURE':
        extra = f" bones={len(o.data.bones)} action={(o.animation_data.action.name if o.animation_data and o.animation_data.action else None)}"
    if o.type == 'MESH':
        mods = [(m.type, getattr(m, 'object', None).name if getattr(m, 'object', None) else None) for m in o.modifiers if m.type == 'ARMATURE']
        extra = f" verts={len(o.data.vertices)} vg={len(o.vertex_groups)} arm_mods={mods}"
    print("ORIG_OBJ", o.type, repr(o.name), extra, flush=True)
print("ORIG_ACTIONS", len(bpy.data.actions), flush=True)
for a in bpy.data.actions:
    print("ORIG_ACT", repr(a.name), list(a.frame_range), flush=True)
print("ORIG_DONE", flush=True)
