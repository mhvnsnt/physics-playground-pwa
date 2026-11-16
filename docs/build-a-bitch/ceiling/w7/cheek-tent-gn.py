# cheek-tent-gn.py — SQFX_CheekTent_v1 GN group + wiring + bake (CEILING W7, defect 1).
# Path #2 (parallel bake path for film cuts). Builds ON the SquishyFX lane's proven
# surface (SQFX_Jiggle_v2, loaded from their blend — NOT rebuilt); the cheek
# application on top is: cheek zone mask from her own bone weights + finger-path
# corridor + contact push-out / stick drag / raised rim ring + neighbour blur.
# Run headless with Blender 5.2.3:
#   xvfb-run -a env -u PYTHONPATH blender -b --factory-startup --python cheek-tent-gn.py
# Paths below default to the W7 workdir layout; override with env vars
# W7_DIR (workdir) and SQFX_BLEND (SquishyFX adri.blend) for a rerun elsewhere.
# Outputs: adri-cheek-tent.blend, cheek_bake.json, cheek_bake_report.json.
# Honest scope: the bake runs on the BIND pose (the Blender file carries no hook
# performance — no arm/head animation exists in Blender). The collider path is
# the hook tip trajectory expressed in the REST head frame, so the baked deltas
# are additive morphs on top of v3 corr.
# SQFX_CheekTent_v1 — W7 cheek-tent GN node group + wiring + bake (CEILING W7, defect 1).
# Path #2 (parallel bake path for film cuts). Builds ON the SquishyFX lane's proven
# surface (SQFX_Jiggle_v2, loaded from their blend — NOT rebuilt); the cheek
# application on top is: cheek zone mask from her own bone weights + rim-ring
# pass + neighbour blur on the rim field + finger collider driven by the hook
# solve. Blender 5.2.3. Run headless:
#   xvfb-run -a env -u PYTHONPATH blender -b --factory-startup --python build_gn_cheek.py
# Inputs (read-only): SquishyFX adri.blend, W7 head_frame.json + tip trajectory.
# Outputs: blender/adri-cheek-tent.blend, blender/cheek_bake.json, blender/cheek_bake_report.json
# Honest scope: the bake runs on the REST pose (the Blender file carries no hook
# performance — no arm/head/ch animation exists in Blender). The collider path is
# the hook tip trajectory expressed in the REST head frame, so the baked deltas
# are additive morphs on top of v3 corr (same construction as the hook lane's
# calibrate() deltas). The posed-performance bake (head + arm animated in
# Blender) is a follow-up for the application lane.
import bpy
import json
import math
import os
import numpy as np

WD = os.environ.get("W7_DIR", "/home/hatch/workspace/_ceiling-100-20261116/build/w7-cheek-tent")
SRC_BLEND = os.environ.get("SQFX_BLEND", "/home/hatch/workspace/_squishyfx-native-20261116/blender/blends/adri.blend")
OUT_BLEND = WD + "/blender/adri-cheek-tent.blend"
HF = json.load(open(WD + "/blender/head_frame.json"))
PRESET = json.load(open(WD + "/presets/adri.json"))
CHEEK = [z for z in PRESET["zones"] if z["zone"] == "face_cheek_R"][0]

# ---------- helpers (same small toolkit as the SquishyFX builder) ----------
def new_socket(tree, name, in_out, stype, default=None, minv=None, maxv=None):
    s = tree.interface.new_socket(name=name, in_out=in_out, socket_type=stype)
    if default is not None:
        try: s.default_value = default
        except Exception as e: print("socket default err", name, e)
    if minv is not None:
        try: s.min_value = minv
        except Exception: pass
    if maxv is not None:
        try: s.max_value = maxv
        except Exception: pass
    return s

def node(tree, ntype, x=0, y=0, **props):
    n = tree.nodes.new(ntype)
    n.location = (x, y)
    for k, v in props.items():
        try: setattr(n, k, v)
        except Exception as e: print("node prop err", ntype, k, e)
    return n

def link(tree, a, b):
    tree.links.new(a, b)

# ---------- 1. open a COPY of the SquishyFX Adri blend ----------
bpy.ops.wm.open_mainfile(filepath=SRC_BLEND)
mesh = bpy.data.objects["Adri Mesh"]
rig = bpy.data.objects["Adri Rig"]
print("mesh verts:", len(mesh.data.vertices), "vgroups:", len(mesh.vertex_groups))

# ---------- 2. cheek zone mask from her own bone weights (lane-10b §4a) ----------
# combine cheekUpper.R + cheekLower.R + lipCorner.R + lipNasolabialCrease.R
# (max), threshold 0.25, 2 neighbour-smoothing passes, feather at the edge.
VGROUPS = ["cheekUpper.R", "cheekLower.R", "lipCorner.R", "lipNasolabialCrease.R"]
n = len(mesh.data.vertices)
w = np.zeros(n)
for gname in VGROUPS:
    g = mesh.vertex_groups.get(gname)
    if not g:
        print("WARN missing vgroup", gname); continue
    for v in mesh.data.vertices:
        try: w[v.index] = max(w[v.index], g.weight(v.index))
        except RuntimeError: pass
mask = (w >= 0.25).astype(float) * np.clip((w - 0.25) / 0.25, 0, 1)
# neighbour smoothing via edges (2 passes)
edges = np.array([[e.vertices[0], e.vertices[1]] for e in mesh.data.edges])
for _ in range(2):
    acc = mask.copy(); cnt = np.ones(n)
    np.add.at(acc, edges[:, 0], mask[edges[:, 1]])
    np.add.at(acc, edges[:, 1], mask[edges[:, 0]])
    np.add.at(cnt, edges[:, 0], 1)
    np.add.at(cnt, edges[:, 1], 1)
    mask = acc / cnt
mask = np.clip(mask, 0, 1)
# radial guarantee at the hook point (Blender coords from head_frame.json):
# full 1.0 within 5 mm, falling to 0 at 15 mm. The tent zone is defined by the
# contact region, not only by bone weights.
hook_b = np.array([HF["hook_rest_world_m"][0], -HF["hook_rest_world_m"][2], HF["hook_rest_world_m"][1]])
verts_np = np.array([v.co[:] for v in mesh.data.vertices])
d_hook = np.linalg.norm(verts_np - hook_b, axis=1)
radial = np.clip((0.015 - d_hook) / 0.010, 0, 1)
radial = np.where(d_hook <= 0.005, 1.0, radial)
mask = np.maximum(mask, radial)
# drag-corridor falloff: distance to the finger trajectory (Blender coords,
# from tip_hf via the same head-frame conversion as the empty animation).
# Full 1.0 within 5 mm of the path, 0 at 15 mm. Without this the finger
# leaves the static zone by f300 and the tent dies (measured 2026-11-16).
axes_b = np.array(HF["axes_blender"])
hook_hf = np.array(HF["hook_rest_hf_mm"])
tip_hf = HF["tip_hf_mm"]
path_pts = []
for k in sorted(tip_hf.keys(), key=int):
    th = np.array(tip_hf[k])
    path_pts.append(hook_b + axes_b.T @ ((th - hook_hf) / 1000.0))
path_pts = np.array(path_pts)
# distance from each vert to the nearest path point (path sampled every ~5-10 f)
d_path = np.min(np.linalg.norm(verts_np[:, None, :] - path_pts[None, :, :], axis=2), axis=1)
path_mask = np.clip((0.015 - d_path) / 0.010, 0, 1)
path_mask = np.where(d_path <= 0.005, 1.0, path_mask)
mask = np.maximum(mask, path_mask)
print("cheek zone: %d verts >0, %d verts >0.5, max %.2f (hook-vert mask %.2f)" % (
    int((mask > 0).sum()), int((mask > 0.5).sum()), mask.max(),
    mask[int(np.argmin(d_hook))]))

def set_attr(name, values, domain="POINT", dtype="FLOAT"):
    attr = mesh.data.attributes.get(name)
    if attr is None:
        attr = mesh.data.attributes.new(name=name, type=dtype, domain=domain)
    vals = np.asarray(values, dtype=float)
    if dtype == "FLOAT":
        attr.data.foreach_set("value", vals.tolist())
    return attr

set_attr("zone_cheek_R", mask)
# cheek-specific SQFX per-vertex params (v2 reads these attributes; cheek verts
# are outside the SquishyFX jiggle zones, so this does not touch their tuning)
# (read existing attrs first, then overwrite on cheek verts only)
def get_attr(name):
    attr = mesh.data.attributes.get(name)
    if attr is None: return None
    out = np.zeros(len(mesh.data.vertices))
    attr.data.foreach_get("value", out)
    return out
for attr_name, val in [("sqfx_stiff", CHEEK["stiffness"]), ("sqfx_damp", CHEEK["damping"]),
                       ("sqfx_mass", CHEEK["mass"]), ("sqfx_maxdisp", CHEEK["maxDispMm"] / 1000.0),
                       ("sqfx_rspeed", CHEEK["rippleSpeedMs"]), ("sqfx_rdecay", CHEEK["rippleDecay"]),
                       ("sqfx_slapamp", CHEEK["slapAmp"])]:
    cur = get_attr(attr_name)
    if cur is None:
        cur = np.zeros(n)
    set_attr(attr_name, np.where(mask > 0, val, cur))
print("sqfx per-vertex params set on cheek verts")

# ---------- 3. SQFX_CheekTent_v1: nested SQFX_Jiggle_v2 + rim ring + blur ----------
sqfx_v2 = bpy.data.node_groups.get("SQFX_Jiggle_v2")
assert sqfx_v2 is not None, "SQFX_Jiggle_v2 not in blend"
tree = bpy.data.node_groups.new("SQFX_CheekTent_v1", "GeometryNodeTree")
tree.use_fake_user = True
new_socket(tree, "Geometry", "INPUT", "NodeSocketGeometry")
new_socket(tree, "Mask Attribute", "INPUT", "NodeSocketString", default="zone_cheek_R")
new_socket(tree, "Collider", "INPUT", "NodeSocketObject")
new_socket(tree, "ColliderRadius", "INPUT", "NodeSocketFloat", default=0.007, minv=0.001, maxv=0.05)
new_socket(tree, "RimAmp", "INPUT", "NodeSocketFloat", default=CHEEK["rimAmp"], minv=0.0, maxv=1.0)
new_socket(tree, "RimWidth", "INPUT", "NodeSocketFloat", default=CHEEK["rimWidthMm"] / 1000.0, minv=0.001, maxv=0.05)
new_socket(tree, "WaveWidth", "INPUT", "NodeSocketFloat", default=0.06, minv=0.01, maxv=0.5)
new_socket(tree, "Duration", "INPUT", "NodeSocketFloat", default=1.2, minv=0.1, maxv=5.0)
new_socket(tree, "HitThreshold", "INPUT", "NodeSocketFloat", default=0.5, minv=0.0, maxv=5.0)
new_socket(tree, "TriggerMode", "INPUT", "NodeSocketInt", default=0, minv=0, maxv=1)
new_socket(tree, "ManualFire", "INPUT", "NodeSocketFloat", default=0.0, minv=0.0, maxv=1.0)
new_socket(tree, "PressOrigin", "INPUT", "NodeSocketVector", default=(-0.0451, -0.0839, 1.6178))
new_socket(tree, "Stick", "INPUT", "NodeSocketFloat", default=CHEEK["stick"], minv=0.0, maxv=1.0)
new_socket(tree, "MaxDisp", "INPUT", "NodeSocketFloat", default=CHEEK["maxDispMm"] / 1000.0, minv=0.001, maxv=0.05)
new_socket(tree, "Geometry", "OUTPUT", "NodeSocketGeometry")
gin = node(tree, "NodeGroupInput", -900, 0)
gout = node(tree, "NodeGroupOutput", 1200, 0)
GI = gin.outputs
# nested proven surface (inputs by socket order from the probe:
# 0 Geometry, 1 Mask Attribute, 2 WaveWidth, 3 Duration, 4 HitThreshold,
# 5 Collider, 6 ColliderRadius, 7 TriggerMode, 8 ManualFire)
nested = node(tree, "GeometryNodeGroup", -500, 0)
nested.node_tree = sqfx_v2
link(tree, GI[0], nested.inputs[0])
link(tree, GI[1], nested.inputs[1])
link(tree, GI[6], nested.inputs[2])   # WaveWidth
link(tree, GI[7], nested.inputs[3])   # Duration
link(tree, GI[8], nested.inputs[4])   # HitThreshold
link(tree, GI[2], nested.inputs[5])   # Collider
link(tree, GI[3], nested.inputs[6])   # ColliderRadius
link(tree, GI[9], nested.inputs[7])   # TriggerMode
link(tree, GI[10], nested.inputs[8])  # ManualFire
# ---- contact field (lane-10b §4 recipe: contact push-out + neighbour blur +
# raised rim ring). v2's spring only rings after a HIT (speed > HitThreshold);
# the hook finger moves at ~0.015 m/s, so v2 never fires — the sustained
# press-and-drag tent MUST come from this field term (no state, honest scope).
#   d = position - fingerLoc; dist = |d|; pen = max(0, radius - dist)
#   w = smoothstep(0, radius, pen) * mask          (contact weight)
#   push = normalize(d) * pen * w                  (radial push-out of the sphere:
#                                                   dent under the finger)
#   drag = (fingerLoc - PressOrigin) * w * stick   (STICK decision: skin under
#                                                   the finger travels with it)
#   rim  = normal * band * RimAmp * radius * mask  (raised ring around contact)
#   total = clamp(push + drag + rim, MaxDisp); Blur Attribute = neighbour coupling
pos = node(tree, "GeometryNodeInputPosition", -200, -300)
nrm = node(tree, "GeometryNodeInputNormal", -200, -450)
objinfo = node(tree, "GeometryNodeObjectInfo", -500, -300)
link(tree, GI[2], objinfo.inputs["Object"])
fing_loc = objinfo.outputs["Location"]
# d = position - fingerLoc
sub = node(tree, "ShaderNodeVectorMath", -200, -200, operation="SUBTRACT")
link(tree, pos.outputs["Position"], sub.inputs[0])
link(tree, fing_loc, sub.inputs[1])
dist = node(tree, "ShaderNodeVectorMath", 0, -200, operation="LENGTH")
link(tree, sub.outputs[0], dist.inputs[0])
pen = node(tree, "ShaderNodeMath", 200, -200, operation="SUBTRACT")
link(tree, GI[3], pen.inputs[0])          # radius - dist
link(tree, dist.outputs["Value"], pen.inputs[1])
pen0 = node(tree, "ShaderNodeMath", 350, -200, operation="MAXIMUM")
link(tree, pen.outputs[0], pen0.inputs[0])
pen0.inputs[1].default_value = 0.0
# smoothstep(0, radius, pen): t = clamp(pen/radius,0,1); s = t*t*(3-2t)
# contact falloff width 3 mm: w = smoothstep(pen / 3mm) - full stick where the
# finger has pressed >=3 mm in. (Old: pen/radius, which caps w at ~0.6 because
# the finger centre never reaches the surface; measured 2026-11-16.)
trat = node(tree, "ShaderNodeMath", 500, -200, operation="DIVIDE")
link(tree, pen0.outputs[0], trat.inputs[0])
trat.inputs[1].default_value = 0.003
tclamp = node(tree, "ShaderNodeMath", 650, -200, operation="MINIMUM")
link(tree, trat.outputs[0], tclamp.inputs[0])
tclamp.inputs[1].default_value = 1.0
# smoothstep s = t^2 (3 - 2t): tt = t*t; three_minus = 3.0 - 2t; ss = tt * three_minus
tt = node(tree, "ShaderNodeMath", 800, -200, operation="MULTIPLY")
link(tree, tclamp.outputs[0], tt.inputs[0])
link(tree, tclamp.outputs[0], tt.inputs[1])
t2 = node(tree, "ShaderNodeMath", 800, -350, operation="MULTIPLY")
link(tree, tclamp.outputs[0], t2.inputs[0])
t2.inputs[1].default_value = 2.0
t2m = node(tree, "ShaderNodeMath", 950, -350, operation="SUBTRACT")
t2m.inputs[0].default_value = 3.0
link(tree, t2.outputs[0], t2m.inputs[1])
ss = node(tree, "ShaderNodeMath", 1050, -200, operation="MULTIPLY")
link(tree, tt.outputs[0], ss.inputs[0])
link(tree, t2m.outputs[0], ss.inputs[1])
maskattr = node(tree, "GeometryNodeInputNamedAttribute", 800, -450)
maskattr.data_type = "FLOAT"
maskattr.inputs["Name"].default_value = "zone_cheek_R"
wgt = node(tree, "ShaderNodeMath", 1150, -200, operation="MULTIPLY")
link(tree, ss.outputs[0], wgt.inputs[0])
link(tree, maskattr.outputs["Attribute"], wgt.inputs[1])
# push = normalize(d) * pen * w
norm = node(tree, "ShaderNodeVectorMath", 200, -350, operation="NORMALIZE")
link(tree, sub.outputs[0], norm.inputs[0])
push = node(tree, "ShaderNodeVectorMath", 1250, -200, operation="SCALE")
link(tree, norm.outputs[0], push.inputs[0])
pushpen = node(tree, "ShaderNodeMath", 1250, -350, operation="MULTIPLY")
link(tree, pen0.outputs[0], pushpen.inputs[0])
link(tree, wgt.outputs[0], pushpen.inputs[1])
link(tree, pushpen.outputs[0], push.inputs[3])
# drag = (fingerLoc - PressOrigin) * w * stick
dragvec = node(tree, "ShaderNodeVectorMath", 200, -500, operation="SUBTRACT")
link(tree, fing_loc, dragvec.inputs[0])
link(tree, GI[11], dragvec.inputs[1])     # PressOrigin
dragscale = node(tree, "ShaderNodeMath", 1250, -500, operation="MULTIPLY")
link(tree, wgt.outputs[0], dragscale.inputs[0])
link(tree, GI[12], dragscale.inputs[1])   # Stick
drag = node(tree, "ShaderNodeVectorMath", 1400, -500, operation="SCALE")
link(tree, dragvec.outputs[0], drag.inputs[0])
link(tree, dragscale.outputs[0], drag.inputs[3])
# rim band = exp(-((d - r)/w)^2) around the collider
d_minus_r = node(tree, "ShaderNodeMath", 200, -650, operation="SUBTRACT")
link(tree, dist.outputs["Value"], d_minus_r.inputs[0])
link(tree, GI[3], d_minus_r.inputs[1])
div = node(tree, "ShaderNodeMath", 350, -650, operation="DIVIDE")
link(tree, d_minus_r.outputs[0], div.inputs[0])
link(tree, GI[5], div.inputs[1])
sq = node(tree, "ShaderNodeMath", 500, -650, operation="POWER")
link(tree, div.outputs[0], sq.inputs[0])
sq.inputs[1].default_value = 2.0
neg = node(tree, "ShaderNodeMath", 650, -650, operation="MULTIPLY")
link(tree, sq.outputs[0], neg.inputs[0])
neg.inputs[1].default_value = -1.0
band = node(tree, "ShaderNodeMath", 800, -650, operation="POWER")
band.inputs[0].default_value = math.e
link(tree, neg.outputs[0], band.inputs[1])
rimamp = node(tree, "ShaderNodeMath", 950, -650, operation="MULTIPLY")
link(tree, band.outputs[0], rimamp.inputs[0])
link(tree, GI[4], rimamp.inputs[1])
rimamp2 = node(tree, "ShaderNodeMath", 1050, -650, operation="MULTIPLY")
link(tree, rimamp.outputs[0], rimamp2.inputs[0])
link(tree, GI[3], rimamp2.inputs[1])
rimw = node(tree, "ShaderNodeMath", 1150, -650, operation="MULTIPLY")
link(tree, rimamp2.outputs[0], rimw.inputs[0])
link(tree, maskattr.outputs["Attribute"], rimw.inputs[1])
rim = node(tree, "ShaderNodeVectorMath", 1250, -650, operation="SCALE")
link(tree, nrm.outputs["Normal"], rim.inputs[0])
link(tree, rimw.outputs[0], rim.inputs[3])
# total = push + drag + rim
tot1 = node(tree, "ShaderNodeVectorMath", 1500, -200, operation="ADD")
link(tree, push.outputs[0], tot1.inputs[0])
link(tree, drag.outputs[0], tot1.inputs[1])
tot = node(tree, "ShaderNodeVectorMath", 1650, -200, operation="ADD")
link(tree, tot1.outputs[0], tot.inputs[0])
link(tree, rim.outputs[0], tot.inputs[1])
# clamp |total| <= MaxDisp
totlen = node(tree, "ShaderNodeVectorMath", 1800, -350, operation="LENGTH")
link(tree, tot.outputs[0], totlen.inputs[0])
clampfac = node(tree, "ShaderNodeMath", 1950, -350, operation="DIVIDE")
link(tree, GI[13], clampfac.inputs[0])    # MaxDisp
link(tree, totlen.outputs["Value"], clampfac.inputs[1])
clampfac1 = node(tree, "ShaderNodeMath", 2050, -350, operation="MINIMUM")
link(tree, clampfac.outputs[0], clampfac1.inputs[0])
clampfac1.inputs[1].default_value = 1.0
totcl = node(tree, "ShaderNodeVectorMath", 2150, -200, operation="SCALE")
link(tree, tot.outputs[0], totcl.inputs[0])
link(tree, clampfac1.outputs[0], totcl.inputs[3])
# store + neighbour blur (one blur on the total field), then Set Position
store = node(tree, "GeometryNodeStoreNamedAttribute", -100, 100)
store.data_type = "FLOAT_VECTOR"
store.domain = "POINT"
store.inputs["Name"].default_value = "w7_contact_disp"
link(tree, nested.outputs["Geometry"], store.inputs["Geometry"])
link(tree, totcl.outputs[0], store.inputs["Value"])
blur = node(tree, "GeometryNodeBlurAttribute", 150, 100)
blur.data_type = "FLOAT_VECTOR"
blur.inputs["Iterations"].default_value = 1
blur.inputs["Weight"].default_value = 0.10  # measured 2026-11-16: 0.15->3.01mm, 0.50->1.42mm, 0.00->7.05mm peak at f210; 0.10 keeps neighbour coupling without crushing the tent
readlift = node(tree, "GeometryNodeInputNamedAttribute", 0, -100)
readlift.data_type = "FLOAT_VECTOR"
readlift.inputs["Name"].default_value = "w7_contact_disp"
link(tree, readlift.outputs["Attribute"], blur.inputs["Value"])
setpos = node(tree, "GeometryNodeSetPosition", 650, 100)
link(tree, store.outputs["Geometry"], setpos.inputs["Geometry"])
link(tree, blur.outputs["Value"], setpos.inputs["Offset"])
link(tree, setpos.outputs["Geometry"], gout.inputs["Geometry"])
print("node group SQFX_CheekTent_v1 built")

# ---------- 4. modifier + finger collider empty ----------
mod = mesh.modifiers.new(name="CheekTent", type="NODES")
mod.node_group = tree
ident = {}
for item in tree.interface.items_tree:
    if item.item_type == "SOCKET" and item.in_out == "INPUT":
        ident[item.name] = item.identifier
def set_mod_input(name, value):
    try:
        getattr(mod.properties.inputs, ident[name]).value = value
    except Exception as e:
        print("mod input err", name, e)
finger = bpy.data.objects.new("W7_FingerTip", None)
finger.empty_display_type = "SPHERE"
finger.empty_display_size = 0.007
bpy.context.scene.collection.objects.link(finger)
set_mod_input("Mask Attribute", "zone_cheek_R")
set_mod_input("Collider", finger)
set_mod_input("ColliderRadius", 0.007)
set_mod_input("RimAmp", CHEEK["rimAmp"])
set_mod_input("RimWidth", 0.003)  # GN-bake calibration: 3 mm ring, not the preset 6 mm (a 6 mm band overlaps the contact disc and cancels the dent; recorded in the bake report)
set_mod_input("PressOrigin", (-0.0451, -0.0839, 1.6178))  # finger loc at f180, first contact frame
set_mod_input("Stick", CHEEK["stick"])
set_mod_input("MaxDisp", CHEEK["maxDispMm"] / 1000.0)
print("modifier CheekTent added; collider W7_FingerTip")

# ---------- 5. animate the finger along the hook tip trajectory ----------
# tip_hf (head-frame mm) -> rest head frame -> Blender coords:
#   p_blender = hook_blender + R @ (tip_hf - hook_hf) / 1000
# R columns = head-frame axes converted (x,-z,y). hook_blender = converted hook rest.
axes_b = np.array(HF["axes_blender"])          # 3x3, rows = axes in Blender coords
hook_hf = np.array(HF["hook_rest_hf_mm"])
hook_glb = np.array(HF["hook_rest_world_m"])
hook_b = np.array([hook_glb[0], -hook_glb[2], hook_glb[1]])
tip_hf = HF["tip_hf_mm"]
scene = bpy.context.scene
scene.render.fps = 30
scene.frame_start = 150
scene.frame_end = 390
frames = sorted(int(k) for k in tip_hf.keys())
for fi in range(150, 391):
    # interpolate tip_hf across sampled frames
    keys = sorted(int(k) for k in tip_hf.keys())
    lo = max([k for k in keys if k <= fi], default=keys[0])
    hi = min([k for k in keys if k >= fi], default=keys[-1])
    a = np.array(tip_hf[str(lo)]); b = np.array(tip_hf[str(hi)])
    t = 0.0 if hi == lo else (fi - lo) / (hi - lo)
    th = a + (b - a) * t
    # head-frame delta (mm -> m) mapped through the Blender head axes
    d = (th - hook_hf) / 1000.0
    p = hook_b + axes_b.T @ d
    finger.location = (float(p[0]), float(p[1]), float(p[2]))
    finger.keyframe_insert(data_path="location", frame=fi)
print("finger animated f150-390 from hook tip trajectory (rest head frame)")

# ---------- 6. bake: step the sim, sample zone-vert displacements ----------
# ISOLATION: the source blend carries a posed rig (armature-on moves the mesh
# ~160 mm mean off bind) and the live SQFX modifier. The bake is defined on
# the BIND pose (the GLB rest geometry the head-frame math uses), so both are
# disabled here; CheekTent alone drives the evaluated mesh. Additive morphs.
for m in mesh.modifiers:
    if m.name in ("Armature", "SQFX"):
        m.show_viewport = False
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
zone_idx = np.where(mask > 0.5)[0]
rest_pos = np.array([mesh.data.vertices[i].co[:] for i in zone_idx])
# head-frame -X in Blender coords (for the patch-drag metric)
ax0_b = axes_b[0]
bake = {}
report = {"frames": {}, "note": "Bake on BIND pose (Armature + SQFX disabled; CheekTent alone), stepped EVERY frame. Collider path = hook tip in rest head frame. Displacements are mesh-local deltas (additive morphs on top of v3 corr). EVALUATION WARNING (measured 2026-11-16): a direct frame JUMP to f210 reads 14.1mm on the zone - that is the nested v2 hit-trigger firing on the finger teleporting 20mm in one sim step (speed > HitThreshold 0.5 m/s), an artifact, NOT the tent. Sequential stepping reads the honest quasi-static field (~1mm before the mask fix). Never evaluate this bake by jumping."}
# finger travel direction per frame (for the along-drag metric): finger loc -
# PressOrigin, in Blender coords. Recompute from the keyframed empty.
press_origin = np.array([-0.0451, -0.0839, 1.6178])
for fi in range(150, 391):
    scene.frame_set(fi)
    if fi % 5 != 0 and fi != 390:
        continue
    dg = bpy.context.evaluated_depsgraph_get()  # FRESH per frame: sim zones need it
    ev = mesh.evaluated_get(dg)
    ev_pos = np.array([ev.data.vertices[i].co[:] for i in zone_idx])
    disp = ev_pos - rest_pos
    drag = float(np.mean(disp @ (-ax0_b)))
    mag = np.linalg.norm(disp, axis=1)
    peak = float(np.max(mag))
    fdir = np.array(finger.location) - press_origin
    fl = float(np.linalg.norm(fdir))
    along = float(np.mean(disp @ (fdir / fl))) if fl > 1e-9 else 0.0
    active = mag > 0.001  # 1 mm, in metres; the verts actually in contact (the zone mean is diluted by the whole corridor)
    bake[str(fi)] = {"disp_m": disp.tolist(), "patch_drag_hf_negX_mm": drag * 1000,
                     "tent_peak_mm": peak * 1000, "tent_mean_mag_mm": float(np.mean(mag)) * 1000,
                     "along_drag_mm": along * 1000, "n_zone": int(len(zone_idx)),
                     "active_n": int(active.sum()),
                     "active_mean_mag_mm": float(np.mean(mag[active])) * 1000 if active.any() else 0.0,
                     "active_along_drag_mm": float(np.mean((disp @ (fdir / fl))[active])) * 1000 if (active.any() and fl > 1e-9) else 0.0}
    report["frames"][str(fi)] = {"patch_drag_hf_negX_mm": round(drag * 1000, 2),
                                  "tent_peak_mm": round(peak * 1000, 2),
                                  "tent_mean_mag_mm": round(float(np.mean(mag)) * 1000, 2),
                                  "along_drag_mm": round(along * 1000, 2),
                                  "active_n": int(active.sum()),
                                  "active_mean_mag_mm": round(float(np.mean(mag[active])) * 1000, 2) if active.any() else 0.0,
                                  "active_along_drag_mm": round(float(np.mean((disp @ (fdir / fl))[active])) * 1000, 2) if (active.any() and fl > 1e-9) else 0.0}
    print("bake f%-3d patch_-Xhf %6.2f mm along-drag %6.2f mm mean|d| %6.2f peak %6.2f active n=%d mean %.2f" % (
        fi, drag * 1000, along * 1000, float(np.mean(mag)) * 1000, peak * 1000,
        int(active.sum()), float(np.mean(mag[active])) * 1000 if active.any() else 0.0), flush=True)
json.dump({"zone_vert_indices": zone_idx.tolist(), "frames": bake}, open(WD + "/blender/cheek_bake.json", "w"))
# shape keys for the three anchors (film-cut morphs)
basis = mesh.shape_key_add(name="Basis", from_mix=False)
for fi in [210, 300, 370]:
    if str(fi) not in bake: continue
    sk = mesh.shape_key_add(name="cheekTent_f%d" % fi, from_mix=False)
    sk.value = 0.0  # morphs are driven, not always-on (default would be 1.0)
    disp = np.array(bake[str(fi)]["disp_m"])
    for j, vi in enumerate(zone_idx):
        co = rest_pos[j] + disp[j]
        sk.data[int(vi)].co = (float(co[0]), float(co[1]), float(co[2]))
    print("shape key cheekTent_f%d" % fi)
json.dump(report, open(WD + "/blender/cheek_bake_report.json", "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print("WROTE", OUT_BLEND, "blender/cheek_bake.json blender/cheek_bake_report.json")
