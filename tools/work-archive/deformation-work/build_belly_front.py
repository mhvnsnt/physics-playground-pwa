"""TRUE belly poke (front, -Y) — correction.
Proven 2026-11-03: Kiriko's front is -Y (v1 front camera at -Y showed
face/breasts). The v3 "belly" area (y>=0.02, max-Y surface) is actually
the lower back / buttock — the 3/4 test frame shows buttocks + BLACK
tattoo + ball in the cleft. That back result is relabelled, NOT belly.
This script builds a NEW front belly area from kiriko_deform_v3.blend:
verts within 0.30 m of abdomenLower, y <= -0.02 (front side only),
clean triangulated sim, pin group, SurfaceDeform falloff 4.0 strength
1.0, Cloth (v3 settings), poker at the TRUE front surface point,
3/4 front-side camera (pure side hides a midline poke behind the near
side of the body — proven by two test frames), bright background,
textured (1024px packed), Subsurf render_levels = viewport levels.
Saves kiriko_belly_front.blend + renders ONE test frame (21, poke hold).
"""
import bpy, os, json, bmesh
from mathutils import Vector
D = "/home/hatch/workspace/deformation-work/kiriko/v2_side"
SRC = "/home/hatch/workspace/deformation-work/kiriko/kiriko_deform_v3.blend"
TEXDIR = "/home/hatch/workspace/bare-base-work/kiriko/textures"
LOG = open(D + "/belly_front.log", "w")
def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()
bpy.ops.wm.open_mainfile(filepath=SRC)
body = bpy.data.objects["Kiriko Mesh"]
arm = bpy.data.objects["Kiriko"]
# --- Textures: downscale to 1024 + pack (proven v2 prep) ---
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
log("textures downscaled+packed")
# --- Front belly area ---
mw = body.matrix_world
local = [v.co.copy() for v in body.data.vertices]
world = [mw @ v.co for v in body.data.vertices]
C = Vector(arm.data.bones["abdomenLower"].head_local)
RAD = 0.30
sel = set(i for i, co in enumerate(world) if (co - C).length <= RAD and co.y <= -0.02)
faces = [list(p.vertices) for p in body.data.polygons if all(i in sel for i in p.vertices)]
log("front belly verts", len(sel), "faces", len(faces), "bone head", [round(x, 4) for x in C])
remap = {old: new for new, old in enumerate(sorted(sel))}
mesh = bpy.data.meshes.new("Kiriko Mesh.belly_front_sim_mesh")
mesh.from_pydata([local[old] for old in sorted(sel)], [], [[remap[i] for i in f] for f in faces])
mesh.update()
bm = bmesh.new(); bm.from_mesh(mesh); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(mesh); bm.free()
sim = bpy.data.objects.new("Kiriko Mesh.belly_front_sim", mesh)
sim.matrix_world = mw; bpy.context.collection.objects.link(sim)
pin = sim.vertex_groups.new(name="pin")
for new, old in enumerate(sorted(sel)):
    d = (world[old] - C).length
    wgt = 0.0 if d < 0.6 * RAD else min(1.0, (d - 0.6 * RAD) / (0.4 * RAD))
    pin.add([new], wgt, 'REPLACE')
vg = body.vertex_groups.new(name="belly_front")
for i in sel:
    d = (world[i] - C).length
    vg.add([i], max(0.0, 1.0 - (d / RAD) ** 2), 'REPLACE')
bpy.context.view_layer.objects.active = body
sd = body.modifiers.new("SurfaceDeform_belly_front", "SURFACE_DEFORM")
sd.target = sim; sd.vertex_group = "belly_front"; sd.falloff = 4.0; sd.strength = 1.0
r = bpy.ops.object.surfacedeform_bind(modifier=sd.name)
log("belly_front bind op:", r, "is_bound:", sd.is_bound)
if not sd.is_bound:
    log("BIND FAILED — aborting, do not render a fake")
    raise SystemExit("belly_front bind failed")
bpy.context.view_layer.objects.active = sim
mod = sim.modifiers.new("Cloth", "CLOTH"); s = mod.settings
s.quality = 5; s.mass = 0.30; s.tension_stiffness = 15.0; s.compression_stiffness = 15.0
s.shear_stiffness = 5.0; s.bending_stiffness = 0.5; s.tension_damping = 5.0
s.compression_damping = 5.0; s.shear_damping = 5.0; s.bending_damping = 0.5
s.air_damping = 1.0; s.vertex_group_mass = "pin"
sim.hide_render = True
# --- Strip old (back) deformation for the render copy ---
for m in list(body.modifiers):
    if m.type == 'SURFACE_DEFORM' and m.name != "SurfaceDeform_belly_front":
        _nm = m.name; body.modifiers.remove(m); log("stripped old modifier", _nm)
for o in list(bpy.data.objects):
    _nm = o.name
    if _nm.endswith("_sim") and _nm != "Kiriko Mesh.belly_front_sim":
        bpy.data.objects.remove(o, do_unlink=True); log("stripped old sim", _nm)
    elif _nm in ("Poker_Belly", "Poker_PelvisRear", "Cam_Belly"):
        bpy.data.objects.remove(o, do_unlink=True); log("stripped old object", _nm)
# --- Visibility + Subsurf render_levels fix ---
SHOW = {"Kiriko Mesh", "Kiriko Hair Mesh", "Kiriko Eyebrowns Mesh",
        "Genesis 8 Female Eyelashes Mesh"}
for o in bpy.data.objects:
    if o.type == 'MESH':
        o.hide_render = (o.name not in SHOW)
for m in body.modifiers:
    if m.type == 'SUBSURF':
        log("body subsurf before:", m.levels, m.render_levels)
        m.render_levels = m.levels
        log("body subsurf after:", m.levels, m.render_levels)
# --- True front surface point + poker ---
cz = sum(world[i].z for i in sel) / len(sel)
near = [i for i in sel if abs(world[i].z - cz) <= 0.08]
surf_i = min(near, key=lambda i: world[i].y)
S = world[surf_i]
log("front belly centroid Z", round(cz, 4), "surface vertex", surf_i,
    "surface point", [round(x, 4) for x in S])
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=(0, S.y - 0.30, S.z))
poker = bpy.context.active_object; poker.name = "Poker_BellyFront"
poker.modifiers.new("Collision", "COLLISION")
poker.modifiers["Collision"].settings.thickness_outer = 0.02
mat = bpy.data.materials.new("PokerRedFront")
mat.use_nodes = True
em = mat.node_tree.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (1, 0, 0, 1); em.inputs["Strength"].default_value = 1.0
outn = mat.node_tree.nodes.get("Material Output")
mat.node_tree.links.new(em.outputs[0], outn.inputs[0])
poker.data.materials.clear(); poker.data.materials.append(mat)
start = Vector((0.0, S.y - 0.30, S.z)); poke = Vector((0.0, S.y + 0.06, S.z))
for fr, loc in [(1, start), (20, poke), (35, poke), (50, start), (60, start)]:
    poker.location = loc; poker.keyframe_insert(data_path="location", frame=fr)
    log("poker frame", fr, [round(x, 4) for x in loc])
# --- 3/4 front-side camera (pure side hides midline contact) ---
scene = bpy.context.scene
scene.frame_start = 1; scene.frame_end = 60; scene.render.fps = 24
target = Vector((0.0, S.y, S.z))
cam_loc = target + Vector((0.65, -0.65, 0.25))
bpy.ops.object.camera_add(location=cam_loc)
cam = bpy.context.active_object; cam.name = "Cam_Belly_Side"
cam.data.lens = 50.0
d = target - cam_loc
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam
log("3/4 FRONT-SIDE camera", [round(x, 4) for x in cam_loc], "target", [round(x, 4) for x in target])
bpy.ops.mesh.primitive_plane_add(size=4.0, location=target + Vector((-0.65, 0.65, 0.0)))
bg = bpy.context.active_object; bg.name = "BG_Plane_Side"
bd = cam_loc - bg.location
bg.rotation_euler = bd.to_track_quat('Z', 'Y').to_euler()
bgmat = bpy.data.materials.new("BGWhite")
bgmat.use_nodes = True
em2 = bgmat.node_tree.nodes.new("ShaderNodeEmission")
em2.inputs["Color"].default_value = (1, 1, 1, 1); em2.inputs["Strength"].default_value = 1.0
out2 = bgmat.node_tree.nodes.get("Material Output")
bgmat.node_tree.links.new(em2.outputs[0], out2.inputs[0])
bg.data.materials.append(bgmat)
w = scene.world
if not w:
    w = bpy.data.worlds.new("World"); scene.world = w
w.use_nodes = True
bgn = w.node_tree.nodes.get("Background")
bgn.inputs[0].default_value = (1, 1, 1, 1); bgn.inputs[1].default_value = 1.0
scene.render.film_transparent = False
bpy.ops.object.light_add(type='AREA', location=cam_loc + Vector((0, 0, 0.3)))
area = bpy.context.active_object; area.name = "Area_Side"
area.data.energy = 400.0; area.data.size = 0.8
ad = target - area.location
area.rotation_euler = ad.to_track_quat('-Z', 'Y').to_euler()
# --- Displacement, front belly, frame 1 vs 20 ---
def eval_belly(frame):
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg)
    return [ev.matrix_world @ v.co for v in ev.data.vertices]
v1 = eval_belly(1); v20 = eval_belly(20)
disp = [(v20[i] - v1[i]).length for i in sel]
log("DISPLACEMENT front belly frame20 vs frame1: max", round(max(disp), 4),
    "mean", round(sum(disp) / len(disp), 4), "n", len(disp))
log("surface vertex Y rest->poke:", round(v1[surf_i].y, 4), "->", round(v20[surf_i].y, 4))
bpy.ops.wm.save_as_mainfile(filepath=D + "/kiriko_belly_front.blend")
log("SAVED", D + "/kiriko_belly_front.blend")
with open(D + "/belly_front.json", "w") as fh:
    json.dump({"surface_point": [round(x, 4) for x in S], "centroid_z": round(cz, 4),
               "poker_start": [round(x, 4) for x in start], "poker_poke": [round(x, 4) for x in poke],
               "camera_location": [round(x, 4) for x in cam_loc],
               "camera_target": [round(x, 4) for x in target],
               "belly_front_verts": len(sel), "bind": bool(sd.is_bound),
               "displacement_max_m": round(max(disp), 4),
               "displacement_mean_m": round(sum(disp) / len(disp), 4)}, fh, indent=1)
# Test frame 21 only.
scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'
scene.cycles.samples = 32
try:
    scene.cycles.use_denoising = True; scene.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception as e:
    log("denoiser failed", repr(e))
scene.cycles.use_adaptive_sampling = True
scene.render.resolution_x = 640; scene.render.resolution_y = 480
scene.render.image_settings.file_format = 'PNG'
scene.frame_set(21)
scene.render.filepath = D + "/test_belly_front_21.png"
bpy.ops.render.render(write_still=True)
log("TEST_FRAME_DONE 21")
LOG.close()
