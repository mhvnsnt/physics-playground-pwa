#!/usr/bin/env python3
"""Spot-frame render for the v151 anus rebuild (v3an blend).
Tight close-up on the anus from the back at rest (f1) and peak open
(f63), plus a low angle looking INTO the canal at f63. Bright plain
background, Cycles + denoise. Does NOT save the .blend.
Usage:
  blender --background <v3an.blend> --python render_spot_anus.py --
    --out-dir <dir> [--samples 64]
"""
import argparse, json, math, os, sys
import bpy, mathutils
from mathutils import Vector


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--out-dir", required=True)
    p.add_argument("--samples", type=int, default=32)
    p.add_argument("--tex-dir", action="append", default=[])
    p.add_argument("--shots", default="",
                   help="comma list of shot names to render (default: all)")
    return p.parse_args(argv)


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


SHOW = {"Kiriko Mesh", "Kiriko Hair Mesh", "Kiriko Eyebrowns Mesh",
        "Genesis 8 Female Eyelashes Mesh",
        "ANUS_CanalTube", "ANUS_IAS_Ring", "ANUS_EAS_Ring"}

AXIS = Vector((-0.0001, -0.2138, 0.9769)).normalized()


def anus_centroid(frame):
    scene = bpy.context.scene
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    body = bpy.data.objects["Kiriko Mesh"]
    eo = body.evaluated_get(dg)
    idx = eo.data.materials.find("AP_Anus-1")
    pts = [eo.matrix_world @ p.center for p in eo.data.polygons
           if p.material_index == idx]
    return Vector((sum(v.x for v in pts) / len(pts),
                   sum(v.y for v in pts) / len(pts),
                   sum(v.z for v in pts) / len(pts)))


def main():
    a = parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    scene = bpy.context.scene
    found_tex, missing_tex = relink_textures(a.tex_dir)
    print(json.dumps({"textures_relinked": len(found_tex),
                      "textures_still_missing": len(missing_tex),
                      "missing_sample": missing_tex[:5]}), flush=True)
    # hide every mesh not in SHOW (proxy + empties + panty stay hidden)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name not in SHOW:
            o.hide_render = True
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name in SHOW:
            for m in o.modifiers:
                if m.type == "MASK":
                    m.show_render = False
                elif m.type == "SUBSURF" and m.render_levels > 1:
                    m.render_levels = 1
    # mute IK / copy constraints so the baked FK retarget moves the limbs
    for o in bpy.data.objects:
        if o.type == "ARMATURE":
            for b in o.pose.bones:
                for c in b.constraints:
                    if c.type in ("IK", "COPY_TRANSFORMS", "COPY_LOCATION",
                                  "COPY_ROTATION", "STRETCH_TO",
                                  "DAMPED_TRACK", "TRACK_TO"):
                        c.mute = True
    # bright plain background + lights
    world = bpy.data.worlds.new("SpotBright")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (1, 1, 1, 1)
    bg.inputs["Strength"].default_value = 1.0
    scene.world = world
    scene.render.film_transparent = False
    scene.render.engine = "CYCLES"
    scene.cycles.samples = a.samples
    scene.cycles.use_denoising = True
    scene.cycles.device = "CPU"
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 0
    scene.cycles.volume_bounces = 0
    scene.render.use_persistent_data = True
    if "SpotSun" not in bpy.data.objects:
        sun = bpy.data.objects.new("SpotSun",
                                   bpy.data.lights.new("SpotSun", "SUN"))
        sun.data.energy = 3.0
        sun.rotation_euler = (math.radians(30), 0, math.radians(20))
        scene.collection.objects.link(sun)
        for name, loc, energy in (("SpotKey", (2.0, -3.0, 2.5), 400),
                                  ("SpotFill", (-2.0, -2.5, 1.5), 250)):
            li = bpy.data.lights.new(name, "AREA")
            li.energy = energy
            li.shape = "DISK"
            li.size = 1.5
            ob = bpy.data.objects.new(name, li)
            ob.location = loc
            ob.rotation_euler = (math.radians(60), 0, 0)
            scene.collection.objects.link(ob)
    # BACK light: the cleft is a deep shadowed gap from behind — the
    # front-biased lights + white world leave it near-black in a close-up.
    # A soft area light just behind the anus, aimed at it, lights the
    # cleft interior so the canal reads.
    if "SpotBack" not in bpy.data.objects:
        li = bpy.data.lights.new("SpotBack", "AREA")
        li.energy = 300
        li.shape = "DISK"
        li.size = 0.6
        ob = bpy.data.objects.new("SpotBack", li)
        ob.location = (0.0, 0.55, 1.05)
        # aim the light's -Z at the anus
        _d = Vector((0.0, 0.03, 0.94)) - Vector(ob.location)
        ob.rotation_euler = _d.to_track_quat('-Z', 'Y').to_euler()
        scene.collection.objects.link(ob)
    scene.render.resolution_x = 540
    scene.render.resolution_y = 960
    scene.render.fps = 30
    if "SpotCam" in bpy.data.objects:
        cam = bpy.data.objects["SpotCam"]
    else:
        cam_data = bpy.data.cameras.new("SpotCam")
        cam_data.lens = 50
        cam = bpy.data.objects.new("SpotCam", cam_data)
        scene.collection.objects.link(cam)
    scene.camera = cam

    def aim(cam_loc, target):
        cam.location = cam_loc
        direction = Vector(target) - Vector(cam_loc)
        cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

    shots = []
    # 1: rest, tight back close-up (frame ~15 cm tall)
    ac1 = anus_centroid(1)
    shots.append(("spot_f001_back", 1, ac1 + Vector((0, 0.30, 0.01)), ac1))
    # 2: peak open, tight back close-up
    ac63 = anus_centroid(63)
    shots.append(("spot_f063_back", 63, ac63 + Vector((0, 0.30, 0.01)), ac63))
    # 3: peak open, low angle looking INTO the canal (camera below/behind,
    #    aimed up the canal axis)
    canal_in = ac63 + AXIS * 0.03
    shots.append(("spot_f063_canal", 63,
                  ac63 + Vector((0, 0.22, -0.14)), canal_in))
    for name, frame, loc, tgt in shots:
        if a.shots and name not in a.shots.split(","):
            continue
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        aim(loc, tgt)
        scene.render.filepath = os.path.join(a.out_dir, name + ".png")
        bpy.ops.render.render(write_still=True)
        print("SPOT_DONE", name, "frame", frame, "anus",
              [round(v, 4) for v in tgt], flush=True)
    print("SPOTS_DONE", json.dumps([s[0] for s in shots]))


main()
