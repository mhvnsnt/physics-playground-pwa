"""Render ONE frame from a v3 blend, then quit (RAM safety, v2 pattern).
Usage: blender -b --python render_one.py -- <blend> <camera> <frame> <out_png> [hide_poker]
"""
import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:]
SRC, CAM, FRAME, OUT = argv[0], argv[1], int(argv[2]), argv[3]
HIDE_POKER = len(argv) > 4 and argv[4] == "hide_poker"
bpy.ops.wm.open_mainfile(filepath=SRC)
scene = bpy.context.scene
scene.camera = bpy.data.objects[CAM]
if HIDE_POKER:
    for o in bpy.data.objects:
        if o.name.startswith("Poker"):
            o.hide_render = True
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = int(os.environ.get("V4_SAMPLES", "32"))
try:
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception as e:
    print("denoiser set failed", repr(e))
scene.cycles.use_adaptive_sampling = True
scene.render.resolution_x = 640; scene.render.resolution_y = 480
scene.render.film_transparent = False
scene.render.image_settings.file_format = 'PNG'
scene.frame_set(FRAME)
scene.render.filepath = os.path.abspath(OUT)
bpy.ops.render.render(write_still=True)
print("FRAME_DONE", FRAME, OUT, flush=True)
