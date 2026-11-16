import bpy
D = "/home/hatch/workspace/pond-boots-work"
bpy.ops.wm.open_mainfile(filepath=D + "/pond_boots_work.blend")
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.cycles.device = 'CPU'
scene.render.resolution_x = 640; scene.render.resolution_y = 640
scene.render.image_settings.file_format = 'PNG'
scene.camera = bpy.data.objects['Cam_Q34']
scene.frame_start = 1; scene.frame_end = 31
scene.render.filepath = D + "/motion_frames/frame_"
bpy.ops.render.render(animation=True)
print("MOTION DONE", flush=True)
