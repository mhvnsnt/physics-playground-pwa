"""Shape-key survey probe — read-only. Opens each blend, dumps shape keys,
face-bone counts and action counts to JSON. NEVER saves.
Usage: blender -b --python probe_shape_keys.py -- <batch.json> <out.json>
batch.json: [{"model": ..., "path": ..., "note": ...}, ...]
"""
import bpy, json, sys, os, re

argv = sys.argv[sys.argv.index("--") + 1:]
batch_path, out_path = argv[0], argv[1]
batch = json.load(open(batch_path))

FACE_KW = ["brow", "cheek", "eye", "iris", "pupil", "jaw", "lip", "mouth",
           "nose", "forehead", "ear", "tongue", "chin", "teeth", "nostril",
           "eyelid", "lash", "sclera", "cornea", "face"]

def classify_key(name):
    n = name.lower()
    if any(k in n for k in ("smile", "frown", "blink", "wink", "jaw", "lip",
                            "mouth", "brow", "cheek", "eye", "nose", "face",
                            "tongue", "kiss", "pout", "pucker", "o\"", "o ",
                            "grin", "sad", "happy", "angry", "surpris",
                            "squint", "raise", "lower", "close", "open")):
        # "close/open" alone is ambiguous; refined below by mesh name
        return "face?"
    return "other"

results = []
if os.path.exists(out_path):
    try:
        results = json.load(open(out_path))
    except Exception:
        results = []
done = {r["model"] for r in results}

for item in batch:
    model, path = item["model"], item["path"]
    if model in done:
        print(f"SKIP {model} already done")
        continue
    rec = {"model": model, "path": path, "note": item.get("note", ""),
           "size_mb": round(os.path.getsize(path) / 1048576, 1)}
    try:
        bpy.ops.wm.open_mainfile(filepath=path)
    except Exception as e:
        rec["error"] = f"open failed: {e}"
        results.append(rec)
        json.dump(results, open(out_path, "w"), indent=1)
        continue
    meshes = []
    total_keys = 0
    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        sk = o.data.shape_keys
        if not sk:
            continue
        keys = [kb.name for kb in sk.key_blocks]
        total_keys += len(keys)
        drivers = []
        if sk.animation_data:
            for d in sk.animation_data.drivers:
                drivers.append(d.data_path)
        meshes.append({
            "mesh": o.name,
            "verts": len(o.data.vertices),
            "key_count": len(keys),
            "keys": keys,
            "drivers": drivers,
        })
    # armatures / face bones
    arms = []
    for o in bpy.data.objects:
        if o.type != 'ARMATURE':
            continue
        bones = [b.name for b in o.pose.bones] if hasattr(o, "pose") and o.pose else []
        face_bones = [b for b in bones
                      if any(k in b.lower() for k in FACE_KW)]
        arms.append({"armature": o.name, "bones": len(bones),
                     "face_bones": len(face_bones),
                     "face_bone_names": sorted(face_bones)[:80]})
    rec["meshes_with_keys"] = len(meshes)
    rec["total_keys"] = total_keys
    rec["meshes"] = meshes
    rec["armatures"] = arms
    rec["actions"] = len(bpy.data.actions)
    rec["action_names"] = [a.name for a in bpy.data.actions][:40]
    results.append(rec)
    json.dump(results, open(out_path, "w"), indent=1)
    print(f"DONE {model}: {len(meshes)} meshes w/ keys, {total_keys} keys, "
          f"{len(arms)} armatures, {rec['actions']} actions")

print("BATCH COMPLETE")
