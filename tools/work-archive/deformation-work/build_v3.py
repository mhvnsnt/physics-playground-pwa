"""Kiriko belly poke v3 — research-first rebuild.
Usage: blender -b --python build_v3.py -- <version>   version = a | b
(a) user move: centre Z 0.993 (v2 1.0691 minus 0.076 m = 50 px at this camera)
(b) researched best: centre Z 1.05 (most protruding lower belly / navel area)
Changes vs v2 (see RESEARCH.md): narrowed cage (Z span 0.20 m, not 0.557 m),
smooth pin gradient over the whole cage, lower tension/compression (5 not 15),
cloth quality 10 (not 5), thinner poker collision (0.005 not 0.02),
corrective-smooth edge band, front-view landmark check.
Source: kiriko_deform_v3.blend, originals untouched; saves a new working blend.
"""
import bpy, os, sys, json, bmesh
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:]
VER = argv[0]
D = "/home/hatch/workspace/deformation-work/kiriko/v3"
SRC = "/home/hatch/workspace/deformation-work/kiriko/kiriko_deform_v3.blend"
TEXDIR = "/home/hatch/workspace/bare-base-work/kiriko/textures"
CENTRE_Z = 0.993 if VER == "a" else 1.05
HALF_Z, HALF_X = 0.10, 0.17
LOG = open(f"{D}/build_{VER}.log", "w")
def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()

def smoothstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

bpy.ops.wm.open_mainfile(filepath=SRC)
body = bpy.data.objects["Kiriko Mesh"]
arm = bpy.data.objects["Kiriko"]
# strip old deformation / poker / cam objects FIRST (holding a modifier
# reference across a stack change invalidates it in Blender, which crashed v3a)
for m in list(body.modifiers):
    if m.type == 'SURFACE_DEFORM':
        _nm = m.name; body.modifiers.remove(m); print("stripped old modifier", _nm, flush=True)
for o in list(bpy.data.objects):
    _nm = o.name
    if o.name.endswith("_sim"):
        bpy.data.objects.remove(o, do_unlink=True); print("stripped old sim", _nm, flush=True)
    elif o.name.startswith("Poker") or o.name.startswith("Cam_"):
        bpy.data.objects.remove(o, do_unlink=True); print("stripped old object", _nm, flush=True)
# textures downscale + pack (v2-proven RAM saver)
for img in bpy.data.images:
    if img.size[0] == 0 or img.name in ("Render Result",):
        continue
    try:
        ok = os.path.exists(bpy.path.abspath(img.filepath)) if img.filepath else False
    except Exception:
        ok = False
    if not ok and img.filepath:
        cand = os.path.join(TEXDIR, os.path.basename(img.filepath))
        if os.path.exists(cand):
            img.filepath = cand
            try: img.reload()
            except Exception as e: log("reload failed", img.name, repr(e))
    if max(img.size[0], img.size[1]) > 1024:
        try:
            w, h = img.size
            if w >= h: img.scale(1024, int(1024 * h / w))
            else: img.scale(int(1024 * w / h), 1024)
        except Exception as e: log("scale failed", img.name, repr(e))
    try: img.pack()
    except Exception as e: log("pack failed", img.name, repr(e))
log("textures done")

mw = body.matrix_world
local = [v.co.copy() for v in body.data.vertices]
world = [mw @ v.co for v in body.data.vertices]
def dnorm(co):
    dx = co.x / HALF_X
    dz = (co.z - CENTRE_Z) / HALF_Z
    return (dx * dx + dz * dz) ** 0.5
sel = set(i for i, co in enumerate(world)
          if co.y <= -0.02 and abs(co.z - CENTRE_Z) <= HALF_Z and abs(co.x) <= HALF_X)
faces = [list(p.vertices) for p in body.data.polygons if all(i in sel for i in p.vertices)]
log("version", VER, "centre_Z", CENTRE_Z, "belly verts", len(sel), "faces", len(faces),
    "Z range", round(min(world[i].z for i in sel), 3), round(max(world[i].z for i in sel), 3))
remap = {old: new for new, old in enumerate(sorted(sel))}
mesh = bpy.data.meshes.new(f"Kiriko Mesh.belly_v3{VER}_sim_mesh")
mesh.from_pydata([local[old] for old in sorted(sel)], [], [[remap[i] for i in f] for f in faces])
mesh.update()
bm = bmesh.new(); bm.from_mesh(mesh); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(mesh); bm.free()
sim = bpy.data.objects.new(f"Kiriko Mesh.belly_v3{VER}_sim", mesh)
sim.matrix_world = mw; bpy.context.collection.objects.link(sim)
pin = sim.vertex_groups.new(name="pin")
for new, old in enumerate(sorted(sel)):
    pin.add([new], smoothstep(0.35, 1.0, dnorm(world[old])), 'REPLACE')
vg = body.vertex_groups.new(name=f"belly_v3{VER}")
edge = body.vertex_groups.new(name=f"belly_v3{VER}_edge")
for i in sel:
    d = dnorm(world[i])
    vg.add([i], max(0.0, 1.0 - d * d), 'REPLACE')
    if d > 0.75:
        edge.add([i], 1.0, 'REPLACE')
bpy.context.view_layer.objects.active = body
sd = body.modifiers.new(f"SurfaceDeform_belly_v3{VER}", "SURFACE_DEFORM")
sd.target = sim; sd.vertex_group = f"belly_v3{VER}"; sd.falloff = 4.0; sd.strength = 1.0
r = bpy.ops.object.surfacedeform_bind(modifier=sd.name)
log("bind", r, "is_bound", sd.is_bound)
if not sd.is_bound:
    raise SystemExit("bind failed")
cs = body.modifiers.new(f"CorrectiveSmooth_belly_v3{VER}", "CORRECTIVE_SMOOTH")
cs.vertex_group = f"belly_v3{VER}_edge"; cs.factor = 0.5; cs.iterations = 3
bpy.context.view_layer.objects.active = sim
mod = sim.modifiers.new("Cloth", "CLOTH"); s = mod.settings
s.quality = 10; s.mass = 0.30; s.tension_stiffness = 5.0; s.compression_stiffness = 5.0
s.shear_stiffness = 2.0; s.bending_stiffness = 0.5; s.tension_damping = 5.0
s.compression_damping = 5.0; s.shear_damping = 5.0; s.bending_damping = 0.5
s.air_damping = 1.0; s.vertex_group_mass = "pin"
sim.hide_render = True
SHOW = {"Kiriko Mesh", "Kiriko Hair Mesh", "Kiriko Eyebrowns Mesh",
        "Genesis 8 Female Eyelashes Mesh"}
for o in bpy.data.objects:
    if o.type == 'MESH':
        o.hide_render = (o.name not in SHOW)
for m in body.modifiers:
    if m.type == 'SUBSURF':
        m.render_levels = m.levels
# front surface point at centre
cand = [i for i in sel if abs(world[i].z - CENTRE_Z) <= 0.02]
surf_i = min(cand, key=lambda i: world[i].y)
S = world[surf_i]
log("surface point", [round(x, 4) for x in S], "vert", surf_i)
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=(0, S.y - 0.30, S.z))
poker = bpy.context.active_object; poker.name = f"Poker_BellyV3{VER.upper()}"
poker.modifiers.new("Collision", "COLLISION")
poker.modifiers["Collision"].settings.thickness_outer = 0.005
mat = bpy.data.materials.new(f"PokerRedV3{VER.upper()}")
mat.use_nodes = True
em = mat.node_tree.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (1, 0, 0, 1); em.inputs["Strength"].default_value = 1.0
outn = mat.node_tree.nodes.get("Material Output")
mat.node_tree.links.new(em.outputs[0], outn.inputs[0])
poker.data.materials.clear(); poker.data.materials.append(mat)
start = Vector((0.0, S.y - 0.30, S.z)); poke = Vector((0.0, S.y + 0.06, S.z))
for fr, loc in [(1, start), (20, poke), (35, poke), (50, start), (60, start)]:
    poker.location = loc; poker.keyframe_insert(data_path="location", frame=fr)
scene = bpy.context.scene
scene.frame_start = 1; scene.frame_end = 60; scene.render.fps = 24
target = Vector((0.0, S.y, S.z))
cam_loc = target + Vector((0.65, -0.65, 0.25))
bpy.ops.object.camera_add(location=cam_loc)
cam = bpy.context.active_object; cam.name = f"Cam_BellyV3{VER.upper()}"
cam.data.lens = 50.0
cam.rotation_euler = (target - cam_loc).to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam
# straight front camera for the marked landmark still
fcam_loc = Vector((0.0, S.y - 1.20, S.z))
bpy.ops.object.camera_add(location=fcam_loc)
fcam = bpy.context.active_object; fcam.name = f"Cam_FrontV3{VER.upper()}"
fcam.data.lens = 50.0
fcam.rotation_euler = (Vector((0.0, S.y, S.z)) - fcam_loc).to_track_quat('-Z', 'Y').to_euler()
# bright background + light (v2 recipe)
bpy.ops.mesh.primitive_plane_add(size=4.0, location=target + Vector((-0.65, 0.65, 0.0)))
bg = bpy.context.active_object; bg.name = "BG_Plane_V3"
bg.rotation_euler = (cam_loc - bg.location).to_track_quat('Z', 'Y').to_euler()
bgmat = bpy.data.materials.new("BGWhiteV3"); bgmat.use_nodes = True
em2 = bgmat.node_tree.nodes.new("ShaderNodeEmission")
em2.inputs["Color"].default_value = (1, 1, 1, 1); em2.inputs["Strength"].default_value = 1.0
bgmat.node_tree.links.new(em2.outputs[0], bgmat.node_tree.nodes.get("Material Output").inputs[0])
bg.data.materials.append(bgmat)
w = scene.world or bpy.data.worlds.new("World"); scene.world = w
w.use_nodes = True
bgn = w.node_tree.nodes.get("Background")
bgn.inputs[0].default_value = (1, 1, 1, 1); bgn.inputs[1].default_value = 1.0
bpy.ops.object.light_add(type='AREA', location=cam_loc + Vector((0, 0, 0.3)))
area = bpy.context.active_object; area.name = "Area_V3"
area.data.energy = 400.0; area.data.size = 0.8
area.rotation_euler = (target - area.location).to_track_quat('-Z', 'Y').to_euler()
# displacement + projection
def eval_belly(frame):
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg)
    return [ev.matrix_world @ v.co for v in ev.data.vertices]
v1 = eval_belly(1); v20 = eval_belly(20)
disp = [(v20[i] - v1[i]).length for i in sel]
disp_max = max(disp); disp_mean = sum(disp) / len(disp)
near = [i for i in sel if (v20[i] - v20[surf_i]).length < 0.10]
local_disp = sum((v20[i] - v1[i]).length for i in near) / max(1, len(near))
far = [i for i in sel if (v1[i] - v1[surf_i]).length > 0.15]
far_disp = sum((v20[i] - v1[i]).length for i in far) / max(1, len(far))
log("DISP max", round(disp_max, 4), "mean", round(disp_mean, 4),
    "near0.10 mean", round(local_disp, 4), "far>0.15 mean", round(far_disp, 4),
    "surf Y rest->poke", round(v1[surf_i].y, 4), "->", round(v20[surf_i].y, 4))
scene.render.resolution_x = 640; scene.render.resolution_y = 480
def proj(p):
    v = world_to_camera_view(scene, cam, Vector(p))
    return [round(v.x * 640, 1), round((1 - v.y) * 480, 1)]
def proj_front(p):
    v = world_to_camera_view(scene, fcam, Vector(p))
    return [round(v.x * 640, 1), round((1 - v.y) * 480, 1)]
out = {
    "version": VER, "centre_z": CENTRE_Z, "area": {"z_min": CENTRE_Z - HALF_Z, "z_max": CENTRE_Z + HALF_Z, "half_x": HALF_X},
    "surface_point": [round(x, 4) for x in S], "surface_vert": surf_i,
    "poker_start": [round(x, 4) for x in start], "poker_poke": [round(x, 4) for x in poke],
    "camera_location": [round(x, 4) for x in cam_loc], "camera_target": [round(x, 4) for x in target],
    "front_camera_location": [round(x, 4) for x in fcam_loc],
    "poke_pixel_34": proj(S), "poke_pixel_front": proj_front(S),
    "belly_verts": len(sel), "sim_faces": len(sim.data.polygons), "bind": bool(body.modifiers[f"SurfaceDeform_belly_v3{VER}"].is_bound),
    "displacement_max_m": round(disp_max, 4), "displacement_mean_m": round(disp_mean, 4),
    "displacement_near_0.10_m": round(local_disp, 4), "displacement_far_0.15_m": round(far_disp, 4),
    "surface_y_rest": round(v1[surf_i].y, 4), "surface_y_poke": round(v20[surf_i].y, 4),
    "cloth": {"quality": 10, "mass": 0.30, "tension": 5.0, "compression": 5.0, "shear": 2.0, "bending": 0.5,
              "collision_thickness_outer": 0.005},
}
bpy.ops.wm.save_as_mainfile(filepath=f"{D}/kiriko_belly_v3{VER}.blend")
with open(f"{D}/measure_{VER}.json", "w") as fh:
    json.dump(out, fh, indent=1)
log("SAVED", f"{D}/kiriko_belly_v3{VER}.blend")
LOG.close()
