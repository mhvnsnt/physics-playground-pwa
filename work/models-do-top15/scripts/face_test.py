#!/usr/bin/env python3
"""Face-test still (models-do-top15 render pass). RUNS INSIDE BLENDER ONLY.
Opens the ORIGINAL .blend (passed on the blender command line), hides the
nude-plan meshes + all GZM_*/WGT-* helper meshes + any mesh not in the SHOW
list, applies ONE combined face test (blink both eyes 1.0, jawOpen 0.8,
smile L/R 0.8) on the mapping's targets at the bake script's provisional
axis-1 / 0.35 rad scale, then renders one bright Cycles still, full body.
Usage:
  blender --background <orig.blend> --python face_test.py -- \
    --model adri --mapping <adri.json> --show "Adri Mesh,Eyelashes,Hair 1,Hair 2" \
    --out /path/still.png [--res 540x960] [--samples 32]
"""
import argparse, json, math, os, re, sys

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
    p.add_argument("--mapping", required=True)
    p.add_argument("--show", default="")
    p.add_argument("--out", required=True)
    p.add_argument("--res", default="540x960")
    p.add_argument("--samples", type=int, default=32)
    p.add_argument("--tex-dir", action="append", default=[])
    p.add_argument("--face-axis", type=int, default=1, choices=[0, 1, 2])
    p.add_argument("--face-scale", type=float, default=0.35)
    p.add_argument("--shape-keys", default="",
                   help="comma list name=value to set on shown meshes' "
                        "shape keys (e.g. eye-blink-left=1.0) — used "
                        "where bones cannot move the face (Pond's lids)")
    return p.parse_args(argv)


SHOW = {
    "adri": {"Adri Mesh", "Eyelashes", "Hair 1", "Hair 2"},
    "kiriko-original": {"Kiriko Mesh", "Kiriko Hair Mesh",
                        "Kiriko Eyebrowns Mesh",
                        "Genesis 8 Female Eyelashes Mesh"},
    "pond": {"tsuyu", "Hair"},
}


def main():
    a = parse_args()
    show = set(x.strip() for x in a.show.split(",") if x.strip()) or SHOW[a.model]
    # hide every mesh that is not in the SHOW list (outfits, accessories,
    # GZM_*/WGT-* gizmos, templates) — hide_render only, nothing deleted.
    # apply_hide also flips any rig custom prop driving that visibility
    # (Pond's "[Hero] Suit/Gloves/Boots" props), or the driver unhides it.
    hidden = apply_hide([o.name for o in bpy.data.objects
                         if o.type == "MESH" and o.name not in show])
    # On shown meshes: Mask modifiers exist to hide body verts that sit
    # under a suit/boots (Pond). With the suit/boots hidden for the nude
    # base, those masks would leave holes — disable them (render-time
    # only; the original file is never saved over). Cap Subsurf render
    # levels to 1 (CPU speed; base meshes are dense enough).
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
    found_tex, missing_tex = relink_textures(a.tex_dir)
    print(json.dumps({"hidden_meshes": hidden, "masks_disabled": masks_off,
                      "subsurf_capped": subsurf_capped,
                      "textures_relinked": found_tex,
                      "textures_still_missing": missing_tex}), flush=True)
    # find the armature (first one with pose bones)
    arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
    if arm is None:
        raise SystemExit("no armature found")
    # Kiriko Genesis face bones are COPY_TRANSFORMS-driven from Rigify
    # DEF bones — with those live, the test rotations are cancelled
    # (limb probe measured ZERO until they were muted). Mute all
    # transform-overriding constraints in this throwaway session.
    for b in arm.pose.bones:
        for c in b.constraints:
            if c.type in ("IK", "COPY_TRANSFORMS", "COPY_LOCATION",
                          "COPY_ROTATION", "STRETCH_TO", "DAMPED_TRACK",
                          "TRACK_TO"):
                c.mute = True
    mapping = json.load(open(a.mapping))["mapping"]
    tests = {"eyeBlinkLeft": 1.0, "eyeBlinkRight": 1.0,
             "jawOpen": 0.8, "mouthSmileLeft": 0.8, "mouthSmileRight": 0.8}
    scale = a.face_scale
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")
    pb = arm.pose.bones
    applied, missing = [], []
    for ch, v in tests.items():
        for t in mapping[ch]["targets"]:
            if t in pb:
                b = pb[t]
                b.rotation_mode = "XYZ"
                b.rotation_euler[a.face_axis] = max(
                    -scale, min(scale, v * scale))
                applied.append(t)
            else:
                missing.append(t)
    bpy.ops.object.mode_set(mode="OBJECT")
    print(json.dumps({"armature": arm.name, "hidden_meshes": hidden,
                      "face_test_applied": applied,
                      "face_test_missing_targets": missing}))
    # shape-key face test (Pond: lids/smile are morph-driven, the bones
    # cannot close the eye — measured max lid drop 2.7mm at 1.4 rad)
    sk_set, sk_missing = [], []
    if a.shape_keys:
        for item in a.shape_keys.split(","):
            if "=" not in item:
                continue
            name, val = item.split("=", 1)
            done = False
            for o in bpy.data.objects:
                if o.type == "MESH" and o.name in show and o.data.shape_keys:
                    kb = o.data.shape_keys.key_blocks.get(name.strip())
                    if kb is not None:
                        kb.value = float(val)
                        sk_set.append((o.name, name.strip(), float(val)))
                        done = True
            if not done:
                sk_missing.append(name.strip())
    print(json.dumps({"shape_keys_set": sk_set,
                      "shape_keys_missing": sk_missing}), flush=True)

    # ---- bright plain background + lights + Cycles limits ----
    scene = bpy.context.scene
    w, h = (int(x) for x in a.res.split("x"))
    setup_bright_scene(scene, w, h, a.samples)

    # ---- camera: frame the full body (bbox of shown meshes) ----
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
    # Free the evaluated depsgraph before rendering: keeping it referenced
    # holds a second full copy of the deformed geometry in RAM (this VM
    # OOM-kills renders when other lanes are running).
    ev = None
    deps = None
    cx = (mins[0] + maxs[0]) / 2
    cy = (mins[1] + maxs[1]) / 2
    cz = (mins[2] + maxs[2]) / 2
    height = maxs[2] - mins[2]
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    cam_data = bpy.data.cameras.new("Top15Cam")
    cam_data.lens = 50
    cam = bpy.data.objects.new("Top15Cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    vfov = 2 * math.atan(18.0 / 50.0)  # 36mm sensor height / 2, 50mm lens
    dist = (height * 1.18) / (2 * math.tan(vfov / 2))
    cam.location = (cx, cy - dist, cz)
    direction = mathutils.Vector((cx, cy, cz)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    print(json.dumps({"bbox_min": mins, "bbox_max": maxs,
                      "cam_location": list(cam.location), "cam_dist": dist}))

    # ---- Cycles render, one still ----
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = a.out
    scene.frame_set(1)
    print(json.dumps({"render_hide_states":
                      {o.name: o.hide_render for o in bpy.data.objects
                       if o.type == "MESH"}}), flush=True)
    bpy.ops.render.render(write_still=True)
    print("FACE_TEST_DONE " + a.out)


main()
