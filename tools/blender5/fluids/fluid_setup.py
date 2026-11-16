"""Physique Lab fluid stack — Blender-side setup (Mantaflow FLIP).

In-house equivalent of the FLIP Fluids workflow (Top-50 #46), built on
Blender's built-in Mantaflow solver — which IS a FLIP solver (the same
method class: FLIP/APIC liquid sim on a grid + particles). What the paid
add-on sells is workflow polish (helpers, presets, whitewater tooling);
this script reproduces that WORKFLOW from public documentation:

  domain / inflow / effector helpers -> one-command scene build
  preset library (fill / pour / splash) mirroring the Funnel lab scenarios
  bake + mesh export handled by bake_fluid.py

Nothing from the paid add-on is copied: no code, no assets, no names —
only the publicly documented workflow shape (domain, inflow, effector,
obstacle, bake, mesh sequence), re-implemented on the free solver.

Run:
  blender -b --python tools/blender5/fluids/fluid_setup.py -- \
      --preset pour --res 56 --frames 1 72 --out fluids_pour.blend

Presets (see presets.json for the data form + the PWA runtime mapping):
  fill   — a tank filling from an inflow pipe near the top
  pour   — a stream poured through a funnel into a cup (the Funnel lab
           scenario, hero-bake tier)
  splash — a liquid block dropped into a shallow pool (impact splash)
"""
import argparse
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--preset", default="pour",
                   choices=["fill", "pour", "splash"])
    p.add_argument("--res", type=int, default=56,
                   help="domain resolution (longest side, cells)")
    p.add_argument("--frames", nargs=2, type=int, default=[1, 72])
    p.add_argument("--out", default="fluid_scene.blend")
    p.add_argument("--cache", default="")
    return p.parse_args(argv)


def load_presets():
    with open(os.path.join(HERE, "presets.json")) as fh:
        return json.load(fh)["presets"]


def clean_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras,
                       bpy.data.lights):
        pass  # orphans purged on save; keep the run simple


def S(obj, prop, value):
    """Defensive property set: Blender versions rename fluid props;
    set what exists, log what doesn't (never crash a build over a
    version-renamed knob — the sim defaults stay sane)."""
    if hasattr(obj, prop):
        try:
            setattr(obj, prop, value)
            return
        except (TypeError, ValueError) as exc:
            print("fluid_setup: set %s failed: %s" % (prop, exc))
            return
    print("fluid_setup: prop %s not on this Blender build — skipped" % prop)


def cube(name, loc, scale, *, fluid_type=None, flow_type=None,
         effector_type=None, use_plane_init=False):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if fluid_type or effector_type:
        mod = obj.modifiers.new(name="Fluid", type="FLUID")
        mod.fluid_type = "EFFECTOR" if effector_type else "FLOW"
        if effector_type:
            S(mod.effector_settings, "effector_type", effector_type)
        else:
            fs = mod.flow_settings
            S(fs, "flow_type", "LIQUID")
            S(fs, "flow_behavior", flow_type or "INFLOW")
            S(fs, "use_plane_init", use_plane_init)
    return obj


def uv_sphere(name, loc, scale):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return obj


def make_domain(name, loc, scale, res, frames, cache_dir):
    obj = cube(name, loc, scale)
    mod = obj.modifiers.new(name="Fluid", type="FLUID")
    mod.fluid_type = "DOMAIN"
    ds = mod.domain_settings
    S(ds, "domain_type", "LIQUID")
    S(ds, "resolution_max", res)
    S(ds, "use_mesh", True)         # FLIP surface mesh (the renderable part)
    S(ds, "use_speed_vectors", False)
    S(ds, "simulation_method", "FLIP")  # Mantaflow's FLIP solver mode
    S(ds, "flip_ratio", 0.97)
    S(ds, "cache_directory", cache_dir)
    S(ds, "cache_frame_start", frames[0])
    S(ds, "cache_frame_end", frames[1])
    S(ds, "cache_type", "ALL")
    fluid_material(obj)
    return obj


def fluid_material(obj):
    """Give the domain mesh a readable liquid material (the FLIP surface
    mesh renders with the domain object's material slots)."""
    mat = bpy.data.materials.get("PWA_Fluid") or \
        bpy.data.materials.new("PWA_Fluid")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.25, 0.5, 0.95, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.12
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 0.35
    if obj.data and hasattr(obj.data, "materials"):
        obj.data.materials.append(mat)


def build_fill(preset, res, frames, cache):
    d = preset["domain"]
    make_domain("FluidDomain", d["location"], d["scale"], res, frames, cache)
    # tank walls: three effector boxes forming an open-top bin
    for wall in preset["walls"]:
        cube(wall["name"], wall["location"], wall["scale"],
             effector_type="COLLISION")
    flow = preset["inflow"]
    cube("Inflow", flow["location"], flow["scale"], fluid_type="FLOW",
         flow_type="INFLOW")


def build_pour(preset, res, frames, cache):
    d = preset["domain"]
    make_domain("FluidDomain", d["location"], d["scale"], res, frames, cache)
    # cup: effector walls + floor
    for wall in preset["cup"]:
        cube(wall["name"], wall["location"], wall["scale"],
             effector_type="COLLISION")
    # funnel: a cone effector (open) — mesh cone with thickness faked by a
    # second inverted cone is overkill for the bake tier; a single cone
    # effector with surface thickness set in its settings reads fine.
    bpy.ops.mesh.primitive_cone_add(
        radius1=preset["funnel"]["r_bottom"], radius2=preset["funnel"]["r_top"],
        depth=preset["funnel"]["depth"], location=preset["funnel"]["location"])
    funnel = bpy.context.active_object
    funnel.name = "Funnel"
    mod = funnel.modifiers.new(name="Fluid", type="FLUID")
    mod.fluid_type = "EFFECTOR"
    S(mod.effector_settings, "effector_type", "COLLISION")
    S(mod.effector_settings, "surface_thickness", 0.06)
    flow = preset["inflow"]
    cube("Inflow", flow["location"], flow["scale"], fluid_type="FLOW",
         flow_type="INFLOW")


def build_splash(preset, res, frames, cache):
    d = preset["domain"]
    make_domain("FluidDomain", d["location"], d["scale"], res, frames, cache)
    pool = preset["pool"]
    cube("Pool", pool["location"], pool["scale"], fluid_type="FLOW",
         flow_type="GEOMETRY", use_plane_init=True)
    drop = preset["drop"]
    blk = cube("DropBlock", drop["location"], drop["scale"],
               fluid_type="FLOW", flow_type="GEOMETRY")
    fs = blk.modifiers["Fluid"].flow_settings
    S(fs, "use_initial_velocity", True)
    S(fs, "initial_velocity", Vector(drop.get("velocity", [0, 0, -1.5])))


BUILDERS = {"fill": build_fill, "pour": build_pour, "splash": build_splash}


def main():
    args = parse_args()
    presets = load_presets()
    preset = presets[args.preset]
    cache = args.cache or os.path.join(
        os.path.dirname(os.path.abspath(args.out)),
        "fluid_cache_" + args.preset)
    clean_scene()
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = args.frames
    scene.render.fps = 24
    BUILDERS[args.preset](preset, args.res, tuple(args.frames), cache)
    # camera + light so bake_and_render can shoot immediately
    bpy.ops.object.camera_add(location=(3.4, -4.2, 2.2))
    cam = bpy.context.active_object
    cam.rotation_euler = (math.radians(66), 0, math.radians(38))
    scene.camera = cam
    bpy.ops.object.light_add(type="AREA", location=(2.5, -1.5, 4.5))
    bpy.context.active_object.data.energy = 900
    scene["pwa_fluid_preset"] = args.preset
    scene["pwa_fluid_params"] = json.dumps(
        {"preset": args.preset, "res": args.res, "frames": args.frames,
         "solver": "Mantaflow FLIP (Blender built-in)", "cache": cache})
    bpy.ops.wm.save_as_mainfile(filepath=args.out)
    print("fluid_setup: saved", args.out, "preset", args.preset,
          "cache", cache)


if __name__ == "__main__":
    main()
