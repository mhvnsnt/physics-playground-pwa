"""Fix poker placement: v3 hardcoded belly poke height Z=1.28 (chest/waist),
while the belly bulge centre is Z~1.06-1.12. Side view proved the poker
floated above the belly and never touched it at that height.
Fix: poker travels at the TRUE belly surface point — belly verts within
0.30 m of abdomenLower, near belly centroid height, max Y — and the side
camera centres on that height. Same timing (1/20/35/50/60), same Y travel
(+0.30 out, -0.06 in). Saves kiriko_poke_side_v2fixed.blend, measures
displacement frame 1 vs 20, renders ONE test frame (21, poke hold) for
visual contact check before any full re-render.
"""
import bpy, sys, os, json
from mathutils import Vector
D = "/home/hatch/workspace/deformation-work/kiriko/v2_side"
SRC = D + "/kiriko_deform_v2side.blend"
LOG = open(D + "/fix_poker.log", "w")
def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()
bpy.ops.wm.open_mainfile(filepath=SRC)
body = bpy.data.objects["Kiriko Mesh"]
mw = body.matrix_world
world = [mw @ v.co for v in body.data.vertices]
C = Vector((0.0001, 0.0132, 1.1185))
sel = [i for i, co in enumerate(world) if (co - C).length <= 0.30 and co.y >= 0.02]
# Belly centre height: centroid Z of belly verts, then max-Y vertex near it.
cz = sum(world[i].z for i in sel) / len(sel)
near = [i for i in sel if abs(world[i].z - cz) <= 0.08]
surf_i = max(near, key=lambda i: world[i].y)
S = world[surf_i]
log("belly verts", len(sel), "centroid Z", round(cz, 4),
    "surface vertex", surf_i, "surface point", [round(x, 4) for x in S])
log("OLD poker Z was 1.28; NEW surface Z", round(S.z, 4), "surface Y", round(S.y, 4))
poker = bpy.data.objects["Poker_Belly"]
# Clear old location keyframes, re-key at belly height.
poker.animation_data_clear()
start = Vector((0.0, S.y + 0.30, S.z))
poke = Vector((0.0, S.y - 0.06, S.z))
for fr, loc in [(1, start), (20, poke), (35, poke), (50, start), (60, start)]:
    poker.location = loc
    poker.keyframe_insert(data_path="location", frame=fr)
    log("poker frame", fr, [round(x, 4) for x in loc])
# Camera + BG + area light recentred on the true contact height.
cam = bpy.data.objects["Cam_Belly_Side"]
target = Vector((0.0, S.y, S.z))
cam.location = Vector((0.95, S.y, S.z))
d = target - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
bpy.context.scene.camera = cam
log("camera", [round(x, 4) for x in cam.location], "target", [round(x, 4) for x in target])
bg = bpy.data.objects.get("BG_Plane_Side")
if bg:
    bg.location = Vector((-0.55, S.y, S.z))
area = bpy.data.objects.get("Area_Side")
if area:
    area.location = Vector((0.85, S.y, S.z + 0.35))
    ad = target - area.location
    area.rotation_euler = ad.to_track_quat('-Z', 'Y').to_euler()
# Displacement: frame 1 vs 20, belly verts, evaluated mesh.
scene = bpy.context.scene
def eval_belly(frame):
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg)
    return [ev.matrix_world @ v.co for v in ev.data.vertices]
v1 = eval_belly(1); v20 = eval_belly(20)
disp = [(v20[i] - v1[i]).length for i in sel]
log("DISPLACEMENT fixed belly frame20 vs frame1: max", round(max(disp), 4),
    "mean", round(sum(disp) / len(disp), 4), "n", len(disp))
log("surface vertex Y rest->poke:", round(v1[surf_i].y, 4), "->", round(v20[surf_i].y, 4))
bpy.ops.wm.save_as_mainfile(filepath=D + "/kiriko_poke_side_v2fixed.blend")
log("SAVED", D + "/kiriko_poke_side_v2fixed.blend")
with open(D + "/fix_poker.json", "w") as fh:
    json.dump({"surface_point": [round(x, 4) for x in S], "centroid_z": round(cz, 4),
               "poker_start": [round(x, 4) for x in start], "poker_poke": [round(x, 4) for x in poke],
               "camera_location": [round(x, 4) for x in cam.location],
               "camera_target": [round(x, 4) for x in target],
               "displacement_max_m": round(max(disp), 4),
               "displacement_mean_m": round(sum(disp) / len(disp), 4)}, fh, indent=1)
# Test render: frame 21 (poke hold), same settings as full run.
scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'
scene.cycles.samples = 32
try:
    scene.cycles.use_denoising = True; scene.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception as e:
    log("denoiser failed", repr(e))
scene.cycles.use_adaptive_sampling = True
scene.render.resolution_x = 640; scene.render.resolution_y = 480
scene.render.film_transparent = False
scene.render.image_settings.file_format = 'PNG'
scene.frame_set(21)
scene.render.filepath = D + "/test_frame21_fixed.png"
bpy.ops.render.render(write_still=True)
log("TEST_FRAME_DONE 21")
LOG.close()
