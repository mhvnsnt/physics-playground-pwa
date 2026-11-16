#!/usr/bin/env python3
"""Pond 471 W1 COMBINED re-render — life + repivot proof (2026-11-11).
Adapted from models-do-top15/scripts/render_clip_orbit_zoom.py (the
feet-end zoom render, 2026-11-07/08). Same framing so Jay can compare:
feet-end orbit camera (+90 deg about world Z), dist-scale 0.667,
--cam-start/--cam-end 1868/2103 --frame-max-extent, 540x960, Cycles
32 samples, bright white world. RUNS INSIDE BLENDER ONLY.

DELIBERATE DIFFERENCES from the old script (each one named):
1. BASE BLEND is v471-pond-v10-repivot.blend, active action
   RETARGETED_TOP15_v471_pond_v10_sharefix_smooth_repivot. Do NOT
   set the active action back to v7 by name (loses re-pivot + elbow).
   Do NOT render from v471-pond-v10-repivot-elbow.blend (superseded).
2. PELVIC DEFAULT, not the old anatomy call: the old script keyed
   `spread vagina` = 1.0 at every frame (that IS the open look the
   pelvic build fixed). This script keys `[Hero] expose vagina` = True
   (vulva visible so the closed slit can be seen) and
   `spread vagina` = 0.0 plus pelvic_open / pelvic_spread /
   pelvic_spread_override / penetration = 0.0 — the CLOSED default.
   The open/dilated preset is an option, not the default.
3. FLOOR + STEP SHOWN: Floor_W1 and Step_W1 (the contact surfaces
   the re-pivot pinned her to) render visible, so the contact can be
   judged on screen. They have no materials (default grey). The
   CAMERA bbox is still computed from tsuyu + Hair ONLY, so the
   framing matches the earlier renders exactly.
4. BOOTS stay hidden (as in the earlier renders — bare feet, so the
   comparison is apples-to-apples). The re-pivot sole-contact numbers
   were measured on the boot mesh; the visible bare foot sits ~one
   boot-sole thickness above the boot sole by construction.
5. relink_textures skips PACKED images (all textures in this blend
   are packed; repointing their filepath is pointless).
6. Mask handling unchanged: non-anatomy masks disabled on shown
   meshes (they are already off in the saved blend); the anatomy
   mask (Mask.002 / 'expose vagina') stays driver-driven.
"""
import argparse, json, math, os, re, sys, time

import bpy
import mathutils


def set_prop_keyed(pb, name, value, frame):
    """Set a rig custom prop AND keyframe it at the render frame.
    The baked action keyframes the rig props, and the depsgraph
    re-evaluates those keyframed values on every frame_set — a plain
    Python assignment is silently overwritten. Keyframing the wanted
    value at the render frame makes the EVALUATED value the wanted
    one. In-memory only; the blend is never saved."""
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


def apply_hide(names, frame):
    """Hide meshes for the nude base AND honour driver-controlled
    visibility: some rigs (Pond) drive hide_render from rig custom
    props — the driving property is set False first, KEYFRAMED at the
    render frame so the baked action cannot overwrite it. NEVER call
    this on Penis/Bulge: the saved blend has them author-hidden and
    their drivers hide them at prop False."""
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
                                    set_prop_keyed(pb, m.group(1), False,
                                                   frame)
        o.hide_render = True
        hidden.append(name)
    return hidden


def apply_pelvic_default(pb, frame):
    """Pond pelvic default (CLOSED), keyframed at the render frame.
    expose=True so the vulva is visible (Mask.002 off) and the closed
    slit can be seen; everything that opens it stays 0.0. This
    REPLACES the old apply_anatomy, which keyed spread vagina = 1.0
    (the open look). Returns {prop: keyed?}."""
    if pb is None:
        return {}
    out = {
        "[Hero] expose vagina": set_prop_keyed(
            pb, "[Hero] expose vagina", True, frame),
        "spread vagina": set_prop_keyed(pb, "spread vagina", 0.0, frame),
        "pelvic_open": set_prop_keyed(pb, "pelvic_open", 0.0, frame),
        "pelvic_spread": set_prop_keyed(pb, "pelvic_spread", 0.0, frame),
        "pelvic_spread_override": set_prop_keyed(
            pb, "pelvic_spread_override", 0.0, frame),
        "penetration": set_prop_keyed(pb, "penetration", 0.0, frame),
    }
    return out


def relink_textures(tex_dirs):
    """Point missing image textures at a textures dir on disk.
    Skips PACKED images (they load from the blend). Filepath only,
    NO reload() — reloading every image forces them all into RAM."""
    found, missing = [], []
    for im in bpy.data.images:
        if im.has_data or not im.filepath:
            continue
        if im.packed_file is not None:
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
    """Fresh plain-white world, film_transparent OFF, bright lights,
    Cycles limits for CPU speed."""
    world = bpy.data.worlds.new("Top15Bright")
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
    if "Top15Sun" not in bpy.data.objects:
        sun = bpy.data.objects.new("Top15Sun",
                                   bpy.data.lights.new("Top15Sun", "SUN"))
        sun.data.energy = 3.0
        sun.rotation_euler = (math.radians(30), 0, math.radians(20))
        scene.collection.objects.link(sun)
        for name, loc, energy in (("Top15Key", (2.0, -3.0, 2.5), 400),
                                  ("Top15Fill", (-2.0, -2.5, 1.5), 250)):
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
    p.add_argument("--model", required=True)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--start", type=int, default=1)
    p.add_argument("--end", type=int, required=True)
    p.add_argument("--res", default="540x960")
    p.add_argument("--samples", type=int, default=32)
    p.add_argument("--tex-dir", action="append", default=[])
    p.add_argument("--cam-start", type=int, default=None)
    p.add_argument("--cam-end", type=int, default=None)
    p.add_argument("--frame-max-extent", action="store_true")
    p.add_argument("--dist-scale", type=float, default=1.0)
    return p.parse_args(argv)


SHOW = {
    "pond": {"tsuyu", "Hair", "Floor_W1", "Step_W1"},
}
# Camera bbox is computed from these ONLY (matches the earlier
# renders exactly — the 6x6 floor plane must not blow up the bbox).
CAM_MESHES = {
    "pond": {"tsuyu", "Hair"},
}

LEAVE_ALONE = {
    "pond": {"Penis", "Bulge"},
}


def main():
    a = parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    show = SHOW[a.model]
    cam_meshes = CAM_MESHES[a.model]
    leave_alone = LEAVE_ALONE.get(a.model, set())
    hide_list = [o.name for o in bpy.data.objects
                 if o.type == "MESH" and o.name not in show
                 and o.name not in leave_alone]
    arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
    pb = arm.pose.bones.get("properties") if arm is not None else None
    # SAFETY: never render from the wrong action. The repivot action
    # carries the re-pivot AND the elbow fix; v7 loses both, the
    # repivot-elbow file regressed the elbow.
    act = arm.animation_data.action if arm and arm.animation_data else None
    act_name = act.name if act else None
    print(json.dumps({"active_action": act_name}), flush=True)
    if act_name != "RETARGETED_TOP15_v471_pond_v10_sharefix_smooth_repivot":
        print("WRONG_ACTIVE_ACTION %s — refusing to render" % act_name,
              flush=True)
        raise SystemExit(2)
    scene = bpy.context.scene
    scene.render.fps = 30
    scene.frame_start = a.start
    scene.frame_end = a.end
    scene.frame_set(a.start)
    hidden = apply_hide(hide_list, a.start)
    masks_off, subsurf_capped = [], []
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name in show:
            for m in o.modifiers:
                if m.type == "MASK":
                    if m.name == "exposed vagina" or \
                            getattr(m, "vertex_group", None) == "expose vagina":
                        continue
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
    scene.frame_start = a.start
    scene.frame_end = a.end

    w, h = (int(x) for x in a.res.split("x"))
    setup_bright_scene(scene, w, h, a.samples)

    if a.cam_start is not None and a.cam_end is not None:
        cam_frames = sorted(set(list(range(a.cam_start, a.cam_end + 1, 8))
                                + [a.cam_start, a.cam_end]))
    else:
        cam_frames = [a.start]
    mins = [1e9] * 3
    maxs = [-1e9] * 3
    for _cf in cam_frames:
        scene.frame_set(_cf)
        deps = bpy.context.evaluated_depsgraph_get()
        for o in bpy.data.objects:
            if o.type == "MESH" and o.name in cam_meshes \
                    and not o.hide_render:
                ev = o.evaluated_get(deps)
                for c in ev.bound_box:
                    wv = o.matrix_world @ mathutils.Vector(c)
                    for i in range(3):
                        mins[i] = min(mins[i], wv[i])
                        maxs[i] = max(maxs[i], wv[i])
        ev = None
        deps = None
    cx = (mins[0] + maxs[0]) / 2
    cy = (mins[1] + maxs[1]) / 2
    cz = (mins[2] + maxs[2]) / 2
    height = maxs[2] - mins[2]
    width = maxs[0] - mins[0]
    w, h = (int(x) for x in a.res.split("x"))
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    if "Top15Cam" in bpy.data.objects:
        cam = bpy.data.objects["Top15Cam"]
    else:
        cam_data = bpy.data.cameras.new("Top15Cam")
        cam_data.lens = 50
        cam = bpy.data.objects.new("Top15Cam", cam_data)
        scene.collection.objects.link(cam)
    scene.camera = cam
    vfov = 2 * math.atan(18.0 / 50.0)
    if a.frame_max_extent:
        eff_height = max(height, width / (w / h))
    else:
        eff_height = height
    dist = (eff_height * 1.18) / (2 * math.tan(vfov / 2))
    dist_unscaled = dist
    dist = dist * a.dist_scale
    # ORBIT (+90 deg about world Z through the focus): camera at
    # (cx + dist, cy, cz) — her FEET end. Same distance, same height,
    # same look-at point as the earlier feet-end renders.
    ox, oy = 0.0, -dist
    rx, ry = -oy, ox
    cam.location = (cx + rx, cy + ry, cz)
    direction = mathutils.Vector((cx, cy, cz)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    print(json.dumps({"hidden_meshes": hidden, "bbox_min": mins,
                      "bbox_max": maxs, "cam_location": list(cam.location),
                      "cam_focus": [cx, cy, cz], "cam_dist": dist,
                      "cam_frames_sampled": cam_frames,
                      "eff_height": eff_height,
                      "dist_unscaled": dist_unscaled,
                      "dist_scale": a.dist_scale, "orbit_deg": 90,
                      "orbit_axis": "world Z", "cam_side": "feet (+X)"}),
          flush=True)

    scene.render.image_settings.file_format = "PNG"
    t0 = time.time()
    done = 0
    pelvic_failures = []
    for frame in range(a.start, a.end + 1):
        path = os.path.join(a.out_dir, "frame_%04d.png" % frame)
        if os.path.exists(path):
            continue
        scene.frame_set(frame)
        apply_hide(hide_list, frame)
        if a.model == "pond":
            keyed = apply_pelvic_default(pb, frame)
            for k, v in keyed.items():
                if not v:
                    pelvic_failures.append((frame, k))
        bpy.context.view_layer.update()
        # DEPSGRAPH QUIRK (measured 2026-11-11, diag_expose1868): after
        # keyframing a rig prop, ONE view_layer.update() leaves the
        # evaluated depsgraph STALE (new key not yet applied — the
        # f1868 expose prop still read False). A second frame_set to
        # the same frame + update forces the fresh evaluation. Free
        # insurance that the render sees the keyframed pelvic default.
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        done += 1
        if done % 10 == 0:
            el = time.time() - t0
            print("RENDER_PROGRESS frame=%d done=%d elapsed=%.0fs avg=%.1fs/f"
                  % (frame, done, el, el / done), flush=True)
    print("RENDER_DONE model=%s frames=%d-%d rendered=%d elapsed=%.0fs"
          % (a.model, a.start, a.end, done, time.time() - t0), flush=True)
    if pelvic_failures:
        print("PELVIC_KEYFRAME_FAILURES %s" % json.dumps(pelvic_failures),
              flush=True)


main()
