#!/usr/bin/env python3
"""Pond art pack v1 — WAVE 1 safe shots. RUNS INSIDE BLENDER ONLY.

Renders shots from shots_wave1.json from the BAKED v295-pond.blend as
high-res Cycles stills: bright plain background, nude base.

WAVE 1 RULES (parent task 2026-11-06 ~08:21):
- NO anatomy props are touched at all. The pussy stays covered and the
  Penis/Bulge meshes stay exactly as the saved blend has them
  (author-hidden) — every Wave-1 framing keeps the crotch out of frame,
  so the anatomy fix is not needed for these shots.
- Penis/Bulge are NEVER passed to apply_hide: that function sets their
  driving props False, and False = VISIBLE for those two (the exact bug
  that put the blob in the 295 video). They are left alone and their
  evaluated hide_render is printed for the log.
- Per-shot SHOW sets: base {tsuyu, Hair} + show_extra from the shot.
  Showing boots sets the [Hero] Boots prop True first (False = hidden);
  showing goggles just unhides the mesh (no known driver prop).
- Masks on the tsuyu body: "suit hide" is always disabled (suit is
  hidden, body under it must show); "Bootshide" is disabled EXCEPT in
  the boots shot, where it stays ON so the body feet don't poke through
  the boots. The "exposed vagina" modifier is never touched.
- Each shot is wrapped in try/except so one failure cannot kill the
  rest of the pack. A render-log JSON is written at the end.

Adapted from render_pack_v1.py (same bright scene, hide/IK/texture
logic, camera math) minus apply_anatomy.

Usage:
  blender --background <baked.blend> --python render_wave1.py -- \
    --shots shots_wave1.json --out-dir ~/workspace/pond-art-pack/v1 \
    --samples 128 --res 1365x2048 \
    --tex-dir ~/workspace/pond-boots-work/wh-source/intake/textures
"""
import argparse
import json
import math
import os
import re
import sys
import time
import traceback

import bpy
import mathutils


def set_prop_keyed(pb, name, value, frame):
    """Set a rig custom prop AND keyframe it at the render frame.

    WHY: the baked action keyframes every rig prop to False/0, and the
    depsgraph re-evaluates those keyframed values on every frame_set /
    update — a plain Python assignment (or setting it before frame_set)
    is silently overwritten, so the boots stayed hidden in shot 08 and
    the anatomy props would fail the same way in Wave 2. Keyframing the
    wanted value at the render frame makes the EVALUATED value the
    wanted one. In-memory only; the blend is never saved. Returns True
    if the keyframe landed."""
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
    """Return the rig custom-prop name driving this object's hide_render,
    or None. Looks for a driver variable pointing at an ARMATURE's
    pose.bones["properties"]["..."]."""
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


def apply_hide(names, frame):
    """Hide meshes AND honour driver-controlled visibility: set the
    driving rig prop False first (suit/boots/gloves props: False =
    hidden), KEYFRAMED at the render frame so the baked action cannot
    overwrite it. NEVER call this on Penis/Bulge."""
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
                set_prop_keyed(pb, pname, False, frame)
        o.hide_render = True
        hidden.append(name)
    return hidden


def show_mesh(name, frame):
    """Unhide a mesh, setting its driving rig prop True first if it has
    one (boots prop: True = visible), KEYFRAMED at the render frame.
    Returns what was done."""
    o = bpy.data.objects.get(name)
    if o is None:
        return {"name": name, "error": "object not found"}
    got = prop_name_for_driver(o)
    keyed = None
    if got:
        pname, arm = got
        pb = arm.pose.bones.get("properties")
        if pb is not None:
            keyed = set_prop_keyed(pb, pname, True, frame)
    o.hide_render = False
    return {"name": name, "driver_prop": got[0] if got else None,
            "keyed": keyed}


def set_masks_for_shot(boots_shown):
    """On the tsuyu body: disable 'suit hide' always; disable
    'Bootshide' unless boots are shown (then it must stay ON so the
    body feet don't poke through the boots). NEVER touch the anatomy
    mask (vertex group 'expose vagina' / modifier 'exposed vagina'):
    it stays exactly as its driver sets it (prop False = covered).
    Masks are matched by VERTEX GROUP here, not modifier name — in
    the baked blend the modifiers are named Mask/Mask.001/Mask.002."""
    body = bpy.data.objects.get("tsuyu")
    if body is None:
        return {"error": "no tsuyu mesh"}
    out = {}
    for m in body.modifiers:
        if m.name == "exposed vagina" or m.vertex_group == "expose vagina":
            out[m.name] = "untouched (anatomy)"
            continue
        if m.type == "MASK":
            if m.vertex_group == "Bootshide" and boots_shown:
                m.show_render = True
                out[m.name] = "kept ON (Bootshide, boots shown)"
            else:
                m.show_render = False
                out[m.name] = "disabled"
    return out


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
    """Fresh plain-white world, bright lights, Cycles limits for CPU.
    Same as render_pack_v1.py (proven)."""
    world = bpy.data.worlds.new("PackBright")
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
    if "PackSun" not in bpy.data.objects:
        sun = bpy.data.objects.new("PackSun",
                                   bpy.data.lights.new("PackSun", "SUN"))
        sun.data.energy = 3.0
        sun.rotation_euler = (math.radians(30), 0, math.radians(20))
        scene.collection.objects.link(sun)
        for name, loc, energy in (("PackKey", (2.0, -3.0, 2.5), 400),
                                  ("PackFill", (-2.0, -2.5, 1.5), 250)):
            li = bpy.data.lights.new(name, "AREA")
            li.energy = energy
            li.shape = "DISK"
            li.size = 1.5
            ob = bpy.data.objects.new(name, li)
            ob.location = loc
            ob.rotation_euler = (math.radians(60), 0, 0)
            scene.collection.objects.link(ob)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--shots", required=True)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--samples", type=int, default=128)
    p.add_argument("--res", default="1365x2048")
    p.add_argument("--tex-dir", action="append", default=[])
    return p.parse_args(argv)


BASE_SHOW = {"tsuyu", "Hair"}
# Never hidden by this script, never prop-touched: the saved blend has
# them author-hidden; apply_hide would set their props False = visible.
LEAVE_ALONE = {"Penis", "Bulge"}

# Framing: (target_z_fraction_of_height_from_bottom, framing_height_fraction)
# Bands are exact now that the sensor fit is locked to VERTICAL (vfov
# 27.0 deg, see frame_camera). Crotch top sits at ~0.48 of height:
# 'upper' ends at 0.59 of height (waist in, crotch out); 'feet' ends at
# 0.41 (boot tops + mid-thigh in, crotch out).
FRAMINGS = {
    "full": (0.50, 1.00),
    "face": (0.84, 0.32),    # head + shoulders + upper chest
    "upper": (0.79, 0.40),   # head + shoulders + chest + waist, crotch out
    "feet": (0.19, 0.42),    # feet to mid-thigh, full boots, crotch out
}


def frame_camera(scene, cam, mins, maxs, framing, azimuth_deg):
    """Place the camera: target from the bbox + framing, azimuth rotates
    around the figure (0 = front, 90 = side, 180 = back). Lens 50, same
    distance formula as render_clip.py."""
    cx = (mins[0] + maxs[0]) / 2
    cy = (mins[1] + maxs[1]) / 2
    height = maxs[2] - mins[2]
    tz_frac, fh_frac = FRAMINGS[framing]
    tz = mins[2] + tz_frac * height
    fh = fh_frac * height
    # Vertical FOV with the sensor fit locked to VERTICAL: sensor height
    # 24 mm, half 12 mm, lens 50 -> vfov = 2*atan(12/50) = 27.0 deg.
    # (The old 18/50 = 39.6 deg was the HORIZONTAL fov and framed every
    # 2:3 portrait still ~1.5x too tight.)
    vfov = 2 * math.atan(12.0 / 50.0)
    dist = (fh * 1.18) / (2 * math.tan(vfov / 2))
    az = math.radians(azimuth_deg)
    ox = -math.sin(az) * dist
    oy = -math.cos(az) * dist
    cam.location = (cx + ox, cy + oy, tz)
    target = mathutils.Vector((cx, cy, tz))
    direction = target - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return {"target": [cx, cy, tz], "framing_height": fh,
            "cam_location": list(cam.location), "cam_dist": dist,
            "azimuth_deg": azimuth_deg}


def evaluated_visibility():
    """Ground truth: evaluated hide_render for every mesh object."""
    deps = bpy.context.evaluated_depsgraph_get()
    out = {}
    for o in bpy.data.objects:
        if o.type == "MESH":
            ev = o.evaluated_get(deps)
            out[o.name] = bool(ev.hide_render)
    return out


def main():
    a = parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    with open(a.shots) as f:
        spec = json.load(f)

    # Subsurf cap on shown meshes (same as the pack script).
    subsurf_capped = []
    for o in bpy.data.objects:
        if o.type == "MESH":
            for m in o.modifiers:
                if m.type == "SUBSURF" and m.render_levels > 1:
                    m.render_levels = 1
                    subsurf_capped.append((o.name, m.name))
    found_tex, missing_tex = relink_textures(a.tex_dir)
    print(json.dumps({"subsurf_capped": subsurf_capped,
                      "textures_relinked": found_tex,
                      "textures_still_missing": missing_tex}), flush=True)
    # Anatomy props are NOT touched in Wave 1. Log their current values
    # as evidence (read-only).
    for o in bpy.data.objects:
        if o.type == "ARMATURE":
            pb = o.pose.bones.get("properties")
            if pb is not None:
                print("PROPS_UNTOUCHED " + json.dumps(
                    {k: pb[k] for k in pb.keys()}), flush=True)

    # Mute IK/COPY constraints so the baked FK retarget moves the limbs.
    ik_muted = []
    for o in bpy.data.objects:
        if o.type == "ARMATURE":
            for b in o.pose.bones:
                for c in b.constraints:
                    if c.type in ("IK", "COPY_TRANSFORMS", "COPY_LOCATION",
                                  "COPY_ROTATION", "STRETCH_TO",
                                  "DAMPED_TRACK", "TRACK_TO"):
                        c.mute = True
                        ik_muted.append((o.name, b.name, c.name))
    print(json.dumps({"ik_constraints_muted": len(ik_muted)}), flush=True)

    scene = bpy.context.scene
    scene.render.fps = 30
    w, h = (int(x) for x in a.res.split("x"))
    setup_bright_scene(scene, w, h, a.samples)
    if "PackCam" in bpy.data.objects:
        cam = bpy.data.objects["PackCam"]
    else:
        cam_data = bpy.data.cameras.new("PackCam")
        cam_data.lens = 50
        # Portrait stills: lock the sensor fit to VERTICAL so the vertical
        # field of view is exactly 2*atan(12/50) = 27.0 deg (sensor height
        # 24 mm). Blender's AUTO fit does NOT give the 39.6 deg the old
        # formula assumed at 2:3 aspect — shot 07 proved it (head cropped,
        # waist out of frame). With VERTICAL locked, the distance formula
        # below is exact at any portrait aspect.
        cam_data.sensor_fit = "VERTICAL"
        cam = bpy.data.objects.new("PackCam", cam_data)
        scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.image_settings.file_format = "PNG"

    results = []
    t0 = time.time()
    for shot in spec["shots"]:
        fname = shot["file"]
        path = os.path.join(a.out_dir, fname)
        if os.path.exists(path):
            print("SKIP exists %s" % fname, flush=True)
            results.append({"file": fname, "skipped": True})
            continue
        try:
            frame = int(shot["frame"])
            framing = shot.get("framing", "full")
            azimuth = float(shot.get("azimuth", 0))
            # FRAME FIRST: the baked action owns the rig props, so the
            # frame must be set before any prop is touched — and every
            # prop change is keyframed at this frame (see set_prop_keyed),
            # or the action's keyframed False wins at render time.
            scene.frame_set(frame)
            show = set(BASE_SHOW) | set(shot.get("show_extra", []))
            # Hide everything not shown, EXCEPT Penis/Bulge (left alone).
            hide_list = [o.name for o in bpy.data.objects
                         if o.type == "MESH" and o.name not in show
                         and o.name not in LEAVE_ALONE]
            hidden = apply_hide(hide_list, frame)
            shown = [show_mesh(n, frame) for n in sorted(show)]
            masks = set_masks_for_shot("boots" in show)
            bpy.context.view_layer.update()
            vis = evaluated_visibility()
            print("SHOT_SETUP %s show=%s hidden=%s masks=%s "
                  "penis_hide=%s bulge_hide=%s boots_hide=%s shown=%s" % (
                      fname, sorted(show), hidden, json.dumps(masks),
                      vis.get("Penis"), vis.get("Bulge"),
                      vis.get("boots"), json.dumps(shown)), flush=True)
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
            caminfo = frame_camera(scene, cam, mins, maxs, framing, azimuth)
            st = time.time()
            scene.render.filepath = path
            bpy.ops.render.render(write_still=True)
            el = time.time() - st
            print("SHOT_DONE %s frame=%d framing=%s azimuth=%s %.0fs"
                  % (fname, frame, framing, azimuth, el), flush=True)
            results.append({"file": fname, "frame": frame,
                            "framing": framing, "azimuth": azimuth,
                            "seconds": round(el, 1), "bbox_min": mins,
                            "bbox_max": maxs, "camera": caminfo,
                            "show": sorted(show),
                            "penis_hide_render": vis.get("Penis"),
                            "bulge_hide_render": vis.get("Bulge"),
                            "boots_hide_render": vis.get("boots")})
        except Exception:
            print("SHOT_FAILED %s\n%s" % (fname, traceback.format_exc()),
                  flush=True)
            results.append({"file": fname, "failed": True,
                            "error": traceback.format_exc()[-500:]})
    print("WAVE1_DONE shots=%d elapsed=%.0fs"
          % (len(results), time.time() - t0), flush=True)
    with open(os.path.join(a.out_dir, "render-log-wave1.json"), "w") as f:
        json.dump({"wave": 1, "shots": results}, f, indent=1)


main()
