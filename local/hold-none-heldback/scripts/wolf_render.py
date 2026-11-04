import bpy, os
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/hold-none-work/held-back/wolf_werewolf_rigged.blend")
sc=bpy.context.scene
sc.render.engine='BLENDER_EEVEE'
sc.render.resolution_x=480; sc.render.resolution_y=270; sc.render.resolution_percentage=100
sc.render.fps=24; sc.frame_start=1; sc.frame_end=30
sc.render.filepath="/home/hatch/workspace/hold-none-work/held-back/wolf-frames/frame_"
os.makedirs("/home/hatch/workspace/hold-none-work/held-back/wolf-frames", exist_ok=True)
# camera: look at the wolf (centre ~(-0.17, 0.68, 1.0)), from front-side
import mathutils
cam_data=bpy.data.cameras.new("WolfCam"); cam=bpy.data.objects.new("WolfCam", cam_data)
bpy.context.collection.objects.link(cam); sc.camera=cam
cam.location=(-0.17, -1.6, 1.2)
d=mathutils.Vector((-0.17, 0.68, 1.0))-cam.location
cam.rotation_euler=(0,0,0)
# point camera at target via track: use simple look rotation
rot=d.to_track_quat('-Z','Y'); cam.rotation_euler=rot.to_euler()
sun=bpy.data.lights.new("Sun","SUN"); sun.energy=3.0
sun_o=bpy.data.objects.new("Sun", sun); bpy.context.collection.objects.link(sun_o); sun_o.location=(2, -2, 4)
# authored idle on the rig object (same loop as the GLB, 30 frames of it)
rig=bpy.data.objects.get("rig")
act=bpy.data.actions.new(name="AUTHORED_idle_video")
if not rig.animation_data: rig.animation_data_create()
rig.animation_data.action=act
base_loc=rig.location.copy(); base_rot=rig.rotation_euler.copy()
for fr, dz, rz in [(1,0.0,0.0),(8,0.03,0.02),(15,0.0,-0.02),(23,-0.03,0.02),(30,0.0,0.0)]:
    sc.frame_set(fr)
    rig.location=(base_loc.x, base_loc.y, base_loc.z+dz); rig.rotation_euler=(base_rot.x, base_rot.y, base_rot.z+rz)
    rig.keyframe_insert(data_path="location", index=2); rig.keyframe_insert(data_path="rotation_euler", index=2)
bpy.ops.render.render(animation=True)
print("RENDER_DONE", flush=True)
