"""Blender 5 — bake the funnel rig and export a PWA-ready GLB.

Bakes cloth/rigid-body simulation to the scene frame range, converts
the funnel cloth to a baked mesh sequence baked into shape keys is NOT
used (the PWA simulates live) — what ships is the rest-pose rig:
funnel + rod + aperture ring as one GLB whose object names and custom
props the PWA's Funnel lab recognises ("Funnel", "Rod", "ApertureRing",
pwa_* parameter props written by funnel_setup.py).

glTF export settings matched to the PWA loaders (GLTFLoader r147):
  - format GLB, Y-up (export_yup), +Z forward convention of three.js
  - apply modifiers ON except the Simulation Nodes group (rest pose)
  - morph targets exported when present (face labs need them)
  - no cameras/lights, Draco OFF (the PWA has no Draco decoder vendored;
    size is handled by gltfpack afterwards — see README.md)

Run:  blender -b funnel_rig.blend --python tools/blender5/bake_and_export.py -- \
          [--frames 1 120] [--out funnel_rig.glb]
"""
import argparse
import sys

import bpy


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--frames", nargs=2, type=int, default=[1, 120])
    p.add_argument("--out", default="funnel_rig.glb")
    # Top-50 #12: Khronos glTF-Validator gate (tools/blender5/validate_gltf.py).
    # --validate runs the gate after export; a failed gate fails the bake so
    # a broken GLB never reaches the PWA silently. --strict also fails on
    # warnings. Can also be forced with env VALIDATE_GLTF=1.
    p.add_argument("--validate", action="store_true")
    p.add_argument("--strict", action="store_true")
    return p.parse_args(argv)


def bake(args):
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = args.frames
    # point-cache bake for cloth + rigid body world step
    for obj in bpy.context.scene.objects:
        for mod in obj.modifiers:
            if mod.type == "CLOTH":
                cache = mod.point_cache
                cache.frame_start, cache.frame_end = args.frames
    bpy.ops.ptcache.free_bake_all()
    bpy.ops.ptcache.bake_all(bake=True)
    if bpy.context.scene.rigidbody_world:
        bpy.context.scene.rigidbody_world.point_cache.frame_start = args.frames[0]
        bpy.context.scene.rigidbody_world.point_cache.frame_end = args.frames[1]
    scene.frame_set(args.frames[0])  # export the REST frame, PWA simulates live
    print("bake_and_export: baked frames", args.frames)


def export_glb(path):
    bpy.ops.object.select_all(action="SELECT")
    kwargs = dict(
        filepath=path,
        export_format="GLB",
        export_yup=True,
        export_apply=False,          # keep modifiers; GLB stores evaluated rest pose per loader needs
        export_animations=False,     # PWA drives motion procedurally
        export_morph=True,
        export_cameras=False,
        export_lights=False,
        export_draco_mesh_compression_enable=False,
    )
    # Blender 4.2+/5 renamed some kwargs; drop the ones this build lacks
    import inspect
    props = bpy.ops.export_scene.gltf.get_rna_type().properties
    kwargs = {k: v for k, v in kwargs.items() if k in props}
    bpy.ops.export_scene.gltf(**kwargs)
    print("bake_and_export: wrote", path)


def validate_export(path, strict=False):
    """Post-export glTF-Validator gate (Top-50 #12). Runs the standalone
    wrapper as a subprocess so it works from Blender's bundled Python too
    (the wrapper itself is bpy-free)."""
    import os
    import subprocess
    here = os.path.dirname(os.path.abspath(__file__))
    wrapper = os.path.join(here, "validate_gltf.py")
    cmd = [sys.executable, wrapper] + (["--strict"] if strict else []) + [path]
    print("bake_and_export: validation gate:", " ".join(cmd))
    rc = subprocess.call(cmd)
    if rc == 2:
        print("bake_and_export: WARNING — validator unavailable, gate "
              "skipped (see validate_gltf.py acquisition steps)")
    elif rc != 0:
        raise RuntimeError(
            "glTF validation FAILED for %s — fix the export before "
            "shipping it to the PWA" % path)
    else:
        print("bake_and_export: validation gate passed for", path)


def main():
    import os
    args = parse_args()
    bake(args)
    export_glb(args.out)
    if args.validate or os.environ.get("VALIDATE_GLTF") == "1":
        validate_export(args.out, strict=args.strict)


if __name__ == "__main__":
    main()
