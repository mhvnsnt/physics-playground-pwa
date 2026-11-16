import bpy, os, json
W = "/home/hatch/workspace/blender-top3-work"
EXP = os.path.join(W, "exports")
out = {}

def report(tag):
    meshes, arms = [], []
    for o in bpy.data.objects:
        if o.type == 'MESH':
            # triangulated count: sum over polygons (n-2 tris)
            tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
            meshes.append({"name": o.name, "verts": len(o.data.vertices),
                           "polys": len(o.data.polygons), "tris": tris})
        if o.type == 'ARMATURE':
            arms.append({"name": o.name, "bones": len(o.data.bones)})
    out[tag] = {"meshes": meshes, "armatures": arms}
    print(tag, "MESHES", [(m["name"], m["verts"], m["tris"]) for m in meshes][:6])
    print(tag, "ARMS", arms)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(EXP, "golden-thumbs-rigified.fbx"))
report("fbx_reimport")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(EXP, "golden-thumbs-rigified.glb"))
report("glb_reimport")
with open(os.path.join(W, "verify_exports.json"), "w") as f:
    json.dump(out, f, indent=2)
print("VERIFY_JSON_WRITTEN")
