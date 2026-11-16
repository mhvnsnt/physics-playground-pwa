#!/usr/bin/env python3
"""Cycles render step (models-do-top15 render pass). RUNS INSIDE BLENDER ONLY.
KAGGLE PATCH: GPU single-device (was CPU) + ANUS_RimTorus added to the SHOW list
(the v4an rim torus did not exist when the original script was written).
Opens a BAKED .blend (from retarget_top15.py), hides every mesh not in the
model's SHOW list, sets a bright plain background + lights, frames the full
body with a front camera computed from the frame-1 bounding box, and renders
a PNG sequence (resume: existing frames are skipped).
Usage:
  blender --background <baked.blend> --python render_clip.py -- \
    --model kiriko-original --out-dir out/v151-kiriko/frames \
    --start 1 --end 160 [--res 540x960] [--samples 32]
Then encode with ffmpeg (see run_render.sh).
"""
import argparse, json, math, os, re, sys, time

import bpy
import mathutils


def apply_hide(names):
    """Hide meshes for the nude base AND honour driver-controlled
    visibility: some rigs (Pond) drive hide_render from rig custom
    props (e.g. pose.bones["properties"]["[Hero] Suit"]) — a plain
    hide_render=True assignment is overwritten by the driver on the
    next evaluation, so the driving property is set False first.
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
                                    pb[m.group(1)] = False
        o.hide_render = True
        hidden.append(name)
    return hidden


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
    scene.cycles.device = "GPU"
    # Kaggle single-GPU fix: enable ONLY the first CUDA device (last run died exit 137 with all devices enumerated)
    _prefs = bpy.context.preferences.addons['cycles'].preferences
    _prefs.compute_device_type = 'CUDA'
    _prefs.get_devices()
    for _d in _prefs.devices:
        _d.use = False
    for _d in _prefs.devices:
        if _d.type == 'CUDA':
            _d.use = True
            break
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
    p.add_argument("--focus", default="full", choices=["full", "hips"])
    p.add_argument("--samples", type=int, default=32)
    p.add_argument("--tex-dir", action="append", default=[])
    p.add_argument("--no-sim", action="store_true",
                   help="diagnostic only: disable Cloth modifiers (sim off)")
    p.add_argument("--mat-override", action="store_true",
                   help="diagnostic only: replace all materials with a single simple diffuse (material override)")
    p.add_argument("--rest-pose", action="store_true",
                   help="diagnostic only: set every armature to rest pose (pose muted)")
    p.add_argument("--only-mesh", action="append", default=None,
                   help="diagnostic only: hide all visible meshes except those whose name contains ANY of these substrings (repeatable)")
    return p.parse_args(argv)


SHOW = {
    "adri": {"Adri Mesh", "Eyelashes", "Hair 1", "Hair 2"},
    "kiriko-original": {"Kiriko Mesh", "Kiriko Hair Mesh",
                        "Kiriko Eyebrowns Mesh",
                        "Genesis 8 Female Eyelashes Mesh",
                        # v3an anus rebuild: the canal tube + sphincter
                        # rings are real visible organs — show them.
                        # (ANUS_CollisionProxy stays hidden: collision shell.)
                        "ANUS_CanalTube", "ANUS_IAS_Ring", "ANUS_EAS_Ring",
                        "ANUS_RimTorus"},
    "pond": {"tsuyu", "Hair"},
}


def main():
    a = parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    show = SHOW[a.model]
    # apply_hide also flips any rig custom prop driving that visibility
    # (Pond's "[Hero] Suit/Gloves/Boots" props), or the driver unhides it.
    hidden = apply_hide([o.name for o in bpy.data.objects
                         if o.type == "MESH" and o.name not in show])
    # Mask modifiers on shown meshes hide body verts under a suit/boots
    # (Pond) — with those hidden for the nude base, disable the masks or
    # the body has holes. Cap Subsurf render levels to 1 (CPU speed).
    masks_off, subsurf_capped = [], []
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name in show:
            for m in o.modifiers:
                if m.type == "MASK":
                    m.show_render = False
                    masks_off.append((o.name, m.name))
                elif m.type == "SUBSURF" and m.render_levels > 1:
                    m.render_levels = 1
                    subsurf_capped.append((o.name, m.name))
    # Diagnostic --no-sim: disable every Cloth modifier (sim off).
    # Mirrors the Kaggle patch (2026-11-06): the six sim meshes are
    # Kiriko Mesh.{belly,breast_L,breast_R,pelvis_rear,thigh_L,thigh_R}_sim.
    cloth_off = []
    if a.no_sim:
        for o in bpy.data.objects:
            if o.type == "MESH":
                for m in o.modifiers:
                    if m.type == "CLOTH":
                        m.show_render = False
                        cloth_off.append((o.name, m.name))
        print(json.dumps({"cloth_disabled_no_sim": cloth_off}), flush=True)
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
    # Diagnostic --rest-pose: set every armature to rest pose (pose muted).
    # Isolates whether the DEFORMATION at frame 2 is what hangs the render.
    # The camera bbox is computed after this, so it frames the rest-pose
    # (T-pose) mesh — framing will be off, which is fine for a diagnostic
    # (we only care whether it renders).
    if a.rest_pose:
        rest_arms = []
        for o in bpy.data.objects:
            if o.type == "ARMATURE":
                o.data.pose_position = "REST"
                rest_arms.append(o.name)
        print(json.dumps({"rest_pose_armatures": rest_arms}), flush=True)
    # Diagnostic --only-mesh: hide every mesh set to render except those
    # whose name contains the substring. Follow-up isolation (run after the
    # rest-pose result): body-only = "Kiriko Mesh", ANUS-only = "ANUS".
    if a.only_mesh:
        kept, hidden_only = [], []
        for o in bpy.data.objects:
            if o.type == "MESH" and not o.hide_render:
                if any(p in o.name for p in a.only_mesh):
                    kept.append(o.name)
                else:
                    o.hide_render = True
                    hidden_only.append(o.name)
        print(json.dumps({"only_mesh": a.only_mesh, "kept": kept,
                          "hidden": hidden_only}), flush=True)
    scene = bpy.context.scene
    scene.render.fps = 30
    scene.frame_start = a.start
    scene.frame_end = a.end

    # bright plain background + lights + Cycles limits (fresh white world)
    w, h = (int(x) for x in a.res.split("x"))
    setup_bright_scene(scene, w, h, a.samples)

    # camera from the frame-1 bounding box of the shown meshes
    scene.frame_set(a.start)
    deps = bpy.context.evaluated_depsgraph_get()
    mins = [1e9] * 3
    maxs = [-1e9] * 3
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name in show:
            ev = o.evaluated_get(deps)
            for c in ev.bound_box:
                wv = o.matrix_world @ mathutils.Vector(c)
                for i in range(3):
                    mins[i] = min(mins[i], wv[i])
                    maxs[i] = max(maxs[i], wv[i])
    # Free the evaluated depsgraph before rendering: keeping it referenced
    # holds a second full copy of the deformed geometry in RAM (this VM
    # OOM-kills renders when other lanes are running).
    ev = None
    deps = None
    cx = (mins[0] + maxs[0]) / 2
    cy = (mins[1] + maxs[1]) / 2
    cz = (mins[2] + maxs[2]) / 2
    height = maxs[2] - mins[2]
    w, h = (int(x) for x in a.res.split("x"))
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    if "Top15CamBack" in bpy.data.objects:
        cam = bpy.data.objects["Top15CamBack"]
    else:
        cam_data = bpy.data.cameras.new("Top15CamBack")
        cam_data.lens = 50
        cam = bpy.data.objects.new("Top15CamBack", cam_data)
        scene.collection.objects.link(cam)
    scene.camera = cam
    vfov = 2 * math.atan(18.0 / 50.0)
    # BACK view: camera on the +Y side (model faces -Y).
    if a.focus == "hips":
        # Medium shot centred on the buttocks/hips (z ~ 0.98): the spread
        # and the buttocks jiggle only read when the cleft is big in frame.
        # Frames ~1.25 m tall (knees to waist) so the side-to-side sway
        # (hip_cx range 0.111) stays in frame at the extremes.
        cz = 0.98
        dist = (1.25 * 1.18) / (2 * math.tan(vfov / 2))
    else:
        dist = (height * 1.18) / (2 * math.tan(vfov / 2))
    cam.location = (cx, cy + dist, cz)
    direction = mathutils.Vector((cx, cy, cz)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    print(json.dumps({"hidden_meshes": hidden, "bbox_min": mins,
                      "bbox_max": maxs, "cam_location": list(cam.location),
                      "cam_dist": dist}), flush=True)

    # Diagnostic --mat-override: replace every material with a single
    # plain Diffuse BSDF (one closure). If a hung frame renders with this
    # on, the material/shader is the cause; if it still hangs, the material
    # is exonerated and the cause is the geometry/pose.
    if a.mat_override:
        mat = bpy.data.materials.new("Top15MatOverride")
        mat.use_nodes = True
        nt = mat.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
        diff.inputs["Color"].default_value = (0.8, 0.8, 0.8, 1.0)
        diff.inputs["Roughness"].default_value = 1.0
        nt.links.new(diff.outputs[0], out.inputs[0])
        bpy.context.view_layer.material_override = mat
        print(json.dumps({"material_override": mat.name}), flush=True)

    scene.render.image_settings.file_format = "PNG"
    t0 = time.time()
    done = 0
    for frame in range(a.start, a.end + 1):
        path = os.path.join(a.out_dir, "frame_%04d.png" % frame)
        if os.path.exists(path):
            continue
        scene.frame_set(frame)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        done += 1
        if done % 10 == 0:
            el = time.time() - t0
            print("RENDER_PROGRESS frame=%d done=%d elapsed=%.0fs avg=%.1fs/f"
                  % (frame, done, el, el / done), flush=True)
    print("RENDER_DONE model=%s frames=%d-%d rendered=%d elapsed=%.0fs"
          % (a.model, a.start, a.end, done, time.time() - t0), flush=True)


main()
