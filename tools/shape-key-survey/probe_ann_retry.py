"""Tolerant Ann probe: try open_mainfile; on failure, fall back to library
load of mesh datablocks only. Read-only, never saves. Prints JSON."""
import bpy, json, sys

path = "/home/hatch/workspace/browser_downloads/sess-1454347494/browser-download-20261103T011724.902650108Z-15-Ann_v1.11_Public.blend"
rec = {"model": "Ann", "path": path, "method": None}

def dump():
    out = {"meshes": [], "armatures": [], "actions": len(bpy.data.actions)}
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.data.shape_keys:
            out["meshes"].append({"mesh": o.name,
                                  "keys": [kb.name for kb in o.data.shape_keys.key_blocks]})
        if o.type == 'ARMATURE':
            out["armatures"].append({"armature": o.name,
                                     "bones": len(o.pose.bones) if o.pose else 0})
    out["total_keys"] = sum(len(m["keys"]) for m in out["meshes"])
    return out

try:
    bpy.ops.wm.open_mainfile(filepath=path)
    rec["method"] = "open_mainfile"
    rec.update(dump())
    print("ANN-OK " + json.dumps(rec)[:2000])
except Exception as e:
    print("ANN open_mainfile failed: " + str(e)[:300])
    try:
        with bpy.data.libraries.load(path, link=False) as (data_from, data_to):
            data_to.objects = [n for n in data_from.objects]
        rec["method"] = "libraries.load"
        rec.update(dump())
        print("ANN-OK " + json.dumps(rec)[:2000])
    except Exception as e2:
        rec["method"] = "failed"
        rec["error"] = str(e2)[:500]
        print("ANN-FAIL " + json.dumps(rec)[:2000])
