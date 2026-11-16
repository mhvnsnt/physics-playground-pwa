"""KIMIKO V151 — TRUE rest-pose measurement (v2 fix).

The earlier rest-pose attempts silently evaluated the frame-1 POSE
(pose_position did not take effect on the depsgraph). This script gets
a TRUE rest pose: mute the retarget action, clear all pose-bone
transforms, then measure.

Measures (anatomical frame U=trunk pelvis->neck, F=forward to pubis,
R=right; mm):
  - midline skin profile (Torso-6 verts, closest to right=0 per 4mm bin)
    from the lower back to the perineum
  - cleft top/bottom + anus fraction along the cleft
  - ischial tuberosities (lowest rear buttock verts per side)
  - coccyx tip (rearmost midline point just above the crease)
  - anus verge centre (tube rim), perineum lowest midline point
Writes measure_rest_v2.json. Does NOT save the blend (action is muted
only in memory).
"""
import bpy, json, os
from mathutils import Vector

BLEND = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v3an.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "measure_rest_v2.json")
rep = {"blend": BLEND}
MM = 1000.0

rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]
scene = bpy.context.scene

# --- TRUE rest pose: mute the retarget action + clear pose transforms ---
saved_action = None
if rig.animation_data and rig.animation_data.action:
    saved_action = rig.animation_data.action
    rig.animation_data.action = None
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='POSE')
bpy.ops.pose.select_all(action='SELECT')
bpy.ops.pose.transforms_clear()
bpy.ops.object.mode_set(mode='OBJECT')
scene.frame_set(1)
bpy.context.view_layer.update()

def bone_head(name):
    return rig.matrix_world @ rig.pose.bones[name].head

P = bone_head("pelvis")
neck = bone_head("neckLower") if "neckLower" in rig.pose.bones else bone_head("head")
U = (neck - P).normalized()
R = (bone_head("lThighBend") - bone_head("rThighBend")).normalized()
F = U.cross(R).normalized()
pub = bpy.data.objects["ANUS_BONE_PubicSymph"].matrix_world.translation
if (pub - P).dot(F) < 0:
    F = -F
    R = F.cross(U).normalized()
rep["anatomical_frame"] = {"pelvis_head_world": [round(v, 4) for v in P],
                           "U_world": [round(v, 4) for v in U],
                           "F_world": [round(v, 4) for v in F],
                           "R_world": [round(v, 4) for v in R]}

def anat(p):
    d = p - P
    return {"up_mm": round(d.dot(U) * MM, 1), "fwd_mm": round(d.dot(F) * MM, 1),
            "right_mm": round(d.dot(R) * MM, 1)}

def eval_mesh(obj):
    deps = bpy.context.evaluated_depsgraph_get()
    return obj.evaluated_get(deps).to_mesh()

mesh = eval_mesh(body)
t6 = mesh.materials.find("Torso-6")
g1 = mesh.materials.find("Gen-1")
vmat = {}
for p in mesh.polygons:
    for vi in p.vertices:
        vmat.setdefault(vi, set()).add(p.material_index)

# midline profile: closest-to-right=0 Torso-6 vert per 4mm U bin
bins = {}
for v in mesh.vertices:
    if t6 not in vmat.get(v.index, ()):
        continue
    w = body.matrix_world @ v.co
    d = w - P
    up, fwd, right = d.dot(U) * MM, d.dot(F) * MM, d.dot(R) * MM
    if abs(right) > 12:
        continue
    b = round(up / 4) * 4
    if b not in bins or abs(right) < abs(bins[b][2]):
        bins[b] = (up, fwd, right)
prof = sorted((round(u, 1), round(f, 1), round(r, 1)) for u, f, r in bins.values())
rep["midline_profile_up_fwd_right_mm"] = prof

# cleft: rearmost (min fwd) in the upper back region, then the crease
# begins where fwd rises >3mm above the running rearmost; the cleft
# ends where fwd returns to within 3mm of the rearmost (perineum).
ups = [u for u, f, r in prof]
fw = {u: f for u, f, r in prof}
rear = min(fw.values()) if fw else None
cleft_top = cleft_bot = None
if rear is not None:
    for u in sorted(ups, reverse=True):
        if fw[u] > rear + 3:
            cleft_top = u
            break
    if cleft_top is not None:
        for u in sorted([x for x in ups if x < cleft_top], reverse=True):
            if fw[u] <= rear + 3:
                cleft_bot = u
                break
rep["cleft"] = {"top_up_mm": cleft_top, "bottom_up_mm": cleft_bot,
                "rearmost_fwd_mm": rear}
# anus verge centre (tube rim, rest pose)
tube = bpy.data.objects["ANUS_CanalTube"]
tm = eval_mesh(tube)
rim = [tube.matrix_world @ tm.vertices[i].co for i in range(16, 32)]
anus_c = sum(rim, Vector()) / len(rim)
rep["anus_verge_anat_mm"] = anat(anus_c)
rep["anus_verge_world"] = [round(v, 4) for v in anus_c]
if cleft_top is not None and cleft_bot is not None:
    a = rep["anus_verge_anat_mm"]["up_mm"]
    rep["cleft"]["length_mm"] = round(cleft_top - cleft_bot, 1)
    rep["cleft"]["anus_fraction"] = round((cleft_top - a) / (cleft_top - cleft_bot), 3)
    tgt = cleft_top - 0.82 * (cleft_top - cleft_bot)
    rep["cleft"]["target_up_mm_for_0.82"] = round(tgt, 1)
    rep["cleft"]["required_shift_mm_along_minus_U"] = round(tgt - a, 1)
# ischial tuberosities: lowest-U rear buttock verts per side
for side, sgn in (("L", 1), ("R", -1)):
    cand = []
    for v in mesh.vertices:
        if t6 not in vmat.get(v.index, ()):
            continue
        w = body.matrix_world @ v.co
        d = w - P
        up, fwd, right = d.dot(U) * MM, d.dot(F) * MM, d.dot(R) * MM
        if 25 < abs(right) < 55 and (right > 0) == (sgn > 0) and fwd < -30:
            cand.append((up, fwd, right))
    if cand:
        low = min(cand, key=lambda c: c[0])
        rep["ischial_tuberosity_" + side + "_mm"] = {"up_mm": round(low[0], 1),
                                                     "fwd_mm": round(low[1], 1),
                                                     "right_mm": round(low[2], 1)}
# coccyx tip: rearmost midline point in the up range just above the cleft
if cleft_top is not None:
    cand = [(u, f) for u, f, r in prof if cleft_top < u < cleft_top + 60]
    if cand:
        cu, cf = min(cand, key=lambda c: c[1])
        rep["coccyx_tip_approx_mm"] = {"up_mm": cu, "fwd_mm": cf}
# perineum: lowest midline point (min up in the profile below the anus)
below = [u for u, f, r in prof if u < rep["anus_verge_anat_mm"]["up_mm"]]
if below:
    rep["perineum_lowest_midline_up_mm"] = min(below)
# vulva posterior edge: lowest-U Gen-1 vert near midline
cand = []
for v in mesh.vertices:
    if g1 not in vmat.get(v.index, ()):
        continue
    w = body.matrix_world @ v.co
    d = w - P
    up, fwd, right = d.dot(U) * MM, d.dot(F) * MM, d.dot(R) * MM
    if abs(right) < 10:
        cand.append((up, fwd, right))
if cand:
    low = min(cand, key=lambda c: c[0])
    rep["vulva_posterior_edge_mm"] = {"up_mm": round(low[0], 1),
                                      "fwd_mm": round(low[1], 1),
                                      "right_mm": round(low[2], 1)}

with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print("REST MEASURE DONE ->", OUT)
print(json.dumps(rep, indent=1))
