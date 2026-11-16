import bpy, os
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.expanduser("~/workspace/hold-none-work/phone-glbs/kiriko_phone.glb"))
print("OBJECTS:")
for o in bpy.data.objects:
    print(" ", o.type, o.name, "parent:", o.parent.name if o.parent else None)
print("ACTIONS:", [(a.name, int(a.frame_range[0]), int(a.frame_range[1])) for a in bpy.data.actions])
print("MESHES:", [(m.name, len(m.polygons), len(m.vertices)) for m in bpy.data.meshes])
print("ARMATURES:", [(a.name, len(a.bones)) for a in bpy.data.armatures])
print("IMAGES:", [(i.name, i.size[:]) for i in bpy.data.images][:20])
for o in bpy.data.objects:
    if o.animation_data:
        print("ANIMDATA", o.name, o.animation_data.action.name if o.animation_data.action else None, len(o.animation_data.nla_tracks) if o.animation_data.nla_tracks else 0)
