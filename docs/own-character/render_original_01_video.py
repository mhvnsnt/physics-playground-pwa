import bpy, os
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/own-character-pipeline/original_01.blend")
scene = bpy.context.scene
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.resolution_x = 480
scene.render.resolution_y = 480
scene.render.image_settings.file_format = "PNG"
frames_dir = "/home/hatch/workspace/own-character-pipeline/original_01_proof/video_frames"
os.makedirs(frames_dir, exist_ok=True)
bpy.ops.object.camera_add(location=(0, -3.4, 1.5))
cam = bpy.context.active_object
d = Vector((0, 0, 1.05)) - cam.location
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
scene.camera = cam
for f in range(1, 49, 2):  # every other frame: 24 frames, 1 s at 24 fps
    scene.frame_set(f)
    scene.render.filepath = f"{frames_dir}/f{f:04d}.png"
    bpy.ops.render.render(write_still=True)
print("ORIGINAL01_VIDEO_FRAMES_DONE")
