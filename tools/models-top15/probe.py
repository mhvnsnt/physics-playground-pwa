#!/usr/bin/env python3
"""Diagnostic probe (models-do-top15). RUNS INSIDE BLENDER ONLY.
Prints: film_transparent, world nodes, image textures (path/packed/missing),
mesh objects (verts, modifiers, hide_render after applying the SHOW hide),
armature name. No render. Usage:
  blender --background <blend> --python probe.py -- --model pond
"""
import argparse, json, os, sys

import bpy


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True)
    return p.parse_args(argv)


SHOW = {
    "adri": {"Adri Mesh", "Eyelashes", "Hair 1", "Hair 2"},
    "kiriko-original": {"Kiriko Mesh", "Kiriko Hair Mesh",
                        "Kiriko Eyebrowns Mesh",
                        "Genesis 8 Female Eyelashes Mesh"},
    "pond": {"tsuyu", "Hair"},
}


def main():
    a = parse_args()
    scene = bpy.context.scene
    print("FILM_TRANSPARENT", scene.render.film_transparent)
    print("WORLD", scene.world.name if scene.world else None,
          "use_nodes", scene.world.use_nodes if scene.world else None)
    if scene.world and scene.world.use_nodes:
        print("WORLD_NODES", [(n.bl_idname, n.name) for n in
                              scene.world.node_tree.nodes])
    print("IMAGES", json.dumps([
        {"name": im.name, "filepath": im.filepath, "packed": bool(im.packed_file),
         "has_data": im.has_data, "size": list(im.size)}
        for im in bpy.data.images], indent=0)[:3000])
    show = SHOW[a.model]
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = o.name not in show
            print("MESH", json.dumps({
                "name": o.name, "verts": len(o.data.vertices),
                "hide_render_now": o.hide_render,
                "modifiers": [(m.type, m.name,
                               getattr(m, "render_levels", None),
                               getattr(m, "show_render", None))
                              for m in o.modifiers],
                "materials": [m.name if m else None for m in o.data.materials],
            }))
    for o in bpy.data.objects:
        if o.type == "ARMATURE":
            print("ARMATURE", o.name, "bones", len(o.data.bones))
    print("PROBE_DONE", a.model)


main()
