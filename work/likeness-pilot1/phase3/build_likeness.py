"""Phase 3 — Daldri likeness build (ICT-FaceKit fit -> "Photo Face" shape key).

Opens the WORKING copy (daldri_work.blend), saves it as daldri_likeness.blend
(the original is never touched), then:
  1. Aligns the ICT-FaceKit mean head to Daldri's head (Umeyama similarity on
     nose / eye L / eye R / chin anchors, computed from HER OWN mesh; both X
     signs tested, the better residual wins — pre-validated: fx=-1, s~1.50).
  2. Transfers the fitted ICT identity delta (fitted - mean) onto Daldri's
     body mesh as a new shape key "Photo Face", sampled by nearest ICT vertex
     (KD-tree), with a smoothstep falloff from the chin to the neck so the
     neck/body get zero delta. The delta field is smooth (adjacent-vert diff
     mean 0.033 cm), so nearest-vertex sampling is sound.
  3. Measures + reports the bone deltas (jaw / brows / eyes) — the bones are
     NOT moved (the shape key composes with the armature; moving rest poses
     is risky and the animation gate does not require it).
  4. Adds the 3 piercings (lip stud her-left of centre, left-nostril stud,
     left-brow stud) as small toggleable prop meshes, parented to the head
     bone, driven by a "Piercings" custom prop on the rig.
  5. Builds the purple locs (beveled-curve ropes, ~48, centre part, longest
     to the collarbone) + a dark scalp cap, and hides Daldri's straight hair
     (kept in the file, banked — not deleted).

Run (needs the Blender lock; one invocation, fresh process):
  blender -b --python build_likeness.py
Writes: daldri_likeness.blend + likeness_build_log.json in phase3/.
"""
import bpy, os, sys, json, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree

WORK = "/home/hatch/workspace/daldri-work/daldri_work.blend"
OUT_BLEND = "/home/hatch/workspace/likeness-pilot1/phase3/daldri_likeness.blend"
PHASE3 = "/home/hatch/workspace/likeness-pilot1/phase3"
ICT_MEAN_OBJ = os.path.join(PHASE3, "ict_mean.obj")
ICT_FIT_OBJ = "/home/hatch/workspace/likeness-pilot1/ict-fit/fit_ict_real_lam1.0/fitted_head.obj"
ICT_LM_MAP = "/home/hatch/workspace/likeness-pilot1/ict-fit/ict_landmark_map.json"
LOG = {}

def log(*a):
    print(*a)

def smoothstep(x, a, b):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

# ---------- 0. open working copy, save-as likeness copy ----------
bpy.ops.wm.open_mainfile(filepath=WORK)
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
log("Opened working copy, saved as", OUT_BLEND)

body = bpy.data.objects["Daldri Body"]
rig = bpy.data.objects["Daldri Rig"]
mesh = body.data
n_verts = len(mesh.vertices)
# MEASURED (probe 2026-11-10): the body object is rotated 90 deg on X and
# offset (loc 0, 0.0277, 1.4349), so mesh-local coords are NOT world coords
# (local z spans -0.53..0.53; world z spans -0.03..2.90). ALL thresholds in
# this script (chin 2.481, nose 2.635, z>2.44) and the GLB anchors are WORLD
# coords, so `base` must be world; the shape key still needs local coords.
mw = body.matrix_world
base_local = np.array([tuple(v.co) for v in mesh.vertices], dtype=np.float64)  # shape-key space
base = np.array([tuple(mw @ v.co) for v in mesh.vertices], dtype=np.float64)  # world coords
LOG["body_verts"] = n_verts
LOG["body_shape_keys_before"] = [kb.name for kb in mesh.shape_keys.key_blocks] if mesh.shape_keys else []

# ---------- 1. Daldri's head anchors, from HER OWN mesh ----------
# face band: verts with z in [2.55, 2.75], near the midline |x|<0.02
mid = (np.abs(base[:, 0]) < 0.02) & (base[:, 2] > 2.55) & (base[:, 2] < 2.75)
nose_i = np.where(mid)[0][np.argmin(base[mid][:, 1])]  # most forward (-Y)
nose = base[nose_i]
# chin: the front-most midline vert of the jaw's underside plateau.
# MEASURED (profile 2026-11-10): the midline front profile is a plateau at
# y~+0.010 from z 2.45-2.51 (throat below, lips above at z>=2.53, y<=-0.09);
# the front-most vert in z [2.47, 2.49] is (0, 0.0120, 2.4807) — the GLB
# chin exactly. (The old argmin-z rule picked the neck bottom, z=2.4009.)
chin_band = (np.abs(base[:, 0]) < 0.02) & (base[:, 2] > 2.47) & (base[:, 2] < 2.49)
chin_i = np.where(chin_band)[0][np.argmin(base[chin_band][:, 1])]
chin = base[chin_i]
# eye centres: the eye meshes' BOUNDING-BOX centres (world).
# MEASURED (2026-11-10): the vertex centroid is tessellation-dependent —
# the blend Eye L.001 (903 verts) centroid sits 1.49 cm behind the GLB
# eyeball part (559 verts) though the bboxes are identical; the bbox centre
# reproduces the GLB value to <1 mm on both eyes.
eyeL_obj = bpy.data.objects.get("Eye L.001") or bpy.data.objects.get("Eye L")
eyeR_obj = bpy.data.objects.get("Eye R.001") or bpy.data.objects.get("Eye R")
def obj_centre(o):
    vs = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
    return (vs.min(0) + vs.max(0)) / 2.0
eyeL = obj_centre(eyeL_obj)
eyeR = obj_centre(eyeR_obj)
dal = {"nose": nose, "eyeL": eyeL, "eyeR": eyeR, "chin": chin}
log("Daldri anchors (Blender m): nose", np.round(nose, 4), " eyeL", np.round(eyeL, 4),
    " eyeR", np.round(eyeR, 4), " chin", np.round(chin, 4))
# sanity vs the GLB-derived values (must agree within 5 mm)
glb = {"nose": np.array([0.0, -0.1281, 2.6354]), "eyeL": np.array([0.0598, -0.0478, 2.6778]),
       "eyeR": np.array([-0.0611, -0.0478, 2.6778]), "chin": np.array([0.0, 0.012, 2.4807])}
for k in dal:
    d = float(np.linalg.norm(dal[k] - glb[k]))
    log("  anchor check", k, "GLB-vs-blend diff %.4f m" % d)
    assert d < 0.005, "anchor %s disagrees with GLB by %.4f m" % (k, d)
LOG["daldri_anchors"] = {k: [round(float(x), 4) for x in v] for k, v in dal.items()}

# ---------- 2. import ICT mean + fitted, bake to Blender frame ----------
def import_obj(path, name):
    # Blender 5.2 removed the legacy import_scene.obj operator; the new
    # wm.obj_import keeps the raw vertex coords (verified 2026-11-10:
    # landmark-1 vert identical before/after import) and puts the axis
    # conversion on the OBJECT rotation (1.571 on X) — clear it so the
    # baked aligned coords stored below are true world coords in the file.
    bpy.ops.wm.obj_import(filepath=path)
    o = bpy.context.selected_objects[0]
    o.rotation_euler = (0.0, 0.0, 0.0)
    o.name = name
    return o
ict_mean_o = import_obj(ICT_MEAN_OBJ, "ICT_Mean")
ict_fit_o = import_obj(ICT_FIT_OBJ, "ICT_Fitted")
# ICT (x,y,z) cm -> Blender: (fx*x, -z, y) * 0.01 ; fx tested below.
def ict_blender(verts_cm, fx):
    # ICT (x,y,z) cm -> Blender (fx*x, -z, y) * 0.01 ; fx = -1 wins (pre-validated)
    return np.stack([fx * verts_cm[:, 0], -verts_cm[:, 2], verts_cm[:, 1]], axis=1) * 0.01

ict_mean_cm = np.array([tuple(v.co) for v in ict_mean_o.data.vertices], dtype=np.float64)
ict_fit_cm = np.array([tuple(v.co) for v in ict_fit_o.data.vertices], dtype=np.float64)
with open(ICT_LM_MAP) as f:
    lm_map = json.load(f)["map"]
LE = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
RE = [263, 249, 390, 373, 374, 380, 381, 382, 362, 398, 384, 385, 386, 387, 388, 466]
ict_anchors_cm = {
    "nose": np.array([0.0, 0.091, 13.088]),
    "eyeL": ict_mean_cm[[lm_map[str(i)]["vertex"] for i in LE]].mean(0),
    "eyeR": ict_mean_cm[[lm_map[str(i)]["vertex"] for i in RE]].mean(0),
    "chin": np.array([0.0, -10.701, 4.952]),
}

def umeyama(P, Q):
    n = len(P); muP = P.mean(0); muQ = Q.mean(0)
    X = P - muP; Y = Q - muQ
    C = (Y.T @ X) / n
    U, S, Vt = np.linalg.svd(C)
    d = np.sign(np.linalg.det(U @ Vt))
    D = np.diag([1, 1, d])
    R = U @ D @ Vt
    s = float((S * np.array([1, 1, d])).sum() / ((X ** 2).sum() / n))
    t = muQ - s * R @ muP
    return s, R, t

keys = ["nose", "eyeL", "eyeR", "chin"]
best = None
for fx in (1, -1):
    P = ict_blender(np.array([ict_anchors_cm[k] for k in keys]), fx)
    Q = np.array([dal[k] for k in keys])
    s, R, t = umeyama(P, Q)
    pred = s * (P @ R.T) + t
    res = np.linalg.norm(pred - Q, axis=1)
    rms = float(np.sqrt((res ** 2).mean()))
    log("  fx=%+d scale %.3f residuals %s RMS %.4f m" % (fx, s, np.round(res, 4), rms))
    if best is None or rms < best[0]:
        best = (rms, fx, s, R, t, res)
rms, fx, s, R, t, res = best
assert rms < 0.02, "alignment RMS %.4f m too large" % rms
log("ALIGNMENT: fx=%d scale %.3f RMS %.4f m  R~I, t=%s" % (fx, s, rms, np.round(t, 3)))
LOG["alignment"] = {"fx": fx, "scale": round(float(s), 4), "rms_m": round(rms, 4),
                    "residuals_m": {k: round(float(r), 4) for k, r in zip(keys, res)},
                    "t": [round(float(x), 4) for x in t]}

# bake the alignment onto the ICT objects (so the file carries it)
def bake(o, verts_cm):
    P = ict_blender(verts_cm, fx)
    aligned = s * (P @ R.T) + t
    for v, co in zip(o.data.vertices, aligned):
        v.co = Vector(tuple(co))
    return aligned
ict_mean_al = bake(ict_mean_o, ict_mean_cm)
ict_fit_al = bake(ict_fit_o, ict_fit_cm)
# hide the reference heads (kept in the file, auditable, never rendered)
for o in (ict_mean_o, ict_fit_o):
    o.hide_render = True
    o.hide_viewport = True
delta_ict = ict_fit_al - ict_mean_al  # Blender-frame delta, metres, already scaled
LOG["delta_stats_cm"] = {"mean": round(float(np.linalg.norm(delta_ict, axis=1).mean() * 100), 3),
                         "max": round(float(np.linalg.norm(delta_ict, axis=1).max() * 100), 3)}

# ---------- 3. sample the delta onto Daldri's head, make the shape key ----------
kd = KDTree(len(ict_mean_al))
for i, co in enumerate(ict_mean_al):
    kd.insert(Vector(tuple(co)), i)
kd.balance()
# head region: z > 2.44 (neck is ~2.44); falloff 0 at 2.44 -> 1 at 2.47 (chin is 2.481)
CHIN_Z = float(chin[2])
w = np.array([smoothstep(z, 2.44, 2.47) for z in base[:, 2]])
head_idx = np.where(base[:, 2] > 2.44)[0]
log("head-region verts (z>2.44):", len(head_idx), " chin z=%.4f" % CHIN_Z)
deltas = np.zeros_like(base)
max_face = 0.0
for i in head_idx:
    co, idx, dist = kd.find(Vector(tuple(base[i])))
    d = delta_ict[idx] * w[i]
    deltas[i] = d
    if w[i] > 0.99:
        max_face = max(max_face, float(np.linalg.norm(d)))
# per-region displacement (face only, w==1)
def region_disp(mask):
    sel = mask & (w > 0.99)
    if sel.sum() == 0:
        return None
    return {"n": int(sel.sum()),
            "mean_cm": round(float(np.linalg.norm(deltas[sel], axis=1).mean() * 100), 3),
            "max_cm": round(float(np.linalg.norm(deltas[sel], axis=1).max() * 100), 3)}
regions = {
    "chin_jaw": (base[:, 2] < 2.56) & (base[:, 2] > 2.47),
    "lips": (base[:, 2] > 2.53) & (base[:, 2] < 2.60) & (np.abs(base[:, 0]) < 0.05) & (base[:, 1] < -0.02),
    "nose": (base[:, 2] > 2.60) & (base[:, 2] < 2.68) & (np.abs(base[:, 0]) < 0.04) & (base[:, 1] < -0.05),
    "brows": (base[:, 2] > 2.68) & (base[:, 2] < 2.74) & (np.abs(base[:, 0]) > 0.02),
    "forehead": (base[:, 2] > 2.74) & (base[:, 1] < -0.02),
    "cheeks": (base[:, 2] > 2.56) & (base[:, 2] < 2.70) & (np.abs(base[:, 0]) > 0.04),
}
LOG["shapekey_regions_cm"] = {k: region_disp(m) for k, m in regions.items()}
LOG["shapekey_max_face_cm"] = round(max_face * 100, 3)
log("SHAPEKEY regions (cm):", json.dumps(LOG["shapekey_regions_cm"], indent=1))
log("SHAPEKEY max face disp: %.3f cm" % (max_face * 100))

# create the key (from_mix=False -> starts at Basis, we set the coords)
# NOTE: shape-key coords live in mesh-LOCAL space, but `deltas` are world
# vectors — transform them back through the inverse linear part of matrix_world.
if mesh.shape_keys is None:
    mesh.shape_keys = None
key = body.shape_key_add(name="Photo Face", from_mix=False)
Minv = np.array(mw.inverted().to_3x3())  # world -> local linear map
for i, d in enumerate(deltas):
    if np.any(d):
        key.data[i].co = Vector(tuple(base_local[i] + Minv @ d))
key.value = 1.0
try:
    key.keyframe_insert(data_path="value", frame=1)
except Exception as e:
    log("shapekey keyframe failed:", e)
log("SHAPEKEY 'Photo Face' created, value=1.0, %d verts moved" % int((np.linalg.norm(deltas, axis=1) > 1e-6).sum()))

# transfer check: Daldri's deformed anchors vs the ICT fitted anchors (aligned)
def deformed_anchor(name, idx):
    return base[idx] + deltas[idx]
ict_fit_anchor = {"nose": ict_fit_al[lm_map["1"]["vertex"]],
                  "chin": ict_fit_al[lm_map["152"]["vertex"]]}
LOG["transfer_check"] = {}
for name, idx in (("nose", nose_i), ("chin", chin_i)):
    got = deformed_anchor(name, idx)
    want = ict_fit_anchor[name]
    err = float(np.linalg.norm(got - want))
    LOG["transfer_check"][name] = {"err_m": round(err, 4),
                                   "deformed": [round(float(x), 4) for x in got],
                                   "ict_fitted": [round(float(x), 4) for x in want]}
    log("TRANSFER %s: deformed %s vs ICT-fitted %s  err %.4f m" % (name, np.round(got, 3), np.round(want, 3), err))

# ---------- 4. bone deltas (measured, NOT applied — shape key composes with the rig) ----------
def bone_delta(bone_name):
    pb = rig.pose.bones.get(bone_name)
    if pb is None:
        return None
    head = np.array(tuple(rig.matrix_world @ pb.head))
    co, idx, dist = kd.find(Vector(tuple(head)))
    d = delta_ict[idx]
    return {"bone": bone_name, "head": [round(float(x), 4) for x in head],
            "delta_cm": [round(float(x) * 100, 3) for x in d],
            "delta_mag_cm": round(float(np.linalg.norm(d) * 100), 3),
            "nearest_ict_dist_m": round(float(dist), 4)}
# find the face bones by name
face_bone_names = [pb.name for pb in rig.pose.bones
                   if any(w in pb.name.lower() for w in ("jaw", "brow", "eye", "lip", "chin", "cheek", "nose"))]
LOG["face_bones_found"] = face_bone_names[:40]
LOG["bone_deltas"] = {}
for bn in ("jaw", "jaw_master", "Jaw", "Jaw_Master"):
    r = bone_delta(bn)
    if r:
        LOG["bone_deltas"][bn] = r
for bn in face_bone_names:
    if any(w in bn.lower() for w in ("brow", "eye")) and bn not in LOG["bone_deltas"]:
        r = bone_delta(bn)
        if r and r["delta_mag_cm"] > 0.3:
            LOG["bone_deltas"][bn] = r
log("BONE DELTAS (measured, not applied):", json.dumps(LOG["bone_deltas"], indent=1))

# ---------- 5. piercings (lip her-left, left nostril, left brow) ----------
# head bone: the bone whose head is nearest the neck/head junction
head_bone = None
for pb in rig.pose.bones:
    if pb.name.lower() in ("head", "head.001"):
        head_bone = pb.name
        break
if head_bone is None:
    # fall back: the bone with "head" in the name nearest z~2.6
    cands = [(pb.name, float(np.linalg.norm(np.array(tuple(rig.matrix_world @ pb.head)) - np.array([0, 0, 2.6]))))
             for pb in rig.pose.bones if "head" in pb.name.lower()]
    head_bone = min(cands, key=lambda c: c[1])[0] if cands else None
log("head bone:", head_bone)
LOG["head_bone"] = head_bone

def surface_point(target, radius=0.03):
    """Nearest body vertex to a target point (in world == object coords here)."""
    kd2 = KDTree(len(base))
    for i, co in enumerate(base):
        kd2.insert(Vector(tuple(co)), i)
    kd2.balance()
    co, idx, dist = kd2.find(Vector(tuple(target)))
    return np.array(tuple(co)), idx, float(dist)

def make_stud(name, target, axis_hint):
    pos, idx, dist = surface_point(target)
    # offset slightly outward along the surface normal (approx: from head centre)
    n = pos - np.array([0.0, 0.0, 2.70])
    n = n / (np.linalg.norm(n) + 1e-9)
    pos = pos + n * 0.002
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0028, location=tuple(pos))
    ball = bpy.context.active_object
    ball.name = name
    # short post through the skin, along the normal
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0012, depth=0.008, location=tuple(pos - n * 0.002))
    post = bpy.context.active_object
    post.name = name + "_post"
    post.rotation_mode = "QUATERNION"
    post.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(tuple(n)))
    # metal material (gold-ish, matches the photo's lip stud)
    mat = bpy.data.materials.get("PiercingMetal")
    if mat is None:
        mat = bpy.data.materials.new("PiercingMetal")
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (0.72, 0.55, 0.25, 1.0)
        bsdf.inputs["Metallic"].default_value = 1.0
        bsdf.inputs["Roughness"].default_value = 0.25
    for o in (ball, post):
        o.data.materials.append(mat)
    # bone-parent via the operator (it sets matrix_parent_inverse correctly)
    bpy.ops.object.select_all(action="DESELECT")
    ball.select_set(True)
    post.select_set(True)
    bpy.context.view_layer.objects.active = rig
    rig.data.bones.active = rig.data.bones[head_bone]
    bpy.ops.object.parent_set(type="BONE")
    bpy.ops.object.select_all(action="DESELECT")
    return {"name": name, "pos": [round(float(x), 4) for x in pos],
            "nearest_vert_dist_m": round(dist, 4)}

# lip stud: just below the lower lip (lip lowest z ~2.557), her left (+X) of centre
lip_low_z = 2.557
piercings = []
piercings.append(make_stud("Piercing_Lip", (0.010, -0.075, lip_low_z - 0.006), "lip"))
# left nostril wing (her left = +X): nose base, widest point
piercings.append(make_stud("Piercing_Nostril_L", (0.016, -0.120, 2.600), "nostril"))
# left brow (her left = +X), outer third (eye centre x=0.060, brow spans ~0.02-0.10)
piercings.append(make_stud("Piercing_Brow_L", (0.072, -0.058, 2.712), "brow"))
LOG["piercings"] = piercings
log("PIERCINGS:", json.dumps(piercings, indent=1))

# toggle: a "Piercings" custom prop on the rig driving the studs' hide_render
rig["Piercings"] = 1.0
for p in piercings:
    for suffix in ("", "_post"):
        o = bpy.data.objects.get(p["name"] + suffix)
        if o is None:
            continue
        drv = o.driver_add("hide_render").driver
        drv.type = "SCRIPTED"
        var = drv.variables.new()
        var.name = "p"
        var.type = "SINGLE_PROP"
        var.targets[0].id = rig
        var.targets[0].data_path = '["Piercings"]'
        drv.expression = "1 - p"
log("PIERCINGS toggle: rig['Piercings']=1 (visible); drivers on hide_render")

# ---------- 6. locs (beveled-curve ropes) + scalp cap; hide her straight hair ----------
hair_mat = None
for hn in ("Hair Back", "Hair Back.001", "Hair front center"):
    o = bpy.data.objects.get(hn)
    if o and o.material_slots:
        hair_mat = o.material_slots[0].material
        break
log("hair material:", hair_mat.name if hair_mat else None)
LOG["hair_material"] = hair_mat.name if hair_mat else None

# head verts KD-tree (for root finding)
head_mask = base[:, 2] > 2.64
head_verts = base[head_mask]
kd_head = KDTree(len(head_verts))
for i, co in enumerate(head_verts):
    kd_head.insert(Vector(tuple(co)), i)
kd_head.balance()
head_centre = np.array([0.0, 0.0, 2.70])

def head_surface(direction, z_hint):
    """Outermost head-vert in the given direction, near the target height.
    MEASURED (2026-11-10): the old fixed-radius (0.17 m) target + 5 cm
    tolerance dropped 20 of 44 roots — Daldri's head is narrower than 0.17 m
    in most directions (nearest-vert distances up to 0.105 m). The
    direction-based pick yields all 44 roots on the surface (along-distance
    0.069–0.220 m), in the right direction and height band.
    Returns (root, along_distance)."""
    d = np.array(direction, dtype=np.float64)
    rel = head_verts - head_centre
    along = rel @ d
    near = np.abs(head_verts[:, 2] - z_hint) < 0.04
    cand = np.where(near)[0]
    if len(cand) == 0:
        return None, 0.0
    j = cand[int(np.argmax(along[cand]))]
    return head_verts[j], float(along[j])

# taper curve for the locs (radius 1.0 at the root -> 0.55 at the tip)
taper_data = bpy.data.curves.new("LocTaper", type="CURVE")
taper_data.dimensions = "2D"
sp = taper_data.splines.new("POLY")
sp.points.add(1)
sp.points[0].co = (0.0, 1.0, 0.0, 1.0)
sp.points[1].co = (1.0, 0.55, 0.0, 1.0)
taper_obj = bpy.data.objects.new("LocTaper", taper_data)
bpy.context.scene.collection.objects.link(taper_obj)

locs = []
rng = np.random.default_rng(7)
levels = [2.88, 2.80, 2.72, 2.64]
for li, zlev in enumerate(levels):
    for ai in range(12):
        az = math.radians(ai * 30.0 + (15.0 if li % 2 else 0.0))
        # azimuth 0 = back (+Y), 180 = front (-Y)
        direction = np.array([math.sin(az), math.cos(az), 0.0])
        # skip the face front (az near 180 deg = pi, low levels) and the centre part
        if abs(az - math.pi) < math.radians(25) and zlev < 2.80:
            continue  # face front — no loc roots on the face
        if zlev >= 2.80 and abs(math.sin(az)) < 0.09 and math.cos(az) < 0:
            continue  # centre part at the top-front
        root, along = head_surface(direction, zlev)
        if root is None or along < 0.05:
            continue  # no head surface in this direction at this height
        # loc length target by zone: front -> collarbone 2.32, side -> 2.28, back -> 2.24
        frontness = -math.cos(az)  # 1 at the front, -1 at the back
        z_target = 2.32 - 0.04 * (1 - frontness)  # front 2.32, back 2.24
        z_target += float(rng.uniform(-0.015, 0.015))
        # path: root -> out along the normal -> down the head -> hang with a slight wave
        n = root - head_centre
        n = n / (np.linalg.norm(n) + 1e-9)
        pts = [root, root + n * 0.02]
        # walk down the head surface
        p = root + n * 0.02
        for step in range(3):
            p = p + np.array([n[0] * 0.012, n[1] * 0.012, -0.055])
            pts.append(p.copy())
        # hang to the target with a small S-wave
        n_hang = 6
        for j in range(1, n_hang + 1):
            f = j / n_hang
            z = pts[-1][2] + (z_target - pts[-1][2]) * f
            wave = 0.008 * math.sin(f * math.pi * 1.5 + ai)
            x = pts[-1][0] + wave * math.cos(az) * f
            y = pts[-1][1] + wave * math.sin(az) * f
            pts.append(np.array([x, y, z]))
        # build the curve
        cu = bpy.data.curves.new("Loc_%02d" % len(locs), type="CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.007
        cu.bevel_resolution = 3
        cu.taper_object = taper_obj
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for k, pt in enumerate(pts):
            sp.points[k].co = (pt[0], pt[1], pt[2], 1.0)
        ob = bpy.data.objects.new("Loc_%02d" % len(locs), cu)
        bpy.context.scene.collection.objects.link(ob)
        if hair_mat:
            ob.data.materials.append(hair_mat)
        locs.append({"name": ob.name, "root": [round(float(x), 4) for x in root],
                     "length_m": round(float(root[2] - z_target), 3),
                     "tip_z": round(float(z_target), 3)})
LOG["locs"] = {"count": len(locs), "items": locs}
log("LOCS built:", len(locs), " longest %.3f m" % max(l["length_m"] for l in locs))

# scalp cap: the head's top verts (z>2.70, not the face front), offset outward, dark material
# NOTE: bmesh verts are mesh-LOCAL; the thresholds are WORLD — select on mw @ v.co.
import bmesh
bm = bmesh.new()
bm.from_mesh(mesh)
cap_verts = []
for v in bm.verts:
    wco = mw @ v.co
    if wco.z > 2.70 and not (wco.y < -0.05 and wco.z < 2.80):
        cap_verts.append(v)
keep = set(v.index for v in cap_verts)
for v in list(bm.verts):
    if v.index not in keep:
        bm.verts.remove(v)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
for v in bm.verts:
    v.co = v.co + v.normal * 0.006
cap_mesh = bpy.data.meshes.new("LocCapMesh")
bm.to_mesh(cap_mesh)
bm.free()
cap = bpy.data.objects.new("LocCap", cap_mesh)
bpy.context.scene.collection.objects.link(cap)
dark = bpy.data.materials.get("LocRootsDark")
if dark is None:
    dark = bpy.data.materials.new("LocRootsDark")
    dark.use_nodes = True
    bsdf = dark.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.08, 0.05, 0.10, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.9
cap.data.materials.append(dark)
log("SCALP CAP: %d verts (dark roots under the locs)" % len(cap_mesh.vertices))
LOG["scalp_cap_verts"] = len(cap_mesh.vertices)

# hide her straight hair (kept in the file — banked, not deleted)
hidden_hair = []
for o in list(bpy.data.objects):
    if o.type == "MESH" and (o.name.startswith("Hair ") or o.name.startswith("Hair") or o.name == "Cowlick") \
            and "Icon" not in o.name and o.name not in ("LocCap",):
        o.hide_render = True
        o.hide_viewport = True
        hidden_hair.append(o.name)
LOG["hair_hidden_banked"] = hidden_hair
log("HAIR HIDDEN (banked):", hidden_hair)

# ---------- 7. save + log ----------
bpy.ops.wm.save_mainfile()
with open(os.path.join(PHASE3, "likeness_build_log.json"), "w") as f:
    json.dump(LOG, f, indent=2)
log("SAVED", OUT_BLEND)
log("LOG written to likeness_build_log.json")
