# Two-phase job, ONE Blender process, sequential:
#  Phase 1: Sharpie SIDE proof still from the staged GLB. The pen's long
#   axis lies along Y, so the front (-Y) view is end-on; a side view
#   from -X shows the full pen. Bright proof floor: Cycles 128, denoise,
#   0.92-grey world, Key 300 / Fill 150 / Rim 100 + Sun 2.0.
#  Phase 2: read-only check of the HorseDilder WORKING copy's HorseMeat
#   material: print the Group transmission input chain values, to confirm
#   the GLB's transmissionFactor=1 is as-authored (not an exporter default).
import bpy, os, mathutils

# ---------- Phase 1: Sharpie side view ----------
glb = "/home/hatch/workspace/gap-fill-work/blender-exports/stage/Sharpie_phone.glb"
out = "/home/hatch/workspace/gap-fill-work/blender-exports/proof/Sharpie_side.png"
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
for o in [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Icosphere")]:
    print("SHARPIE_SIDE removing phantom:", o.name, flush=True)
    bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.update()
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
pts = []
for o in meshes:
    for c in o.bound_box:
        pts.append(o.matrix_world @ mathutils.Vector(c))
mn = mathutils.Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = mathutils.Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
centre = (mn + mx) / 2
size = max((mx - mn).x, (mx - mn).y, (mx - mn).z, 0.01)
print(f"SHARPIE_SIDE bbox min={tuple(round(v,4) for v in mn)} max={tuple(round(v,4) for v in mx)} centre={tuple(round(v,4) for v in centre)} size={size:.4f}", flush=True)
# Side view: camera on -X axis looking at centre (pen along Y -> vertical in frame).
bpy.ops.object.camera_add(location=(centre.x - size * 2.2, centre.y, centre.z + size * 0.15))
cam = bpy.context.active_object
cam.data.lens = 50
d = mathutils.Vector(centre) - cam.location
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
sc.camera = cam
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print(f"SHARPIE_SIDE_OK {out}", flush=True)

# ---------- Phase 2: HorseDilder transmission chain (read-only) ----------
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/gap-fill-work/work/toybox/HorseDilder_work.blend")
mat = bpy.data.materials.get("HorseMeat")
if mat and mat.use_nodes and mat.node_tree:
    for n in mat.node_tree.nodes:
        if n.type == "GROUP":
            print(f"HORSE_GROUP node={n.name} inputs:", flush=True)
            for inp in n.inputs:
                try:
                    print(f"  {inp.name} = {inp.default_value}", flush=True)
                except Exception:
                    pass
        if n.type == "VALUE":
            print(f"HORSE_VALUE node={n.name} value={n.outputs[0].default_value}", flush=True)
    for l in mat.node_tree.links:
        if "Transmission" in l.to_socket.name or "Transmission" in l.from_socket.name:
            print(f"HORSE_LINK {l.from_node.name}.{l.from_socket.name} -> {l.to_node.name}.{l.to_socket.name}", flush=True)
print("SHARPIE_HORSE_DONE", flush=True)
