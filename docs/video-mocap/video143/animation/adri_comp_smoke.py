#!/usr/bin/env python3
"""Adri smoke: inspect compositor, then render frame 1 with compositing OFF.
Hypothesis: Adri's scene has use_compositing=True (Qhala's is False) and
Blender 5.2's GPU compositor needs libEGL, which this VM no longer has.
Turning compositing off in memory only (blend never saved back) should
let Cycles CPU render, as the sibling's compositing-off Qhala renders do.
If the compositor tree is just Render Layers -> Composite, skipping it
is visually identical; any other nodes are printed here for the record.
Usage: blender -b adri_face.blend --python adri_comp_smoke.py -- outdir
"""
import bpy, os, sys, time
outdir = sys.argv[-1]
sc = bpy.context.scene
print("COMP_BEFORE", sc.render.use_compositing, flush=True)
for ng in bpy.data.node_groups:
    if getattr(ng, "type", "") == "COMPOSITING":
        print("COMP_GROUP", ng.name, [(n.type, n.name) for n in ng.nodes], flush=True)
cg = getattr(sc, "compositing_node_group", None)
print("SCENE_COMP_GROUP", cg.name if cg else None, flush=True)
sc.render.use_compositing = False
print("COMP_AFTER", sc.render.use_compositing, flush=True)
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 24
sc.cycles.use_denoising = True
sc.render.use_persistent_data = True
sc.render.resolution_x = 480
sc.render.resolution_y = 480
sc.render.image_settings.file_format = 'PNG'
cam = bpy.data.objects.get("Close Cam")
if cam is not None:
    sc.camera = cam
    print("USING_CAM Close Cam", flush=True)
os.makedirs(outdir, exist_ok=True)
out = os.path.join(outdir, "f0001.png")
sc.frame_set(1)
sc.render.filepath = out
t = time.time()
bpy.ops.render.render(write_still=True)
print("FRAME 1 SECONDS", round(time.time() - t, 1), "OUT", out, flush=True)
print("COMP_SMOKE_DONE", flush=True)
