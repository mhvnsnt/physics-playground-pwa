#!/usr/bin/env python3
"""Adri 143 render, sibling-proven style (render_seq.py pattern).
Deliberately does NOT create cameras/lights or edit world nodes: those
additions preceded the EGL abort/crash in render_face_keep.py, while the
sibling's Cycles render (existing camera, engine/samples/denoise only)
succeeds on this VM with no libEGL at all.
Uses the blend's existing camera ("Close Cam") and its existing
lights/world. If the viewed frame is dark or wrongly framed, that is
reported and the bright-world variant is tested as a separate step.
Usage (inside Blender, blend already loaded via -b):
  blender -b adri_face.blend --python adri_seq.py -- outdir start end step res samples
  e.g. ... -- /path/outdir 1 457 3 480 24
Resume: existing frame files are skipped. No save-back of the blend.
"""
import bpy, os, sys, time

outdir, start, end, step, res, samples = (
    sys.argv[-6], int(sys.argv[-5]), int(sys.argv[-4]),
    int(sys.argv[-3]), int(sys.argv[-2]), int(sys.argv[-1]))
sc = bpy.context.scene
print("SCENE_CAM", sc.camera.name if sc.camera else None,
      "RES", sc.render.resolution_x, sc.render.resolution_y,
      "WORLD", sc.world.name if sc.world else None, flush=True)
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = samples
sc.cycles.use_denoising = True
sc.render.use_persistent_data = True
sc.render.resolution_x = res
sc.render.resolution_y = res
sc.render.image_settings.file_format = 'PNG'
cam = bpy.data.objects.get("Close Cam")
if cam is not None:
    sc.camera = cam
    print("USING_CAM Close Cam", flush=True)
else:
    print("USING_CAM existing:", sc.camera.name if sc.camera else None, flush=True)
os.makedirs(outdir, exist_ok=True)
for fr in range(start, end + 1, step):
    out = os.path.join(outdir, "f%04d.png" % fr)
    if os.path.exists(out):
        print("SKIP", fr, flush=True)
        continue
    sc.frame_set(fr)
    sc.render.filepath = out
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print("FRAME", fr, "SECONDS", round(time.time() - t, 1), flush=True)
print("SEQ_DONE", flush=True)
