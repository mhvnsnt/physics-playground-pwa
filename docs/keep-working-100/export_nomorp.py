import bpy, os, sys
argv = sys.argv[sys.argv.index("--")+1:]
src, out, label = argv[0], argv[1], argv[2]
print("EXPORT", label, src, "->", out, "(morphs OFF for phone copy)")
bpy.ops.wm.open_mainfile(filepath=src)
for o in list(bpy.data.objects):
    if o.name.startswith("WGT") or o.name.startswith("WDGT"):
        try: bpy.data.objects.remove(o, do_unlink=True)
        except Exception: pass
for o in bpy.data.objects:
    if o.type=='MESH':
        print("MESH", o.name, len(o.data.vertices) if o.data else 0, "shapekeys", len(o.data.shape_keys.key_blocks) if o.data and o.data.shape_keys else 0)
print("IMAGES", len(bpy.data.images))
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=True, export_apply=True, export_materials='EXPORT', use_selection=False, export_morph=False, export_morph_normal=False, export_morph_tangent=False, export_animations=False)
print("EXPORTED", out, os.path.getsize(out))
