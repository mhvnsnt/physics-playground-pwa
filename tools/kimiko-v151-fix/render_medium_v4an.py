"""Low-memory medium-frame render (back-hips camera, the view Jay replied
to) for the v4an height check. Subsurf render levels forced to 0 so the
render fits in the VM's RAM (the v4an spot render OOMs at Subsurf 1).
Renders frame 63 (peak open) and frame 1 (rest) at 540x960.
The anus pixel is measured from the PNG afterwards; the camera is the
same back-hips camera as the ray-march (aim x=0, cy from bound_box,
cz=0.98, dist=2.0486, 50mm) so pixels are directly comparable to the
v3an medium frame (anus was at 262.7,535.3; target ~550).
Usage:
  blender -t 2 --background <v4an.blend> --python render_medium_v4an.py --
    --out-dir <dir> [--samples 16] [--tex-dir <dir>]
"""
import argparse, math, os, sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
p = argparse.ArgumentParser()
p.add_argument("--out-dir", required=True)
p.add_argument("--samples", type=int, default=16)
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
# low-memory: Subsurf render levels 0, no persistent data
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
world = bpy.data.worlds.new("MedBright")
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
scene.render.use_persistent_data = False
if "MedSun" not in bpy.data.objects:
    sun = bpy.data.objects.new("MedSun", bpy.data.lights.new("MedSun", "SUN"))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(30), 0, math.radians(20))
    scene.collection.objects.link(sun)
    for name, loc, energy in (("MedKey", (2.0, -3.0, 2.5), 400),
                              ("MedFill", (-2.0, -2.5, 1.5), 250),
                              ("MedBack", (0.0, 0.55, 1.05), 300)):
        li = bpy.data.lights.new(name, "AREA")
        li.energy = energy
        li.shape = "DISK"
        li.size = 1.5 if name != "MedBack" else 0.6
        ob = bpy.data.objects.new(name, li)
        ob.location = loc
        if name == "MedBack":
            _d = Vector((0.0, 0.03, 0.94)) - Vector(loc)
            ob.rotation_euler = _d.to_track_quat('-Z', 'Y').to_euler()
        else:
            ob.rotation_euler = (math.radians(60), 0, 0)
        scene.collection.objects.link(ob)
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.fps = 30
# back-hips camera (same as the ray-march / render_lowmem)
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
cam_data = bpy.data.cameras.new("MedCam")
cam_data.lens = 50.0
cam = bpy.data.objects.new("MedCam", cam_data)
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
    print("MEDIUM_DONE", frame, flush=True)
print("MEDIUM_ALL_DONE")
