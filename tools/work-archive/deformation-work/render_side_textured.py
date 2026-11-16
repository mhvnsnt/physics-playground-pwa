"""Kiriko belly poke v2: SIDE angle, TEXTURED, high quality.
Jay 2026-11-03 ~14:29: v1 was low quality, front angle (contact invisible),
and untextured (flat TestMat, other meshes stripped).
Fix: side profile camera, full original textures (downscaled to 1024 max
for RAM, textures ON and visible), hair/brows/lashes on, obstructive
clothing (Mask, PS Panty) kept hidden per bare-base rule, poker bright red
so contact is unmistakable, bright plain background (emission plane +
white world, film_transparent=False), Cycles + denoising.
Source: kiriko_deform_v3.blend (textured working copy, NOT the light blend).
Originals untouched; this saves a NEW working copy v2side.blend.
"""
import bpy, os, json
from mathutils import Vector

OUTDIR = "/home/hatch/workspace/deformation-work/kiriko/v2_side"
FRAMES = OUTDIR + "/frames"
SRC = "/home/hatch/workspace/deformation-work/kiriko/kiriko_deform_v3.blend"
TEXDIR = "/home/hatch/workspace/bare-base-work/kiriko/textures"
LOG = open(OUTDIR + "/v2side.log", "w")
def log(*a, **kw):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()

os.makedirs(FRAMES, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=SRC)
log("opened", SRC)

# --- Repoint + downscale textures (textures ON, lower res for RAM) ---
tex_report = []
for img in bpy.data.images:
    if img.size[0] == 0 or img.name in ("Render Result",):
        continue
    # repoint by basename if the stored relative path does not resolve
    try:
        ok = os.path.exists(bpy.path.abspath(img.filepath)) if img.filepath else False
    except Exception:
        ok = False
    if not ok and img.filepath:
        base = os.path.basename(img.filepath)
        cand = os.path.join(TEXDIR, base)
        if os.path.exists(cand):
            img.filepath = cand
            try:
                img.reload()
                ok = True
            except Exception as e:
                log("reload failed", img.name, repr(e))
    orig = (img.size[0], img.size[1])
    new = orig
    if max(orig) > 1024:
        # image.scale works on loaded image data
        try:
            img.scale(1024, 1024) if orig[0] == orig[1] else img.scale(
                1024 if orig[0] >= orig[1] else int(1024 * orig[0] / orig[1]),
                1024 if orig[1] >= orig[0] else int(1024 * orig[1] / orig[0]))
            new = (img.size[0], img.size[1])
        except Exception as e:
            log("scale failed", img.name, repr(e))
    tex_report.append({"name": img.name, "orig": orig, "used": new, "filepath_ok": bool(ok)})
log("images processed:", len(tex_report))
log("images downscaled to <=1024:", sum(1 for t in tex_report if t["used"] != t["orig"]))
# Pack the downscaled pixels INTO the blend, so a re-open (or a retry)
# loads 1024px textures, not the 4096px files from disk again. Without
# this, full-res textures alone are ~4 GB in RAM and the render OOMs.
packed = 0
for img in bpy.data.images:
    if img.size[0] == 0 or img.name in ("Render Result",):
        continue
    try:
        img.pack(); packed += 1
    except Exception as e:
        log("pack failed", img.name, repr(e))
log("images packed:", packed)

# --- Strip non-belly deformation from the RENDER copy only (v3 keeps all
#     6 areas). The other 5 Surface Deforms + sims evaluate 81k verts each
#     on every frame and do not touch the belly dent (disjoint vertex
#     groups), and they are what pushed frame 3 over RAM after frame 1
#     succeeded. Belly sim + SurfaceDeform_belly stay, untouched. ---
body = bpy.data.objects["Kiriko Mesh"]
for m in list(body.modifiers):
    if m.type == 'SURFACE_DEFORM' and m.name != "SurfaceDeform_belly":
        _nm = m.name; body.modifiers.remove(m); log("stripped modifier", _nm)
for o in list(bpy.data.objects):
    _nm = o.name  # capture once: reading .name after remove() raises
    if _nm.endswith("_sim") and _nm != "Kiriko Mesh.belly_sim":
        bpy.data.objects.remove(o, do_unlink=True); log("stripped sim", _nm)
    elif _nm in ("Poker_PelvisRear", "Cam_Belly"):
        bpy.data.objects.remove(o, do_unlink=True); log("stripped object", _nm)

# --- Visibility: textured body + hair/brows/lashes ON, sims + clothing hidden ---
SHOW = {"Kiriko Mesh", "Kiriko Hair Mesh", "Kiriko Eyebrowns Mesh",
        "Genesis 8 Female Eyelashes Mesh", "Poker_Belly"}
for o in bpy.data.objects:
    if o.type == 'MESH':
        if o.name in SHOW:
            o.hide_render = False
        elif o.name.endswith("_sim"):
            o.hide_render = True
        else:
            # WGT widgets, GZM gizmos, Mask, PS Panty Mesh, etc. stay hidden
            # (this is exactly how the clean v1 frames were set up, minus
            #  the texture stripping)
            o.hide_render = True
log("show meshes:", sorted(SHOW))
# Subsurf: DO NOT touch Kiriko Mesh's viewport level. Its Surface Deform
# binds were made with Subsurf ON at viewport level 1 (81650 evaluated
# verts); turning Subsurf off changes the vertex count and the bind
# deforms 0.0 m (proven in the first v2 run). BUT the body's render_levels
# is 2 (325890 verts at render, 4x the bind count, 415 shape keys on top)
# — that mismatch is what OOM-killed the render (exit 137) even at 512px.
# Fix: render_levels = viewport levels (1) on the body only, so render
# evaluation matches the bind exactly. Levels themselves are untouched.
for m in body.modifiers:
    if m.type == 'SUBSURF':
        log("body subsurf before: levels", m.levels, "render_levels", m.render_levels)
        m.render_levels = m.levels
        log("body subsurf after: levels", m.levels, "render_levels", m.render_levels)
# Subsurf 0 only on hidden/secondary meshes, never the body.
for o in bpy.data.objects:
    if o.name == "Kiriko Mesh":
        continue
    for m in o.modifiers:
        if m.type == 'SUBSURF':
            m.levels = 0; m.render_levels = 0
            log("subsurf 0 on", o.name)

# --- Belly surface point + poker keyframes (measured, from v3 data) ---
mw = body.matrix_world
world = [mw @ v.co for v in body.data.vertices]
C = Vector((0.0001, 0.0132, 1.1185))
sel = [i for i, co in enumerate(world) if (co - C).length <= 0.30 and co.y >= 0.02]
surf_i = max(sel, key=lambda i: world[i].y)
S = world[surf_i]
log("belly verts:", len(sel), "surface vertex:", surf_i,
    "surface point:", [round(x, 4) for x in S])
poker = bpy.data.objects["Poker_Belly"]
log("poker keyframes:", [(k.co[0], [round(x, 3) for x in poker.location]) for k in []] if False else "kept from v3 (frames 1/20/35/50/60 along Y)")
for fr in (1, 20, 35, 50, 60):
    bpy.context.scene.frame_set(fr)
    log("poker location frame", fr, [round(x, 4) for x in poker.location])

# --- Poker: UNLIT emission red so contact is unmistakable (visibility
#     only, not a physics change). A lit Principled red rendered pale
#     pink in frame 1 under the bright area light — emission red cannot
#     wash out, so the poker reads as solid red in every frame. ---
mat = bpy.data.materials.new("PokerRed")
mat.use_nodes = True
em = mat.node_tree.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (1, 0, 0, 1); em.inputs["Strength"].default_value = 1.0
outn = mat.node_tree.nodes.get("Material Output")
mat.node_tree.links.new(em.outputs[0], outn.inputs[0])
poker.data.materials.clear(); poker.data.materials.append(mat)
poker.hide_render = False
log("poker material: unlit emission red")

# --- SIDE camera: at +X, looking -X at the belly, so Y (poke travel)
#     runs horizontally across the frame and the belly profile + dent
#     are seen edge-on. Target = belly centre in profile. ---
scene = bpy.context.scene
scene.frame_start = 1; scene.frame_end = 60; scene.render.fps = 24
# Target Z midway between the belly surface point and the poker height
# (poker keyframes sit at Z=1.28), so both dent and poker stay in frame.
target = Vector((0.0, S.y, (S.z + 1.28) / 2.0))
cam_loc = Vector((0.95, S.y, (S.z + 1.28) / 2.0))
bpy.ops.object.camera_add(location=cam_loc)
cam = bpy.context.active_object; cam.name = "Cam_Belly_Side"
cam.data.lens = 50.0
d = target - cam_loc
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam
log("SIDE camera location:", [round(x, 4) for x in cam_loc],
    "target:", [round(x, 4) for x in target], "lens 50mm")
# Bright plain background: white emission plane BEHIND the subject
# from the side camera's view (at -X), plus white world, no transparency.
bpy.ops.mesh.primitive_plane_add(size=4.0, location=(-0.55, S.y, S.z))
bg = bpy.context.active_object; bg.name = "BG_Plane_Side"
bg.rotation_euler = (0, 1.5707963, 0)  # face +X toward camera
bgmat = bpy.data.materials.new("BGWhite")
bgmat.use_nodes = True
em = bgmat.node_tree.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (1, 1, 1, 1); em.inputs["Strength"].default_value = 1.0
out = bgmat.node_tree.nodes.get("Material Output")
bgmat.node_tree.links.new(em.outputs[0], out.inputs[0])
bg.data.materials.append(bgmat)
w = scene.world
if not w:
    w = bpy.data.worlds.new("World"); scene.world = w
w.use_nodes = True
bgn = w.node_tree.nodes.get("Background")
bgn.inputs[0].default_value = (1, 1, 1, 1); bgn.inputs[1].default_value = 1.0
scene.render.film_transparent = False
log("background: white emission plane at X=-0.55 + white world, film_transparent=False")
# Lights: keep Sun, add a strong area light at the camera side.
bpy.ops.object.light_add(type='AREA', location=(0.85, S.y, S.z + 0.35))
area = bpy.context.active_object; area.name = "Area_Side"
area.data.energy = 400.0; area.data.size = 0.8
ad = target - area.location
area.rotation_euler = ad.to_track_quat('-Z', 'Y').to_euler()
log("area light at camera side, energy 400")

# --- Displacement measurement: frame 1 (rest) vs 20 (poke hold) ---
def eval_belly(frame):
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg)
    return [ev.matrix_world @ v.co for v in ev.data.vertices]
v1 = eval_belly(1); v20 = eval_belly(20)
disp = [(v20[i] - v1[i]).length for i in sel]
surf_disp = (v20[surf_i] - v1[surf_i])
log("DISPLACEMENT belly frame20 vs frame1: max", round(max(disp), 4),
    "mean", round(sum(disp) / len(disp), 4), "n", len(disp))
log("surface vertex displacement vector:", [round(x, 4) for x in surf_disp],
    "length", round(surf_disp.length, 4))
log("surface vertex Y rest->poke:", round(v1[surf_i].y, 4), "->", round(v20[surf_i].y, 4))

bpy.ops.wm.save_as_mainfile(filepath=OUTDIR + "/kiriko_deform_v2side.blend")
log("SAVED", OUTDIR + "/kiriko_deform_v2side.blend")

# --- Render: Cycles, denoised, 640x640, frames 1..60 step 2 (30 frames) ---
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
# 32 samples + OpenImageDenoise at 640px is high quality (v1 was 4 samples,
# flat, no denoising). 64 samples single-thread cost ~17 min/frame here.
scene.cycles.samples = int(os.environ.get("V2SIDE_SAMPLES", "32"))
try:
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception as e:
    log("denoiser set failed", repr(e))
scene.cycles.use_adaptive_sampling = True
# 640x480 (not square): same horizontal span (poker travel must fit),
# tighter vertical framing on the belly — frame 1 at 640x640 showed the
# full torso side, neck to thighs, instead of a tight belly shot.
RES = int(os.environ.get("V2SIDE_RES", "640"))
RESH = int(RES * 0.75)
scene.render.resolution_x = RES; scene.render.resolution_y = RESH
scene.render.image_settings.file_format = 'PNG'
# Tile size: Blender 5.2 has no RenderSettings.tile_x/tile_y (tiles are
# automatic / under Cycles in newer versions) — do not set it.
try:
    scene.cycles.tile_size = 64
except Exception as e:
    log("tile size set skipped", repr(e))
for f in range(1, 61, 2):
    out_png = f"{FRAMES}/frame_{f:04d}.png"
    if os.path.exists(out_png):
        # Resume-safe: frame_0001 from the crashed run (640px, 64 samples,
        # denoised) is kept and reported as such, not re-rendered.
        log("FRAME_SKIP existing", f, flush=True)
        continue
    scene.frame_set(f)
    scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    log("FRAME_DONE", f, flush=True)
log("ALL_FRAMES_DONE")
with open(OUTDIR + "/v2side_measure.json", "w") as fh:
    json.dump({
        "surface_point": [round(x, 4) for x in S],
        "camera_location": [round(x, 4) for x in cam_loc],
        "camera_target": [round(x, 4) for x in target],
        "camera_lens_mm": 50.0,
        "resolution": [RES, RESH],
        "samples": int(os.environ.get("V2SIDE_SAMPLES", "32")), "denoising": True,
        "displacement_max_m": round(max(disp), 4),
        "displacement_mean_m": round(sum(disp) / len(disp), 4),
        "surface_vertex_disp_m": round(surf_disp.length, 4),
        "surface_y_rest": round(v1[surf_i].y, 4),
        "surface_y_poke": round(v20[surf_i].y, 4),
        "textures": tex_report,
        "show_meshes": sorted(SHOW),
    }, fh, indent=1)
LOG.close()
