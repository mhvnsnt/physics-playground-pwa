# Lae'zel textured proof stills from the STAGED GLB (re-import check).
# Front + 3/4 views, proof floor: Cycles, denoising ON, 128 samples,
# bright well-lit plain background, no dark lighting, no texture downscale.
# Usage: blender -b --python render_laezel_proof.py -- <glb> <outdir>
import bpy, sys, os, mathutils

glb, outdir = sys.argv[sys.argv.index("--") + 1:3]
os.makedirs(outdir, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 128
sc.cycles.use_denoising = True
sc.cycles.device = "CPU"
sc.render.resolution_x = 720
sc.render.resolution_y = 720
sc.render.image_settings.file_format = "PNG"
w = bpy.data.worlds.new("BrightWorld")
w.use_nodes = True
bg = w.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.92, 0.92, 0.92, 1.0)
bg.inputs[1].default_value = 1.0
sc.world = w

def area(name, loc, energy):
    bpy.ops.object.light_add(type="AREA", location=loc)
    o = bpy.context.active_object
    o.name = name; o.data.energy = energy; o.data.size = 3.0
    return o
area("Key", (4, -5, 7), 300)
area("Fill", (-5, -4, 4), 150)
area("Rim", (0, 6, 6), 100)
bpy.ops.object.light_add(type="SUN", location=(0, 0, 10))
bpy.context.active_object.data.energy = 2.0

bpy.ops.import_scene.gltf(filepath=glb)
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
pts = []
for o in meshes:
    for c in o.bound_box:
        pts.append(o.matrix_world @ mathutils.Vector(c))
mn = mathutils.Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = mathutils.Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
centre = (mn + mx) / 2
size = max((mx - mn).x, (mx - mn).y, (mx - mn).z, 0.01)
print(f"LAEZEL_PROOF bbox min={tuple(round(v,3) for v in mn)} max={tuple(round(v,3) for v in mx)} centre={tuple(round(v,3) for v in centre)} size={size:.3f}", flush=True)

def look_at(cam, target):
    d = mathutils.Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

def shoot(name, loc):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.active_object
    cam.name = name; cam.data.lens = 50
    look_at(cam, centre)
    sc.camera = cam
    sc.render.filepath = os.path.join(outdir, name + ".png")
    bpy.ops.render.render(write_still=True)
    print(f"LAEZEL_PROOF_OK {name}", flush=True)
    bpy.data.objects.remove(cam, do_unlink=True)

# Front is -Y; 3/4 is diagonal front-side.
shoot("Laezel_front", (centre.x, centre.y - size * 2.2, centre.z + size * 0.15))
shoot("Laezel_q34", (centre.x + size * 1.1, centre.y - size * 1.9, centre.z + size * 0.35))
print("LAEZEL_PROOF_DONE", flush=True)
