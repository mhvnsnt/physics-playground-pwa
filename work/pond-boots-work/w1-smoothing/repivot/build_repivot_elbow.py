"""Pond elbow fix + belly jiggle on the LIFE blend.
v471-pond-v10-life.blend -> v471-pond-v10-life-elbow.blend (distinct file, life blend untouched).

ELBOW (root cause, measured): the v10 pole twist is structurally incapable of
fixing the elbow - it rotates the forearm about its OWN long axis (elbow->wrist),
which moves neither the elbow nor the wrist. And the v9 3D forearm aim keys the
tracked z channel, whose magnitude (~-0.17, ~-92 px equivalent) exceeds the 2D
forearm segment length, swinging the forearm 34-56 deg out of the image plane.
This script fixes BOTH at the arm layer (no re-bake of the v7 action):
  1. Forearm re-aim: per frame, the forearm world direction is set to the
     filtered 2D elbow->wrist direction (unwrap + median-3, 0.15 rad, same as
     retarget_top15_v10._limb_ang), i.e. world (sin a, 0, -cos a) where
     a = atan2(dx, dy). Shortest-arc rotation from the current forearm
     direction - direction only, twist preserved.
  2. True pole twist: with the new wrist W*, the twist angle theta about the
     shoulder->wrist axis SW* is the signed angle from the elbow's current
     offset direction to the pole direction (projected perpendicular to SW*).
     The SAME rotation is applied to BOTH the upper arm and the forearm world
     rotations - equal twists keep the wrist fixed (the perpendicular
     components cancel) while moving the elbow around the two-bone circle,
     and the interior angle is preserved.
     Pole (torso frame, per frame): mostly AWAY from the chest front (-cf,
     cf = spine.003 local +Z in world) with a 0.5 outward component along
     the body's left-right axis (toward that arm's shoulder). Pole is ~153 deg
     from chest forward - target band 130-170 deg. The 0.5/1.0 blend is TUNING,
     verified by the resulting angles in the verification step.
  The corrected rotations are written as local quaternions into a REPLACE NLA
  strip "ElbowFix" (ElbowFixAction, 16 fcurves x 236 frames, f1868-2103,
  extrapolation NOTHING so it cannot leak outside the W1 window).
  Local quaternions use the v10 _aim_quat formula:
  local = rest_local_inv @ parent_world_inv @ desired_world, with the forearm
  using the CORRECTED Elbow helper bone's world rotation as its parent
  (forearm.L's parent is Elbow.L, a 0.068 m helper child of upper_arm.L -
  not the upper arm itself; its local rotation is read from the
  pre-correction evaluation, so the corrected parent is Ru2 @ that local
  rotation). Quaternion sign continuity enforced across frames.

BELLY JIGGLE: no belly vertex group existed. The belly region is defined by the
existing BellyInflate shape key (2,007 moved verts, max 442.6 mm at value 1.0).
New shape key BellyJiggle = BellyInflate deltas scaled so the max displacement
is 3.0 mm at value 1.0, mirrored to the suit by nearest-vertex transfer (same
pattern as the pelvic build). Live driver on its value with the thrust clock:
  -life_enable * env * cos(2*pi*(frame-1902)/51.7)
(env = the same 17-frame in / 13-frame out ramps as the pelvic/breast jiggle),
so the belly oscillates +-3 mm at the thrust rhythm. Target measured 1-4 mm.

Re-runnable: re-copy the life blend and re-run (needed if the torso is ever
re-pivoted for the floor fix, since the arm correction is built on the current
torso geometry).
"""
import bpy, csv, json, math, os, shutil
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.kdtree import KDTree

WS = "/home/hatch/workspace"
LIFE = WS + "/models-do-top15/out/v471-pond-v10-repivot.blend"
OUT = WS + "/models-do-top15/out/v471-pond-v10-repivot-elbow.blend"
CSV_PATH = WS + "/pond-boots-work/w1-smoothing/v471_pose_smooth.csv"
REPORT = WS + "/pond-boots-work/w1-smoothing/repivot/build_repivot_elbow_report.json"
CS, CE = 1868, 2103
T, T0 = 51.7, 1902.0
POLE_OUT = 0.5   # outward component of the pole (tuning, see header)
POLE_AWAY = 1.0  # away-from-chest component of the pole
BELLY_MM = 3.0

def log(msg):
    print("REPIVOT_ELBOW_BUILD " + msg)

# ---------------------------------------------------------------- 0. copy + open
shutil.copyfile(LIFE, OUT)
bpy.ops.wm.open_mainfile(filepath=OUT)
arm = bpy.data.objects.get("tsuyu rig")
scene = bpy.context.scene
tsuyu = bpy.data.objects.get("tsuyu")
suit = bpy.data.objects.get("suit")
arm.data.pose_position = "POSE"
V7 = "RETARGETED_TOP15_v471_pond_v10_sharefix_smooth_repivot"
assert bpy.data.actions.get(V7) is not None, "v7 action missing"
arm.animation_data.action = bpy.data.actions.get(V7)
assert "properties" in arm.pose.bones, "properties bone missing"
assert "life_enable" in arm.pose.bones["properties"], "life_enable prop missing"
log("opened copy %s (life blend untouched)" % OUT)

# ---------------------------------------------------------------- 1. CSV filtered forearm angles
rows = {}
with open(CSV_PATH) as fh:
    for r in csv.DictReader(fh):
        rows[int(float(r["frame"])) + 1] = r   # CSV frame + 1 = Blender frame

def seg_angle(x1, y1, x2, y2):
    return math.atan2(x2 - x1, y2 - y1)

def wrap_pi(a):
    return (a + math.pi) % (2.0 * math.pi) - math.pi

def unwrap(vals):
    out = [vals[0]]
    for v in vals[1:]:
        out.append(out[-1] + wrap_pi(v - out[-1]))
    return out

fa2d, fix_counts, tracked_counts = {}, {}, {}
for side, pre in (("L", "l"), ("R", "r")):
    vals, frames = [], []
    for f in range(CS, CE + 1):
        r = rows.get(f)
        if r is None:
            continue
        if float(r["%s_elbow_v" % pre]) < 0.5 or float(r["%s_wrist_v" % pre]) < 0.5:
            continue
        vals.append(seg_angle(float(r["%s_elbow_x" % pre]), float(r["%s_elbow_y" % pre]),
                              float(r["%s_wrist_x" % pre]), float(r["%s_wrist_y" % pre])))
        frames.append(f)
    uw = unwrap(vals)
    filt = list(uw)
    nfix = 0
    for i in range(1, len(uw) - 1):
        m = sorted((uw[i - 1], uw[i], uw[i + 1]))[1]
        if abs(wrap_pi(uw[i] - m)) > 0.15:
            filt[i] = m
            nfix += 1
    d = {}
    last = filt[0]
    fi = 0
    for f in range(CS, CE + 1):
        if fi < len(frames) and frames[fi] == f:
            last = filt[fi]
            fi += 1
        d[f] = last
    fa2d[side] = d
    fix_counts[side] = nfix
    tracked_counts[side] = len(frames)
    log("forearm 2D %s: %d/%d tracked, %d median-3 fixes, %d gated (held)" %
        (side, len(frames), CE - CS + 1, nfix, (CE - CS + 1) - len(frames)))

# ---------------------------------------------------------------- 2. rest matrices + lengths
ARM_BONES = ("upper_arm.L", "forearm.L", "upper_arm.R", "forearm.R")
rest_world = {}
for bn in ARM_BONES + ("shoulder.L", "shoulder.R", "Elbow.L", "Elbow.R"):
    rest_world[bn] = arm.data.bones[bn].matrix_local.to_3x3()
parent_of = {bn: arm.data.bones[bn].parent.name for bn in ARM_BONES}
log("forearm parents: %s" % {bn: parent_of[bn] for bn in ARM_BONES})
rest_local_inv = {}
for bn in ARM_BONES:
    rest_local = rest_world[parent_of[bn]].inverted() @ rest_world[bn]
    rest_local_inv[bn] = rest_local.inverted()
arm_len = {bn: arm.data.bones[bn].length for bn in ("forearm.L", "forearm.R")}
log("forearm rest lengths L %.4f m R %.4f m" % (arm_len["forearm.L"], arm_len["forearm.R"]))

# ---------------------------------------------------------------- 3. per-frame evaluation + correction
frames = list(range(CS, CE + 1))
corr = {bn: {} for bn in ARM_BONES}
theta_stats = {"L": [], "R": []}
prev_q = {}
eval_cache = {}
for f in frames:
    scene.frame_set(f)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ae = arm.evaluated_get(dg)
    rec = {}
    for side in ("L", "R"):
        ua = ae.pose.bones["upper_arm.%s" % side]
        fa = ae.pose.bones["forearm.%s" % side]
        sh = ae.pose.bones["shoulder.%s" % side]
        el = ae.pose.bones["Elbow.%s" % side]
        rec[side] = {"S": Vector(ua.head), "E": Vector(fa.head), "W": Vector(fa.tail),
                     "Ru": ua.matrix.to_3x3(), "Rf": fa.matrix.to_3x3(),
                     "Rsh": sh.matrix.to_3x3(), "Relb": el.matrix.to_3x3()}
    sp3 = ae.pose.bones["spine.003"]
    rec["cf"] = sp3.matrix.to_3x3() @ Vector((0.0, 0.0, 1.0))
    rec["up_t"] = sp3.matrix.to_3x3() @ Vector((0.0, 1.0, 0.0))
    rec["chest_c"] = Vector(sp3.head)
    eval_cache[f] = rec

for f in frames:
    rec = eval_cache[f]
    cf = rec["cf"]
    up_t = rec["up_t"]
    lr = (up_t.cross(cf)).normalized()  # body left-right axis (either sign)
    for side in ("L", "R"):
        S, E, W = rec[side]["S"], rec[side]["E"], rec[side]["W"]
        Ru, Rf = rec[side]["Ru"], rec[side]["Rf"]
        # --- step 1: forearm re-aim to the filtered 2D direction ---
        # The 2D source angle fixes only the IMAGE-PLANE (XZ) direction. The
        # forearm's out-of-plane (Y) tilt comes from the re-pivoted torso lean
        # and must be PRESERVED - forcing Y=0 (as the pre-re-pivot build did)
        # straightens the L elbow by ~35 deg after the torso re-pivot.
        a2 = fa2d[side][f]
        fore_dir = (W - E).normalized()
        _fy = fore_dir.y
        _c = math.sqrt(max(0.0, 1.0 - _fy * _fy))
        fa_w = Vector((math.sin(a2) * _c, _fy, -math.cos(a2) * _c))
        R_f1 = fore_dir.rotation_difference(fa_w).to_matrix() @ Rf
        L2 = arm_len["forearm.%s" % side]
        Wstar = E + L2 * fa_w
        # --- step 2: true pole twist about S->W* ---
        sw = (Wstar - S).normalized()
        p = E - (S + (E - S).dot(sw) * sw)
        if p.length < 1e-6:
            theta = 0.0
        else:
            ph = p.normalized()
            # outward = toward this arm's shoulder along the left-right axis
            s_out = 1.0 if (S - rec["chest_c"]).dot(lr) >= 0 else -1.0
            outward = s_out * lr
            pole = (-POLE_AWAY * cf + POLE_OUT * outward).normalized()
            dstar = pole - pole.dot(sw) * sw
            if dstar.length < 1e-6:
                theta = 0.0
            else:
                dh = dstar.normalized()
                theta = math.atan2((ph.cross(dh)).dot(sw), ph.dot(dh))
        theta_stats[side].append(math.degrees(theta))
        Rtw = Matrix.Rotation(theta, 3, sw)
        Ru2 = Rtw @ Ru
        Rf2 = Rtw @ R_f1
        # forearm's parent is the Elbow helper bone (child of the upper arm):
        # its local rotation relative to the upper arm is read from the
        # pre-correction evaluation, so the corrected Elbow world rotation
        # is Ru2 @ that local rotation (exact whether or not Elbow is keyed).
        R_elb_local = Ru.inverted() @ rec[side]["Relb"]
        R_parent_fore = Ru2 @ R_elb_local
        q_u = (rest_local_inv["upper_arm.%s" % side] @ rec[side]["Rsh"].inverted() @ Ru2).to_quaternion()
        q_f = (rest_local_inv["forearm.%s" % side] @ R_parent_fore.inverted() @ Rf2).to_quaternion()
        for bn, q in (("upper_arm.%s" % side, q_u), ("forearm.%s" % side, q_f)):
            if bn in prev_q and prev_q[bn].dot(q) < 0:
                q = -q
            prev_q[bn] = q
            corr[bn][f] = q
for side in ("L", "R"):
    th = np.array(theta_stats[side])
    log("pole twist %s: min %.1f max %.1f median %.1f deg (n=%d)" %
        (side, th.min(), th.max(), np.median(th), len(th)))

# ---------------------------------------------------------------- 4. correction action + NLA strip
act = bpy.data.actions.new("ElbowFixAction")
slot = act.slots.new(id_type="OBJECT", name="tsuyu rig")
ch = act.layers.new("Layer").strips.new(type="KEYFRAME").channelbags.new(slot)
for bn in ARM_BONES:
    for i in range(4):
        fc = ch.fcurves.new(data_path='pose.bones["%s"].rotation_quaternion' % bn, index=i)
        for f in frames:
            fc.keyframe_points.insert(f, corr[bn][f][i], options={"FAST"})
        fc.update()
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
log("ElbowFixAction: %d fcurves x %d keys" % (len(ch.fcurves), len(frames)))
tr = arm.animation_data.nla_tracks.new()
tr.name = "ElbowFix"
st = tr.strips.new("ElbowFix_Strip", CS, act)
st.frame_start = CS
st.frame_end = CE
st.blend_type = "REPLACE"
st.extrapolation = "NOTHING"
st.influence = 1.0
log("NLA track ElbowFix: REPLACE %d-%d influence 1.0 extrapolation NOTHING" % (CS, CE))

# ---------------------------------------------------------------- 5. belly jiggle
sk = tsuyu.data.shape_keys
kb = sk.key_blocks
basis = np.array([v.co for v in kb[0].data], dtype=float)
bi = kb["BellyInflate"]
bi_delta = np.array([v.co for v in bi.data], dtype=float) - basis
bi_mag = np.linalg.norm(bi_delta, axis=1) * 1000.0
belly_idx = np.where(bi_mag > 0.1)[0]
max_mag = float(bi_mag[belly_idx].max())
scale = BELLY_MM / max_mag
log("BellyInflate: %d moved verts, max %.1f mm, scale %.5f -> BellyJiggle max %.1f mm" %
    (len(belly_idx), max_mag, scale, BELLY_MM))
if "BellyJiggle" in kb:
    bj = kb["BellyJiggle"]
else:
    bj = tsuyu.shape_key_add(name="BellyJiggle", from_mix=False)
bj.value = 0.0
for i in belly_idx:
    bj.data[int(i)].co = Vector(basis[int(i)] + bi_delta[int(i)] * scale)

# suit mirror (nearest-vertex, same pattern as the pelvic build)
suit_report = {"verts_transferred": 0}
if suit is not None and suit.data.shape_keys is not None:
    kd = KDTree(len(basis))
    for i, c in enumerate(basis):
        kd.insert(Vector(c), i)
    kd.balance()
    suit_basis = np.array([v.co for v in suit.data.shape_keys.key_blocks[0].data], dtype=float)
    belly_set = set(int(i) for i in belly_idx)
    co_map = {}
    for j, sc in enumerate(suit_basis):
        hit, hit_i, dist = kd.find(Vector(sc))
        if dist < 0.005 and hit_i in belly_set:
            d = bi_delta[hit_i] * scale
            if float(np.linalg.norm(d)) > 1e-6:
                co_map[j] = tuple(sc + d)
    if co_map:
        skb = (suit.data.shape_keys.key_blocks["BellyJiggle"] if "BellyJiggle" in suit.data.shape_keys.key_blocks
               else suit.shape_key_add(name="BellyJiggle", from_mix=False))
        for j, co in co_map.items():
            skb.data[j].co = Vector(co)
        skb.value = 0.0
        suit_report["verts_transferred"] = len(co_map)
    log("suit BellyJiggle mirror: %d verts" % suit_report["verts_transferred"])
else:
    log("suit BellyJiggle mirror SKIPPED (suit or its shape keys missing)")

# drivers (live, thrust clock, same env ramps as pelvic/breast jiggle)
def key_driver(obj, key_name, expression, var_names):
    skd = obj.data.shape_keys
    kbk = skd.key_blocks[key_name]
    if skd.animation_data:
        for d in list(skd.animation_data.drivers):
            if d.data_path == 'key_blocks["%s"].value' % key_name:
                skd.animation_data.drivers.remove(d)
    fc = kbk.driver_add("value")
    d = fc.driver
    d.type = "SCRIPTED"
    d.expression = expression
    for nm in var_names:
        var = d.variables.new()
        var.name = nm
        var.type = "SINGLE_PROP"
        t = var.targets[0]
        t.id_type = "OBJECT"
        t.id = arm
        t.data_path = 'pose.bones["properties"]["%s"]' % nm
    return fc

belly_expr = ("-life_enable*min(max((frame-%d)/17,0),1)*min(max((%d-frame)/13,0),1)"
              "*cos(2*pi*(frame-%.1f)/%.1f)" % (CS, CE, T0, T))
key_driver(tsuyu, "BellyJiggle", belly_expr, ["life_enable"])
if suit is not None and suit.data.shape_keys is not None and "BellyJiggle" in suit.data.shape_keys.key_blocks:
    key_driver(suit, "BellyJiggle", belly_expr, ["life_enable"])
log("BellyJiggle drivers installed: %s" % belly_expr)

# ---------------------------------------------------------------- 6. save + report
def count_action_fcurves(act):
    n = 0
    for layer in act.layers:
        for strip in layer.strips:
            if strip.type == "KEYFRAME":
                for cb in strip.channelbags:
                    n += len(cb.fcurves)
    return n

bpy.ops.wm.save_mainfile(filepath=OUT)
report = {
    "output_blend": OUT,
    "base_blend": LIFE,
    "window": [CS, CE],
    "forearm_2d": {"tracked": tracked_counts, "median3_fixes": fix_counts},
    "pole_twist_deg": {s: {"min": round(float(np.min(theta_stats[s])), 1),
                           "max": round(float(np.max(theta_stats[s])), 1),
                           "median": round(float(np.median(theta_stats[s])), 1)}
                       for s in ("L", "R")},
    "pole": {"away": POLE_AWAY, "out": POLE_OUT, "frame": "torso (spine.003 +Z/-cf + left-right)"},
    "elbow_fix_action": {"name": "ElbowFixAction", "fcurves": len(ch.fcurves), "keys_per_fcurve": len(frames),
                         "track": "ElbowFix", "blend": "REPLACE", "extrapolation": "NOTHING"},
    "belly": {"key": "BellyJiggle", "verts": int(len(belly_idx)), "belly_inflate_max_mm": round(max_mag, 1),
              "scale": round(scale, 5), "target_max_mm": BELLY_MM,
              "driver": belly_expr, "suit_mirror": suit_report},
    "shape_keys_tsuyu": len(tsuyu.data.shape_keys.key_blocks),
    "nla_tracks": [t.name for t in arm.animation_data.nla_tracks],
    "v7_action_fcurves": count_action_fcurves(bpy.data.actions[V7]),
}
json.dump(report, open(REPORT, "w"), indent=1)
log("SAVED %s" % OUT)
log("REPORT %s" % REPORT)
print("BUILD_ELBOW_BELLY DONE")
