#!/usr/bin/env python3
"""Pond 295 anus check — RUNS INSIDE BLENDER ONLY.
One back-view close-up of the buttocks/cleft at frame 45, anatomy
settings on (expose+spread keyframed), from the probe COPY of the baked
blend. Answers with pixels: is a modeled anus opening present, or is
the cleft smooth/closed (a second build job like Kimiko's)?
NEVER save the blend.
"""
import argparse
import json
import math
import os
import sys

import bpy
import mathutils


def set_prop_keyed(pb, name, value, frame):
    ok = False
    for v in (value, int(value) if isinstance(value, float) else value,
              bool(value)):
        try:
            pb[name] = v
            ok = True
            break
        except Exception:
            continue
    if not ok:
        return False
    try:
        return bool(pb.keyframe_insert(
            data_path='["%s"]' % name, frame=frame))
    except Exception:
        return False


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--frame", type=int, default=45)
    p.add_argument("--tex-dir", action="append", default=[])
    a = p.parse_args(argv)

    # Mute IK so baked FK moves the limbs.
    for o in bpy.data.objects:
        if o.type == "ARMATURE":
            for b in o.pose.bones:
                for c in b.constraints:
                    if c.type in ("IK", "COPY_TRANSFORMS", "COPY_LOCATION",
                                  "COPY_ROTATION", "STRETCH_TO",
                                  "DAMPED_TRACK", "TRACK_TO"):
                        c.mute = True
    for im in bpy.data.images:
        if im.has_data or not im.filepath:
            continue
        base = os.path.basename(im.filepath)
        for d in a.tex_dir:
            cand = os.path.join(d, base)
            if os.path.isfile(cand):
                im.filepath = cand
                break

    scene = bpy.context.scene
    scene.render.fps = 30
    world = bpy.data.worlds.new("AnusBright")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (1, 1, 1, 1)
    bg.inputs["Strength"].default_value = 1.0
    scene.world = world
    scene.render.film_transparent = False
    scene.render.resolution_x = 540
    scene.render.resolution_y = 960
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.cycles.device = "CPU"
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 0
    scene.cycles.volume_bounces = 0
    if "AnusSun" not in bpy.data.objects:
        sun = bpy.data.objects.new("AnusSun",
                                   bpy.data.lights.new("AnusSun", "SUN"))
        sun.data.energy = 3.0
        sun.rotation_euler = (math.radians(30), 0, math.radians(20))
        scene.collection.objects.link(sun)
        for name, loc, energy in (("AnusKey", (2.0, -3.0, 2.5), 400),
                                  ("AnusFill", (-2.0, -2.5, 1.5), 250)):
            li = bpy.data.lights.new(name, "AREA")
            li.energy = energy
            li.shape = "DISK"
            li.size = 1.5
            ob = bpy.data.objects.new(name, li)
            ob.location = loc
            ob.rotation_euler = (math.radians(60), 0, 0)
            scene.collection.objects.link(ob)

    frame = a.frame
    scene.frame_set(frame)
    show = {"tsuyu"}  # diagnostic: hair hidden so the top of the cleft is visible
    # Hide everything not shown EXCEPT Penis/Bulge (leave alone,
    # author-hidden; their drivers hide them at prop False).
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name not in show \
                and o.name not in ("Penis", "Bulge"):
            o.hide_render = True
    arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
    pb = arm.pose.bones.get("properties") if arm else None
    keyed = {}
    if pb is not None:
        keyed["expose"] = set_prop_keyed(pb, "[Hero] expose vagina", True, frame)
        keyed["spread"] = set_prop_keyed(pb, "spread vagina", 1.0, frame)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name in show:
            for m in o.modifiers:
                if m.type == "MASK" and m.name != "exposed vagina" \
                        and getattr(m, "vertex_group", None) != "expose vagina":
                    m.show_render = False
    bpy.context.view_layer.update()

    if "AnusCam" in bpy.data.objects:
        cam = bpy.data.objects["AnusCam"]
    else:
        cam_data = bpy.data.cameras.new("AnusCam")
        cam_data.lens = 50
        cam_data.sensor_fit = "VERTICAL"
        cam = bpy.data.objects.new("AnusCam", cam_data)
        scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.image_settings.file_format = "PNG"
    deps = bpy.context.evaluated_depsgraph_get()
    mins = [1e9] * 3
    maxs = [-1e9] * 3
    for o in bpy.data.objects:
        if o.type == "MESH" and not o.hide_render:
            ev = o.evaluated_get(deps)
            for c in ev.bound_box:
                wv = o.matrix_world @ mathutils.Vector(c)
                for i in range(3):
                    mins[i] = min(mins[i], wv[i])
                    maxs[i] = max(maxs[i], wv[i])
    cx = (mins[0] + maxs[0]) / 2
    cy = (mins[1] + maxs[1]) / 2
    height = maxs[2] - mins[2]
    tz = mins[2] + 0.47 * height
    fh = 0.45 * height
    vfov = 2 * math.atan(12.0 / 50.0)
    dist = (fh * 1.18) / (2 * math.tan(vfov / 2))
    az = math.radians(180)  # back view
    cam.location = (cx - math.sin(az) * dist, cy - math.cos(az) * dist, tz)
    direction = mathutils.Vector((cx, cy, tz)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = a.out
    bpy.ops.render.render(write_still=True)
    print("ANUS_CHECK_DONE keyed=%s" % json.dumps(keyed), flush=True)


main()
