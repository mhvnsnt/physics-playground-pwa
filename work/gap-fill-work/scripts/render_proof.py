# Re-import still check — ONE Blender process, GLBs rendered SEQUENTIALLY.
# Proof floor: Cycles, denoising ON, 128 samples, bright well-lit plain
# background (0.92 grey world, strength 1.0; Key 300 / Fill 150 / Rim 100
# area lights + Sun 2.0), 720x720, NO texture downscale, NO dark lighting.
# Usage: blender -b --python render_proof.py -- <glb> <out.png> [<glb> <out.png> ...]
import bpy, sys, os, mathutils

argv = sys.argv[sys.argv.index("--") + 1:]
pairs = [(argv[i], argv[i + 1]) for i in range(0, len(argv), 2)]

def setup_scene():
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
    return sc

def look_at(cam, target):
    d = mathutils.Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

for glb, out in pairs:
    try:
        sc = setup_scene()
        bpy.ops.import_scene.gltf(filepath=glb)
        meshes = [o for o in bpy.data.objects if o.type == "MESH"]
        # world-space bounding box over all meshes
        pts = []
        for o in meshes:
            for c in o.bound_box:
                pts.append(o.matrix_world @ mathutils.Vector(c))
        if pts:
            mn = mathutils.Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            mx = mathutils.Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            centre = (mn + mx) / 2
            size = max((mx - mn).x, (mx - mn).y, (mx - mn).z, 0.01)
        else:
            centre = mathutils.Vector((0, 0, 0)); size = 1.0
        bpy.ops.object.camera_add(location=(centre.x, centre.y - size * 2.2, centre.z + size * 0.35))
        cam = bpy.context.active_object
        cam.data.lens = 50
        look_at(cam, centre)
        sc.camera = cam
        sc.render.filepath = out
        bpy.ops.render.render(write_still=True)
        print(f"PROOF_OK {glb} -> {out} centre={tuple(round(v,3) for v in centre)} size={size:.3f}", flush=True)
    except Exception as e:
        import traceback
        print(f"PROOF_FAIL {glb}: {e}", flush=True)
        traceback.print_exc()
    # clean for next item
    bpy.ops.wm.read_factory_settings(use_empty=True)
print("PROOF_DONE", flush=True)
