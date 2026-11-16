import bpy, sys
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/browser_downloads/sess-1062573267/browser-download-20261103T175113.252892865Z-0-AnalHook_V1.0.0.blend")
for o in bpy.data.objects:
    print("OBJ", o.type, o.name)
for m in bpy.data.meshes:
    print("MESH", m.name, len(m.vertices), len(m.polygons))
for img in bpy.data.images:
    print("IMG", img.name, img.size[0], img.size[1], img.has_data)
for mat in bpy.data.materials:
    print("MAT", mat.name)
