"""Kiriko belly poke v4 — closed-volume + pressure cage rebuild (study method).
Usage: blender -b --python build_v4.py -- <version>   version = a | b
(a) user's 50px-down point: surface Z 1.0079, patch centred on it (0.908-1.108)
(b) researched belly point: surface Z 1.0691, patch centred on it (0.969-1.169)
Method (videos 133/134 study, ~/workspace/video-mocap/BLENDER_STUDY.md):
  even quad grid (tris->quads, subdivide twice) -> belly-only group, poke in
  the middle -> duplicate + separate -> extrude inward 0.05 m -> grid-fill
  the rim into a CLOSED volume -> pin group on rim + inner rim only ->
  Cloth with PRESSURE on the cage -> Surface Deform on the body targeting
  the cage (falloff 4.0, strength 1.0, unchanged tutorial numbers) ->
  hide cage, Collision poker. NO CorrectiveSmooth (study method has none).
Timing (24 fps): 1 rest, 13 full poke (0.5 s press), 25 hold, 37 withdrawn
(0.5 s release), 61 settled (1.0 s settle). Overshoot, if any, comes from
the pressure volume springing back, not from keyframed wobble.
Source: kiriko_deform_v3.blend (same original working copy as v3);
originals untouched; saves a new working blend in v4/.
"""
import bpy, os, sys, json, bmesh
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:]
VER = argv[0]
D = "/home/hatch/workspace/deformation-work/kiriko/v4"
SRC = "/home/hatch/workspace/deformation-work/kiriko/kiriko_deform_v3.blend"
TEXDIR = "/home/hatch/workspace/bare-base-work/kiriko/textures"
SURF_Z = 1.0079 if VER == "a" else 1.0691
HALF_Z, HALF_X = 0.10, 0.17
EXTRUDE_M = 0.05
LOG = open(f"{D}/build_{VER}.log", "w")
def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()

bpy.ops.wm.open_mainfile(filepath=SRC)
body = bpy.data.objects["Kiriko Mesh"]
for m in list(body.modifiers):
    if m.type == 'SURFACE_DEFORM':
        _nm = m.name; body.modifiers.remove(m); log("stripped old modifier", _nm)
for o in list(bpy.data.objects):
    _nm = o.name
    if o.name.endswith("_sim"):
        bpy.data.objects.remove(o, do_unlink=True); log("stripped old sim", _nm)
    elif o.name.startswith("Poker") or o.name.startswith("Cam_"):
        bpy.data.objects.remove(o, do_unlink=True); log("stripped old object", _nm)
# textures downscale + pack (v2/v3-proven RAM saver)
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
mw_inv = mw.inverted()
local = [v.co.copy() for v in body.data.vertices]
world = [mw @ v.co for v in body.data.vertices]
sel = set(i for i, co in enumerate(world)
          if co.y <= -0.02 and abs(co.z - SURF_Z) <= HALF_Z and abs(co.x) <= HALF_X)
faces = [list(p.vertices) for p in body.data.polygons if all(i in sel for i in p.vertices)]
log("version", VER, "patch centre Z", SURF_Z, "belly verts", len(sel), "faces", len(faces),
    "Z range", round(min(world[i].z for i in sel), 3), round(max(world[i].z for i in sel), 3))
remap = {old: new for new, old in enumerate(sorted(sel))}
mesh = bpy.data.meshes.new(f"Kiriko Mesh.belly_v4{VER}_cage_mesh")
mesh.from_pydata([local[old] for old in sorted(sel)], [], [[remap[i] for i in f] for f in faces])
mesh.update()
cage = bpy.data.objects.new(f"Kiriko Mesh.belly_v4{VER}_cage", mesh)
cage.matrix_world = mw; bpy.context.collection.objects.link(cage)
bpy.context.view_layer.objects.active = cage
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.tris_convert_to_quads()
bpy.ops.mesh.subdivide(number_cuts=1, smoothness=0)
bpy.ops.mesh.subdivide(number_cuts=1, smoothness=0)
bpy.ops.object.mode_set(mode='OBJECT')
log("cage after quads+2x subdivide: verts", len(cage.data.vertices), "faces", len(cage.data.polygons))
# rim loop verts (boundary) BEFORE extrude, in world coords for pin matching
bm = bmesh.new(); bm.from_mesh(cage.data); bm.verts.ensure_lookup_table()
rim_idx = [v.index for v in bm.verts if any(len(e.link_faces) == 1 for e in v.link_edges)]
rim_world = [(bm.verts[i].co.copy()) for i in rim_idx]
log("rim verts", len(rim_idx))
bm.free()
# inward direction in cage-local space: world +Y (into the body, front is -Y)
inward_local = (mw_inv.to_3x3() @ Vector((0.0, 1.0, 0.0))).normalized() * EXTRUDE_M
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.extrude_region_move(TRANSFORM_OT_translate={"value": tuple(inward_local)})
bpy.ops.object.mode_set(mode='OBJECT')
log("after extrude: verts", len(cage.data.vertices), "faces", len(cage.data.polygons))
# inner rim verts: cage verts at rim_world + inward world offset
inward_world = Vector((0.0, EXTRUDE_M, 0.0))
bm = bmesh.new(); bm.from_mesh(cage.data); bm.verts.ensure_lookup_table()
cage_world = [mw @ v.co for v in bm.verts]
def nearest_world(p):
    best, bd = None, 1e9
    for j, q in enumerate(cage_world):
        d = (q - p).length
        if d < bd: best, bd = j, d
    return best, bd
inner_idx = []
for p in rim_world:
    j, d = nearest_world(mw @ p + inward_world)
    if d < 0.01 and j not in inner_idx:
        inner_idx.append(j)
log("inner rim verts matched", len(inner_idx), "of rim", len(rim_idx))
# grid-fill the rim opening (boundary loop edges)
bnd_edges = [e for e in bm.edges if len(e.link_faces) == 1]
log("boundary edges before grid fill", len(bnd_edges))
grid_ok = False
if len(bnd_edges) == 0:
    # extrude_region_move in Blender 5.2 already kept the original patch
    # faces as the outer cap, so the volume is closed with no rim to fill
    log("already closed after extrude, no grid fill needed")
    grid_ok = True
if bnd_edges:
    try:
        ret = bmesh.ops.grid_fill(bm, edges=bnd_edges)
        log("grid_fill result faces", len(ret.get('faces', [])))
        grid_ok = len(ret.get('faces', [])) > 0
    except Exception as e:
        log("grid_fill FAILED", repr(e))
if not grid_ok:
    # fallback: close with the rim loop as one ngon (back cap only; the
    # deforming belly surface is the subdivided quad patch, not this cap)
    loop_verts = []
    seen = set()
    # order rim verts by walking boundary edges
    adj = {}
    for e in bnd_edges:
        a, b = e.verts[0].index, e.verts[1].index
        adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    if adj:
        start = next(iter(adj)); prev, cur = None, start
        while cur is not None and cur not in seen:
            seen.add(cur); loop_verts.append(cur)
            nxt = [n for n in adj.get(cur, []) if n != prev]
            prev, cur = cur, (nxt[0] if nxt else None)
    if len(loop_verts) >= 3:
        bm.faces.new([bm.verts[i] for i in loop_verts])
        log("fallback ngon cap, loop verts", len(loop_verts))
    else:
        log("FALLBACK FAILED: could not order rim loop")
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
# SD binding rejects concave target polygons, and a subdivided curved
# patch has concave quads: triangulate the cage (triangles are never
# concave). The cloth solver triangulates internally anyway, so the
# even-quad edge distribution that the sim cares about is preserved.
bmesh.ops.triangulate(bm, faces=bm.faces[:])
bnd_after = [e for e in bm.edges if len(e.link_faces) == 1]
vol = bm.calc_volume(signed=True)
log("boundary edges after close", len(bnd_after), "signed volume", round(vol, 6),
    "closed:", len(bnd_after) == 0)
bm.to_mesh(cage.data); bm.free()
cage.data.update()
log("cage final: verts", len(cage.data.vertices), "faces", len(cage.data.polygons))
pin = cage.vertex_groups.new(name="pin")
for i in set(rim_idx) | set(inner_idx):
    pin.add([i], 1.0, 'REPLACE')
log("pin group verts", len(set(rim_idx) | set(inner_idx)))
# body belly group (full weight; cage rim is pinned so edges barely move)
vg = body.vertex_groups.new(name=f"belly_v4{VER}")
for i in sel:
    vg.add([i], 1.0, 'REPLACE')
bpy.context.view_layer.objects.active = body
sd = body.modifiers.new(f"SurfaceDeform_belly_v4{VER}", "SURFACE_DEFORM")
sd.target = cage; sd.vertex_group = f"belly_v4{VER}"; sd.falloff = 4.0; sd.strength = 1.0
r = bpy.ops.object.surfacedeform_bind(modifier=sd.name)
log("bind", r, "is_bound", sd.is_bound)
if not sd.is_bound:
    raise SystemExit("bind failed")
bpy.context.view_layer.objects.active = cage
mod = cage.modifiers.new("Cloth", "CLOTH"); s = mod.settings
s.quality = 10; s.mass = 0.30; s.tension_stiffness = 5.0; s.compression_stiffness = 5.0
s.shear_stiffness = 2.0; s.bending_stiffness = 0.5
s.tension_damping = 1.0; s.compression_damping = 1.0; s.shear_damping = 1.0; s.bending_damping = 0.5
s.air_damping = 1.0; s.vertex_group_mass = "pin"
s.use_pressure = True; s.pressure_factor = 1.0
log("cloth pressure:", s.use_pressure, "factor", s.pressure_factor,
    "use_pressure_volume:", getattr(s, 'use_pressure_volume', 'n/a'))
cage.hide_render = True
SHOW = {"Kiriko Mesh", "Kiriko Hair Mesh", "Kiriko Eyebrowns Mesh",
        "Genesis 8 Female Eyelashes Mesh"}
for o in bpy.data.objects:
    if o.type == 'MESH':
        o.hide_render = (o.name not in SHOW)
for m in body.modifiers:
    if m.type == 'SUBSURF':
        m.render_levels = m.levels
# front surface point at patch centre
cand = [i for i in sel if abs(world[i].z - SURF_Z) <= 0.02]
surf_i = min(cand, key=lambda i: world[i].y)
S = world[surf_i]
log("surface point", [round(x, 4) for x in S], "vert", surf_i)
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=(0, S.y - 0.30, S.z))
poker = bpy.context.active_object; poker.name = f"Poker_BellyV4{VER.upper()}"
poker.modifiers.new("Collision", "COLLISION")
poker.modifiers["Collision"].settings.thickness_outer = 0.005
mat = bpy.data.materials.new(f"PokerRedV4{VER.upper()}")
mat.use_nodes = True
em = mat.node_tree.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (1, 0, 0, 1); em.inputs["Strength"].default_value = 1.0
outn = mat.node_tree.nodes.get("Material Output")
mat.node_tree.links.new(em.outputs[0], outn.inputs[0])
poker.data.materials.clear(); poker.data.materials.append(mat)
start = Vector((0.0, S.y - 0.30, S.z)); poke = Vector((0.0, S.y + 0.06, S.z))
for fr, loc in [(1, start), (13, poke), (25, poke), (37, start), (61, start)]:
    poker.location = loc; poker.keyframe_insert(data_path="location", frame=fr)
scene = bpy.context.scene
scene.frame_start = 1; scene.frame_end = 61; scene.render.fps = 24
target = Vector((0.0, S.y, S.z))
cam_loc = target + Vector((0.65, -0.65, 0.25))
bpy.ops.object.camera_add(location=cam_loc)
cam = bpy.context.active_object; cam.name = f"Cam_BellyV4{VER.upper()}"
cam.data.lens = 50.0
cam.rotation_euler = (target - cam_loc).to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam
fcam_loc = Vector((0.0, S.y - 1.20, S.z))
bpy.ops.object.camera_add(location=fcam_loc)
fcam = bpy.context.active_object; fcam.name = f"Cam_FrontV4{VER.upper()}"
fcam.data.lens = 50.0
fcam.rotation_euler = (Vector((0.0, S.y, S.z)) - fcam_loc).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=4.0, location=target + Vector((-0.65, 0.65, 0.0)))
bg = bpy.context.active_object; bg.name = "BG_Plane_V4"
bg.rotation_euler = (cam_loc - bg.location).to_track_quat('Z', 'Y').to_euler()
bgmat = bpy.data.materials.new("BGWhiteV4"); bgmat.use_nodes = True
em2 = bgmat.node_tree.nodes.new("ShaderNodeEmission")
em2.inputs["Color"].default_value = (1, 1, 1, 1); em2.inputs["Strength"].default_value = 1.0
bgmat.node_tree.links.new(em2.outputs[0], bgmat.node_tree.nodes.get("Material Output").inputs[0])
bg.data.materials.append(bgmat)
w = scene.world or bpy.data.worlds.new("World"); scene.world = w
w.use_nodes = True
bgn = w.node_tree.nodes.get("Background")
bgn.inputs[0].default_value = (1, 1, 1, 1); bgn.inputs[1].default_value = 1.0
bpy.ops.object.light_add(type='AREA', location=cam_loc + Vector((0, 0, 0.3)))
area = bpy.context.active_object; area.name = "Area_V4"
area.data.energy = 400.0; area.data.size = 0.8
area.rotation_euler = (target - area.location).to_track_quat('-Z', 'Y').to_euler()
# BAKE the cloth cache BEFORE measuring: bare frame_set jumps return the
# bind-time state for a pressure cage in background eval (proved: probe
# showed the dent frozen at frames 37/61 while renders showed it settled).
# Baking runs the sim once, then every frame reads its true state.
for _o in bpy.data.objects:
    for _m in _o.modifiers:
        if _m.type == 'CLOTH':
            _m.point_cache.frame_start = 1; _m.point_cache.frame_end = 61
log("baking cloth cache 1-61 ...")
bpy.ops.ptcache.bake_all(bake=True)
log("bake done")
# measurements: contact (13) vs rest (1), settle series, dent width
def eval_belly(frame):
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg)
    return [ev.matrix_world @ v.co for v in ev.data.vertices]
v1 = eval_belly(1); v13 = eval_belly(13)
disp = [(v13[i] - v1[i]).length for i in sel]
disp_max = max(disp); disp_mean = sum(disp) / len(disp)
near = [i for i in sel if (v1[i] - v1[surf_i]).length < 0.10]
near_disp = sum((v13[i] - v1[i]).length for i in near) / max(1, len(near))
far = [i for i in sel if (v1[i] - v1[surf_i]).length > 0.15]
far_disp = sum((v13[i] - v1[i]).length for i in far) / max(1, len(far))
# dent width: verts displaced > half max, span in X and Z at contact
deep = [i for i in sel if (v13[i] - v1[i]).length > 0.5 * disp_max]
xs = [v1[i].x for i in deep]; zs = [v1[i].z for i in deep]
dent_w = (max(xs) - min(xs)) if xs else 0.0
dent_h = (max(zs) - min(zs)) if zs else 0.0
# settle series: surface-point Y at key frames vs rest
settle = {}
for fr in (37, 41, 45, 49, 53, 57, 61):
    vf = eval_belly(fr)
    settle[str(fr)] = round(vf[surf_i].y - v1[surf_i].y, 4)
v61 = eval_belly(61)
settle_disp = sum((v61[i] - v1[i]).length for i in sel) / len(sel)
settle_max = max((v61[i] - v1[i]).length for i in sel)
log("DISP contact max", round(disp_max, 4), "mean", round(disp_mean, 4),
    "near0.10 mean", round(near_disp, 4), "far>0.15 mean", round(far_disp, 4),
    "surf Y rest->poke", round(v1[surf_i].y, 4), "->", round(v13[surf_i].y, 4))
log("DENT width X", round(dent_w, 4), "height Z", round(dent_h, 4),
    "poker diameter 0.110; deep verts", len(deep))
log("SETTLE surfY deltas", settle, "settle mean disp", round(settle_disp, 4),
    "settle max disp", round(settle_max, 4))
scene.render.resolution_x = 640; scene.render.resolution_y = 480
def proj(p, camera):
    v = world_to_camera_view(scene, camera, Vector(p))
    return [round(v.x * 640, 1), round((1 - v.y) * 480, 1)]
out = {
    "version": VER, "method": "closed-volume pressure cage (study videos 133/134)",
    "patch_centre_z": SURF_Z, "patch": {"z_min": SURF_Z - HALF_Z, "z_max": SURF_Z + HALF_Z, "half_x": HALF_X},
    "surface_point": [round(x, 4) for x in S], "surface_vert": surf_i,
    "poker_start": [round(x, 4) for x in start], "poker_poke": [round(x, 4) for x in poke],
    "poker_keys_24fps": {"1": "start", "13": "poke", "25": "poke", "37": "start", "61": "start"},
    "camera_location": [round(x, 4) for x in cam_loc], "camera_target": [round(x, 4) for x in target],
    "front_camera_location": [round(x, 4) for x in fcam_loc],
    "poke_pixel_34": proj(S, cam), "poke_pixel_front": proj(S, fcam),
    "belly_verts": len(sel), "cage_verts": len(cage.data.vertices), "cage_faces": len(cage.data.polygons),
    "cage_closed": len(bnd_after) == 0 if 'bnd_after' in dir() else None,
    "grid_fill_ok": grid_ok, "pin_verts": len(set(rim_idx) | set(inner_idx)),
    "bind": bool(body.modifiers[f"SurfaceDeform_belly_v4{VER}"].is_bound),
    "displacement_max_m": round(disp_max, 4), "displacement_mean_m": round(disp_mean, 4),
    "displacement_near_0.10_m": round(near_disp, 4), "displacement_far_0.15_m": round(far_disp, 4),
    "surface_y_rest": round(v1[surf_i].y, 4), "surface_y_poke": round(v13[surf_i].y, 4),
    "dent_width_x_m": round(dent_w, 4), "dent_height_z_m": round(dent_h, 4),
    "settle_surf_y_deltas_m": settle, "settle_mean_disp_m": round(settle_disp, 4),
    "settle_max_disp_m": round(settle_max, 4),
    "cloth": {"quality": 10, "mass": 0.30, "tension": 5.0, "compression": 5.0, "shear": 2.0,
              "bending": 0.5, "damping": 1.0, "pressure": True, "pressure_factor": 1.0,
              "collision_thickness_outer": 0.005},
    "surface_deform": {"falloff": 4.0, "strength": 1.0},
}
bpy.ops.wm.save_as_mainfile(filepath=f"{D}/kiriko_belly_v4{VER}.blend")
with open(f"{D}/measure_{VER}.json", "w") as fh:
    json.dump(out, fh, indent=1)
log("SAVED", f"{D}/kiriko_belly_v4{VER}.blend")
LOG.close()
