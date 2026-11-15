import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/real-model-demo-v2/_studio/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend")
for o in bpy.data.objects:
    if o.parent is None:
        print("TOP", o.type, o.name, flush=True)
