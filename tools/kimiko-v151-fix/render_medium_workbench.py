"""EEVEE medium-frame render (back-hips camera) for the v4an height check.
Cycles OOMs on this VM while the lifelike stage2 agent's Playwright
Chromium holds ~2.4 GB; EEVEE is a rasterizer and fits. This is a
POSITION check only (is the anus at the lower cleft, pixel ~550?) — the
final deliverable video is still Cycles on the GPU. Subsurf 0 to keep
memory low; geometry position is unchanged by Subsurf level.
Usage:
  blender -t 2 --background <v4an.blend> --python render_medium_eevee.py --
    --out-dir <dir> [--tex-dir <dir>]
"""
import argparse, math, os, sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
p = argparse.ArgumentParser()
p.add_argument("--out-dir", required=True)
p.add_argument("--tex-dir", action="append", default=[])
a = p.parse_args(argv)

def relink(tex_dirs):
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

os.makedirs(a.out_dir, exist_ok=True)
scene = bpy.context.scene
found, missing = relink(a.tex_dir)
print(f"TEXTURES relinked={len(found)} missing={len(missing)}", flush=True)
for o in bpy.data.objects:
    if o.type == "MESH":
        for m in o.modifiers:
            if m.type == "SUBSURF":
                m.render_levels = 0
for o in bpy.data.objects:
    if o.type == "ARMATURE":
        for b in o.pose.bones:
            for c in b.constraints:
                if c.type in ("IK", "COPY_TRANSFORMS", "COPY_LOCATION",
                              "COPY_ROTATION", "STRETCH_TO",
                              "DAMPED_TRACK", "TRACK_TO"):
                    c.mute = True
world = bpy.data.worlds.new("WorkBright")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (1, 1, 1, 1)
bg.inputs["Strength"].default_value = 1.0
scene.world = world
scene.render.film_transparent = False
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.type = "SOLID"
scene.display.shading.color_type = "MATERIAL"
scene.display.shading.light = "STUDIO"
scene.display.shading.show_cavity = False
scene.render.use_persistent_data = False
if "WorkSun" not in bpy.data.objects:
    sun = bpy.data.objects.new("WorkSun", bpy.data.lights.new("WorkSun", "SUN"))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(30), 0, math.radians(20))
    scene.collection.objects.link(sun)
    for name, loc, energy in (("WorkKey", (2.0, -3.0, 2.5), 800),
                              ("WorkFill", (-2.0, -2.5, 1.5), 500),
                              ("WorkBack", (0.0, 0.55, 1.05), 600)):
        li = bpy.data.lights.new(name, "AREA")
        li.energy = energy
        li.shape = "DISK"
        li.size = 1.5 if name != "WorkBack" else 0.6
        ob = bpy.data.objects.new(name, li)
        ob.location = loc
        if name == "WorkBack":
            _d = Vector((0.0, 0.03, 0.94)) - Vector(loc)
            ob.rotation_euler = _d.to_track_quat('-Z', 'Y').to_euler()
        else:
            ob.rotation_euler = (math.radians(60), 0, 0)
        scene.collection.objects.link(ob)
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.fps = 30
body = bpy.data.objects["Kiriko Mesh"]
scene.frame_set(1)
bpy.context.view_layer.update()
mw = body.matrix_world
vs = [mw @ Vector(c) for c in body.bound_box]
cy = sum(v.y for v in vs) / len(vs)
cz = 0.98
cx = 0.0
vfov = 2 * math.atan(18.0 / 50.0)
dist = (1.25 * 1.18) / (2 * math.tan(vfov / 2))
cam_data = bpy.data.cameras.new("WorkCam")
cam_data.lens = 50.0
cam = bpy.data.objects.new("WorkCam", cam_data)
scene.collection.objects.link(cam)
cam.location = (cx, cy + dist, cz)
cam.rotation_euler = (Vector((cx, cy, cz)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam
print("CAMERA", tuple(round(v, 4) for v in cam.location), flush=True)
for frame in (1, 63):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    scene.render.filepath = os.path.join(a.out_dir, f"frame_{frame:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("EEVEE_DONE", frame, flush=True)
print("EEVEE_ALL_DONE")
