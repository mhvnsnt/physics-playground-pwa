#!/usr/bin/env python3
"""Zoom variant of render_clip_orbit.py (ONE-OFF for the Pond 471 W1
feet-end clip, zoomed +50%, 2026-11-07). Identical to render_clip_orbit.py
except --dist-scale multiplies the computed camera distance (0.667 =
12.24 -> ~8.16, she reads 50% bigger). Same orbit angle, same height,
same look-at point — a dolly-in only. Feet-end camera check was
2026-11-07 (frame_1985.png, dist 12.24). Identical to render_clip_v2.py
except the camera: the stock camera sits at (cx, cy - dist, cz) — her
left side; this one orbits +90 deg about world Z through the focus to
(cx + dist, cy, cz) — her FEET end. Same distance, same height, same
look-at point. See the ORBIT comment at the camera block. RUNS INSIDE
BLENDER ONLY. One frame at a time: pass --start/--end for the single
frame wanted, with --cam-start/--cam-end = the full clip range so the
bbox/dist match the stock render exactly."""
import argparse, json, math, os, re, sys, time

import bpy
import mathutils


def set_prop_keyed(pb, name, value, frame):
    """Set a rig custom prop AND keyframe it at the render frame.
    WHY (Wave 1 maker finding): the baked action keyframes the rig props,
    and the depsgraph re-evaluates those keyframed values on every
    frame_set / update — a plain Python assignment is silently
    overwritten. Keyframing the wanted value at the render frame makes
    the EVALUATED value the wanted one. In-memory only; the blend is
    never saved. Returns True if the keyframe landed.
    (Pattern copied from pond-art-pack/v1/render_wave1.py.)"""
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
    props (e.g. pose.bones["properties"]["[Hero] Suit"]) — a plain
    hide_render=True assignment is overwritten by the driver on the
    next evaluation, so the driving property is set False first,
    KEYFRAMED at the render frame so the baked action cannot overwrite
    it (see set_prop_keyed). NEVER call this on Penis/Bulge (see
    LEAVE_ALONE): the saved blend has them author-hidden and their
    drivers hide them at prop False — setting the prop is unnecessary
    and the Wave-1 maker measured the plain-set path as the blob bug.
    Returns the list of hidden names."""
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


def apply_anatomy(pb, frame):
    """Pond CLOSED rest (labia-realism build, 2026-11-08): expose the pussy
    (mask OFF so the vulva shows) but DO NOT spread it — spread vagina=0.0
    (the old script keyed 1.0 here, which is part of the open look), and
    key the pelvic rig props to rest/closed every frame so the baked
    action cannot overwrite them (same keyed-prop pattern as set_prop_keyed).
    LIFE stays on (breathing/heartbeat drivers are additive).
    Returns {prop: keyed?}."""
    if pb is None:
        return {}
    out = {
        "[Hero] expose vagina": set_prop_keyed(
            pb, "[Hero] expose vagina", True, frame),
        "spread vagina": set_prop_keyed(pb, "spread vagina", 0.0, frame),
    }
    for prop, value in (("pelvic_open", 0.0),
                        ("pelvic_spread_override", 0.0),
                        ("penetration", 0.0),
                        ("life_enable", 1.0)):
        try:
            out[prop] = set_prop_keyed(pb, prop, value, frame)
        except Exception:
            out[prop] = False
    return out


def relink_textures(tex_dirs):
    """Point missing image textures (//textures/...) at a textures dir on
    disk. NOTE: filepath only, NO reload() — reloading every image up
    front forces all of them (including ones for hidden meshes) into RAM
    and got the render OOM-killed; Cycles loads each texture on demand
    at render time from the corrected path. Render-time only; the
    original .blend is never saved over. Returns (found, still_missing)."""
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
    """Fresh plain-white world (replaces any HDRI/blacked world),
    film_transparent OFF, bright lights, Cycles limits for CPU speed."""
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
    p.add_argument("--cam-start", type=int, default=None,
                   help="v2 FIX (471 W1 camera pops): if set, the camera "
                        "is computed from the UNION bbox sampled over "
                        "[--cam-start, --cam-end] (every 8th frame + "
                        "endpoints) instead of the chunk's start frame, "
                        "so every chunk of one clip shares ONE fixed "
                        "camera. Pass the full clip range for every chunk.")
    p.add_argument("--cam-end", type=int, default=None)
    p.add_argument("--frame-max-extent", action="store_true",
                   help="v2 FIX (471 W1 tight framing): frame by "
                        "max(height, width/aspect) instead of height "
                        "only, so a spread-out pose wider than the "
                        "portrait frame still fits.")
    p.add_argument("--dist-scale", type=float, default=1.0,
                   help="Zoom: multiply the computed camera distance by "
                        "this factor (0.667 = 50%% bigger in frame). "
                        "Angle, height and look-at point are unchanged.")
    return p.parse_args(argv)


SHOW = {
    "adri": {"Adri Mesh", "Eyelashes", "Hair 1", "Hair 2"},
    "kiriko-original": {"Kiriko Mesh", "Kiriko Hair Mesh",
                        "Kiriko Eyebrowns Mesh",
                        "Genesis 8 Female Eyelashes Mesh"},
    "pond": {"tsuyu", "Hair"},
}

# Pond only: NEVER hidden by this script, never prop-touched. The saved
# blend has Penis/Bulge author-hidden and every hide_render driver is
# not(var) (measured 2026-11-06), so prop False = hidden and they stay
# hidden untouched. Passing them to apply_hide risks unhiding them.
LEAVE_ALONE = {
    "pond": {"Penis", "Bulge"},
}


def main():
    a = parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    show = SHOW[a.model]
    leave_alone = LEAVE_ALONE.get(a.model, set())
    hide_list = [o.name for o in bpy.data.objects
                 if o.type == "MESH" and o.name not in show
                 and o.name not in leave_alone]
    arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
    pb = arm.pose.bones.get("properties") if arm is not None else None
    # FRAME FIRST for the camera bbox: the baked action owns the rig
    # props, so the frame must be set before any prop is touched — and
    # every prop change is keyframed at the render frame (see
    # set_prop_keyed), or the action's keyframed False wins at render.
    scene = bpy.context.scene
    scene.render.fps = 30
    scene.frame_start = a.start
    scene.frame_end = a.end
    scene.frame_set(a.start)
    # apply_hide also flips any rig custom prop driving that visibility
    # (Pond's "[Hero] Suit/Gloves/Boots" props), or the driver unhides it.
    # Keyframed at the start frame; re-applied per frame in the loop.
    hidden = apply_hide(hide_list, a.start)
    # Mask modifiers on shown meshes hide body verts under a suit/boots
    # (Pond) — with those hidden for the nude base, disable the masks or
    # the body has holes. Cap Subsurf render levels to 1 (CPU speed).
    # NEVER touch the anatomy mask (name "exposed vagina" / vertex group
    # "expose vagina"): its driver sets it from the expose prop, and the
    # anatomy fix needs it driven, not killed.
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
    # Mute IK constraints on every armature (Pond's forearm/shin/hand/foot
    # IK overrides FK rotations) so the baked FK retarget moves the limbs.
    # Kiriko Genesis is also COPY_TRANSFORMS/STRETCH_TO-driven from Rigify
    # DEF bones — mute those overrides too (same list as the bake script).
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

    # bright plain background + lights + Cycles limits (fresh white world)
    w, h = (int(x) for x in a.res.split("x"))
    setup_bright_scene(scene, w, h, a.samples)

    # camera from the bounding box of the shown meshes.
    # v2 FIX (471 W1 camera pops + tight framing): by default the camera
    # is computed from the chunk's start frame only — but run_chunks.sh
    # renders one clip in 16f chunks, each a separate Blender invocation,
    # so the camera moved at every chunk boundary (11 jumps in W1) and
    # the framing fit height only (a spread-out thrust pose is wider
    # than the portrait frame). With --cam-start/--cam-end the camera is
    # computed from the UNION bbox sampled over the FULL clip range
    # (every 8th frame + endpoints), so every chunk shares ONE fixed
    # camera; with --frame-max-extent the distance fits
    # max(height, width/aspect) instead of height only. Both are opt-in
    # so other lanes' in-progress renders keep their existing camera.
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
            if o.type == "MESH" and not o.hide_render:
                ev = o.evaluated_get(deps)
                for c in ev.bound_box:
                    wv = o.matrix_world @ mathutils.Vector(c)
                    for i in range(3):
                        mins[i] = min(mins[i], wv[i])
                        maxs[i] = max(maxs[i], wv[i])
        ev = None
        deps = None
    # Free the evaluated depsgraph before rendering: keeping it referenced
    # holds a second full copy of the deformed geometry in RAM (this VM
    # OOM-kills renders when other lanes are running).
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
    # ORBIT (+90 deg about world Z through the focus): the stock script
    # puts the camera at (cx, cy - dist, cz) — the -Y side (her LEFT side
    # for W1: head image-left = world -X, feet image-right = world +X,
    # verified on frame_1985.png + the source CSV nose_x 0.31 < foot_x
    # 0.65-0.82). Rotating the offset (0, -dist) by +90 deg about Z:
    # (x, y) -> (-y, x) gives (+dist, 0), i.e. camera at (cx + dist, cy,
    # cz) — the +X end, her FEET. Same distance, same height (cz), same
    # look-at point (cx, cy, cz). -90 deg would put it at her HEAD.
    # This is an ORBIT (camera moves around her), not a roll (camera
    # spins about its own lens axis). Rotation is by math, not by eye.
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
    anatomy_failures = []
    for frame in range(a.start, a.end + 1):
        path = os.path.join(a.out_dir, "frame_%04d.png" % frame)
        if os.path.exists(path):
            continue
        # FRAME FIRST, then visibility: re-apply the keyed hide + the
        # Pond anatomy props at THIS frame (the baked action would
        # otherwise re-assert its keyframed False on frame_set), then
        # update before rendering.
        scene.frame_set(frame)
        apply_hide(hide_list, frame)
        if a.model == "pond":
            keyed = apply_anatomy(pb, frame)
            for k, v in keyed.items():
                if not v:
                    anatomy_failures.append((frame, k))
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
    if anatomy_failures:
        print("ANATOMY_KEYFRAME_FAILURES %s" % json.dumps(anatomy_failures),
              flush=True)


main()
