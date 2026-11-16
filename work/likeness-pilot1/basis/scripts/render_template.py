"""Render the template head (front, orthographic, Eevee, skin material) for the
MediaPipe landmark-mapping step. Also saves the camera framing so template
verts can be projected to the same pixels.
blender -b --factory-startup -noaudio --python render_template.py -- <template_npz> <out_png> <out_json>
"""
import sys, os, json
import bpy
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
NPZ, OUT_PNG, OUT_JSON = argv[0], argv[1], argv[2]

z = np.load(NPZ)
verts, faces = z["verts"].astype(np.float64), z["faces"]
me = bpy.data.meshes.new("template")
me.from_pydata(verts.tolist(), [], faces.tolist())
me.update()
ob = bpy.data.objects.new("template", me)
bpy.context.scene.collection.objects.link(ob)

# skin-ish material, bright
mat = bpy.data.materials.new("skin")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.72, 0.48, 0.38, 1.0)
bsdf.inputs["Roughness"].default_value = 0.65
ob.data.materials.append(mat)

# lights: key sun + fill
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", 'SUN'))
sun.data.energy = 3.0
sun.rotation_euler = (0.6, 0.2, 0.3)
bpy.context.scene.collection.objects.link(sun)
fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", 'AREA'))
fill.data.energy = 60.0
fill.location = (-0.6, -1.0, 0.3)
fill.rotation_euler = (1.2, 0.0, -0.6)
bpy.context.scene.collection.objects.link(fill)

# camera: orthographic, front (-Y), centred on the head
c = (verts.min(0) + verts.max(0)) / 2
height = verts.max(0)[2] - verts.min(0)[2]
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = 'ORTHO'
cam.data.ortho_scale = height * 1.25
cam.location = (c[0], c[1] - 2.0, c[2])
cam.rotation_euler = (np.pi / 2, 0, 0)  # look along +Y
bpy.context.scene.collection.objects.link(cam)
bpy.context.scene.camera = cam

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 16
scene.cycles.use_denoising = False
scene.cycles.device = 'CPU'
scene.render.resolution_x = 480
scene.render.resolution_y = 480
scene.render.filepath = OUT_PNG
scene.world = bpy.data.worlds.new("w")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.92, 0.92, 0.94, 1.0)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
bpy.ops.render.render(write_still=True)

with open(OUT_JSON, "w") as f:
    json.dump({"centre": [float(x) for x in c], "head_height": float(height),
               "ortho_scale": float(height * 1.25), "res": [480, 480],
               "facing": "-Y (nose toward -Y)"}, f, indent=1)
print("RENDER DONE", OUT_PNG)
