# Export-only split of laezel_export_final.py (renders run separately after).
# Same route: original file, in-memory prune, in-memory arm mute, fps 30, 1-501, JPEG, cap 1024.
import bpy, os, json
SRC = "/home/hatch/workspace/real-model-demo-v2/_laezel/Lae'zel.blend"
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
capped = []
for im in bpy.data.images:
    if im.has_data and (im.size[0] > 1024 or im.size[1] > 1024):
        w, h = im.size; s = 1024 / max(w, h)
        try: im.scale(int(w * s), int(h * s)); capped.append((im.name, [w, h], list(im.size)))
        except Exception as e: print("CAPERR", im.name, e, flush=True)
print("IMAGES", len(bpy.data.images), "CAPPED", len(capped), flush=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 501
sc.render.fps = 30
bpy.ops.export_scene.gltf(filepath="/home/hatch/workspace/lane2b-work/laezel_phone_full501.glb",
                          export_format='GLB', export_animations=True, export_force_sampling=True,
                          export_frame_range=True, export_nla_strips=False,
                          export_optimize_animation_size=True, export_image_format='JPEG',
                          export_morph=False, export_morph_normal=False, export_morph_tangent=False)
print("EXPORTED_ONLY", os.path.getsize("/home/hatch/workspace/lane2b-work/laezel_phone_full501.glb"), flush=True)
json.dump({"muted": muted, "capped": capped, "images": len(bpy.data.images)},
          open("/home/hatch/workspace/lane2b-work/laezel_export_only_report.json", "w"), indent=1)
print("EXPORT_ONLY_DONE", flush=True)
