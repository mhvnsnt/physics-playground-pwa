#!/usr/bin/env python3
"""Pond 295 anatomy probe — RUNS INSIDE BLENDER ONLY.
Opens a COPY of the baked v295-pond.blend (never the original), prints
driver facts, and renders close-up tests. ONLY RENDERED PIXELS ARE PROOF
(eval reads lie — Wave 1 proved it).

Tests (all at frame 45, front, crotch close-up, 540x960, 32 samples):
  T1 baseline  — render_clip.py's CURRENT logic (apply_hide incl.
                 Penis/Bulge via plain prop set + disable ALL masks).
                 Expect: reproduces the 295 blob, pussy hidden.
  T2 no-male   — T1 + Penis and Bulge objects DELETED from the scene.
                 If the blob is gone -> it WAS Penis/Bulge.
                 If the blob stays -> it is tsuyu's own geometry.
  T3 anatomy   — expose vagina=True + spread vagina=1 KEYFRAMED at the
                 frame (set_prop_keyed), Penis/Bulge LEFT ALONE
                 (author-hidden, never prop-touched), anatomy mask
                 untouched, other masks per maker (suit-hide off).
                 Expect: vulva visible, no blob.
  T4 fullbody  — T3 settings, full-body framing (proof for delivery).

Driver facts printed (strings are facts, not eval reads):
  - Penis/Bulge hide_render driver expression + variable targets.
  - tsuyu modifiers: type, vertex_group, show_render driver expression.
  - PussySpread shape-key driver expression.
  - Baked action's keyframed prop values at frames 1/45/92.

Usage:
  blender --background <COPY of baked blend> --python probe_295_anatomy.py -- \
    --out-dir /tmp/pond295/probe --tex-dir <textures> [--frame 45]
NEVER save the blend.
"""
import argparse
import json
import math
import os
import re
import sys

import bpy
import mathutils


def set_prop_keyed(pb, name, value, frame):
    """Set a rig custom prop AND keyframe it at the render frame.
    (Maker's pattern from render_wave1.py — plain assignment is silently
    overwritten by the baked action's keyframed False/0.)"""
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


def prop_name_for_driver(o, data_path="hide_render"):
    if not o.animation_data:
        return None
    for d in list(o.animation_data.drivers):
        if d.data_path != data_path:
            continue
        for v in d.driver.variables:
            for t in v.targets:
                if (t.id is not None and t.id.type == "ARMATURE"
                        and t.data_path.startswith(
                            'pose.bones["properties"]["')):
                    m = re.match(
                        r'pose\.bones\["properties"\]\["([^"]+)"\]',
                        t.data_path)
                    if m:
                        return m.group(1), t.id
    return None


def driver_info(o, data_path):
    """Expression string + variable targets for one driven property."""
    out = []
    if not o.animation_data:
        return out
    for d in list(o.animation_data.drivers):
        if d.data_path != data_path:
            continue
        vars_ = []
        for v in d.driver.variables:
            for t in v.targets:
                vars_.append({"name": v.name,
                              "id": t.id.name if t.id else None,
                              "data_path": t.data_path})
        out.append({"data_path": d.data_path,
                    "expression": d.driver.expression,
                    "variables": vars_})
    return out


def print_driver_facts():
    """Driver expressions as strings + baked key values (facts)."""
    facts = {"hide_render_drivers": {}, "modifiers": {},
             "shapekey_drivers": {}, "baked_prop_keys": {}}
    for name in ("Penis", "Bulge", "suit", "boots", "gloves"):
        o = bpy.data.objects.get(name)
        if o is not None:
            facts["hide_render_drivers"][name] = driver_info(o, "hide_render")
    body = bpy.data.objects.get("tsuyu")
    if body is not None:
        for m in body.modifiers:
            facts["modifiers"][m.name] = {
                "type": m.type,
                "vertex_group": getattr(m, "vertex_group", None),
                "show_render_drivers": driver_info(body, 'modifiers["%s"].show_render' % m.name),
                "show_viewport_drivers": driver_info(body, 'modifiers["%s"].show_viewport' % m.name),
            }
        key = body.data.shape_keys
        if key is not None:
            for kb in key.key_blocks:
                if kb.name == "PussySpread":
                    facts["shapekey_drivers"]["PussySpread"] = driver_info(
                        body.data.shape_keys, 'key_blocks["PussySpread"].value')
    # Baked action's keyframed prop values (from the action, not eval).
    # Blender 4.4+ layered actions: fcurves live in
    # layers[].strips[].channelbag.fcurves; legacy actions have .fcurves.
    def action_fcurves(act):
        fcs = []
        if hasattr(act, "layers"):
            for layer in act.layers:
                for strip in layer.strips:
                    cb = getattr(strip, "channelbag", None)
                    if cb is None:
                        continue
                    if callable(cb):
                        try:
                            cb = cb()
                        except Exception:
                            continue
                    try:
                        fcs.extend(cb.fcurves)
                    except Exception:
                        pass
        if not fcs and hasattr(act, "fcurves"):
            try:
                fcs.extend(act.fcurves)
            except Exception:
                pass
        return fcs
    for act in bpy.data.actions:
        for fc in action_fcurves(act):
            if 'properties' in fc.data_path:
                pts = [(round(k.co.x), k.co.y) for k in fc.keyframe_points]
                facts["baked_prop_keys"].setdefault(act.name, {})[fc.data_path] = pts
    print("DRIVER_FACTS " + json.dumps(facts, default=str), flush=True)
    return facts


def relink_textures(tex_dirs):
    found, missing = [], []
    for im in bpy.data.images:
        if im.has_data or not im.filepath:
            continue
        base = os.path.basename(im.filepath)
        for d in tex_dirs:
            cand = os.path.join(d, base)
            if os.path.isfile(cand):
                im.filepath = cand
                found.append(base)
                break
        else:
            missing.append(base)
    return found, missing


def setup_bright_scene(scene, res_w, res_h, samples):
    world = bpy.data.worlds.new("ProbeBright")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (1, 1, 1, 1)
    bg.inputs["Strength"].default_value = 1.0
    scene.world = world
    scene.render.film_transparent = False
    scene.render.resolution_x = res_w
    scene.render.resolution_y = res_h
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.device = "CPU"
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 0
    scene.cycles.volume_bounces = 0
    if hasattr(scene.cycles, "caustics_reflective"):
        scene.cycles.caustics_reflective = False
    if hasattr(scene.cycles, "caustics_refractive"):
        scene.cycles.caustics_refractive = False
    try:
        scene.render.use_persistent_data = True
    except Exception:
        pass
    if "ProbeSun" not in bpy.data.objects:
        sun = bpy.data.objects.new("ProbeSun",
                                   bpy.data.lights.new("ProbeSun", "SUN"))
        sun.data.energy = 3.0
        sun.rotation_euler = (math.radians(30), 0, math.radians(20))
        scene.collection.objects.link(sun)
        for name, loc, energy in (("ProbeKey", (2.0, -3.0, 2.5), 400),
                                  ("ProbeFill", (-2.0, -2.5, 1.5), 250)):
            li = bpy.data.lights.new(name, "AREA")
            li.energy = energy
            li.shape = "DISK"
            li.size = 1.5
            ob = bpy.data.objects.new(name, li)
            ob.location = loc
            ob.rotation_euler = (math.radians(60), 0, 0)
            scene.collection.objects.link(ob)


def frame_camera(scene, cam, mins, maxs, tz_frac, fh_frac, azimuth_deg=0):
    cx = (mins[0] + maxs[0]) / 2
    cy = (mins[1] + maxs[1]) / 2
    height = maxs[2] - mins[2]
    tz = mins[2] + tz_frac * height
    fh = fh_frac * height
    vfov = 2 * math.atan(12.0 / 50.0)  # VERTICAL sensor fit, lens 50
    dist = (fh * 1.18) / (2 * math.tan(vfov / 2))
    az = math.radians(azimuth_deg)
    ox = -math.sin(az) * dist
    oy = -math.cos(az) * dist
    cam.location = (cx + ox, cy + oy, tz)
    target = mathutils.Vector((cx, cy, tz))
    direction = target - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return {"target": [cx, cy, tz], "framing_height": fh,
            "cam_location": list(cam.location), "cam_dist": dist}


def apply_hide_plain(names):
    """render_clip.py's CURRENT logic: plain prop set + hide_render."""
    hidden = []
    for name in names:
        o = bpy.data.objects.get(name)
        if o is None:
            continue
        got = prop_name_for_driver(o)
        if got:
            pname, arm = got
            pb = arm.pose.bones.get("properties")
            if pb is not None:
                try:
                    pb[pname] = False
                except Exception:
                    pass
        o.hide_render = True
        hidden.append(name)
    return hidden


def mute_ik():
    n = 0
    for o in bpy.data.objects:
        if o.type == "ARMATURE":
            for b in o.pose.bones:
                for c in b.constraints:
                    if c.type in ("IK", "COPY_TRANSFORMS", "COPY_LOCATION",
                                  "COPY_ROTATION", "STRETCH_TO",
                                  "DAMPED_TRACK", "TRACK_TO"):
                        c.mute = True
                        n += 1
    return n


def bbox_shown():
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
    return mins, maxs


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--out-dir", required=True)
    p.add_argument("--frame", type=int, default=45)
    p.add_argument("--tex-dir", action="append", default=[])
    a = p.parse_args(argv)
    os.makedirs(a.out_dir, exist_ok=True)

    facts = print_driver_facts()
    mute_ik()
    found_tex, missing_tex = relink_textures(a.tex_dir)
    print(json.dumps({"textures_relinked": found_tex,
                      "textures_still_missing": missing_tex}), flush=True)

    scene = bpy.context.scene
    scene.render.fps = 30
    setup_bright_scene(scene, 540, 960, 32)
    if "ProbeCam" in bpy.data.objects:
        cam = bpy.data.objects["ProbeCam"]
    else:
        cam_data = bpy.data.cameras.new("ProbeCam")
        cam_data.lens = 50
        cam_data.sensor_fit = "VERTICAL"
        cam = bpy.data.objects.new("ProbeCam", cam_data)
        scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.image_settings.file_format = "PNG"

    arm = None
    for o in bpy.data.objects:
        if o.type == "ARMATURE":
            arm = o
            break
    pb = arm.pose.bones.get("properties") if arm else None

    frame = a.frame
    # ---- T1 baseline: current render_clip.py logic ----
    scene.frame_set(frame)
    show = {"tsuyu", "Hair"}
    hidden = apply_hide_plain([o.name for o in bpy.data.objects
                               if o.type == "MESH" and o.name not in show])
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name in show:
            for m in o.modifiers:
                if m.type == "MASK":
                    m.show_render = False
    bpy.context.view_layer.update()
    mins, maxs = bbox_shown()
    frame_camera(scene, cam, mins, maxs, 0.47, 0.45, 0)
    scene.render.filepath = os.path.join(a.out_dir, "probe_T1_baseline.png")
    bpy.ops.render.render(write_still=True)
    print("PROBE_DONE T1_baseline hidden=%s" % json.dumps(hidden), flush=True)

    # ---- T2: T1 + Penis/Bulge DELETED (blob identity test) ----
    for name in ("Penis", "Bulge"):
        o = bpy.data.objects.get(name)
        if o is not None:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    scene.render.filepath = os.path.join(a.out_dir, "probe_T2_noPenisBulge.png")
    bpy.ops.render.render(write_still=True)
    print("PROBE_DONE T2_noPenisBulge", flush=True)

    # ---- T3: anatomy ON via keyframed props, Penis/Bulge already deleted
    # so this frame tests expose+spread alone. ----
    scene.frame_set(frame)
    keyed = {}
    if pb is not None:
        keyed["expose"] = set_prop_keyed(pb, "[Hero] expose vagina", True, frame)
        keyed["spread"] = set_prop_keyed(pb, "spread vagina", 1.0, frame)
    # Masks: disable all EXCEPT the anatomy one (vertex group
    # "expose vagina" / modifier "exposed vagina") — it must stay driven.
    # Belt and braces: also set the anatomy mask show_render=True
    # explicitly (a driver, if present, wins on evaluation anyway).
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name in show:
            for m in o.modifiers:
                if m.type == "MASK" and m.name != "exposed vagina" \
                        and getattr(m, "vertex_group", None) != "expose vagina":
                    m.show_render = False
                elif m.type == "MASK" and (m.name == "exposed vagina"
                        or getattr(m, "vertex_group", None) == "expose vagina"):
                    m.show_render = True
    bpy.context.view_layer.update()
    scene.render.filepath = os.path.join(a.out_dir, "probe_T3_anatomy.png")
    bpy.ops.render.render(write_still=True)
    print("PROBE_DONE T3_anatomy keyed=%s" % json.dumps(keyed), flush=True)

    # ---- T4: T3 settings, full-body framing ----
    mins, maxs = bbox_shown()
    frame_camera(scene, cam, mins, maxs, 0.50, 1.00, 0)
    scene.render.filepath = os.path.join(a.out_dir, "probe_T4_fullbody.png")
    bpy.ops.render.render(write_still=True)
    print("PROBE_DONE T4_fullbody", flush=True)
    print("PROBE_ALL_DONE", flush=True)


main()
