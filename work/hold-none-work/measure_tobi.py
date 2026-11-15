import bpy, sys, json, os

def clear():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for coll in (bpy.data.meshes, bpy.data.armatures, bpy.data.actions,
                 bpy.data.images, bpy.data.materials):
        for x in list(coll):
            try:
                coll.remove(x)
            except Exception:
                pass

clear()
bpy.ops.import_scene.gltf(filepath="/home/hatch/workspace/hold-none-work/src/Tobi_plain.glb")
out = {"meshes": [], "armatures": [], "actions": []}
for o in bpy.data.objects:
    if o.type == 'MESH':
        me = o.data
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        out["meshes"].append({"name": o.name, "verts": len(me.vertices), "tris": tris})
    elif o.type == 'ARMATURE':
        out["armatures"].append({"name": o.name, "bones": len(o.data.bones),
                                 "bone_names": [b.name for b in o.data.bones]})
for a in bpy.data.actions:
    fr = a.frame_range
    # count animated bones: fcurves grouped by bone
    bones = set()
    fcurves = []
    try:
        for layer in a.layers:
            for strip in layer.strips:
                cb = getattr(strip, "channelbag", None)
                if cb is not None:
                    fcurves.extend(cb.fcurves)
    except Exception:
        pass
    for fc in fcurves:
        dp = fc.data_path
        if dp.startswith('pose.bones["'):
            bones.add(dp.split('"')[1])
    out["actions"].append({"name": a.name, "start": fr[0], "end": fr[1],
                           "frames": fr[1] - fr[0], "animated_bones": len(bones),
                           "animated_bone_sample": sorted(bones)[:30]})
print("TOBI_JSON:" + json.dumps(out))
with open("/home/hatch/workspace/hold-none-work/measure/tobi.json", "w") as f:
    json.dump(out, f, indent=2)
print("TOBI_DONE")
