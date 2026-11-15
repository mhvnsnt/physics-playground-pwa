"""Render ONE belly-poke side frame, then quit (frees all RAM per frame).
Source: kiriko_deform_v2side.blend — already stripped (belly sim only),
packed 1024px textures, side camera, emission-red poker, Subsurf
render_levels=1 matching the bind. Render settings are set here explicitly
because the saved blend predates them in the prep script.
Usage: blender -b -t N --python render_one.py -- <frame> <out_png>
"""
import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:]
frame = int(argv[0]); out_png = argv[1]
SRC = "/home/hatch/workspace/deformation-work/kiriko/v2_side/kiriko_deform_v2side.blend"
bpy.ops.wm.open_mainfile(filepath=SRC)
scene = bpy.context.scene
scene.camera = bpy.data.objects["Cam_Belly_Side"]
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = int(os.environ.get("V2SIDE_SAMPLES", "32"))
try:
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception as e:
    print("denoiser set failed", repr(e))
scene.cycles.use_adaptive_sampling = True
scene.render.resolution_x = 640; scene.render.resolution_y = 480
scene.render.film_transparent = False
scene.render.image_settings.file_format = 'PNG'
scene.frame_set(frame)
scene.render.filepath = out_png
bpy.ops.render.render(write_still=True)
print("FRAME_DONE", frame, flush=True)
