# check_original.py — run AFTER a download lands, before any conversion.
# Usage: blender -b -noaudio --python check_original.py -- <file.blend>
# Loads the original as-is (no-regeneration rule), reports meshes, armatures,
# bones, images, shapekeys, actions. Writes <file>.check.json next to the file.
import bpy, sys, json, os
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
path = argv[0] if argv else ""
bpy.ops.wm.open_mainfile(filepath=path)
meshes, arms, imgs, keys, acts = [], [], [], [], []
for o in bpy.data.objects:
    if o.type == 'MESH':
        meshes.append({"name": o.name, "verts": len(o.data.vertices), "polys": len(o.data.polygons)})
    if o.type == 'ARMATURE':
        arms.append({"name": o.name, "bones": len(o.data.bones)})
for i in bpy.data.images:
    imgs.append({"name": i.name, "packed": bool(i.packed_file), "size": list(i.size)})
for m in bpy.data.meshes:
    if m.shape_keys:
        keys.append({"mesh": m.name, "shapekeys": len(m.shape_keys.key_blocks)})
for a in bpy.data.actions:
    acts.append({"name": a.name, "frames": (a.frame_range[1] - a.frame_range[0]) if a.frame_range else 0})
out = {"file": path, "bytes": os.path.getsize(path), "meshes": meshes, "armatures": arms, "images": imgs, "shapekeys": keys, "actions": acts}
with open(path + ".check.json", "w") as f:
    json.dump(out, f, indent=2)
print("CHECK_OK", json.dumps(out)[:2000])
