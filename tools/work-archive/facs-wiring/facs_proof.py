"""FACS AU proof stills — Adri + Qhala, in-memory only, NEVER saves the blend.
AU poses from facs_map.aus_to_model (tables in facs_tables.json).
Tongue is NOT a FACS AU: tongueOut is never set here and AU19 is never
claimed from these stills (tracker CSVs carry no tongue column).
Usage: blender -b <blend> --python facs_proof.py -- <model> <outdir>
  model = adri | qhala. Renders 3 poses: brow (AU1+AU2), smile (AU6+AU12),
  pucker (AU18). Bright Cycles, textured, face crop.
"""
import bpy, sys, os, math
sys.path.insert(0, "/home/hatch/workspace/facs-wiring")
from facs_map import aus_to_model

model = sys.argv[sys.argv.index("--") + 1]
outdir = sys.argv[sys.argv.index("--") + 2]
os.makedirs(outdir, exist_ok=True)

POSES = [("brow", {"AU1": 1.0, "AU2": 1.0}),
         ("smile", {"AU6": 1.0, "AU12": 1.0}),
         ("pucker", {"AU18": 1.0})]

# find the mesh carrying FACS shape keys
mesh = None
for ob in bpy.data.objects:
    if ob.type == "MESH" and ob.data.shape_keys:
        names = [k.name for k in ob.data.shape_keys.key_blocks]
        if any("facs" in n.lower() or n in ("smile", "pucker", "eyebrow up", "blink") for n in names):
            mesh = ob
            break
if mesh is None:
    # fallback: largest mesh
    mesh = max((o for o in bpy.data.objects if o.type == "MESH"),
               key=lambda o: len(o.data.vertices))
print("PROOF_MESH", mesh.name, "keys:", len(mesh.data.shape_keys.key_blocks) if mesh.data.shape_keys else 0, flush=True)
# in-memory only: detach drivers/actions on shape keys so posed values hold
if mesh.data.shape_keys and mesh.data.shape_keys.animation_data:
    mesh.data.shape_keys.animation_data.action = None
    print("PROOF_KEYS_ACTION_DETACHED_IN_MEMORY_ONLY", flush=True)

sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 32
sc.cycles.use_denoising = True
sc.render.resolution_x = 512; sc.render.resolution_y = 512
sc.render.film_transparent = False
world = bpy.data.worlds[0] if bpy.data.worlds else bpy.data.worlds.new("Bright")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    bg.inputs["Strength"].default_value = 1.0
sc.world = world
if "Sun" not in bpy.data.objects:
    bpy.ops.object.light_add(type="SUN", location=(2, -3, 5))
    bpy.data.objects["Sun"].data.energy = 3.0

# head centre: top third of the mesh bounding box (face crop)
import mathutils
dims = mesh.dimensions
mw = mesh.matrix_world
centre = mw @ mathutils.Vector((0, 0, 0))
# use bounding-box centre raised toward head
bb = [mw @ mathutils.Vector(c) for c in mesh.bound_box]
cx = sum(v.x for v in bb) / 8; cy = sum(v.y for v in bb) / 8
cz = sum(v.z for v in bb) / 8
head_z = cz + dims[2] * 0.30
target = mathutils.Vector((cx, cy, head_z))
# camera in front: character faces -Y in Qhala rig; Adri face blend: try -Y first,
# fall back handled by viewing the still and re-aiming if it shows the back.
cam_loc = mathutils.Vector((cx, cy - max(dims[1], 0.6) * 1.2, head_z + 0.05))
if "FACS_Cam" in bpy.data.objects:
    bpy.data.objects.remove(bpy.data.objects["FACS_Cam"], do_unlink=True)
bpy.ops.object.camera_add(location=cam_loc, rotation=(0, 0, 0))
cam = bpy.context.active_object; cam.name = "FACS_Cam"
d = target - cam.location
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
sc.camera = cam
print("PROOF_CAM", tuple(round(v, 3) for v in cam_loc), "target", tuple(round(v, 3) for v in target), flush=True)

all_keys = [k.name for k in mesh.data.shape_keys.key_blocks] if mesh.data.shape_keys else []
for pose_name, aus in POSES:
    vals, notes = aus_to_model(aus, model)
    print("POSE", pose_name, aus, "->", vals, "notes", notes, flush=True)
    # zero all FACS/mapped keys first, then set pose values
    for kb in mesh.data.shape_keys.key_blocks:
        if kb.name in vals or "facs" in kb.name.lower() or kb.name in ("smile", "pucker", "eyebrow up", "eyebrow down", "blink", "eyes open", "lips part", "cheeks puff", "frown"):
            kb.value = 0.0
    for k, v in vals.items():
        if k in all_keys:
            mesh.data.shape_keys.key_blocks[k].value = v
        else:
            print("PROOF_KEY_MISSING", k, flush=True)
    sc.frame_set(1)
    out = os.path.join(outdir, f"facs_{model}_{pose_name}.png")
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("PROOF_STILL", pose_name, out, flush=True)
print("FACS_PROOF_DONE", model, flush=True)
