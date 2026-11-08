#!/usr/bin/env python3
"""Bisect probe for the v454-adri render crash (runs INSIDE Blender).
Modes (after `--`):
  --mode inventory  : print images + scene render settings as JSON, no render.
  --mode plain       : plain Cycles CPU, denoising OFF, persistent OFF,
                       frame 504, render to --out. No render_clip setup.
  --mode notex       : like plain, but every image filepath is blanked first
                       (tests a texture file crashing the render).
  --mode plain-setup : plain + bright world/lights like render_clip, but
                       denoising OFF (tests setup-minus-denoising).
Usage: blender -b <blend> --python render_probe.py -- --mode plain --out /tmp/p2.png
"""
import argparse
import json
import os
import sys

import bpy


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--mode", required=True)
    p.add_argument("--out", default="")
    return p.parse_args(argv)


def inventory():
    imgs = []
    for im in bpy.data.images:
        path = bpy.path.abspath(im.filepath) if im.filepath else ""
        imgs.append({
            "name": im.name, "filepath": im.filepath,
            "exists": os.path.isfile(path) if path else False,
            "size": os.path.getsize(path) if path and os.path.isfile(path) else -1,
            "has_data": bool(im.has_data),
            "packed": im.packed_file is not None,
            "w": im.size[0], "h": im.size[1],
        })
    sc = bpy.context.scene
    print(json.dumps({
        "mode": "inventory",
        "engine": sc.render.engine,
        "cycles_device": getattr(sc.cycles, "device", "?"),
        "denoiser": getattr(sc.cycles, "denoiser", "?"),
        "use_denoising": getattr(sc.cycles, "use_denoising", "?"),
        "use_nodes": sc.use_nodes,
        "compositor_nodes": len(sc.node_tree.nodes) if sc.use_nodes and sc.node_tree else 0,
        "images": imgs,
        "n_images": len(imgs),
        "n_meshes": len([o for o in bpy.data.objects if o.type == "MESH"]),
        "n_materials": len(bpy.data.materials),
        "frame": sc.frame_current,
    }), flush=True)


def base_setup():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = False
    try:
        sc.render.use_persistent_data = False
    except Exception:
        pass
    sc.cycles.samples = 32
    sc.render.resolution_x = 540
    sc.render.resolution_y = 960
    sc.frame_set(504)
    print("PROBE base_setup done engine=CYCLES device=CPU denoise=OFF frame=504", flush=True)


def main():
    a = parse()
    if a.mode == "inventory":
        inventory()
        return
    if a.mode == "notex":
        n = 0
        for im in bpy.data.images:
            if im.filepath:
                im.filepath = ""
                n += 1
        print("PROBE notex blanked %d image filepaths" % n, flush=True)
    base_setup()
    if a.mode == "plain-setup":
        import math
        sc = bpy.context.scene
        world = bpy.data.worlds.new("ProbeBright")
        world.use_nodes = True
        bg = world.node_tree.nodes.get("Background")
        bg.inputs["Color"].default_value = (1, 1, 1, 1)
        bg.inputs["Strength"].default_value = 1.0
        sc.world = world
        sun = bpy.data.objects.new("ProbeSun", bpy.data.lights.new("ProbeSun", "SUN"))
        sun.data.energy = 3.0
        sc.collection.objects.link(sun)
        print("PROBE plain-setup bright world+sun added", flush=True)
    sc = bpy.context.scene
    if "Top15Cam" in bpy.data.objects:
        sc.camera = bpy.data.objects["Top15Cam"]
    sc.render.filepath = a.out or "/tmp/probe_0504.png"
    sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print("PROBE RENDER_DONE out=%s exists=%s" % (sc.render.filepath, os.path.isfile(sc.render.filepath)), flush=True)


main()
