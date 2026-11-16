import bpy, json, os, sys
p = "/home/hatch/workspace/lane2b-work/laezel_working.blend"
bpy.ops.wm.open_mainfile(filepath=p)
res = {"file": p, "size": os.path.getsize(p), "objects": [], "materials": [], "images": [], "actions": []}
for ob in bpy.data.objects:
    d = {"name": ob.name, "type": ob.type}
    if ob.type == 'ARMATURE':
        d["bones"] = len(ob.data.bones)
        d["pose_bones"] = len(ob.pose.bones)
    if ob.type == 'MESH':
        d["verts"] = len(ob.data.vertices); d["polys"] = len(ob.data.polygons)
        d["mats"] = [m.name if m else None for m in ob.data.materials]
        d["vg_count"] = len(ob.vertex_groups)
    res["objects"].append(d)
    print("OBJ", d, flush=True)
for m in bpy.data.materials:
    res["materials"].append({"name": m.name})
for im in bpy.data.images:
    d = {"name": im.name, "packed": bool(im.packed_file), "size": list(im.size), "has_data": bool(im.has_data), "source": im.source}
    res["images"].append(d)
print("IMAGES", len(res["images"]), "packed", sum(1 for i in res["images"] if i["packed"]),
      "over1024", sum(1 for i in res["images"] if i["size"][0] > 1024 or i["size"][1] > 1024), flush=True)
for i in res["images"]:
    print("IMG", i, flush=True)
for act in bpy.data.actions:
    try: fr = list(act.frame_range)
    except Exception: fr = [0, 0]
    n = 0
    try:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags: n += len(cb.fcurves)
    except Exception as e: n = -1
    res["actions"].append({"name": act.name, "frame_range": fr, "fcurves": n})
    print("ACT", res["actions"][-1], flush=True)
rig = bpy.data.objects.get("BG3 Female Rig")
if rig and rig.animation_data and rig.animation_data.action:
    print("RIGACTION", rig.animation_data.action.name, flush=True)
json.dump(res, open("/home/hatch/workspace/lane2b-work/laezel_working_verify.json", "w"), indent=1)
print("VERIFY_DONE", flush=True)
