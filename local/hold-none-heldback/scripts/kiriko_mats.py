import bpy, os
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend")
mesh=bpy.data.objects.get("Kiriko Mesh")
print("MESH_MATS", [m.name if m else None for m in mesh.data.materials], flush=True)
for m in mesh.data.materials:
    if not m or not m.use_nodes: continue
    for n in m.node_tree.nodes:
        if n.type=='TEX_IMAGE':
            im=n.image
            print("TEX", m.name, n.name, "image", im.name if im else None,
                  "packed", bool(im.packed_file) if im else None,
                  "filepath", im.filepath if im else None,
                  "exists", os.path.exists(bpy.path.abspath(im.filepath)) if im and im.filepath else None, flush=True)
print("ALL_IMAGES", len(bpy.data.images), "packed", sum(1 for i in bpy.data.images if i.packed_file), flush=True)
