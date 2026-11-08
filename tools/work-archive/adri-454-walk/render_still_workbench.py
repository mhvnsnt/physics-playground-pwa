#!/usr/bin/env python3
"""Workbench face-test still for Adri 454 (runs INSIDE Blender).
Same as render_clip.py, but the render engine is forced to BLENDER_WORKBENCH
with TEXTURE shading so the still shows the face/pose WITHOUT Cycles —
Cycles aborts/segfaults on this blend at render start (EGL init), while
Workbench needs no EGL/Cycles device. The face gate (pucker visible, no
twist, arms relaxed) is geometry, so a Workbench still answers it.
Usage: blender -b <blend> --python render_still_workbench.py -- <same args as render_clip.py>
"""
SRC = "/home/hatch/workspace/models-do-top15/scripts/render_clip.py"
src = open(SRC).read()
src = src.replace("\nmain()\n", "\n")
ns = {"__name__": "render_still_workbench"}
exec(compile(src, SRC, "exec"), ns)

orig_setup = ns["setup_bright_scene"]


def patched_setup(scene, res_w, res_h, samples):
    orig_setup(scene, res_w, res_h, samples)
    # Cycles settings above are harmless; switch the engine to Workbench.
    scene.render.engine = "BLENDER_WORKBENCH"
    try:
        scene.display.shading.light = "STUDIO"
        scene.display.shading.color_type = "TEXTURE"
        scene.display.shading.show_shadows = True
        scene.display.shading.show_cavity = False
        print("WORKBENCH engine=BLENDER_WORKBENCH light=STUDIO color=TEXTURE", flush=True)
    except Exception as e:
        print("WORKBENCH shading patch failed:", e, flush=True)


ns["setup_bright_scene"] = patched_setup
ns["main"]()
