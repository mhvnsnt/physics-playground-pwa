# Coke re-render with framing debug — runs AFTER the main proof job finishes
# (one Blender job at a time). Prints per-mesh world bbox BEFORE and AFTER
# depsgraph update, then frames tightly on the updated bbox.
# Usage: blender -b --python render_coke_debug.py -- <glb> <out.png> [<glb> <out.png> ...]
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

def bbox_of(meshes):
    pts = []
    for o in meshes:
        for c in o.bound_box:
            pts.append(o.matrix_world @ mathutils.Vector(c))
    mn = mathutils.Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = mathutils.Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx

def look_at(cam, target):
    d = mathutils.Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

for glb, out in pairs:
    sc = setup_scene()
    bpy.ops.import_scene.gltf(filepath=glb)
    # Blender's glTF importer creates a phantom unit "Icosphere" mesh object
    # when importing a SKINNED glb (verified: it is NOT in the GLB JSON mesh
    # list — e.g. BenWa GLB has 2 meshes, yet the import scene gains an
    # Icosphere with a +/-1 bbox). It poisons bbox framing, so remove it
    # from the PROOF SCENE ONLY (the staged GLB is never modified).
    # NOTE (v4 fix): a 2-skin import creates "Icosphere" AND "Icosphere.001",
    # so match by prefix, not exact name. FloorDildo v3 was still poisoned
    # by Icosphere.001 and must be re-rendered with this rule.
    phantoms = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Icosphere")]
    for o in phantoms:
        print(f"DEBUG {glb} removing importer phantom mesh: {o.name}", flush=True)
        bpy.data.objects.remove(o, do_unlink=True)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    print(f"DEBUG {glb} proof meshes: {[o.name for o in meshes]}", flush=True)
    mn0, mx0 = bbox_of(meshes)
    print(f"DEBUG {glb} pre-update bbox min={tuple(round(v,4) for v in mn0)} max={tuple(round(v,4) for v in mx0)}", flush=True)
    bpy.context.view_layer.update()
    mn, mx = bbox_of(meshes)
    print(f"DEBUG {glb} post-update bbox min={tuple(round(v,4) for v in mn)} max={tuple(round(v,4) for v in mx)}", flush=True)
    for o in meshes:
        print(f"DEBUG {glb} mesh {o.name} parent={o.parent.name if o.parent else None} "
              f"parent_type={o.parent_type if o.parent else None} loc={tuple(round(v,4) for v in o.location)} "
              f"world_loc={tuple(round(v,4) for v in o.matrix_world.translation)}", flush=True)
    centre = (mn + mx) / 2
    size = max((mx - mn).x, (mx - mn).y, (mx - mn).z, 0.01)
    bpy.ops.object.camera_add(location=(centre.x, centre.y - size * 2.2, centre.z + size * 0.35))
    cam = bpy.context.active_object
    cam.data.lens = 50
    look_at(cam, centre)
    sc.camera = cam
    print(f"DEBUG {glb} centre={tuple(round(v,4) for v in centre)} size={size:.4f} cam_loc={tuple(round(v,4) for v in cam.location)}", flush=True)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print(f"COKE_PROOF_OK {glb} -> {out}", flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
print("COKE_PROOF_DONE", flush=True)
