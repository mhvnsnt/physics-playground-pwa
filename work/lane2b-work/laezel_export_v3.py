# Lae'zel export v3: fixes the v2 OOM (exit 137) two ways.
#  1. Orphan purge after pruning: v2 kept pruned-away hair/clothing meshes,
#     unused materials and 79 unused images' packed bytes in RAM.
#  2. Repoint at 1024-capped copies (textures1024/, PIL-downscaled from the
#     file's own unpacked textures: source max 8192 for GTY tiles, 4096 typical,
#     2048 head maps) instead of full-res files, so the exporter never loads
#     8192/4096px pixels. This IS the texture-cap-1024 step, labelled as such.
# Same otherwise as v2: original file, in-memory only, arm mute, 1-501 @30fps,
# image format AUTO (tattoo PNG alpha preserved), morphs off, force sampling.
import bpy, os, json
SRC = "/home/hatch/workspace/real-model-demo-v2/_laezel/Lae'zel.blend"
TEXDIR = "/home/hatch/workspace/real-model-demo-v2/_laezel/textures1024"
TEXDIR_FULL = "/home/hatch/workspace/real-model-demo-v2/_laezel/textures"
OUT = "/home/hatch/workspace/lane2b-work/laezel_phone_full501.glb"
bpy.ops.wm.open_mainfile(filepath=SRC)
KEEP = {"BG3 Female Rig", "BG3 Female", "BG3 Eye Moisture"}
for ob in list(bpy.data.objects):
    if ob.name not in KEEP:
        try: bpy.data.objects.remove(ob, do_unlink=True)
        except Exception as e: print("RMERR", ob.name, e, flush=True)
for act in list(bpy.data.actions):
    if act.name != "BG3 Female Rig.001|Scene":
        try: bpy.data.actions.remove(act)
        except Exception as e: print("ACTRM", act.name, e, flush=True)
rig = bpy.data.objects["BG3 Female Rig"]
if rig.animation_data is None: rig.animation_data_create()
rig.animation_data.action = bpy.data.actions["BG3 Female Rig.001|Scene"]
def counts():
    return {"objects": len(bpy.data.objects), "meshes": len(bpy.data.meshes),
            "materials": len(bpy.data.materials), "images": len(bpy.data.images),
            "actions": len(bpy.data.actions), "armatures": len(bpy.data.armatures)}
print("COUNTS_BEFORE_PURGE", counts(), flush=True)
counts_before = counts()
try:
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
    print("PURGED", flush=True)
except Exception as e:
    print("PURGE_FAIL", repr(e), flush=True)
counts_after = counts()
print("COUNTS_AFTER_PURGE", counts_after, flush=True)
muted = []
for bone, cname in [("ForearmBend.L", "IK"), ("ForearmBend.R", "IK"),
                    ("Hand.L", "Copy Rotation"), ("Hand.R", "Copy Rotation")]:
    pb = rig.pose.bones.get(bone)
    c = pb.constraints.get(cname) if pb else None
    if c is not None:
        c.mute = True; muted.append((bone, cname)); print("MUTED", bone, cname, flush=True)
used = {}
for ob in bpy.data.objects:
    if ob.name in KEEP and ob.type == 'MESH':
        for m in ob.data.materials:
            if not m or not m.node_tree: continue
            for n in m.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image is not None:
                    used[n.image.name] = n.image
repointed, missing, fullres_fallback = [], [], []
for name, im in sorted(used.items()):
    base = os.path.basename(im.filepath) if im.filepath else name
    if im.source == 'TILED':
        tiles_ok = all(os.path.exists(os.path.join(TEXDIR, base.replace('<UDIM>', str(t))))
                       for t in (1001, 1002, 1003))
        if tiles_ok:
            im.filepath = os.path.join(TEXDIR, base)
            repointed.append((name, im.filepath)); print("REPOINT_UDIM1024", name, flush=True)
        else:
            missing.append((name, base)); print("REPOINT_MISSING_UDIM", name, base, flush=True)
    else:
        cand = os.path.join(TEXDIR, base)
        if os.path.exists(cand):
            im.filepath = cand
            repointed.append((name, cand)); print("REPOINT1024", name, flush=True)
        else:
            full = os.path.join(TEXDIR_FULL, base)
            if os.path.exists(full):
                im.filepath = full
                fullres_fallback.append((name, full)); print("REPOINT_FULLRES_FALLBACK", name, flush=True)
            else:
                missing.append((name, base)); print("REPOINT_MISSING", name, base, flush=True)
print("REPOINT_SUMMARY used", len(used), "repointed1024", len(repointed),
      "fullres_fallback", len(fullres_fallback), "missing", len(missing), flush=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 501
sc.render.fps = 30
bpy.ops.export_scene.gltf(filepath=OUT,
                          export_format='GLB', export_animations=True, export_force_sampling=True,
                          export_frame_range=True, export_nla_strips=False,
                          export_optimize_animation_size=True, export_image_format='AUTO',
                          export_morph=False, export_morph_normal=False, export_morph_tangent=False)
print("EXPORTED_V3", os.path.getsize(OUT), flush=True)
json.dump({"muted": muted, "counts_before_purge": counts_before,
           "counts_after_purge": counts_after,
           "fullres_fallback": fullres_fallback, "missing": missing},
          open("/home/hatch/workspace/lane2b-work/laezel_export_v3_report.json", "w"), indent=1)
print("EXPORT_V3_DONE", flush=True)
