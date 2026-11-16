"""ORIGINAL-01 test character — built from scratch in Blender.
No collected model, mesh, texture, rig, or file is used. No real person.
Mannequin-grade Stage 1-4 proof of the pipeline (base + rig + morphs +
procedural materials + stills). Run: blender --background --python this file.
"""
import bpy, math
from mathutils import Vector

BLEND = "/home/hatch/workspace/own-character-pipeline/original_01.blend"
OUTDIR = "/home/hatch/workspace/own-character-pipeline/original_01_proof"

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
for coll in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials):
    for x in list(coll):
        coll.remove(x)

# ---------- skeleton joints: (name, (x,y,z), skin radius) ----------
# Character faces -Y (camera side). Arms hang relaxed, angled out/down.
J = {
    "pelvis": ((0, 0, 0.98), 0.155),
    "spine": ((0, 0, 1.12), 0.145),
    "chest": ((0, 0, 1.32), 0.150),
    "neck": ((0, 0, 1.48), 0.060),
    "head_top": ((0, 0, 1.64), 0.045),
    "shoulder.L": ((-0.19, 0, 1.44), 0.070),
    "elbow.L": ((-0.35, -0.02, 1.20), 0.050),
    "wrist.L": ((-0.46, -0.04, 0.98), 0.040),
    "hand.L": ((-0.50, -0.04, 0.86), 0.035),
    "shoulder.R": ((0.19, 0, 1.44), 0.070),
    "elbow.R": ((0.35, -0.02, 1.20), 0.050),
    "wrist.R": ((0.46, -0.04, 0.98), 0.040),
    "hand.R": ((0.50, -0.04, 0.86), 0.035),
    "hip.L": ((-0.10, 0, 0.96), 0.095),
    "knee.L": ((-0.12, 0, 0.52), 0.060),
    "ankle.L": ((-0.12, 0, 0.10), 0.045),
    "toe.L": ((-0.12, -0.17, 0.06), 0.040),
    "hip.R": ((0.10, 0, 0.96), 0.095),
    "knee.R": ((0.12, 0, 0.52), 0.060),
    "ankle.R": ((0.12, 0, 0.10), 0.045),
    "toe.R": ((0.12, -0.17, 0.06), 0.040),
}
EDGES = [
    ("pelvis", "spine"), ("spine", "chest"), ("chest", "neck"), ("neck", "head_top"),
    ("chest", "shoulder.L"), ("shoulder.L", "elbow.L"), ("elbow.L", "wrist.L"), ("wrist.L", "hand.L"),
    ("chest", "shoulder.R"), ("shoulder.R", "elbow.R"), ("elbow.R", "wrist.R"), ("wrist.R", "hand.R"),
    ("pelvis", "hip.L"), ("hip.L", "knee.L"), ("knee.L", "ankle.L"), ("ankle.L", "toe.L"),
    ("pelvis", "hip.R"), ("hip.R", "knee.R"), ("knee.R", "ankle.R"), ("ankle.R", "toe.R"),
]
names = list(J.keys())
idx = {n: i for i, n in enumerate(names)}
verts = [Vector(J[n][0]) for n in names]
mesh = bpy.data.meshes.new("ORIGINAL01_BodyMesh")
mesh.from_pydata(verts, [(idx[a], idx[b]) for a, b in EDGES], [])
body = bpy.data.objects.new("ORIGINAL01_Body", mesh)
bpy.context.collection.objects.link(body)
bpy.context.view_layer.objects.active = body
skin = body.modifiers.new("Skin", "SKIN")
skin.branch_smoothing = 0.5
# skin radii (per vertex, in object mode after modifier exists)
sv = mesh.skin_vertices[0].data
for i, n in enumerate(names):
    r = J[n][1]
    sv[i].radius = (r, r)
sub = body.modifiers.new("Subdivision", "SUBSURF")
sub.levels = 2
sub.render_levels = 2
for p in mesh.polygons:
    p.use_smooth = True

# ---------- armature from the same joints ----------
arm_data = bpy.data.armatures.new("ORIGINAL01_Rig")
rig = bpy.data.objects.new("ORIGINAL01_Rig", arm_data)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
BONES = [
    ("root", "pelvis", "spine"), ("pelvis", "pelvis", "spine"),
    ("spine", "spine", "chest"), ("chest", "chest", "neck"),
    ("neck", "neck", "head_top"), ("head", "neck", "head_top"),
    ("upper_arm.L", "shoulder.L", "elbow.L"), ("forearm.L", "elbow.L", "wrist.L"),
    ("hand.L", "wrist.L", "hand.L"),
    ("upper_arm.R", "shoulder.R", "elbow.R"), ("forearm.R", "elbow.R", "wrist.R"),
    ("hand.R", "wrist.R", "hand.R"),
    ("thigh.L", "hip.L", "knee.L"), ("shin.L", "knee.L", "ankle.L"),
    ("foot.L", "ankle.L", "toe.L"),
    ("thigh.R", "hip.R", "knee.R"), ("shin.R", "knee.R", "ankle.R"),
    ("foot.R", "ankle.R", "toe.R"),
]
for bname, h, t in BONES:
    b = arm_data.edit_bones.new(bname)
    b.head = Vector(J[h][0])
    tail = Vector(J[t][0])
    if (tail - b.head).length < 0.05:  # head bone needs length: extend up
        tail = b.head + Vector((0, 0, 0.18))
    b.tail = tail
# parenting
par = {"pelvis": "root", "spine": "pelvis", "chest": "spine", "neck": "chest",
       "head": "neck", "upper_arm.L": "chest", "forearm.L": "upper_arm.L",
       "hand.L": "forearm.L", "upper_arm.R": "chest", "forearm.R": "upper_arm.R",
       "hand.R": "forearm.R", "thigh.L": "root", "shin.L": "thigh.L",
       "foot.L": "shin.L", "thigh.R": "root", "shin.R": "thigh.R", "foot.R": "shin.R"}
for child, parent in par.items():
    arm_data.edit_bones[child].parent = arm_data.edit_bones[parent]
bpy.ops.object.mode_set(mode="OBJECT")

# ---------- skin the body to the rig (automatic weights) ----------
bpy.ops.object.select_all(action="DESELECT")
body.select_set(True)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type="ARMATURE_AUTO")

# ---------- materials (procedural, no images) ----------
def mat(name, color, rough=0.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    return m

skin_mat = mat("ORIGINAL01_Skin", (0.72, 0.52, 0.42), 0.6)
hair_mat = mat("ORIGINAL01_Hair", (0.14, 0.08, 0.05), 0.8)
white_mat = mat("ORIGINAL01_EyeWhite", (0.95, 0.95, 0.93), 0.4)
dark_mat = mat("ORIGINAL01_Pupil", (0.05, 0.04, 0.04), 0.3)
lip_mat = mat("ORIGINAL01_Lips", (0.45, 0.20, 0.20), 0.5)
body.data.materials.append(skin_mat)

# ---------- head + face parts, bone-parented to the head bone ----------
def parent_to_head(ob):
    # Direct parent assignment re-interprets the location in bone space and
    # displaces the part (eyes/lips landed at chin level in the first run).
    # Use the operator with keep_transform so the world placement is kept.
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    rig.data.bones.active = rig.data.bones["head"]
    bpy.ops.object.parent_set(type="BONE", keep_transform=True)
    bpy.ops.object.select_all(action="DESELECT")

def sphere(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = scale
    ob.data.materials.append(material)
    return ob

head = sphere("ORIGINAL01_Head", (0, 0, 1.60), (1.0, 0.95, 1.15), skin_mat)
head.dimensions = (0.23, 0.22, 0.26)
parent_to_head(head)
eyeL = sphere("ORIGINAL01_Eye.L", (-0.045, -0.10, 1.62), (1, 1, 1), white_mat)
eyeL.dimensions = (0.045, 0.02, 0.045)
parent_to_head(eyeL)
eyeR = sphere("ORIGINAL01_Eye.R", (0.045, -0.10, 1.62), (1, 1, 1), white_mat)
eyeR.dimensions = (0.045, 0.02, 0.045)
parent_to_head(eyeR)
pupL = sphere("ORIGINAL01_Pupil.L", (-0.045, -0.115, 1.62), (1, 1, 1), dark_mat)
pupL.dimensions = (0.02, 0.01, 0.02)
parent_to_head(pupL)
pupR = sphere("ORIGINAL01_Pupil.R", (0.045, -0.115, 1.62), (1, 1, 1), dark_mat)
pupR.dimensions = (0.02, 0.01, 0.02)
parent_to_head(pupR)
lips = sphere("ORIGINAL01_Lips", (0, -0.108, 1.535), (1, 1, 1), lip_mat)
lips.dimensions = (0.09, 0.02, 0.035)
parent_to_head(lips)
# hair cap: sphere with front-lower verts removed
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=(0, 0.01, 1.62))
hair = bpy.context.active_object
hair.name = "ORIGINAL01_Hair"
hair.scale = (1.05, 1.02, 1.18)
hair.dimensions = (0.25, 0.24, 0.30)
hair.data.materials.append(hair_mat)
parent_to_head(hair)
bpy.context.view_layer.objects.active = hair
bpy.ops.object.mode_set(mode="EDIT")
import bmesh
bm = bmesh.from_edit_mesh(hair.data)
for v in list(bm.verts):
    w = hair.matrix_world @ v.co
    if w.y < -0.03 and w.z < 1.64:  # front-lower face area stays open
        bm.verts.remove(v)
bmesh.update_edit_mesh(hair.data)
bpy.ops.object.mode_set(mode="OBJECT")

# ---------- shape keys: body morphs + face keys ----------
def add_key(ob, name, fn):
    if not ob.data.shape_keys:
        ob.shape_key_add(name="Basis")
    kb = ob.shape_key_add(name=name)
    for i, v in enumerate(ob.data.vertices):
        kb.data[i].co = fn(i, v.co.copy())
    kb.value = 0.0
    return kb

def body_morph(i, co, kind):
    c = co.copy()
    if kind == "build_broad" and c.z > 0.85:
        c.x *= 1.10
    if kind == "build_slim" and c.z > 0.85:
        c.x *= 0.93
    if kind == "taller" and c.z > 0.50:
        c.z = 0.50 + (c.z - 0.50) * 1.06
    return c

for kind in ("build_broad", "build_slim", "taller"):
    add_key(body, kind, lambda i, co, k=kind: body_morph(i, co, k))

def lip_key(i, co, kind):
    c = co.copy()
    if kind == "smile":
        c.x *= 1.35
    if kind == "pucker":
        c.x *= 0.65
        c.y -= 0.004
    return c

for kind in ("smile", "pucker"):
    add_key(lips, kind, lambda i, co, k=kind: lip_key(i, co, k))

def blink_key(i, co):
    c = co.copy()
    c.z = 1.62 + (c.z - 1.62) * 0.30
    return c

add_key(eyeL, "blink", blink_key)
add_key(eyeR, "blink", blink_key)

# ---------- scene: bright, plain background, cameras, lights ----------
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 64
scene.cycles.use_denoising = True
scene.render.resolution_x = 720
scene.render.resolution_y = 720
world = bpy.data.worlds.new("ORIGINAL01_World")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
scene.world = world
bpy.ops.object.light_add(type="SUN", location=(2, -3, 4))
sun = bpy.context.active_object
sun.data.energy = 3.0
bpy.ops.object.light_add(type="SUN", location=(-2, -2, 3))
sun2 = bpy.context.active_object
sun2.data.energy = 1.0

def look_at(cam, target):
    import mathutils
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

def render_view(name, loc):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.active_object
    look_at(cam, (0, 0, 1.05))
    scene.camera = cam
    scene.render.filepath = f"{OUTDIR}/{name}.png"
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)

import os
os.makedirs(OUTDIR, exist_ok=True)
# showcase pose: smile on, broad build at 0.5
lips.data.shape_keys.key_blocks["smile"].value = 0.6
body.data.shape_keys.key_blocks["build_broad"].value = 0.5
render_view("original01_front", (0, -3.4, 1.5))
render_view("original01_three_quarter", (2.4, -2.4, 1.5))
# neutral pose still (keys off)
lips.data.shape_keys.key_blocks["smile"].value = 0.0
body.data.shape_keys.key_blocks["build_broad"].value = 0.0
render_view("original01_front_neutral", (0, -3.4, 1.5))

# ---------- idle motion: 48 frames, breathing + arm sway + smile/pucker ----------
scene.frame_start = 1
scene.frame_end = 48
scene.render.fps = 24
pb = rig.pose.bones
def key_bone(bone, frame, loc=None, rot=None, scale=None):
    pb[bone].keyframe_insert(data_path="location", frame=frame) if loc is not None else None
    if rot is not None:
        pb[bone].rotation_mode = "XYZ"
        pb[bone].rotation_euler = rot
        pb[bone].keyframe_insert(data_path="rotation_euler", frame=frame)
for f, chest_rot, arm_rot in [(1, 0.0, 0.0), (12, 0.03, 0.12), (24, 0.0, 0.0),
                               (36, 0.03, -0.12), (48, 0.0, 0.0)]:
    key_bone("chest", f, rot=(chest_rot, 0, 0))
    key_bone("upper_arm.L", f, rot=(arm_rot, 0, 0.05))
    key_bone("upper_arm.R", f, rot=(-arm_rot, 0, -0.05))
    key_bone("head", f, rot=(0, 0, 0.06 if f == 24 else 0.0))
lips.data.shape_keys.key_blocks["smile"].keyframe_insert(data_path="value", frame=1)
lips.data.shape_keys.key_blocks["smile"].value = 0.8
lips.data.shape_keys.key_blocks["smile"].keyframe_insert(data_path="value", frame=24)
lips.data.shape_keys.key_blocks["smile"].value = 0.0
lips.data.shape_keys.key_blocks["smile"].keyframe_insert(data_path="value", frame=48)
# reset keys for stills consistency after animation keys
for kb in body.data.shape_keys.key_blocks:
    kb.value = 0.0
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
print("ORIGINAL01_DONE", BLEND, OUTDIR)
