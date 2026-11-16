import bpy, os, sys
# usage: blender -b --python export_generic.py -- <blend> <out> <label>
argv = sys.argv[sys.argv.index("--")+1:]
src, out, label = argv[0], argv[1], argv[2]
print("EXPORT", label, src, "->", out)
bpy.ops.wm.open_mainfile(filepath=src)
# drop widget/control helper objects that are not part of the character
for o in list(bpy.data.objects):
    if o.name.startswith("WGT") or o.name.startswith("WDGT") or o.name.startswith("WGT-"):
        try: bpy.data.objects.remove(o, do_unlink=True)
        except Exception as e: print("skip remove", o.name, e)
meshes = [(o.name, len(o.data.vertices) if o.type=='MESH' and o.data else 0) for o in bpy.data.objects if o.type=='MESH']
print("MESHES", len(meshes), meshes[:20])
print("IMAGES", len(bpy.data.images), "ARMATURES", [o.name for o in bpy.data.objects if o.type=='ARMATURE'][:5])
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=True, export_apply=True, export_materials='EXPORT', use_selection=False)
print("EXPORTED", out, os.path.getsize(out))
