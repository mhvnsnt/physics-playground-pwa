"""KIMIKO V151 — measure the anus height error (v2 fix).

Loads v151-kiriko-v3an.blend, measures where the anus sits NOW vs where
anatomy says it should be — in the body's OWN anatomical frame (so the
pose rotation cannot fool the numbers) and as pixels in the f63 render
camera (what Jay actually sees).

Anatomical frame (origin = pelvis bone head, built per frame from bones):
  U = trunk axis (pelvis -> neck), F = body forward (toward pubic
      symphysis), R = body right. All distances reported in mm.
Research targets (ANATOMY-RESEARCH.md v2):
  - anal orifice ~40 mm below+in front of the coccyx tip
    (ischio-rectal fossa notes: "4 cm below & in front of tip of coccyx")
  - anus ~10 mm POSTERIOR to the interischial line (the line joining the
    ischial tuberosities passes ~1 cm ANTERIOR to the anus)
  - perineal body ~12.5 mm ANTERIOR to the anus (Wikipedia) / ~1 inch
    (Buchanan); perineal body sits at the midpoint of the intertuberosity
    line (Netter Plate 359 / 377 order: vagina -> perineal body -> anus
    -> anococcygeal body -> coccyx tip)
  - anus at the LOWER end of the intergluteal cleft, just above the
    perineum, roughly at ischial-tuberosity level
Writes measure_height_v2.json next to this script. Does NOT save the blend.
Run: blender -t 2 --background <v3an.blend> --python measure_height_v2.py
"""
import bpy, json, math, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

BLEND = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v3an.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "measure_height_v2.json")
rep = {"blend": BLEND}
MM = 1000.0

rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]
scene = bpy.context.scene
me = body.data
mw = body.matrix_world

# --- bone name probe (Daz import naming varies) ---------------------------
pb_names = [b.name for b in rig.pose.bones]
rep["bone_name_probe"] = {k: [n for n in pb_names if k in n.lower()]
                          for k in ("pelvis", "hip", "thigh", "spine", "neck", "head", "coccyx", "sacrum")}

def bone_head(name):
    return rig.matrix_world @ rig.pose.bones[name].head

def frame_anatomical():
    """U/F/R axes + pelvis head, from the CURRENT pose."""
    P = bone_head("pelvis")
    neck = bone_head("neck") if "neck" in rig.pose.bones else bone_head("head")
    U = (neck - P).normalized()
    # right: thigh L - thigh R (fallbacks if names differ)
    tl = next((n for n in ("thigh.L", "lThigh", "Thigh_L") if n in rig.pose.bones), None)
    tr = next((n for n in ("thigh.R", "rThigh", "Thigh_R") if n in rig.pose.bones), None)
    if tl and tr:
        R = (bone_head(tl) - bone_head(tr)).normalized()
    else:
        R = Vector((1, 0, 0))
    F = U.cross(R).normalized()
    # forward must point toward the pubic symphysis empty
    pub = bpy.data.objects["ANUS_BONE_PubicSymph"].matrix_world.translation
    if (pub - P).dot(F) < 0:
        F = -F
        R = F.cross(U).normalized()
    return P, U, F, R

def to_anat(p, P, U, F, R):
    d = p - P
    return {"up_mm": round(d.dot(U) * MM, 1),
            "fwd_mm": round(d.dot(F) * MM, 1),
            "right_mm": round(d.dot(R) * MM, 1)}

def eval_mesh_world(obj):
    deps = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(deps)
    return ev.to_mesh(), ev

# --- PART A: rest pose is NOT used; measure at frame 1 and frame 63 POSE --
results = {}
for frame in (1, 63):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    P, U, F, R = frame_anatomical()
    fr = {"pelvis_head_world": [round(v, 4) for v in P],
          "U_world": [round(v, 4) for v in U],
          "F_world": [round(v, 4) for v in F]}
    # anus verge centre: ANUS_CanalTube station s=0 = verts 16..31 of the
    # evaluated tube mesh (stations have 16 radial verts each)
    tube = bpy.data.objects["ANUS_CanalTube"]
    tm, _ = eval_mesh_world(tube)
    rim = [tube.matrix_world @ tm.vertices[i].co for i in range(16, 32)]
    anus_c = sum(rim, Vector()) / len(rim)
    fr["anus_verge_centre_world"] = [round(v, 4) for v in anus_c]
    fr["anus_verge_anat_mm"] = to_anat(anus_c, P, U, F, R)
    # skin hole centre: remaining AP_Anus-1 faces on the evaluated body
    bm, bev = eval_mesh_world(body)
    anus_idx = bm.materials.find("AP_Anus-1")
    hole = [body.matrix_world @ p.center for p in bm.polygons
            if p.material_index == anus_idx]
    if hole:
        hc = sum(hole, Vector()) / len(hole)
        fr["skin_anus_patch_centre_world"] = [round(v, 4) for v in hc]
        fr["skin_anus_patch_anat_mm"] = to_anat(hc, P, U, F, R)
        fr["skin_anus_patch_faces"] = len(hole)
    # bone-frame empties
    for name in ("ANUS_BONE_SacrumTip", "ANUS_BONE_CoccyxTip",
                 "ANUS_BONE_Isch_L", "ANUS_BONE_Isch_R",
                 "ANUS_BONE_PubicSymph", "ANUS_BONE_PerinealBody"):
        e = bpy.data.objects.get(name)
        if e:
            p = e.matrix_world.translation
            fr[name + "_anat_mm"] = to_anat(p, P, U, F, R)
    # vulva posterior edge: lowest-U Gen-1 face centre near midline
    gen1_idx = bm.materials.find("Gen-1")
    g1 = [body.matrix_world @ p.center for p in bm.polygons
          if p.material_index == gen1_idx]
    if g1:
        mid = [v for v in g1 if abs((v - P).dot(R)) < 0.01]
        if mid:
            vulv = min(mid, key=lambda v: (v - P).dot(U))
            fr["vulva_posterior_edge_anat_mm"] = to_anat(vulv, P, U, F, R)
    # cleft top proxy: sacrum tip; cleft bottom proxy: perineal body.
    # anus fraction along the cleft (0 = sacrum tip, 1 = perineal body)
    a = fr["anus_verge_anat_mm"]["up_mm"]
    top = fr["ANUS_BONE_SacrumTip_anat_mm"]["up_mm"]
    bot = fr["ANUS_BONE_PerinealBody_anat_mm"]["up_mm"]
    fr["anus_fraction_along_cleft"] = round((top - a) / (top - bot), 3) if top != bot else None
    # distances in the sagittal (U-F) plane
    coc = bpy.data.objects["ANUS_BONE_CoccyxTip"].matrix_world.translation
    dc = anus_c - coc
    fr["anus_to_coccyx_tip_mm"] = round(dc.length * MM, 1)
    fr["anus_to_coccyx_up_mm"] = round(dc.dot(U) * MM, 1)
    fr["anus_to_coccyx_fwd_mm"] = round(dc.dot(F) * MM, 1)
    il = bpy.data.objects["ANUS_BONE_Isch_L"].matrix_world.translation
    ir = bpy.data.objects["ANUS_BONE_Isch_R"].matrix_world.translation
    isch_mid = (il + ir) / 2
    fr["anus_to_interischial_mid_fwd_mm"] = round((anus_c - isch_mid).dot(F) * MM, 1)
    fr["anus_to_interischial_mid_up_mm"] = round((anus_c - isch_mid).dot(U) * MM, 1)
    pb = bpy.data.objects["ANUS_BONE_PerinealBody"].matrix_world.translation
    fr["perineal_body_to_anus_mm"] = round((anus_c - pb).length * MM, 1)
    fr["perineal_body_to_anus_fwd_mm"] = round((anus_c - pb).dot(F) * MM, 1)
    fr["anus_up_vs_ischial_tuberosity_mm"] = round(
        a - (fr["ANUS_BONE_Isch_L_anat_mm"]["up_mm"] +
             fr["ANUS_BONE_Isch_R_anat_mm"]["up_mm"]) / 2, 1)
    results["frame_%d" % frame] = fr
    # free evaluated meshes
    body.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
rep["pose_measurements"] = results

# --- PART B: pixels in the f63 hips-focus render camera --------------------
scene.frame_set(63)
bpy.context.view_layer.update()
# replicate render_clip_back.py camera math (frame-1 bbox, hips focus)
scene.frame_set(1)
deps = bpy.context.evaluated_depsgraph_get()
mins = [1e9] * 3
maxs = [-1e9] * 3
for o in bpy.data.objects:
    if o.type == "MESH" and not o.hide_render:
        ev = o.evaluated_get(deps)
        for c in ev.bound_box:
            wv = o.matrix_world @ Vector(c)
            for i in range(3):
                mins[i] = min(mins[i], wv[i])
                maxs[i] = max(maxs[i], wv[i])
cx = (mins[0] + maxs[0]) / 2
cy = (mins[1] + maxs[1]) / 2
cz = 0.98
vfov = 2 * math.atan(18.0 / 50.0)
dist = (1.25 * 1.18) / (2 * math.tan(vfov / 2))
if "Top15CamBack" in bpy.data.objects:
    cam = bpy.data.objects["Top15CamBack"]
else:
    cam_data = bpy.data.cameras.new("Top15CamBack")
    cam_data.lens = 50
    cam = bpy.data.objects.new("Top15CamBack", cam_data)
    scene.collection.objects.link(cam)
scene.camera = cam
cam.location = (cx, cy + dist, cz)
direction = Vector((cx, cy, cz)) - cam.location
cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.frame_set(63)
bpy.context.view_layer.update()
rep["camera"] = {"location": [round(v, 4) for v in cam.location],
                 "bbox_min": [round(v, 3) for v in mins],
                 "bbox_max": [round(v, 3) for v in maxs],
                 "dist_m": round(dist, 3)}

def project(p):
    v = world_to_camera_view(scene, cam, p)
    return {"x_px": round(v.x * 540, 1), "y_px_from_top": round((1 - v.y) * 960, 1),
            "depth_m": round(v.z, 3)}

pix = {}
tube = bpy.data.objects["ANUS_CanalTube"]
tm, _ = eval_mesh_world(tube)
rim = [tube.matrix_world @ tm.vertices[i].co for i in range(16, 32)]
anus_c = sum(rim, Vector()) / len(rim)
pix["anus_verge_centre"] = project(anus_c)
for name in ("ANUS_BONE_SacrumTip", "ANUS_BONE_CoccyxTip",
             "ANUS_BONE_Isch_L", "ANUS_BONE_Isch_R",
             "ANUS_BONE_PubicSymph", "ANUS_BONE_PerinealBody"):
    e = bpy.data.objects.get(name)
    if e:
        pix[name] = project(e.matrix_world.translation)
bm, _ = eval_mesh_world(body)
gen1_idx = bm.materials.find("Gen-1")
g1 = [body.matrix_world @ p.center for p in bm.polygons if p.material_index == gen1_idx]
if g1:
    P, U, F, R = frame_anatomical()
    mid = [v for v in g1 if abs((v - P).dot(R)) < 0.01]
    if mid:
        vulv = min(mid, key=lambda v: (v - P).dot(U))
        pix["vulva_posterior_edge"] = project(vulv)
# cleft extent in the image: sacrum tip (top) -> perineal body (bottom)
top_y = pix["ANUS_BONE_SacrumTip"]["y_px_from_top"]
bot_y = pix["ANUS_BONE_PerinealBody"]["y_px_from_top"]
a_y = pix["anus_verge_centre"]["y_px_from_top"]
pix["anus_fraction_along_cleft_px"] = round((a_y - top_y) / (bot_y - top_y), 3) if bot_y != top_y else None
pix["cleft_length_px"] = round(bot_y - top_y, 1)
rep["f63_pixels"] = pix

with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print("MEASURE DONE ->", OUT)
print(json.dumps(rep, indent=1))
