#!/usr/bin/env python3
"""Render a retarget GLB test: import, frame the figure from its bbox,
render N evenly-spaced frames of the RETARGETED action with Cycles 32 + denoise,
bright background. Usage (inside Blender):
  blender -b --python render_test.py -- <glb> <outdir> <nframes> <samples>
Writes outdir/frame_XXXX.png + frames.json (action, frame range, camera, bbox).
One Blender job at a time (OOM rule). Originals untouched; GLB only read.
"""
import bpy, sys, os, json, math
argv = sys.argv[sys.argv.index("--") + 1:]
glb, outdir, nframes, samples = argv[0], argv[1], int(argv[2]), int(argv[3])
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
print("armatures:", [o.name for o in arms], "meshes:", len(meshes))
# bbox over meshes (world)
xs, ys, zs = [], [], []
for o in meshes:
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        xs.append(w.x); ys.append(w.y); zs.append(w.z)
cx, cy, cz = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2, (min(zs)+max(zs))/2
height = max(zs) - min(zs)
print("bbox center", round(cx,3), round(cy,3), round(cz,3), "height", round(height,3))
arm = arms[0]
# pick the RETARGETED action
acts = [a for a in bpy.data.actions if "RETARGET" in a.name]
act = acts[0] if acts else (arm.animation_data.action if arm.animation_data else None)
print("actions:", [a.name for a in bpy.data.actions], "chosen:", act.name if act else None)
if arm.animation_data is None:
    arm.animation_data_create()
arm.animation_data.action = act
f0, f1 = act.frame_range if act else (1, 1)
print("frame_range", f0, f1)
# scene / world / camera / lights
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = samples
sc.cycles.use_denoising = True
sc.render.resolution_x = 480
sc.render.resolution_y = 480
sc.render.film_transparent = False
world = bpy.data.worlds.new("BrightWorld")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.92, 0.92, 0.92, 1.0)
bg.inputs[1].default_value = 1.0
sc.world = world
dist = max(height * 1.6, 1.2)
bpy.ops.object.camera_add(location=(cx + dist*0.35, cy - dist, cz + height*0.15))
cam = bpy.context.active_object
from mathutils import Vector
direction = Vector((cx, cy, cz)) - cam.location
cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
sc.camera = cam
bpy.ops.object.light_add(type='SUN', location=(cx+2, cy-2, cz+4))
sun = bpy.context.active_object; sun.data.energy = 2.0
bpy.ops.object.light_add(type='AREA', location=(cx+2, cy-2, cz+2))
key = bpy.context.active_object; key.data.energy = 300
bpy.ops.object.light_add(type='AREA', location=(cx-2, cy-2, cz+2))
fill = bpy.context.active_object; fill.data.energy = 150
frames = []
for i in range(nframes):
    f = int(round(f0 + (f1 - f0) * i / max(nframes - 1, 1)))
    sc.frame_set(f)
    sc.render.filepath = os.path.join(outdir, f"frame_{i:04d}.png")
    bpy.ops.render.render(write_still=True)
    frames.append({"index": i, "frame": f, "file": f"frame_{i:04d}.png"})
with open(os.path.join(outdir, "frames.json"), "w") as fh:
    json.dump({"glb": os.path.basename(glb), "action": act.name if act else None,
               "frame_range": [f0, f1], "bbox_center": [cx, cy, cz], "height": height,
               "samples": samples, "frames": frames}, fh, indent=1)
print("DONE", outdir, len(frames))
