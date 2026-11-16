"""Lane 2B Lae'zel FINAL export — verdict-driven route (2026-11-03).
VERDICT from laezel_orig_test.glb: the SAME assignment + export params on
the ORIGINAL file reproduce motion (Scene animation: 1251 channels, 58
moving, matching the old laezel_real.glb count exactly), while sessions on
the SAVED pruned working copy evaluate static poses at every frame.
Therefore this script does NOT use laezel_working.blend for export.
It opens the ORIGINAL file, prunes objects IN-MEMORY ONLY (keep set =
the old scripts' set: BG3 Female Rig, BG3 Female, BG3 Eye Moisture),
mutes the 4 arm-constraint pins IN-MEMORY ONLY, and exports — never
saving any .blend. Original untouched; no intermediate saved copy.
Own rig: BG3 Female Rig, 417 bones. Texture cap 1024 (in-memory).
Pass 1: EEVEE textured stills, BRIGHT plain background (Jay 12:02),
frame 75 front (travelling segment) + frame 250 front/back
(upper-body segment), 480x640.
Phone GLB: REAL clip FULL 1-501 @30fps (12:05 correction), labelled
'REAL clip 1-501 with working-copy arm-constraint fix (in-memory mute:
ForearmBend.L/R IK, Hand.L/R Copy Rotation)' — the mute's effect on
motion is verified from THIS export's own GLB parse (arm channel
amplitudes + hand travel), not assumed. If this export's GLB is
static, it must NOT ship — report it as failed instead.
Loop check: fcurve evaluation at frames 1 vs 501 (cheap, no pose eval).
"""
import bpy, os, json, math

SRC = "/home/hatch/workspace/real-model-demo-v2/_laezel/Lae'zel.blend"
bpy.ops.wm.open_mainfile(filepath=SRC)
print("FINAL_SRC", SRC, flush=True)
KEEP = {"BG3 Female Rig", "BG3 Female", "BG3 Eye Moisture"}
for ob in list(bpy.data.objects):
    if ob.name not in KEEP:
        try: bpy.data.objects.remove(ob, do_unlink=True)
        except Exception as e: print("RMERR", ob.name, e, flush=True)
print("FINAL_KEPT", [o.name for o in bpy.data.objects], flush=True)
for act in list(bpy.data.actions):
    if act.name != "BG3 Female Rig.001|Scene":
        try: bpy.data.actions.remove(act)
        except Exception as e: print("ACTRM", act.name, e, flush=True)
rig = bpy.data.objects["BG3 Female Rig"]
if rig.animation_data is None: rig.animation_data_create()
rig.animation_data.action = bpy.data.actions["BG3 Female Rig.001|Scene"]
mesh = bpy.data.objects["BG3 Female"]
print("FINAL_MESH_DIMS", list(mesh.dimensions), "RIG_BONES", len(rig.data.bones), flush=True)
# Arm-constraint mute, in-memory only (recorded by name)
muted = []
for bone, cname in [("ForearmBend.L", "IK"), ("ForearmBend.R", "IK"),
                    ("Hand.L", "Copy Rotation"), ("Hand.R", "Copy Rotation")]:
    pb = rig.pose.bones.get(bone)
    c = pb.constraints.get(cname) if pb else None
    if c is not None:
        c.mute = True; muted.append((bone, cname))
        print("FINAL_MUTED", bone, cname, flush=True)
    else:
        print("FINAL_MUTE_MISSING", bone, cname, flush=True)
# Texture cap 1024, in-memory only
capped = []
for im in bpy.data.images:
    if im.has_data and (im.size[0] > 1024 or im.size[1] > 1024):
        w, h = im.size
        s = 1024 / max(w, h)
        try:
            im.scale(int(w * s), int(h * s)); capped.append((im.name, [w, h], list(im.size)))
        except Exception as e: print("CAPERR", im.name, e, flush=True)
print("FINAL_TEXTURES_CAPPED", len(capped), flush=True)
act = bpy.data.actions["BG3 Female Rig.001|Scene"]
maxdiff, ncurves = 0.0, 0
for layer in act.layers:
    for strip in layer.strips:
        for cb in strip.channelbags:
            for fc in cb.fcurves:
                try: d = abs(fc.evaluate(1) - fc.evaluate(501))
                except Exception: continue
                ncurves += 1; maxdiff = max(maxdiff, d)
print("FINAL_LOOPCHECK curves", ncurves, "max_first_last_diff", maxdiff, flush=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 501
sc.render.fps = 30
bpy.ops.object.light_add(type='SUN', location=(3, 5, 4))
bpy.context.active_object.data.energy = 3.0
bpy.ops.object.light_add(type='SUN', location=(-3, -5, 4))
bpy.context.active_object.data.energy = 1.5
world = bpy.data.worlds.new("L2B_World")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.95, 0.95, 0.95, 1.0)
    bg.inputs[1].default_value = 1.0
sc.world = world
sc.render.engine = 'BLENDER_EEVEE'
sc.eevee.taa_render_samples = 16
sc.render.resolution_x, sc.render.resolution_y = 480, 640
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
for fr, tag, loc, rot in [(75, "frame75_front", (0, -3.0, 1.0), (math.radians(90), 0, 0)),
                          (250, "frame250_front", (0, -3.0, 1.0), (math.radians(90), 0, 0)),
                          (250, "frame250_back", (0, 3.0, 1.0), (math.radians(90), 0, math.radians(180)))]:
    sc.frame_set(fr)
    bpy.ops.object.camera_add(location=loc, rotation=rot)
    sc.camera = bpy.context.active_object
    sc.render.filepath = f"/home/hatch/workspace/lane2b-work/laezel_pass1_{tag}.png"
    bpy.ops.render.render(write_still=True)
    print("FINAL_RENDERED", tag, os.path.getsize(sc.render.filepath),
          "engine=BLENDER_EEVEE (textured, NOT Cycles, NOT Workbench)", flush=True)
bpy.ops.export_scene.gltf(filepath="/home/hatch/workspace/lane2b-work/laezel_phone_full501.glb",
                          export_format='GLB', export_animations=True, export_force_sampling=True,
                          export_frame_range=True, export_nla_strips=False,
                          export_optimize_animation_size=True, export_image_format='JPEG',
                          export_morph=False, export_morph_normal=False, export_morph_tangent=False)
print("FINAL_EXPORTED_GLB", os.path.getsize("/home/hatch/workspace/lane2b-work/laezel_phone_full501.glb"), flush=True)
json.dump({"muted_constraints": muted, "capped_textures": capped,
           "loopcheck_curves": ncurves, "loopcheck_max_first_last_diff": maxdiff},
          open("/home/hatch/workspace/lane2b-work/laezel_export_final_report.json", "w"), indent=1)
print("FINAL_DONE", flush=True)
