"""KIMIKO V151 — measure the anus along the intergluteal cleft (v2 fix).

Ground truth for Jay's "too high": the anus's position along the cleft
traced ON THE SKIN MESH itself — not the (misplaced) bone-frame empties.

Method: anatomical frame (U=trunk axis pelvis->neck, F=forward toward
pubis, R=right) rebuilt per frame. Midline skin profile: Torso-6 verts
with |right|<6mm, binned by U; the surface fwd in each bin traces the
back from the lower back down through the cleft to the perineum. The
cleft = the stretch where the midline surface dips forward (+F) between
the cheek mounds. Reports:
  - cleft top U (crease begins), cleft bottom U (perineum), anus U
  - anus fraction along the cleft (0=top, 1=bottom) — target ~0.80-0.85
    (lower end, just above the perineum)
  - corrected landmarks in rest pose: coccyx tip (top of crease),
    ischial tuberosities (lowest buttock points per side), perineal body
    (midpoint anus<->vulva on the perineum skin)
  - the same profile at f63 POSE (what the render shows)
Writes measure_cleft_v2.json. Does NOT save the blend.
"""
import bpy, json, os
from mathutils import Vector

BLEND = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v3an.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "measure_cleft_v2.json")
rep = {"blend": BLEND}
MM = 1000.0

rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]
scene = bpy.context.scene

def bone_head(name):
    return rig.matrix_world @ rig.pose.bones[name].head

def frame_anatomical():
    P = bone_head("pelvis")
    neck = bone_head("neckLower") if "neckLower" in rig.pose.bones else bone_head("head")
    U = (neck - P).normalized()
    tl = next((n for n in ("lThighBend", "thigh.L") if n in rig.pose.bones), None)
    tr = next((n for n in ("rThighBend", "thigh.R") if n in rig.pose.bones), None)
    if tl and tr:
        R = (bone_head(tl) - bone_head(tr)).normalized()
    else:
        R = Vector((1, 0, 0))
    F = U.cross(R).normalized()
    pub = bpy.data.objects["ANUS_BONE_PubicSymph"].matrix_world.translation
    if (pub - P).dot(F) < 0:
        F = -F
        R = F.cross(U).normalized()
    return P, U, F, R

def eval_body_world():
    deps = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(deps)
    return ev.to_mesh()

def profile(P, U, F, R, mesh):
    """Midline skin profile: bins of U (5mm), most-rearward (min fwd)
    Torso-6 vert per bin. Returns list of (up_mm, fwd_mm)."""
    t6 = mesh.materials.find("Torso-6")
    pts = []
    for p in mesh.polygons:
        if p.material_index != t6:
            continue
        w = body.matrix_world @ p.center
        d = w - P
        up, fwd, right = d.dot(U) * MM, d.dot(F) * MM, d.dot(R) * MM
        if abs(right) < 6:
            pts.append((up, fwd))
    bins = {}
    for up, fwd in pts:
        b = round(up / 5) * 5
        bins.setdefault(b, []).append(fwd)
    return sorted((b, round(min(v), 1)) for b, v in bins.items())

def landmarks(P, U, F, R, mesh):
    """Corrected landmarks from the mesh (rest pose)."""
    t6 = mesh.materials.find("Torso-6")
    g1 = mesh.materials.find("Gen-1")
    out = {}
    # ischial tuberosities: lowest-U Torso-6 point per side, |right| 30-90mm
    for side, sgn in (("L", 1), ("R", -1)):
        cand = []
        for p in mesh.polygons:
            if p.material_index != t6:
                continue
            w = body.matrix_world @ p.center
            d = w - P
            up, fwd, right = d.dot(U) * MM, d.dot(F) * MM, d.dot(R) * MM
            if 30 < abs(right) < 90 and (right > 0) == (sgn > 0):
                cand.append((up, fwd, right))
        if cand:
            low = min(cand, key=lambda c: c[0])
            out["ischial_tuberosity_" + side + "_mm"] = {
                "up_mm": round(low[0], 1), "fwd_mm": round(low[1], 1), "right_mm": round(low[2], 1)}
    # vulva posterior edge: lowest-U Gen-1 point near midline
    cand = []
    for p in mesh.polygons:
        if p.material_index != g1:
            continue
        w = body.matrix_world @ p.center
        d = w - P
        up, fwd, right = d.dot(U) * MM, d.dot(F) * MM, d.dot(R) * MM
        if abs(right) < 10:
            cand.append((up, fwd, right))
    if cand:
        low = min(cand, key=lambda c: c[0])
        out["vulva_posterior_edge_mm"] = {"up_mm": round(low[0], 1), "fwd_mm": round(low[1], 1), "right_mm": round(low[2], 1)}
    return out

# --- REST pose -----------------------------------------------------------
rig.data.pose_position = 'REST'
scene.frame_set(1)
bpy.context.view_layer.update()
P, U, F, R = frame_anatomical()
mesh = eval_body_world()
prof = profile(P, U, F, R, mesh)
rep["rest_midline_profile_up_fwd_mm"] = [[u, f] for u, f in prof]
rep["rest_landmarks_mm"] = landmarks(P, U, F, R, mesh)
# anus verge centre in rest pose (tube station s=0, verts 16..31)
tube = bpy.data.objects["ANUS_CanalTube"]
deps = bpy.context.evaluated_depsgraph_get()
tm = tube.evaluated_get(deps).to_mesh()
rim = [tube.matrix_world @ tm.vertices[i].co for i in range(16, 32)]
anus_c = sum(rim, Vector()) / len(rim)
d = anus_c - P
rep["rest_anus_verge_anat_mm"] = {"up_mm": round(d.dot(U) * MM, 1),
                                  "fwd_mm": round(d.dot(F) * MM, 1),
                                  "right_mm": round(d.dot(R) * MM, 1)}
# cleft top/bottom from the profile: cleft = where fwd dips (crease).
# Find the rearmost (min fwd) point above the dip = crease top region,
# and the perineum = where fwd comes back after the dip.
# Robust: cleft top = the up of the min-fwd point in the upper half;
# cleft bottom = the up where fwd returns to within 5mm of the cheek
# level (the fwd at the cleft top) going down.
ups = [u for u, f in prof]
fwds = {u: f for u, f in prof}
top_up = max(ups)
# cheek level: fwd at the top of the profile (lower back, above cleft)
cheek_fwd = fwds[top_up]
# walk down from the top; the crease begins where fwd rises 3mm above
# the rearmost value seen so far (surface dipping forward into the cleft)
rear = cheek_fwd
cleft_top = None
for u in sorted(ups, reverse=True):
    if fwds[u] < rear:
        rear = fwds[u]
    if fwds[u] > rear + 3 and cleft_top is None:
        cleft_top = u
        break
# cleft bottom: walking further down, where fwd returns to rear+3 (the
# surface coming back out at the perineum)
cleft_bot = None
if cleft_top is not None:
    for u in sorted([x for x in ups if x < cleft_top], reverse=True):
        if fwds[u] <= rear + 3:
            cleft_bot = u
            break
if cleft_top is not None and cleft_bot is not None:
    a = rep["rest_anus_verge_anat_mm"]["up_mm"]
    rep["rest_cleft"] = {"top_up_mm": cleft_top, "bottom_up_mm": cleft_bot,
                         "length_mm": cleft_top - cleft_bot,
                         "anus_fraction": round((cleft_top - a) / (cleft_top - cleft_bot), 3)}
    # target: anus at fraction 0.82 -> required up; shift = target_up - a
    # (negative = move down along -U)
    tgt = cleft_top - 0.82 * (cleft_top - cleft_bot)
    rep["rest_cleft"]["target_up_mm_for_fraction_0.82"] = round(tgt, 1)
    rep["rest_cleft"]["required_shift_mm_along_minus_U"] = round(tgt - a, 1)

# --- f63 POSE ------------------------------------------------------------
rig.data.pose_position = 'POSE'
scene.frame_set(63)
bpy.context.view_layer.update()
P, U, F, R = frame_anatomical()
mesh = eval_body_world()
prof63 = profile(P, U, F, R, mesh)
rep["f63_midline_profile_up_fwd_mm"] = [[u, f] for u, f in prof63]
tm = tube.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
rim = [tube.matrix_world @ tm.vertices[i].co for i in range(16, 32)]
anus_c = sum(rim, Vector()) / len(rim)
d = anus_c - P
rep["f63_anus_verge_anat_mm"] = {"up_mm": round(d.dot(U) * MM, 1),
                                 "fwd_mm": round(d.dot(F) * MM, 1),
                                 "right_mm": round(d.dot(R) * MM, 1)}
ups = [u for u, f in prof63]
fwds = {u: f for u, f in prof63}
top_up = max(ups)
cheek_fwd = fwds[top_up]
rear = cheek_fwd
cleft_top = None
for u in sorted(ups, reverse=True):
    if fwds[u] < rear:
        rear = fwds[u]
    if fwds[u] > rear + 3 and cleft_top is None:
        cleft_top = u
        break
cleft_bot = None
if cleft_top is not None:
    for u in sorted([x for x in ups if x < cleft_top], reverse=True):
        if fwds[u] <= rear + 3:
            cleft_bot = u
            break
if cleft_top is not None and cleft_bot is not None:
    a = rep["f63_anus_verge_anat_mm"]["up_mm"]
    rep["f63_cleft"] = {"top_up_mm": cleft_top, "bottom_up_mm": cleft_bot,
                        "length_mm": cleft_top - cleft_bot,
                        "anus_fraction": round((cleft_top - a) / (cleft_top - cleft_bot), 3)}
    tgt = cleft_top - 0.82 * (cleft_top - cleft_bot)
    rep["f63_cleft"]["target_up_mm_for_fraction_0.82"] = round(tgt, 1)
    rep["f63_cleft"]["required_shift_mm_along_minus_U"] = round(tgt - a, 1)

scene.frame_set(1)
with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print("CLEFT MEASURE DONE ->", OUT)
print(json.dumps({k: v for k, v in rep.items() if k != "rest_midline_profile_up_fwd_mm" and k != "f63_midline_profile_up_fwd_mm"}, indent=1))
