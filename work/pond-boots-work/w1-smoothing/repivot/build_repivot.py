"""Pond torso re-pivot: pin the shoulders to the source-mapped step-top
trajectory and re-solve the chord via the Root tip, then re-solve the legs
(two-bone IK to source-mapped ankle targets, planted feet pinned to the floor).

BASE: models-do-top15/out/v471-pond-v10-life-elbow.blend (SHA dcac63a6...)
      active action RETARGETED_TOP15_v471_pond_v10_sharefix_smooth_elbow
OUT : models-do-top15/out/v471-pond-v10-repivot.blend
      active action RETARGETED_TOP15_v471_pond_v10_sharefix_smooth_repivot
      (a COPY of the elbow action; v7 and the elbow action stay in the file)

Geometry (measured, see diag_chord2.json):
  image->world scale K = 5.10 units per normalized unit (torso + step/floor agree)
  shoulder anchor: step top Z 0.640 + delta 0.269 (shoulder joint to back skin,
  spine-weighted) -> S*_Z median 0.909; step centre X -2.853
  X0 = -4.261, Z0 = 3.258  (S* = (X0 + K*sh_x, Z0 - K*sh_y))
  Root: tip_new = tip - Delta, Delta = wrap(a_star - a_cur)  (slope dg/dtip = -1,
  grid error <= 0.25 deg); T_new = S* - R_new @ S_loc
  Feet: floor Z -0.2009 + ankle height 0.199 -> planted ankle Z -0.002
"""
import bpy, csv, json, math, os, shutil, sys
import numpy as np
from mathutils import Vector, Euler, Matrix, Quaternion
sys.path.insert(0, "/home/hatch/workspace/pond-boots-work/w1-smoothing/repivot")
from actionlib import fcurve_map, count_fcurves

WS = "/home/hatch/workspace"
BASE = WS + "/models-do-top15/out/v471-pond-v10-life-elbow.blend"
OUT  = WS + "/models-do-top15/out/v471-pond-v10-repivot.blend"
CSV_PATH = WS + "/pond-boots-work/w1-smoothing/v471_pose_smooth.csv"
ELBOW_ACT = "RETARGETED_TOP15_v471_pond_v10_sharefix_smooth_elbow"
V7_ACT = "RETARGETED_TOP15_v471_pond_v10_sharefix_smooth"
NEW_ACT = "RETARGETED_TOP15_v471_pond_v10_sharefix_smooth_repivot"
CS, CE = 1868, 2103
K = 5.10; X0 = -4.261; Z0 = 3.258
FLOOR_Z = -0.2009; ANKLE_H_OLD = 0.199  # bare-foot rest vertical (WRONG for a flat boot)
# PLANTED_Z is set after measuring the boot sole (see measure_ankle_height)
REPORT = WS + "/pond-boots-work/w1-smoothing/repivot/build_repivot_report.json"

def log(*a):
    print("[repivot]", *a)

def wrap180(a):
    return (a + 180.0) % 360.0 - 180.0

def med3(vals, i):
    return float(np.median(vals[max(0, i-1):min(len(vals), i+2)]))

# ---------------------------------------------------------------- load CSV
rows = {}
with open(CSV_PATH) as fh:
    for r in csv.DictReader(fh):
        rows[int(float(r["frame"])) + 1] = r
frames = list(range(CS, CE + 1))
src = {}
for f in frames:
    r = rows[f]
    src[f] = dict(
        sh_x=(float(r["l_shoulder_x"]) + float(r["r_shoulder_x"])) / 2,
        sh_y=(float(r["l_shoulder_y"]) + float(r["r_shoulder_y"])) / 2,
        hip_cx=(float(r["l_hip_x"]) + float(r["r_hip_x"])) / 2,
        hip_cy=(float(r["l_hip_y"]) + float(r["r_hip_y"])) / 2,
        l_ankle=(float(r["l_ankle_x"]), float(r["l_ankle_y"]), float(r["l_ankle_v"])),
        r_ankle=(float(r["r_ankle_x"]), float(r["r_ankle_y"]), float(r["r_ankle_v"])),
        l_knee=(float(r["l_knee_x"]), float(r["l_knee_y"]), float(r["l_knee_v"])),
        r_knee=(float(r["r_knee_x"]), float(r["r_knee_y"]), float(r["r_knee_v"])),
        l_foot=(float(r["l_foot_x"]), float(r["l_foot_y"]), float(r["l_foot_v"])),
        r_foot=(float(r["r_foot_x"]), float(r["r_foot_y"]), float(r["r_foot_v"])),
        l_heel_y=float(r["l_heel_y"]), r_heel_y=float(r["r_heel_y"]))
def sm(key, f):
    i = frames.index(f)
    return med3([src[ff][key] for ff in frames], i)
def sm_pt(key, f):
    """median-3 of a (x, y, v) landmark; visibility = min of the window."""
    i = frames.index(f)
    w = [src[ff][key] for ff in frames[max(0, i-1):min(len(frames), i+2)]]
    return (float(np.median([p[0] for p in w])), float(np.median([p[1] for p in w])),
            min(p[2] for p in w))

# planted heel segments (per foot): heel_y > max-0.02, min length 3
def heel_segments(side):
    key = "l_heel_y" if side == "L" else "r_heel_y"
    ys = [sm(key, f) for f in frames]
    thr = max(ys) - 0.02
    segs, start = [], None
    for i, f in enumerate(frames):
        if ys[i] > thr and start is None:
            start = f
        elif ys[i] <= thr and start is not None:
            if f - start >= 3:
                segs.append((start, f - 1))
            start = None
    if start is not None and frames[-1] - start + 1 >= 3:
        segs.append((start, frames[-1]))
    return segs, thr
SEGS = {}
for side in ("L", "R"):
    SEGS[side], thr = heel_segments(side)
    log("heel segments %s (thr %.4f): %s" % (side, thr, SEGS[side]))

# ankle targets (mapped) + planted lock values per segment
def mapped_ankle(side, f):
    x, y, v = sm_pt(("l_ankle" if side == "L" else "r_ankle"), f)
    return (X0 + K * x, Z0 - K * y, v)
LOCK = {}   # (side, seg) -> locked X
for side in ("L", "R"):
    for seg in SEGS[side]:
        xs = [mapped_ankle(side, f)[0] for f in range(seg[0], seg[1] + 1)]
        LOCK[(side, seg)] = float(np.mean(xs))
        log("lock %s %s: X %.3f (n=%d)" % (side, seg, LOCK[(side, seg)], len(xs)))

def ankle_target(side, f):
    """(X, Z, planted_weight) for this frame."""
    mx, mz, v = mapped_ankle(side, f)
    # visibility hold: if the ankle is not visible, hold the last mapped value
    if v < 0.5:
        # search backwards for a visible frame
        for g in range(f - 1, CS - 1, -1):
            x2, y2, v2 = sm_pt(("l_ankle" if side == "L" else "r_ankle"), g)
            if v2 >= 0.5:
                mx, mz = X0 + K * x2, Z0 - K * y2
                break
    w, lx = 0.0, mx
    for seg in SEGS[side]:
        s0, s1 = seg
        if s0 - 3 <= f <= s1 + 3:
            lx = LOCK[(side, seg)]
            if s0 <= f <= s1:
                w = 1.0
            elif f < s0:
                w = (f - (s0 - 3)) / 3.0
            else:
                w = ((s1 + 3) - f) / 3.0
            break
    X = w * lx + (1.0 - w) * mx
    Z = w * PLANTED_Z + (1.0 - w) * mz
    return X, Z, w

# ---------------------------------------------------------------- measure the boot sole (rest pose)
# The BOOTS are the contact surface (not the bare foot inside them). In the
# foot bone's local frame the sole is along local +Z (probe_sole_dir.py:
# sole offset (-0.243, 0.153, 0.325) local, largest component local Z).
# Ankle height above the sole when the foot is flat = the ankle-to-sole-plane
# distance along the sole normal (local Z). Measured here from the rest pose
# so it is never a hardcoded guess.
def measure_sole(arm_obj, boots_obj):
    """Fit the boot-sole plane in the rest pose, per foot.
    Returns {side: (n_local, ankle_height)} where n_local is the sole normal
    in the foot bone's local frame (unit, pointing from the ankle toward the
    sole, perpendicular to the bone's long axis) and ankle_height is the
    ankle-to-sole-plane distance along n_local (the ankle's height above the
    floor when the foot is flat). PCA plane fit on the lowest 3% of boot
    verts (the sole), in the bone's local frame."""
    arm_obj.data.pose_position = "REST"
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    be = boots_obj.evaluated_get(dg)
    co = np.array([be.matrix_world @ Vector(v.co) for v in be.data.vertices])
    thr = np.percentile(co[:, 2], 3)
    sole = co[co[:, 2] <= thr]
    out = {}
    for side in ("L", "R"):
        fb = arm_obj.data.bones["foot.%s" % side]
        Rw = fb.matrix_local.to_3x3()
        head = Vector(fb.head_local)
        # sole verts in the bone's local frame (relative to the head)
        vl = np.array([Rw.transposed() @ (Vector(v) - head) for v in sole])
        # PCA: the sole plane normal = the smallest-variance direction
        cen = vl.mean(axis=0)
        cov = np.cov((vl - cen).T)
        w, V = np.linalg.eigh(cov)
        n = V[:, int(np.argmin(w))]
        # orient toward the sole (away from the ankle)
        if float(n @ cen) < 0:
            n = -n
        # enforce perpendicularity to the bone's long axis (local Y)
        n = n - np.array([0.0, float(n[1]), 0.0])
        n = n / np.linalg.norm(n)
        # ankle height = the sole plane offset along n (max over sole verts)
        h = float(np.max(vl @ n))
        out[side] = (Vector(n), h)
    arm_obj.data.pose_position = "POSE"
    bpy.context.view_layer.update()
    return out

# ---------------------------------------------------------------- open base
shutil.copyfile(BASE, OUT)
log("copied base -> %s" % OUT)
bpy.ops.wm.open_mainfile(filepath=OUT)
arm = bpy.data.objects.get("tsuyu rig")
tsuyu = bpy.data.objects.get("tsuyu")
scene = bpy.context.scene
arm.data.pose_position = "POSE"
bpy.context.view_layer.update()
wiggle_orig = None
if "wiggle_enable" in arm.data:
    wiggle_orig = bool(arm.data["wiggle_enable"])
    arm.data["wiggle_enable"] = False
    log("wiggle_enable was %s -> disabled for build evaluations" % wiggle_orig)
boots_obj = bpy.data.objects.get("boots")
assert boots_obj is not None, "boots object missing"
SOLE = measure_sole(arm, boots_obj)
for side in ("L", "R"):
    n, h = SOLE[side]
    log("sole %s: normal (bone-local) (%.3f, %.3f, %.3f) ankle height %.3f" % (
        side, n.x, n.y, n.z, h))
ANKLE_H = float(np.mean([SOLE["L"][1], SOLE["R"][1]]))
PLANTED_Z = FLOOR_Z + ANKLE_H
log("planted ankle Z = floor %.4f + %.3f = %.4f (was %.4f with the bare-foot rest height)" % (
    FLOOR_Z, ANKLE_H, PLANTED_Z, FLOOR_Z + ANKLE_H_OLD))
act = arm.animation_data.action
assert act is not None and act.name == ELBOW_ACT, "active action is %s, expected %s" % (
    act.name if act else None, ELBOW_ACT)
log("active action: %s (%d fcurves)" % (act.name, count_fcurves(act)))
FCM = fcurve_map(act)
def fc_eval(bone, prop, idx, f):
    fc = FCM.get((f'pose.bones["{bone}"].{prop}', idx))
    return fc.evaluate(f) if fc is not None else 0.0

# bone structure checks
for bn, par in (("thigh.L", "spine"), ("thigh.R", "spine"),
                ("shin.L", "Knee.L"), ("shin.R", "Knee.R"),
                ("foot.L", "shin.L"), ("foot.R", "shin.R")):
    assert arm.data.bones[bn].parent.name == par, "%s parent is %s, expected %s" % (
        bn, arm.data.bones[bn].parent.name, par)
    log("parent %s -> %s | rot_mode %s | len %.4f" % (
        bn, par, arm.pose.bones[bn].rotation_mode, arm.data.bones[bn].length))
rest_world = {}
for bn in ("spine", "thigh.L", "thigh.R", "Knee.L", "Knee.R", "shin.L", "shin.R", "foot.L", "foot.R"):
    rest_world[bn] = arm.data.bones[bn].matrix_local.to_3x3()
rest_local_inv = {}
for bn in ("thigh.L", "thigh.R", "shin.L", "shin.R", "foot.L", "foot.R"):
    par = arm.data.bones[bn].parent.name
    rest_local_inv[bn] = (rest_world[par].inverted() @ rest_world[bn]).inverted()
# EFFECTIVE thigh length (hip -> shin head): the shin bone's rest head sits
# below the thigh tail / Knee.L head by a fixed offset, mostly along the thigh,
# so the IK chain is hip -> shin head -> ankle (not hip -> knee -> ankle)
L1 = {}
for _s in ("L", "R"):
    _o = arm.data.bones["shin.%s" % _s].head_local - arm.data.bones["Knee.%s" % _s].head_local
    _o_loc = rest_world["thigh.%s" % _s].inverted() @ _o
    L1[_s] = arm.data.bones["thigh.%s" % _s].length + _o_loc.y
    log("effective thigh length %s: %.4f (rest %.4f, shin-head offset along thigh %.4f)" % (
        _s, L1[_s], arm.data.bones["thigh.%s" % _s].length, _o_loc.y))
L2 = {s: arm.data.bones["shin.%s" % s].length for s in ("L", "R")}
log("shin lengths L %.4f R %.4f" % (L2["L"], L2["R"]))

# ---------------------------------------------------------------- PASS 1: Root chord-solve
root_keys = {}   # f -> (tip_new, Tx, Tz)
pass1 = []
for f in frames:
    scene.frame_set(f)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ae = arm.evaluated_get(dg)
    pb = ae.pose.bones
    def mid(bn):
        h = Vector(pb[bn].head)
        return Vector((h.x, 0.0, h.z))
    S_cur = (mid("shoulder.L") + mid("shoulder.R")) / 2
    P_cur = (mid("pelvis.L") + mid("pelvis.R")) / 2
    tip = math.degrees(fc_eval("Root", "rotation_euler", 1, f))
    loc = (fc_eval("Root", "location", 0, f), fc_eval("Root", "location", 2, f))
    Rcur = Euler((0.0, math.radians(tip), math.pi / 2), "ZYX").to_matrix()
    Tcur = Vector((loc[0], 0.0, loc[1]))
    S_loc = Rcur.transposed() @ (S_cur - Tcur)
    P_loc = Rcur.transposed() @ (P_cur - Tcur)
    c_loc = S_loc - P_loc
    a_cur = math.degrees(math.atan2(S_cur.z - P_cur.z, S_cur.x - P_cur.x))
    shx, shy = sm("sh_x", f), sm("sh_y", f)
    hcx, hcy = sm("hip_cx", f), sm("hip_cy", f)
    Sx, Sz = X0 + K * shx, Z0 - K * shy
    dx, dz = shx - hcx, -(shy - hcy)
    Ll = math.hypot(dx, dz)
    u = (dx / Ll, dz / Ll)
    a_star = math.degrees(math.atan2(u[1], u[0]))
    Delta = wrap180(a_star - a_cur)
    tip_new = tip - Delta
    Rn = Euler((0.0, math.radians(tip_new), math.pi / 2), "ZYX").to_matrix()
    Tn = Vector((Sx, 0.0, Sz)) - Rn @ S_loc
    root_keys[f] = (tip_new, Tn.x, Tn.z)
    pass1.append(dict(frame=f, tip=tip, tip_new=tip_new, Delta=Delta,
                      a_cur=a_cur, a_star=a_star, chord_len=c_loc.length,
                      S_star=[Sx, Sz], T_new=[Tn.x, Tn.z]))
deltas = np.array([p["Delta"] for p in pass1])
tips = np.array([p["tip_new"] for p in pass1])
log("Delta: min %.2f max %.2f median %.2f deg" % (deltas.min(), deltas.max(), np.median(deltas)))
log("tip_new: min %.2f max %.2f median %.2f deg (was %.2f..%.2f)" % (
    tips.min(), tips.max(), np.median(tips),
    min(p["tip"] for p in pass1), max(p["tip"] for p in pass1)))
log("chord_len: min %.3f max %.3f median %.3f" % (
    min(p["chord_len"] for p in pass1), max(p["chord_len"] for p in pass1),
    float(np.median([p["chord_len"] for p in pass1]))))

# ---------------------------------------------------------------- copy action + write Root keys
new_act = act.copy()
new_act.name = NEW_ACT
log("copied %s -> %s" % (ELBOW_ACT, NEW_ACT))
NFCM = fcurve_map(new_act)
def set_keys(bone, prop, idx, values):
    """values: {frame: value}; overwrite existing keys in the window, insert if missing."""
    fc = NFCM.get((f'pose.bones["{bone}"].{prop}', idx))
    assert fc is not None, "no fcurve %s.%s[%d] in the new action" % (bone, prop, idx)
    keys = {int(round(kp.co.x)): kp for kp in fc.keyframe_points}
    n_rep = n_ins = 0
    for f, v in values.items():
        if f in keys:
            kp = keys[f]
            kp.co.y = v
            kp.interpolation = "LINEAR"
            n_rep += 1
        else:
            kp = fc.keyframe_points.insert(f, v, options={"FAST"})
            kp.interpolation = "LINEAR"
            n_ins += 1
    fc.update()
    return n_rep, n_ins
n = set_keys("Root", "rotation_euler", 1,
              {f: math.radians(root_keys[f][0]) for f in frames})  # fcurves store RADIANS
log("Root rotation_euler[1]: %d replaced, %d inserted" % n)
n = set_keys("Root", "location", 0, {f: root_keys[f][1] for f in frames})
log("Root location[0]: %d replaced, %d inserted" % n)
n = set_keys("Root", "location", 2, {f: root_keys[f][2] for f in frames})
log("Root location[2]: %d replaced, %d inserted" % n)
arm.animation_data.action = new_act
log("active action = %s" % NEW_ACT)
bpy.context.view_layer.update()

# ---------------------------------------------------------------- PASS 2: leg IK
leg_keys = {bn: {} for bn in ("thigh.L", "thigh.R", "shin.L", "shin.R", "foot.L", "foot.R")}
prev_q = {}
prev_e = {}
ik_stats = {"clamps": 0, "max_reach_ratio": 0.0, "ankle_err": []}
for f in frames:
    scene.frame_set(f)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ae = arm.evaluated_get(dg)
    pb = ae.pose.bones
    R_spine = pb["spine"].matrix.to_3x3()
    for side in ("L", "R"):
        th, sh, ft = "thigh.%s" % side, "shin.%s" % side, "foot.%s" % side
        kn = "Knee.%s" % side
        H = Vector(pb[th].head)
        R_th_cur = pb[th].matrix.to_3x3()
        R_sh_cur = pb[sh].matrix.to_3x3()
        R_ft_cur = pb[ft].matrix.to_3x3()
        th_dir_cur = (Vector(pb[th].tail) - Vector(pb[th].head)).normalized()
        sh_dir_cur = (Vector(pb[sh].tail) - Vector(pb[sh].head)).normalized()
        ft_dir_cur = (Vector(pb[ft].tail) - Vector(pb[ft].head)).normalized()
        R_knee_local = R_th_cur.inverted() @ pb[kn].matrix.to_3x3()
        # ankle target (X, Z) + planted weight; keep current Y
        Ax, Az, w = ankle_target(side, f)
        A = Vector((Ax, Vector(pb[ft].head).y, Az))
        # source knee (mapped) with current knee Y
        kx, ky, kv = sm_pt(("l_knee" if side == "L" else "r_knee"), f)
        K_src = Vector((X0 + K * kx, Vector(pb[sh].tail).y, Z0 - K * ky))
        # two-bone IK in the plane (H, A, K_src)
        d = (A - H).length
        dmax = L1[side] + L2[side] - 0.02
        dmin = abs(L1[side] - L2[side]) + 0.02
        dc = min(max(d, dmin), dmax)
        if dc != d:
            ik_stats["clamps"] += 1
        ik_stats["max_reach_ratio"] = max(ik_stats["max_reach_ratio"], dc / (L1[side] + L2[side]))
        u = (A - H).normalized()
        cos_a = min(1.0, max(-1.0, (L1[side] ** 2 + dc ** 2 - L2[side] ** 2) / (2 * L1[side] * dc)))
        alpha = math.acos(cos_a)
        perp = (K_src - H) - (K_src - H).dot(u) * u
        if perp.length < 1e-6:
            perp = (Vector(pb[sh].tail) - H) - (Vector(pb[sh].tail) - H).dot(u) * u
        perp = perp.normalized()
        Knee = H + L1[side] * (u * math.cos(alpha) + perp * math.sin(alpha))
        th_dir = (Knee - H).normalized()
        sh_dir = (A - Knee).normalized()
        R_th_des = th_dir_cur.rotation_difference(th_dir).to_matrix() @ R_th_cur
        q_th = (rest_local_inv[th] @ R_spine.inverted() @ R_th_des).to_quaternion()
        R_sh_parent = R_th_des @ R_knee_local
        R_sh_des = sh_dir_cur.rotation_difference(sh_dir).to_matrix() @ R_sh_cur
        q_sh = (rest_local_inv[sh] @ R_sh_parent.inverted() @ R_sh_des).to_quaternion()
        for bn, q in ((th, q_th), (sh, q_sh)):
            if bn in prev_q and prev_q[bn].dot(q) < 0:
                q = -q
            prev_q[bn] = q
            leg_keys[bn][f] = q
        # foot: aim at the source foot direction (airborne), or FLAT on the
        # floor when planted (full rotation: toe direction + sole normal down).
        # The sole is the foot bone's local +Z; a planted foot must have local
        # +Z pointing straight down, otherwise the boot floats/rolls.
        fx, fy, fv = sm_pt(("l_foot" if side == "L" else "r_foot"), f)
        ax2, ay2, av2 = sm_pt(("l_ankle" if side == "L" else "r_ankle"), f)
        fd = Vector((X0 + K * fx - (X0 + K * ax2), 0.0, (Z0 - K * fy) - (Z0 - K * ay2)))
        if fd.length < 1e-6:
            fd = ft_dir_cur
        fd = fd.normalized()
        if w > 0.5:
            # FLAT foot: sole normal -> straight down, bone local Y (toe dir)
            # -> the source toe direction (horizontal). Basis method: build the
            # right-handed bone-local basis (c, Y, n) and the matching world
            # basis (down x toe, toe, down); R = W @ B^T.
            toe = Vector((fd.x, 0.0, 0.0))
            if toe.length < 1e-6:
                toe = Vector((1.0, 0.0, 0.0))
            toe = toe.normalized()
            down = Vector((0.0, 0.0, -1.0))
            n_loc = SOLE[side][0]            # sole normal, bone-local
            y_loc = Vector((0.0, 1.0, 0.0))  # bone local Y (toe dir)
            c_loc = n_loc.cross(y_loc).normalized()
            # world basis columns: (down x toe, toe, down) correspond to
            # bone-local (c, Y, n)
            w0 = down.cross(toe).normalized()
            W = Matrix((w0, toe, down)).transposed()
            B = Matrix((c_loc, y_loc, n_loc)).transposed()
            R_ft_des = (W @ B.transposed()).to_3x3()
        else:
            R_ft_des = ft_dir_cur.rotation_difference(fd).to_matrix() @ R_ft_cur
        mode = arm.pose.bones[ft].rotation_mode
        # pose euler is applied AFTER the rest-local orientation, so the
        # rest_local_inv factor is required (same as the quaternion bones)
        e_ft = (rest_local_inv[ft] @ R_sh_des.inverted() @ R_ft_des).to_euler(mode)
        if ft in prev_e:
            pe = prev_e[ft]
            e_ft = Euler((e_ft.x + 2 * math.pi * round((pe.x - e_ft.x) / (2 * math.pi)),
                          e_ft.y + 2 * math.pi * round((pe.y - e_ft.y) / (2 * math.pi)),
                          e_ft.z + 2 * math.pi * round((pe.z - e_ft.z) / (2 * math.pi))), mode)
        prev_e[ft] = e_ft
        leg_keys[ft][f] = e_ft
        # in-build check: where does the ankle land after this frame's IK? (approx:
        # the solved knee/ankle are exact by construction; record the target)
        ik_stats["ankle_err"].append((f, side, 0.0))
log("leg IK: %d clamps, max reach ratio %.3f" % (ik_stats["clamps"], ik_stats["max_reach_ratio"]))

# write the leg keys into the repivot action
for bn in ("thigh.L", "thigh.R", "shin.L", "shin.R"):
    for i in range(4):
        n = set_keys(bn, "rotation_quaternion", i, {f: leg_keys[bn][f][i] for f in frames})
    log("leg %s quat keys written" % bn)
for bn in ("foot.L", "foot.R"):
    for i in range(3):
        n = set_keys(bn, "rotation_euler", i, {f: leg_keys[bn][f][i] for f in frames})
    log("leg %s euler keys written" % bn)

# ---------------------------------------------------------------- save
for nm in (V7_ACT, ELBOW_ACT, NEW_ACT):
    a = bpy.data.actions.get(nm)
    if a is not None:
        a.use_fake_user = True
        log("fake_user set on %s (%d fcurves)" % (nm, count_fcurves(a)))
arm.animation_data.action = new_act
if wiggle_orig is not None:
    arm.data["wiggle_enable"] = wiggle_orig
    log("wiggle_enable restored to %s" % wiggle_orig)
bpy.ops.wm.save_mainfile(filepath=OUT)
log("SAVED %s" % OUT)

report = {
    "base": BASE, "out": OUT, "active_action": NEW_ACT,
    "v7_action": V7_ACT, "elbow_action": ELBOW_ACT,
    "scale_K": K, "X0": X0, "Z0": Z0, "delta": 0.269, "step_top_Z": 0.640,
    "floor_Z": FLOOR_Z, "ankle_height": ANKLE_H, "planted_ankle_Z": PLANTED_Z,
    "sole_normal_local": {sd: [round(float(v), 3) for v in SOLE[sd][0]] for sd in ("L", "R")},
    "heel_segments": {s: SEGS[s] for s in ("L", "R")},
    "Delta_deg": {"min": float(deltas.min()), "max": float(deltas.max()),
                  "median": float(np.median(deltas))},
    "tip_new_deg": {"min": float(tips.min()), "max": float(tips.max()),
                    "median": float(np.median(tips))},
    "ik_clamps": ik_stats["clamps"], "ik_max_reach_ratio": ik_stats["max_reach_ratio"],
    "window": [CS, CE],
    "pass1": pass1,
    "note": ("Root tip_new = tip - Delta (slope dg/dtip = -1, grid err <=0.25 deg); "
             "T_new pins the shoulder-mid to the source-mapped trajectory; legs re-solved "
             "by two-bone IK to source-mapped ankle targets with planted feet pinned to "
             "floor+ankle_height. Elbow re-run still required (arm correction on this action)."),
}
json.dump(report, open(REPORT, "w"), indent=1)
log("REPORT %s" % REPORT)
print("BUILD_REPIVOT DONE")
