import bpy, json, os, math
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/lane2b-work/laezel_working.blend")
# prune actions to the one real clip
for act in list(bpy.data.actions):
    if act.name != "BG3 Female Rig.001|Scene":
        try: bpy.data.actions.remove(act)
        except Exception as e: print("ACTRM", act.name, e)
rig = bpy.data.objects["BG3 Female Rig"]
if rig.animation_data is None: rig.animation_data_create()
rig.animation_data.action = bpy.data.actions["BG3 Female Rig.001|Scene"]
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 501
sc.render.fps = 30
# bbox for framing
mesh = bpy.data.objects["BG3 Female"]
dims = mesh.dimensions
print("MESH_DIMS", list(dims), "loc", list(mesh.location), flush=True)
# loop check: sample a spine-ish bone at frames 1, 250, 501 via pose after frame_set (depsgraph may be heavy; do cheap: read fcurve for root-ish bone)
act = bpy.data.actions["BG3 Female Rig.001|Scene"]
# find fcurves mentioning root/pelvis/spine/hips
for layer in act.layers:
    for strip in layer.strips:
        for cb in strip.channelbags:
            for fc in cb.fcurves:
                if any(k in fc.data_path.lower() for k in ("root","pelvis","hips","spine.001")):
                    ks=[(round(k.co[0],1), round(k.co[1],4)) for k in fc.keyframe_points]
                    print("FC", fc.data_path, "nkeys", len(ks), "first", ks[:2], "last", ks[-2:], flush=True)
                    break
# camera + light (working copy has none after prune); render two sides, facing unknown
bpy.ops.object.light_add(type='SUN', location=(3, 5, 4))
sc.world = bpy.data.worlds.new("W") if not bpy.data.worlds else bpy.data.worlds[0]
sc.render.engine = 'BLENDER_EEVEE'
sc.eevee.taa_render_samples = 16
sc.render.resolution_x, sc.render.resolution_y = 480, 640
sc.render.resolution_percentage = 100
sc.frame_set(250)
sc.render.image_settings.file_format = 'PNG'
import math
for tag, loc, rot in [("front", (0, -3.0, 1.0), (math.radians(90), 0, 0)), ("back", (0, 3.0, 1.0), (math.radians(90), 0, math.radians(180)))]:
    bpy.ops.object.camera_add(location=loc, rotation=rot)
    sc.camera = bpy.context.active_object
    sc.render.filepath = f"/home/hatch/workspace/lane2b-work/laezel_pass1_frame250_{tag}.png"
    bpy.ops.render.render(write_still=True)
    print("RENDERED", tag, os.path.getsize(sc.render.filepath), flush=True)
# GLB full clip, JPEG textures
bpy.ops.export_scene.gltf(filepath="/home/hatch/workspace/lane2b-work/laezel_phone_full151.glb", export_format='GLB', export_animations=True, export_force_sampling=True, export_frame_range=True, export_nla_strips=False, export_optimize_animation_size=True, export_image_format='JPEG', export_morph=False, export_morph_normal=False, export_morph_tangent=False)
print("EXPORTED_GLB", os.path.getsize("/home/hatch/workspace/lane2b-work/laezel_phone_full151.glb"), flush=True)
