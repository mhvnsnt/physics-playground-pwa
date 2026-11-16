import bpy, sys, json, os

path = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=path)

out = {}
out["file"] = path
out["blender_version"] = ".".join(str(x) for x in bpy.app.version)
out["objects_total"] = len(bpy.data.objects)
meshes = []
for ob in bpy.data.objects:
    if ob.type == "MESH":
        sk = 0
        sk_names = []
        if ob.data.shape_keys and ob.data.shape_keys.key_blocks:
            sk_names = [k.name for k in ob.data.shape_keys.key_blocks]
            sk = len(sk_names)
        meshes.append({
            "name": ob.name, "verts": len(ob.data.vertices),
            "materials": [m.name if m else None for m in ob.data.materials],
            "shape_keys": sk, "shape_key_names_sample": sk_names[:40],
            "modifiers": [(m.type, m.name) for m in ob.modifiers],
        })
out["meshes"] = meshes
out["mesh_count"] = len(meshes)

arms = []
for ob in bpy.data.objects:
    if ob.type == "ARMATURE":
        bones = ob.data.bones
        names = [b.name for b in bones]
        face = [n for n in names if any(k in n.lower() for k in
                ("lip", "jaw", "brow", "eye", "cheek", "nose", "mouth", "tongue", "eyelid", "lash", "chin", "face"))]
        tongue = [n for n in names if "tongue" in n.lower()]
        jiggle = [n for n in names if any(k in n.lower() for k in ("jiggle", "wiggle", "spring", "breast", "boob", "butt", "belly"))]
        arms.append({
            "name": ob.name, "bone_count": len(bones),
            "pose_bone_count": len(ob.pose.bones) if ob.pose else 0,
            "face_bone_count": len(face), "face_bones": face[:80],
            "tongue_bones": tongue,
            "jiggle_like_bones": jiggle[:40],
            "bone_names_sample": names[:60],
        })
out["armatures"] = arms

acts = []
for a in bpy.data.actions:
    try:
        fr = a.frame_range
    except Exception:
        fr = [None, None]
    acts.append({"name": a.name, "frame_start": fr[0], "frame_end": fr[1],
                 "fcurves": len(a.fcurves) if hasattr(a, "fcurves") else 0,
                 "users": a.users})
out["actions"] = acts

out["materials"] = sorted([m.name for m in bpy.data.materials])
out["images"] = [{"name": i.name, "size": (i.size[0], i.size[1]), "packed": bool(i.packed_file),
                  "filepath": i.filepath} for i in bpy.data.images]
out["pose_libraries"] = []
for ob in bpy.data.objects:
    if ob.type == "ARMATURE" and ob.pose_library:
        lib = ob.pose_library
        poses = []
        try:
            poses = [p.name for p in lib.pose_markers]
        except Exception:
            pass
        out["pose_libraries"].append({"armature": ob.name, "library": lib.name,
                                      "markers": poses})
# Blender 4.x pose assets live in asset library; list pose assets in file
pose_assets = []
for a in bpy.data.actions:
    if a.asset_data is not None:
        pose_assets.append(a.name)
out["asset_actions"] = pose_assets
# text blocks / drivers summary
out["text_blocks"] = [t.name for t in bpy.data.texts]
out["collections"] = [c.name for c in bpy.data.collections]
# NLA strips (posed clips stored on objects)
nla = []
for ob in bpy.data.objects:
    if ob.animation_data and ob.animation_data.nla_tracks:
        for tr in ob.animation_data.nla_tracks:
            for st in tr.strips:
                nla.append({"object": ob.name, "track": tr.name, "strip": st.name,
                            "action": st.action.name if st.action else None,
                            "frame_start": st.frame_start, "frame_end": st.frame_end})
out["nla_strips"] = nla
# drivers count per object type
out["driver_count"] = sum(len(ob.animation_data.drivers) for ob in bpy.data.objects
                          if ob.animation_data and ob.animation_data.drivers)

print("===ROKU_INVENTORY_JSON_START===")
print(json.dumps(out, indent=1, default=str))
print("===ROKU_INVENTORY_JSON_END===")
