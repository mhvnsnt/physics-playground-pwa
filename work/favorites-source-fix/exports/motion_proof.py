#!/usr/bin/env python3
# Motion GLB + proof renders for one favorite, from the Pond-method export work blend.
# Usage: blender --background --python motion_proof.py -- --model <m> \
#   --work-blend <exports/m_work.blend> --motion-blend <retarget.blend> \
#   --armature <ArmatureName> [--action <ActionName>] \
#   --win-start <f> --win-end <f> --still-frame <f> \
#   --outdir <proof/m> --glb-out <exports/m_motion.glb> [--tex-dir <dir> ...]
# Appends the RETARGETED action from the motion blend, exports a motion GLB
# (the select file), then renders: front still + 3/4 still at 128 samples,
# front 24f + back 24f motion at 32 samples, 480x640, bright plain background.
import argparse, json, math, os, sys, time

import bpy
import mathutils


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
    # Render-safe scene: the DAZ originals store Cycles device=GPU,
    # denoiser=2 (invalid in 5.2) and use_compositing=True. The compositor
    # (empty node tree) inits the GPU/EGL backend at render start and
    # aborts with "Couldn't open libEGL.so.1" on this GPU-less box
    # (proven by bisection 2026-11-06: compositing ON aborts, OFF renders;
    # device/denoiser sets alone do NOT fix it). The tree is empty, so
    # disabling compositing changes nothing visually.
    scene.render.use_compositing = False
    scene.render.use_sequencer = False
    # Downscale textures for the PROOF RENDERS only (the motion GLB was
    # already exported above with full-res textures, and the motion blend
    # was already saved — this only affects the stills/frames rendered
    # next). Adri carries 32 images, many 4096px; Cycles loading them all
    # at render start OOM-killed the proof (rc=137, 2026-11-06 02:41).
    # Proof stills are 480x640, so 1024px textures are plenty.
    for im in bpy.data.images:
        try:
            w, h = im.size
        except Exception:
            continue
        if w > 1024 or h > 1024:
            s = 1024.0 / max(w, h)
            im.scale(int(w * s), int(h * s))
    world = bpy.data.worlds.new("ProofBright")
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
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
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
    if "ProofSun" not in bpy.data.objects:
        sun = bpy.data.objects.new("ProofSun",
                                   bpy.data.lights.new("ProofSun", "SUN"))
        sun.data.energy = 3.0
        sun.rotation_euler = (math.radians(30), 0, math.radians(20))
        scene.collection.objects.link(sun)
        for name, loc, energy in (("ProofKey", (2.0, -3.0, 2.5), 400),
                                  ("ProofFill", (-2.0, -2.5, 1.5), 250)):
            li = bpy.data.lights.new(name, "AREA")
            li.energy = energy
            li.shape = "DISK"
            li.size = 1.5
            ob = bpy.data.objects.new(name, li)
            ob.location = loc
            ob.rotation_euler = (math.radians(60), 0, 0)
            scene.collection.objects.link(ob)


def bbox_at(frame):
    scene = bpy.context.scene
    scene.frame_set(frame)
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


def place_camera(name, mins, maxs, azimuth_deg):
    scene = bpy.context.scene
    cx = (mins[0] + maxs[0]) / 2
    cy = (mins[1] + maxs[1]) / 2
    cz = (mins[2] + maxs[2]) / 2
    height = maxs[2] - mins[2]
    if name in bpy.data.objects:
        cam = bpy.data.objects[name]
    else:
        cam_data = bpy.data.cameras.new(name)
        cam_data.lens = 50
        cam = bpy.data.objects.new(name, cam_data)
        scene.collection.objects.link(cam)
    scene.camera = cam
    vfov = 2 * math.atan(18.0 / 50.0)
    dist = (height * 1.18) / (2 * math.tan(vfov / 2))
    az = math.radians(azimuth_deg)
    # azimuth 0 = front (-Y side), 180 = back (+Y), 45 = front 3/4
    cam.location = (cx + dist * math.sin(az), cy - dist * math.cos(az), cz)
    direction = mathutils.Vector((cx, cy, cz)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return list(cam.location), dist


def iter_action_fcurves(a):
    """Yield an action's fcurves. Blender 5.2 layered actions have no
    Action.fcurves — traverse layers/strips/channelbag, which is a
    callable taking the action's slot."""
    try:
        yield from a.fcurves
        return
    except AttributeError:
        pass
    slots = getattr(a, 'slots', [])
    slot = slots[0] if len(slots) else None
    for layer in getattr(a, 'layers', []):
        for strip in layer.strips:
            cb = getattr(strip, 'channelbag', None)
            if cb is None:
                continue
            if callable(cb):
                try:
                    cb = cb(slot) if slot is not None else cb()
                except Exception:
                    continue
            if cb is None:
                continue
            try:
                yield from cb.fcurves
            except Exception:
                continue


def count_action_fcurves(a):
    """Count an action's fcurves (Blender 5.2 layered actions have no
    Action.fcurves — count via layers/strips/channelbag, which is a
    callable in 5.2 taking the slot)."""
    return sum(1 for _ in iter_action_fcurves(a))


def fix_rotation_modes(arm, action):
    """The retarget bakes key rotation_euler fcurves, but Daz rigs keep
    many bones in QUATERNION (or YZX) rotation mode — euler fcurves on
    such bones are DEAD (the bone's matrix never changes; the exporter
    samples 2 identical keys) or misinterpreted (wrong euler order).
    Set rotation_mode='XYZ' on every bone the action keys with euler
    fcurves, so the baked values actually drive the pose. Working copy
    only — the original blend is never touched."""
    fixed = []
    for fc in iter_action_fcurves(action):
        if '.rotation_euler' not in fc.data_path:
            continue
        try:
            name = fc.data_path.split('"')[1]
        except IndexError:
            continue
        pb = arm.pose.bones.get(name)
        if pb is None or pb.rotation_mode == 'XYZ':
            continue
        old = pb.rotation_mode
        pb.rotation_mode = 'XYZ'
        fixed.append((name, old))
    return fixed

def main():
    argv = sys.argv[sys.argv.index('--') + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True)
    p.add_argument("--work-blend", required=True)
    p.add_argument("--motion-blend", required=True)
    p.add_argument("--armature", required=True)
    p.add_argument("--action", default=None)
    p.add_argument("--win-start", type=int, required=True)
    p.add_argument("--win-end", type=int, required=True)
    p.add_argument("--still-frame", type=int, required=True)
    p.add_argument("--outdir", required=True)
    p.add_argument("--glb-out", required=True)
    p.add_argument("--tex-dir", action="append", default=[])
    # Meshes to hide for this proof (comma-separated). The retarget bakes
    # hide clothing/props so the body motion reads cleanly; the proof
    # matches the bake's hidden list (v301: Bottom, Bra, Dress, Top,
    # Pantie, Pastie, Necklace, Plane; v151: PS Panty Mesh, Mask).
    p.add_argument("--hide-meshes", default="")
    # Qhala v153 keys IK-target LOCATIONS (not FK rotations) and needs the
    # live IK chain: muting IK constraints would freeze her limbs in T-pose
    # (v153_run.json ik_constraints_note). Pass --keep-constraints for her.
    p.add_argument("--keep-constraints", action="store_true")
    # Motion proof frames are a SHORT window (default = win range). The GLB
    # always carries the full win range; only the rendered frames are cut.
    p.add_argument("--render-start", type=int, default=None)
    p.add_argument("--render-end", type=int, default=None)
    a = p.parse_args(argv)
    os.makedirs(a.outdir, exist_ok=True)
    rep = {'model': a.model, 'work_blend': a.work_blend,
           'motion_blend': a.motion_blend}

    bpy.ops.wm.open_mainfile(filepath=a.work_blend)
    arm = bpy.data.objects.get(a.armature)
    assert arm is not None and arm.type == 'ARMATURE', 'armature not found: ' + a.armature
    # hide the bake's hidden meshes (clothing/props) so body motion reads
    hide_names = [s.strip() for s in a.hide_meshes.split(',') if s.strip()]
    hidden = []
    for nm in hide_names:
        o = bpy.data.objects.get(nm)
        if o is not None:
            o.hide_render = True
            o.hide_viewport = True
            hidden.append(nm)
    rep['hidden_meshes'] = hidden
    print('MOTION_HIDDEN', hidden, flush=True)
    # append the retarget action from the motion blend
    with bpy.data.libraries.load(a.motion_blend, link=False) as (src, dst):
        names = [n for n in src.actions if 'RETARGET' in n.upper()]
        if a.action:
            names = [a.action] if a.action in src.actions else names
        assert names, 'no RETARGET action in ' + a.motion_blend
        # pick the action with the most fcurves
        dst.actions = names
    best, best_n = None, -1
    for act in dst.actions:
        if act is None:
            continue
        n = count_action_fcurves(act)
        if n > best_n:
            best, best_n = act, n
    assert best is not None, 'appended action is None'
    rep['action'] = best.name
    rep['action_fcurves'] = best_n
    rep['action_frame_range'] = list(best.frame_range)
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = best
    print('MOTION_ACTION', best.name, 'fcurves', best_n,
          'range', list(best.frame_range), flush=True)
    # rotation-mode fix: euler fcurves are dead on QUATERNION/YZX bones
    fixed_modes = fix_rotation_modes(arm, best)
    rep['rotation_modes_fixed'] = fixed_modes
    print('MOTION_ROTMODE_FIXED', len(fixed_modes), fixed_modes, flush=True)

    # mute IK / copy / stretch / track constraints so the baked FK action drives
    # (SKIPPED with --keep-constraints: Qhala's action keys IK targets live)
    muted = []
    if not a.keep_constraints:
        for o in bpy.data.objects:
            if o.type == "ARMATURE":
                for b in o.pose.bones:
                    for c in b.constraints:
                        if c.type in ("IK", "COPY_TRANSFORMS", "COPY_LOCATION",
                                      "COPY_ROTATION", "STRETCH_TO",
                                      "DAMPED_TRACK", "TRACK_TO"):
                            c.mute = True
                            muted.append((o.name, b.name, c.name))
    rep['constraints_muted'] = len(muted)
    rep['constraints_kept_live'] = bool(a.keep_constraints)

    found_tex, missing_tex = relink_textures(a.tex_dir)
    rep['textures_relinked'] = found_tex
    rep['textures_still_missing'] = missing_tex

    # export the motion GLB (character meshes + armatures, with the action)
    scene = bpy.context.scene
    scene.frame_start = a.win_start
    scene.frame_end = a.win_end
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects:
        if (o.type in ('MESH', 'ARMATURE')) and not o.hide_render:
            o.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.context.scene.frame_set(a.win_start)
    bpy.ops.export_scene.gltf(
        filepath=a.glb_out, export_format='GLB',
        export_materials='EXPORT', export_image_format='AUTO',
        export_texcoords=True, export_normals=True, export_tangents=False,
        export_animations=True, export_frame_range=True, export_force_sampling=True,
        export_skins=True, export_morph=True, export_morph_normal=True,
        export_morph_tangent=False, use_selection=True, export_yup=True)
    rep['motion_glb'] = a.glb_out
    rep['motion_glb_bytes'] = os.path.getsize(a.glb_out)
    print('MOTION_GLB', a.glb_out, rep['motion_glb_bytes'], flush=True)
    bpy.ops.wm.save_mainfile(filepath=os.path.join(a.outdir, a.model + '_motion.blend'))

    # proof renders: stills at 128 samples, motion at 32, 480x640
    setup_bright_scene(scene, 480, 640, 128)
    scene.render.fps = 30
    scene.render.image_settings.file_format = "PNG"
    mins, maxs = bbox_at(a.still_frame)
    rep['bbox_min'] = [round(v, 3) for v in mins]
    rep['bbox_max'] = [round(v, 3) for v in maxs]
    # front still
    loc, dist = place_camera("ProofCamFront", mins, maxs, 0)
    scene.frame_set(a.still_frame)
    scene.render.filepath = os.path.join(a.outdir, "still_front.png")
    bpy.ops.render.render(write_still=True)
    # 3/4 still
    place_camera("ProofCam34", mins, maxs, 45)
    scene.frame_set(a.still_frame)
    scene.render.filepath = os.path.join(a.outdir, "still_34.png")
    bpy.ops.render.render(write_still=True)
    print('STILLS_DONE', flush=True)
    # motion: front then back, 32 samples — SHORT render window only
    # (GLB above already carries the full win range)
    rs = a.render_start if a.render_start is not None else a.win_start
    re_ = a.render_end if a.render_end is not None else a.win_end
    rep['render_window'] = [rs, re_]
    scene.cycles.samples = 32
    for view, az in (("front", 0), ("back", 180)):
        place_camera("ProofCam_" + view, mins, maxs, az)
        d = os.path.join(a.outdir, "motion_" + view)
        os.makedirs(d, exist_ok=True)
        t0 = time.time()
        done = 0
        for fr in range(rs, re_ + 1):
            path = os.path.join(d, "frame_%04d.png" % fr)
            if os.path.exists(path):
                continue
            scene.frame_set(fr)
            scene.render.filepath = path
            bpy.ops.render.render(write_still=True)
            done += 1
        print('MOTION_DONE', view, 'frames', done,
              'elapsed_s', round(time.time() - t0, 1), flush=True)
    rep['stills'] = ["still_front.png", "still_34.png"]
    rep['motion_frames'] = (re_ - rs + 1) * 2
    with open(os.path.join(a.outdir, a.model + '_motion_proof.json'), 'w') as f:
        json.dump(rep, f, indent=1)
    print('MOTION_PROOF_DONE', json.dumps(rep), flush=True)


main()
