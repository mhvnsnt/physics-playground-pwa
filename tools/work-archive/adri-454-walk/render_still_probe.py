#!/usr/bin/env python3
"""Probe wrapper for the Adri 454 face-test still (runs INSIDE Blender).
Loads render_clip.py WITHOUT its trailing main() call, patches
setup_bright_scene to force the CPU denoiser to OPENIMAGEDENOISE and to
switch the compositor off, then runs main(). Tests the hypothesis that the
v454-adri blend triggers a GPU/EGL path (OptiX denoiser or GPU compositor)
that the Kiriko/Qhala baked blends do not.
Usage: blender -b <blend> --python render_still_probe.py -- <same args as render_clip.py>
"""
SRC = "/home/hatch/workspace/models-do-top15/scripts/render_clip.py"
src = open(SRC).read()
src = src.replace("\nmain()\n", "\n")
ns = {"__name__": "render_clip_probe"}
exec(compile(src, SRC, "exec"), ns)

orig_setup = ns["setup_bright_scene"]


def patched_setup(scene, res_w, res_h, samples):
    orig_setup(scene, res_w, res_h, samples)
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
        print("PROBE denoiser forced to OPENIMAGEDENOISE", flush=True)
    except Exception as e:
        print("PROBE denoiser patch failed:", e, flush=True)
    try:
        scene.use_nodes = False
        print("PROBE compositor use_nodes=False", flush=True)
    except Exception as e:
        print("PROBE compositor patch failed:", e, flush=True)


ns["setup_bright_scene"] = patched_setup
ns["main"]()
