# Lae'zel export v2: fixes the v1 failure (UDIM tiles missing on disk).
# Route: original file, in-memory prune to 3 objects, in-memory arm mute,
# repoint kept-material images at the unpacked on-disk copies in
#   real-model-demo-v2/_laezel/textures/  (extracted from the file's OWN packed data,
#   local only, original .blend never saved/modified),
# frames 1-501 @30fps, image format AUTO (keeps PNG alpha for tattoo decals;
# forced JPEG would drop tattoo alpha), morphs off, force sampling, optimize.
# Texture cap 1024 is applied POST-HOC to the GLB (PIL downscale), NOT in Blender:
# the v1 "CAPPED 0" line was a lazy-load artifact (has_data False before any size
# read); real textures include 4096px images. No in-Blender cap claim is made here.
import bpy, os, json
SRC = "/home/hatch/workspace/real-model-demo-v2/_laezel/Lae'zel.blend"
TEXDIR = "/home/hatch/workspace/real-model-demo-v2/_laezel/textures"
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
muted = []
for bone, cname in [("ForearmBend.L", "IK"), ("ForearmBend.R", "IK"),
                    ("Hand.L", "Copy Rotation"), ("Hand.R", "Copy Rotation")]:
    pb = rig.pose.bones.get(bone)
    c = pb.constraints.get(cname) if pb else None
    if c is not None:
        c.mute = True; muted.append((bone, cname)); print("MUTED", bone, cname, flush=True)
# Repoint kept-material images at on-disk unpacked copies.
used = {}
for ob in bpy.data.objects:
    if ob.name in KEEP and ob.type == 'MESH':
        for m in ob.data.materials:
            if not m or not m.node_tree: continue
            for n in m.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image is not None:
                    used[n.image.name] = n.image
repointed, missing = [], []
for name, im in sorted(used.items()):
    base = os.path.basename(im.filepath) if im.filepath else name
    if im.source == 'TILED':
        # filepath pattern like .../UDIM/GTY_<UDIM>.jpg -> textures/GTY_<UDIM>.jpg
        pat = base
        cand = os.path.join(TEXDIR, pat)
        # check tiles exist
        tiles_ok = all(os.path.exists(os.path.join(TEXDIR, pat.replace('<UDIM>', str(t))))
                       for t in (1001, 1002, 1003))
        if tiles_ok:
            im.filepath = cand
            repointed.append((name, cand)); print("REPOINT_UDIM", name, "->", cand, flush=True)
        else:
            missing.append((name, cand)); print("REPOINT_MISSING_UDIM", name, cand, flush=True)
    else:
        cand = os.path.join(TEXDIR, base)
        if os.path.exists(cand):
            im.filepath = cand
            repointed.append((name, cand)); print("REPOINT", name, "->", cand, flush=True)
        else:
            # fall back: unpack this image's own packed data, then repoint
            if im.packed_file is not None:
                try:
                    im.unpack(method='USE_LOCAL')
                    if os.path.exists(cand):
                        im.filepath = cand
                        repointed.append((name, cand)); print("REPOINT_AFTER_UNPACK", name, "->", cand, flush=True)
                    else:
                        missing.append((name, cand)); print("REPOINT_MISSING_AFTER_UNPACK", name, cand, flush=True)
                except Exception as e:
                    missing.append((name, str(e))); print("REPOINT_UNPACK_FAIL", name, e, flush=True)
            else:
                missing.append((name, cand)); print("REPOINT_MISSING_NOPACK", name, cand, flush=True)
print("REPOINT_SUMMARY used", len(used), "repointed", len(repointed), "missing", len(missing), flush=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 501
sc.render.fps = 30
bpy.ops.export_scene.gltf(filepath=OUT,
                          export_format='GLB', export_animations=True, export_force_sampling=True,
                          export_frame_range=True, export_nla_strips=False,
                          export_optimize_animation_size=True, export_image_format='AUTO',
                          export_morph=False, export_morph_normal=False, export_morph_tangent=False)
print("EXPORTED_V2", os.path.getsize(OUT), flush=True)
json.dump({"muted": muted, "used": sorted(used.keys()), "repointed": repointed, "missing": missing},
          open("/home/hatch/workspace/lane2b-work/laezel_export_v2_report.json", "w"), indent=1)
print("EXPORT_V2_DONE", flush=True)
