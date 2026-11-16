"""KIMIKO V151 — measure the anus along the intergluteal cleft, v2b.

Fixes the v2 profile (face centres too sparse at the midline seam):
uses evaluated MESH VERTICES, |right|<12mm, and traces the midline
surface as the vertex closest to right=0 per 4mm U-bin.

Reports the midline (up,fwd) profile in REST and at f63 POSE, the
cleft top/bottom (crease begins where the midline surface dips forward
>3mm from the rearmost point above it; cleft bottom where it returns),
the anus fraction along the cleft, and corrected landmarks (ischial
tuberosities from rear buttock verts, vulva posterior edge).
Writes measure_cleft_v2b.json. Does NOT save the blend.
"""
import bpy, json, os
from mathutils import Vector

BLEND = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v3an.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "measure_cleft_v2b.json")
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
    R = (bone_head(tl) - bone_head(tr)).normalized() if tl and tr else Vector((1, 0, 0))
    F = U.cross(R).normalized()
    pub = bpy.data.objects["ANUS_BONE_PubicSymph"].matrix_world.translation
    if (pub - P).dot(F) < 0:
        F = -F
        R = F.cross(U).normalized()
    return P, U, F, R

def eval_mesh(obj):
    deps = bpy.context.evaluated_depsgraph_get()
    return obj.evaluated_get(deps).to_mesh()

def midline_profile(P, U, F, R, mesh):
    """Per 4mm U-bin: the Torso-6 vertex closest to right=0 (midline
    surface point). Returns sorted [(up_mm, fwd_mm, right_mm)]."""
    t6 = mesh.materials.find("Torso-6")
    # vertex -> material: use polygon membership
    vmat = {}
    for p in mesh.polygons:
        for vi in p.vertices:
            vmat.setdefault(vi, set()).add(p.material_index)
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
    return sorted((round(u, 1), round(f, 1), round(r, 1)) for u, f, r in bins.values())

def find_cleft(prof):
    """prof: sorted [(up,fwd,right)] descending up. Returns
    (top_up, bot_up) or (None, None)."""
    ups = [u for u, f, r in prof]
    fw = {u: f for u, f, r in prof}
    if not ups:
        return None, None
    top_up = max(ups)
    rear = fw[top_up]
    cleft_top = None
    for u in sorted(ups, reverse=True):
        if fw[u] < rear:
            rear = fw[u]
        if fw[u] > rear + 3 and cleft_top is None:
            cleft_top = u
            break
    if cleft_top is None:
        return None, None
    cleft_bot = None
    for u in sorted([x for x in ups if x < cleft_top], reverse=True):
        if fw[u] <= rear + 3:
            cleft_bot = u
            break
    return cleft_top, cleft_bot

def landmarks(P, U, F, R, mesh):
    out = {}
    t6 = mesh.materials.find("Torso-6")
    g1 = mesh.materials.find("Gen-1")
    vmat = {}
    for p in mesh.polygons:
        for vi in p.vertices:
            vmat.setdefault(vi, set()).add(p.material_index)
    # ischial tuberosities: lowest-U rear buttock verts per side
    for side, sgn in (("L", 1), ("R", -1)):
        cand = []
        for v in mesh.vertices:
            if t6 not in vmat.get(v.index, ()):
                continue
            w = body.matrix_world @ v.co
            d = w - P
            up, fwd, right = d.dot(U) * MM, d.dot(F) * MM, d.dot(R) * MM
            if 25 < abs(right) < 55 and (right > 0) == (sgn > 0) and fwd < -20:
                cand.append((up, fwd, right))
        if cand:
            low = min(cand, key=lambda c: c[0])
            out["ischial_tuberosity_" + side] = {"up_mm": round(low[0], 1),
                                                 "fwd_mm": round(low[1], 1),
                                                 "right_mm": round(low[2], 1)}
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
        out["vulva_posterior_edge"] = {"up_mm": round(low[0], 1),
                                       "fwd_mm": round(low[1], 1),
                                       "right_mm": round(low[2], 1)}
    return out

def anus_verge(P, U, F, R):
    tube = bpy.data.objects["ANUS_CanalTube"]
    tm = eval_mesh(tube)
    rim = [tube.matrix_world @ tm.vertices[i].co for i in range(16, 32)]
    c = sum(rim, Vector()) / len(rim)
    d = c - P
    return {"up_mm": round(d.dot(U) * MM, 1), "fwd_mm": round(d.dot(F) * MM, 1),
            "right_mm": round(d.dot(R) * MM, 1)}

for label, pose in (("rest", "REST"), ("f63", "POSE")):
    rig.data.pose_position = pose
    scene.frame_set(1 if label == "rest" else 63)
    bpy.context.view_layer.update()
    P, U, F, R = frame_anatomical()
    mesh = eval_mesh(body)
    prof = midline_profile(P, U, F, R, mesh)
    rep[label + "_midline_profile"] = prof
    rep[label + "_landmarks"] = landmarks(P, U, F, R, mesh)
    rep[label + "_anus_verge"] = anus_verge(P, U, F, R)
    top, bot = find_cleft(prof)
    if top is not None and bot is not None:
        a = rep[label + "_anus_verge"]["up_mm"]
        rep[label + "_cleft"] = {"top_up_mm": top, "bottom_up_mm": bot,
                                 "length_mm": round(top - bot, 1),
                                 "anus_fraction": round((top - a) / (top - bot), 3),
                                 "target_up_mm_for_0.82": round(top - 0.82 * (top - bot), 1),
                                 "required_shift_mm_along_minus_U": round((top - 0.82 * (top - bot)) - a, 1)}
    else:
        rep[label + "_cleft"] = {"top_up_mm": top, "bottom_up_mm": bot, "error": "cleft not found"}

rig.data.pose_position = 'POSE'
scene.frame_set(1)
with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print("CLEFT V2B DONE ->", OUT)
print(json.dumps({k: v for k, v in rep.items() if "profile" not in k}, indent=1))
