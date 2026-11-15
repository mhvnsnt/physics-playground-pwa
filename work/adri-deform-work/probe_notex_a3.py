#!/usr/bin/env python3
"""A3: textureless probe render for the deform work blend (probe_notex2
pattern, proven ~2 GB peak on v454). Removes ALL images from bpy.data,
then renders listed frames at 720x405, Cycles CPU, denoise off, 32 samples.
Usage: blender -b -t 2 -noaudio --python probe_notex_a3.py -- <blend> <outdir> <f1> [f2 ...]
Progress to probe_notex_a3_progress.txt (flushed per line)."""
import bpy
import os
import sys

W = "/home/hatch/workspace/adri-deform-work"
PROG = os.path.join(W, "probe_notex_a3_progress.txt")


def log(msg):
    with open(PROG, "a") as f:
        f.write(msg + "\n")
        f.flush()
    print(msg, flush=True)


argv = sys.argv[sys.argv.index("--") + 1:]
blend, outdir = argv[0], argv[1]
frames = [int(a) for a in argv[2:]]
os.makedirs(outdir, exist_ok=True)
open(PROG, "w").close()
bpy.ops.wm.open_mainfile(filepath=blend)
n0 = len(bpy.data.images)
removed = 0
for im in list(bpy.data.images):
    try:
        im.user_clear()
        bpy.data.images.remove(im)
        removed += 1
    except Exception as e:
        log("NOTEX could not remove %r: %s" % (im.name, e))
log("NOTEX images before=%d removed=%d remaining=%d" % (n0, removed, len(bpy.data.images)))
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.use_denoising = False
try:
    sc.render.use_persistent_data = False
except Exception:
    pass
sc.cycles.samples = 32
sc.render.resolution_x = 720
sc.render.resolution_y = 405
sc.render.use_compositing = False
log("NOTEX setup engine=CYCLES denoise=OFF samples=32 res=720x405 comp=OFF")
for fr in sorted(set(frames)):
    out = os.path.join(outdir, "f%04d.png" % fr)
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        log("NOTEX_SKIP %d" % fr)
        continue
    sc.frame_set(fr)
    sc.render.filepath = os.path.join(outdir, "f%04d" % fr)
    sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    log("NOTEX_RENDERED %d bytes=%d" % (fr, os.path.getsize(out)))
log("NOTEX_DONE")
