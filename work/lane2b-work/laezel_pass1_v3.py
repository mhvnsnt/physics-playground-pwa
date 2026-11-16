"""Lane 2B Lae'zel Pass 1 v3 — RESUME of the killed 17:32 run. Do NOT re-prune.
Opens laezel_working_armfix.blend (arm-fix working copy: ForearmBend.L/R
'IK' + Hand.L/R 'Copy Rotation' muted, see laezel_armfix.json; original and
first working copy untouched), in-memory only — this script NEVER saves.
Own rig: 'BG3 Female Rig', 417 bones (the file's own rig, NOT a substitute).
Texture cap 1024 (in-memory scale-down of packed images over 1024 px, recorded).
Pass 1: EEVEE textured renders (NOT Cycles, NOT Workbench — labelled exactly),
bright plain background (Jay 12:02 rule), front + back at frame 250 AND a
front still at frame 75 (travelling segment), 480x640.
Phone GLB: REAL clip FULL frames 1-501 (12:05 correction: full source clip,
not just the 1-151 clay excerpt; 151-501 is contained in it), labelled
'REAL clip 1-501 with working-copy arm-constraint fix', JPEG textures,
force-sampled, morphs off.
Loop check: cheap fcurve evaluation at frames 1 vs 501 (no depsgraph pose
eval) — the clip is NOT claimed as a loop unless the measured first/last
difference supports it.
"""
import bpy, os, json, math
W = "/home/hatch/workspace/lane2b-work/laezel_working_armfix.blend"
bpy.ops.wm.open_mainfile(filepath=W)
for act in list(bpy.data.actions):
    if act.name != "BG3 Female Rig.001|Scene":
        try: bpy.data.actions.remove(act)
        except Exception as e: print("ACTRM", act.name, e, flush=True)
rig = bpy.data.objects["BG3 Female Rig"]
if rig.animation_data is None: rig.animation_data_create()
rig.animation_data.action = bpy.data.actions["BG3 Female Rig.001|Scene"]
mesh = bpy.data.objects["BG3 Female"]
print("MESH_DIMS", list(mesh.dimensions), "loc", list(mesh.location), flush=True)
print("RIG_BONES", len(rig.data.bones), "MESH_VG", len(mesh.vertex_groups), flush=True)
# Texture cap 1024, in-memory only
capped = []
for im in bpy.data.images:
    if im.has_data and (im.size[0] > 1024 or im.size[1] > 1024):
        w, h = im.size
        s = 1024 / max(w, h)
        try:
            im.scale(int(w * s), int(h * s)); capped.append((im.name, [w, h], list(im.size)))
        except Exception as e:
            print("CAPERR", im.name, e, flush=True)
print("TEXTURES_CAPPED_1024", len(capped), flush=True)
for c in capped: print("CAPPED", c, flush=True)
# Loop check via fcurve evaluation (cheap, no pose evaluation)
act = bpy.data.actions["BG3 Female Rig.001|Scene"]
maxdiff, ncurves = 0.0, 0
for layer in act.layers:
    for strip in layer.strips:
        for cb in strip.channelbags:
            for fc in cb.fcurves:
                try:
                    d = abs(fc.evaluate(1) - fc.evaluate(501))
                except Exception:
                    continue
                ncurves += 1
                if d > maxdiff: maxdiff = d
print("LOOPCHECK curves", ncurves, "max_abs_first_last_diff", maxdiff, flush=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 501
sc.render.fps = 30
# BRIGHT-LIGHTING RULE (Jay 2026-11-03 ~12:02): bright, well-lit, plain
# background — never dark/moody. Near-white plain world + key + fill suns.
bpy.ops.object.light_add(type='SUN', location=(3, 5, 4))
sun = bpy.context.active_object
sun.data.energy = 3.0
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
# Stills: frame 75 (travelling segment, legs moving) front, frame 250
# (upper-body segment, arms moving) front + back. Bright plain background.
for fr, tag, loc, rot in [(75, "frame75_front", (0, -3.0, 1.0), (math.radians(90), 0, 0)),
                          (250, "frame250_front", (0, -3.0, 1.0), (math.radians(90), 0, 0)),
                          (250, "frame250_back", (0, 3.0, 1.0), (math.radians(90), 0, math.radians(180)))]:
    sc.frame_set(fr)
    bpy.ops.object.camera_add(location=loc, rotation=rot)
    sc.camera = bpy.context.active_object
    sc.render.filepath = f"/home/hatch/workspace/lane2b-work/laezel_pass1_{tag}.png"
    bpy.ops.render.render(write_still=True)
    print("RENDERED", tag, os.path.getsize(sc.render.filepath), "engine=BLENDER_EEVEE (textured, NOT Cycles, NOT Workbench)", flush=True)
bpy.ops.export_scene.gltf(filepath="/home/hatch/workspace/lane2b-work/laezel_phone_full501.glb",
                          export_format='GLB', export_animations=True, export_force_sampling=True,
                          export_frame_range=True, export_nla_strips=False,
                          export_optimize_animation_size=True, export_image_format='JPEG',
                          export_morph=False, export_morph_normal=False, export_morph_tangent=False)
print("EXPORTED_GLB", os.path.getsize("/home/hatch/workspace/lane2b-work/laezel_phone_full501.glb"), flush=True)
json.dump({"capped_textures": capped, "loopcheck_curves": ncurves,
           "loopcheck_max_first_last_diff": maxdiff},
          open("/home/hatch/workspace/lane2b-work/laezel_pass1_v3_report.json", "w"), indent=1)
print("PASS1_V3_DONE", flush=True)
