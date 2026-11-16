#!/usr/bin/env python3
"""Pond art pack v1 — high-res still renders. RUNS INSIDE BLENDER ONLY.

Renders the shot list in shots.json from a BAKED Pond blend
(v295-pond.blend) as high-res Cycles stills: bright plain background,
nude base (suit/boots/gloves/mask/belt/goggles hidden), anatomy visible
per the 295 fix.

!!! DO NOT RUN until ANATOMY-VERIFIED.txt exists in this folder !!!
That file is created only after the Pond coordinator's probe confirms
the exact prop values that (a) expose the pussy and (b) hide the
Penis/Bulge meshes. The run_pack.sh driver refuses to run without it.

Adapted from the proven top-15 render_clip.py (same bright scene,
same hide/IK/texture logic) + per-shot camera framing.

WAVE 2 FIXES (2026-11-07, before the Wave 2 run):
- Framing: the old vfov = 2*atan(18/50) was the HORIZONTAL fov and
  framed 2:3 portrait stills ~1.5x too tight; now sensor_fit is
  locked to VERTICAL and vfov = 2*atan(12/50) = 27.0 deg (copied
  from render_wave1.py, proven in Wave 1).
- Boots: Wave 2 front shots show the boots (Wave 1 fault was the
  barefoot back view). "boots" is in SHOW; each shot keys the Boots
  prop True at its frame (show_mesh) and keeps the Bootshide mask ON
  (set_masks_for_shot) so the body feet stay hidden under the boots.
  Driver facts probed 2026-11-07: boots hide_render = not(Boots);
  Bootshide show_render = Boots; Penis/Bulge hide_render = not(prop)
  (prop 0 = HIDDEN — the render_wave1.py docstring claim that
  False = VISIBLE for those two is wrong, corrected by the probe
  and by the Wave 1 render log, which shows both hidden).
- Anatomy props are keyed per shot after frame_set (apply_anatomy);
  the old once-before-the-loop version is gone.

Usage:
  blender --background <baked.blend> --python render_pack_v1.py -- \
    --shots shots.json --out-dir ~/workspace/pond-art-pack/v1 \
    --samples 128 --res 1024x1536 \
    --tex-dir ~/workspace/pond-boots-work/wh-source/intake/textures \
    --expose 1 --spread 1 --penis 0 --bulge 0
  (penis/bulge are 0 = HIDDEN: every hide_render driver is not(var),
  measured 2026-11-06. The old defaults 1,1 would make them VISIBLE.)
"""
import argparse
import json
import math
import os
import re
import sys
import time

import bpy
import mathutils


def prop_name_for_driver(o, data_path="hide_render"):
    """Return the rig custom-prop name driving this object's hide_render,
    or None. Copied from render_wave1.py (proven in Wave 1)."""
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


def show_mesh(name, frame):
    """Unhide a mesh, setting its driving rig prop True first if it has
    one (boots prop: True = visible), KEYFRAMED at the render frame.
    Copied from render_wave1.py (proven in Wave 1 shot 08)."""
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
    """On the tsuyu body: disable 'suit hide' always; keep 'Bootshide'
    ON when boots are shown (so the body feet don't poke through the
    boots), OFF otherwise. NEVER touch the anatomy mask (vertex group
    'expose vagina' / modifier 'exposed vagina'). Copied from
    render_wave1.py (proven in Wave 1). Masks matched by VERTEX GROUP:
    in the baked blend the modifiers are named Mask/Mask.001/Mask.002."""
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


def apply_hide(names):
    """Hide meshes for the nude base AND honour driver-controlled
    visibility: Pond drives hide_render from rig custom props, so the
    driving property is set False first (same as render_clip.py)."""
    hidden = []
    for name in names:
        o = bpy.data.objects.get(name)
        if o is None:
            continue
        if o.animation_data:
            for d in list(o.animation_data.drivers):
                if d.data_path != "hide_render":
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
                                pb = t.id.pose.bones.get("properties")
                                if pb is not None:
                                    pb[m.group(1)] = False
        o.hide_render = True
        hidden.append(name)
    return hidden


def set_prop(pb, name, value):
    """Set a rig custom prop, tolerating int/float/bool storage: try
    the value as given, then int, then bool. Raises only if all fail."""
    for v in (value, int(value), bool(value)):
        try:
            pb[name] = v
            return v
        except Exception:
            continue
    raise TypeError("cannot set prop %r" % name)


def set_prop_keyed(pb, name, value, frame):
    """Set a rig custom prop AND keyframe it at the render frame.
    WHY (Wave 1 maker finding + 295 probe 2026-11-06): the baked action
    keyframes the rig props, and the depsgraph re-evaluates those
    keyframed values on every frame_set / update — a plain Python
    assignment is silently overwritten. Keyframing the wanted value at
    the render frame makes the EVALUATED value the wanted one.
    In-memory only; the blend is never saved. (Pattern copied from
    models-do-top15/scripts/render_clip.py.)"""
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


def apply_anatomy(args, frame):
    """Set the anatomy props on the rig's `properties` bone, KEYFRAMED
    at the shot's frame (the caller must call this AFTER frame_set for
    every shot — a single call before the loop does NOT survive the
    next frame_set, because the baked action re-asserts its keyframed
    values). Then VERIFY by reading the driven values back. Returns a
    dict of what was set and what the evaluated values are.
    MEASURED driver facts (295 probe 2026-11-06):
    - Penis/Bulge hide_render = not(prop): prop False = HIDDEN, so the
      correct hide values are penis=0, bulge=0 (the old defaults 1,1
      would make them VISIBLE).
    - Mask.002 ("expose vagina") show_render = not(expose): expose=True
      turns the mask OFF (show_render False) and the vulva shows.
    - PussySpread shape key = spread prop directly."""
    arm = None
    for o in bpy.data.objects:
        if o.type == "ARMATURE":
            arm = o
            break
    if arm is None:
        return {"error": "no armature found"}
    pb = arm.pose.bones.get("properties")
    if pb is None:
        return {"error": "no properties bone on armature"}
    keyed = {
        "[Hero] expose vagina": set_prop_keyed(
            pb, "[Hero] expose vagina", bool(args.expose), frame),
        "spread vagina": set_prop_keyed(
            pb, "spread vagina", float(args.spread), frame),
        "penis": set_prop_keyed(pb, "penis", float(args.penis), frame),
        "bulge": set_prop_keyed(pb, "bulge", float(args.bulge), frame),
    }
    # Let the drivers evaluate, then read everything back.
    bpy.context.view_layer.update()
    out = {
        "keyed": keyed,
        "props_set": {
            "[Hero] expose vagina": bool(args.expose),
            "spread vagina": float(args.spread),
            "penis": float(args.penis),
            "bulge": float(args.bulge),
        },
    }
    for name in ("Penis", "Bulge"):
        o = bpy.data.objects.get(name)
        if o is not None:
            out["hide_render_%s" % name] = bool(o.hide_render)
    # The "exposed vagina" modifier must NOT be killed by the mask loop
    # above, and its driven show_render must end up FALSE (exposed):
    # show_render = not(expose), so expose=True -> mask OFF -> visible.
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        for m in o.modifiers:
            if m.name == "exposed vagina":
                out["exposed_vagina_modifier"] = {
                    "object": o.name, "type": m.type,
                    "show_render_after_props": bool(m.show_render),
                }
    # PussySpread shape-key value after the spread prop.
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.shape_keys:
            kb = o.data.shape_keys.key_blocks.get("PussySpread")
            if kb is not None:
                out["PussySpread_value"] = float(kb.value)
                out["PussySpread_object"] = o.name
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
    Same as render_clip.py (proven)."""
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
    p.add_argument("--res", default="1024x1536")
    p.add_argument("--tex-dir", action="append", default=[])
    p.add_argument("--expose", type=int, default=1)
    p.add_argument("--spread", type=float, default=1.0)
    p.add_argument("--penis", type=float, default=0.0)
    p.add_argument("--bulge", type=float, default=0.0)
    return p.parse_args(argv)


SHOW = {"pond": {"tsuyu", "Hair", "boots"}}

# Framing: (target_z_fraction_of_height_from_bottom, framing_height_fraction)
# target z is measured from the bbox bottom; full = whole figure.
FRAMINGS = {
    "full": (0.50, 1.00),
    "face": (0.84, 0.32),   # head + shoulders + upper chest
    "body": (0.42, 0.58),   # shoulders to knees: breasts, belly, hips, thighs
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
    # 2:3 portrait still ~1.5x too tight — README fix #1, proven by
    # Wave 1's render_wave1.py. render_pack_v1.py still had the bug.)
    vfov = 2 * math.atan(12.0 / 50.0)
    dist = (fh * 1.18) / (2 * math.tan(vfov / 2))
    az = math.radians(azimuth_deg)
    # Front is -Y; rotate the offset around Z by the azimuth.
    ox = -math.sin(az) * dist
    oy = -math.cos(az) * dist
    cam.location = (cx + ox, cy + oy, tz)
    target = mathutils.Vector((cx, cy, tz))
    direction = target - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return {"target": [cx, cy, tz], "framing_height": fh,
            "cam_location": list(cam.location), "cam_dist": dist,
            "azimuth_deg": azimuth_deg}


def main():
    a = parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    with open(a.shots) as f:
        spec = json.load(f)
    show = SHOW[spec.get("model", "pond")]

    hidden = apply_hide([o.name for o in bpy.data.objects
                         if o.type == "MESH" and o.name not in show])
    # Mask modifiers on shown meshes hide body verts under a suit/boots —
    # with those hidden for the nude base, disable the masks or the body
    # has holes. NEVER touch the "exposed vagina" modifier: it is the
    # anatomy fix itself. And NEVER disable the Bootshide mask here:
    # it is handled per shot (set_masks_for_shot) — with boots shown it
    # must stay ON so the body feet don't poke through the boots.
    masks_off, subsurf_capped = [], []
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name in show:
            for m in o.modifiers:
                if m.name == "exposed vagina":
                    continue
                if m.type == "MASK" and getattr(
                        m, "vertex_group", None) == "Bootshide":
                    continue
                if m.type == "MASK":
                    m.show_render = False
                    masks_off.append((o.name, m.name))
                elif m.type == "SUBSURF" and m.render_levels > 1:
                    m.render_levels = 1
                    subsurf_capped.append((o.name, m.name))
    found_tex, missing_tex = relink_textures(a.tex_dir)
    print(json.dumps({"hidden_meshes": hidden, "masks_disabled": masks_off,
                      "subsurf_capped": subsurf_capped,
                      "textures_relinked": found_tex,
                      "textures_still_missing": missing_tex}), flush=True)
    # Anatomy props are set per shot INSIDE the loop (after frame_set),
    # keyframed at the shot frame — a single call before the loop is
    # overwritten by the baked action on the next frame_set.
    # (see apply_anatomy docstring).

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
    print(json.dumps({"ik_constraints_muted": ik_muted}), flush=True)

    scene = bpy.context.scene
    scene.render.fps = 30
    w, h = (int(x) for x in a.res.split("x"))
    setup_bright_scene(scene, w, h, a.samples)
    if "PackCam" in bpy.data.objects:
        cam = bpy.data.objects["PackCam"]
    else:
        cam_data = bpy.data.cameras.new("PackCam")
        cam_data.lens = 50
        cam = bpy.data.objects.new("PackCam", cam_data)
        scene.collection.objects.link(cam)
    # Portrait stills: lock the sensor fit to VERTICAL so the vertical
    # field of view is exactly 2*atan(12/50) = 27.0 deg (sensor height
    # 24 mm). Blender's AUTO fit does NOT give the 39.6 deg the old
    # formula assumed at 2:3 aspect — Wave 1 shot 07 proved it (head
    # cropped, waist out of frame). With VERTICAL locked, the distance
    # formula in frame_camera is exact at any portrait aspect.
    cam.data.sensor_fit = "VERTICAL"
    scene.camera = cam
    scene.render.image_settings.file_format = "PNG"

    results = []
    anatomy = None
    t0 = time.time()
    for shot in spec["shots"]:
        frame = int(shot["frame"])
        framing = shot.get("framing", "full")
        azimuth = float(shot.get("azimuth", 0))
        path = os.path.join(a.out_dir, shot["file"])
        if os.path.exists(path):
            print("SKIP exists %s" % shot["file"], flush=True)
            results.append({"file": shot["file"], "skipped": True})
            continue
        scene.frame_set(frame)
        # FRAME FIRST, then anatomy: keyframe the props at THIS frame so
        # the baked action cannot overwrite them, then update.
        anatomy = apply_anatomy(a, frame)
        print("ANATOMY %s frame=%d %s"
              % (shot["file"], frame, json.dumps(anatomy)), flush=True)
        # Boots ON for every Wave 2 front shot (Wave 1 fault: the back
        # view came out barefoot). Key the Boots prop True at this frame
        # (the baked action would otherwise re-assert False) and keep
        # the Bootshide mask ON so the body feet stay hidden under the
        # boots. Proven in Wave 1 shot 08.
        boots_shown = show_mesh("boots", frame)
        masks = set_masks_for_shot(True)
        print("BOOTS %s frame=%d %s masks=%s"
              % (shot["file"], frame, json.dumps(boots_shown),
                 json.dumps(masks)), flush=True)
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
        ev = None
        deps = None
        caminfo = frame_camera(scene, cam, mins, maxs, framing, azimuth)
        st = time.time()
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        el = time.time() - st
        print("SHOT_DONE %s frame=%d framing=%s azimuth=%s %.0fs"
              % (shot["file"], frame, framing, azimuth, el), flush=True)
        results.append({"file": shot["file"], "frame": frame,
                        "framing": framing, "azimuth": azimuth,
                        "seconds": round(el, 1), "bbox_min": mins,
                        "bbox_max": maxs, "camera": caminfo,
                        "anatomy": anatomy, "boots": boots_shown,
                        "masks": masks})
    print("PACK_DONE shots=%d elapsed=%.0fs"
          % (len(results), time.time() - t0), flush=True)
    with open(os.path.join(a.out_dir, "render-log.json"), "w") as f:
        json.dump({"anatomy": anatomy, "shots": results}, f, indent=1)


main()
