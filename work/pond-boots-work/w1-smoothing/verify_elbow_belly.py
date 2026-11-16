"""Verification of the ELBOW blend (elbow fix + belly jiggle on the life base).
Read-only (no save). Writes verify_elbow_belly_report.json.
Checks:
 1. Elbow per frame (all 236): side vs chest forward (target 130-170 deg, bar >90),
    interior angle vs the source 2D interior, forearm image-plane direction vs
    the filtered source 2D forearm angle, S->W image-plane direction vs source,
    smoothness (max frame-to-frame change).
 2. Leak check: elbow at f1867/f2104 (outside the strip) identical with the
    ElbowFix track muted vs active (extrapolation NOTHING must not leak).
 3. Belly jiggle: driver value at rest/peak frames + evaluated-mesh displacement
    at a thrust peak (driver ON vs BellyJiggle driver muted), max/median/p90.
 4. Muscle drivers (BicepBulge_L must now VARY - it saturated at 1.0 constant
    when the L elbow was always bent >76 deg).
 5. Sit-up spot check + face keys present.
 6. Pelvic gates re-measured (rest + f1868 <= 0.5 mm, true jiggle 1-4 mm,
    presets) - same methods as verify_refined.py.
 7. Integrity: v7 fcurves 371, NLA tracks, shape keys 86, breast/hair strip intact.
 8. Floor assessment: torso Z per frame (output blend) vs the source CSV
    shoulder/hip y - is the back bob in the source or a retarget artifact?
Run: blender -b <elbow-blend> --python verify_elbow_belly.py
"""
import bpy, csv, json, math
import numpy as np
from mathutils import Quaternion, Vector

OUT_JSON = "/home/hatch/workspace/pond-boots-work/w1-smoothing/verify_elbow_belly_report.json"
CSV_PATH = "/home/hatch/workspace/pond-boots-work/w1-smoothing/v471_pose_smooth.csv"
W = "/home/hatch/workspace/pond-boots-work/labia-realism/build"
probe = json.load(open(W + "/probe_pond_pelvis.json"))
tsuyu_probe = probe["original_probe"]["meshes"]["tsuyu"]
tsuyu = bpy.data.objects.get("tsuyu")
suit = bpy.data.objects.get("suit")
arm = bpy.data.objects.get("tsuyu rig")
scene = bpy.context.scene
me = tsuyu.data
kb = me.shape_keys.key_blocks
kb_map = {k.name: k for k in kb}
basis = np.array([v.co for v in kb[0].data], dtype=float)
labia_idx = np.array([v["i"] for v in tsuyu_probe["PussySpread_deltas"]["verts"]])
anus_idx = np.array([v["i"] for v in tsuyu_probe["AnusSpread_deltas"]["verts"]])
V7_ACTION = "RETARGETED_TOP15_v471_pond_v10_sharefix_smooth"
ACTIVE_ACTION = "RETARGETED_TOP15_v471_pond_v10_sharefix_smooth_elbow"
F_START, F_END = 1868, 2103
CLIP = list(range(F_START, F_END + 1))
WIG02 = ["WIG_Labium_L_02", "WIG_Labium_R_02", "WIG_Perianal_L_02", "WIG_Perianal_R_02"]
TH_MAX = 0.10
PERIOD = 51.7
TH_PEAKS = [1902, 1956, 2004, 2057]
rep = {}

def log(msg):
    print("ELBOW_VERIFY " + msg)

# ---------------------------------------------------------------- CSV + filtered angles
rows = {}
with open(CSV_PATH) as fh:
    for r in csv.DictReader(fh):
        rows[int(float(r["frame"])) + 1] = r

def seg_angle(x1, y1, x2, y2):
    return math.atan2(x2 - x1, y2 - y1)

def wrap_pi(a):
    return (a + math.pi) % (2.0 * math.pi) - math.pi

def unwrap(vals):
    out = [vals[0]]
    for v in vals[1:]:
        out.append(out[-1] + wrap_pi(v - out[-1]))
    return out

def filt_series(vals):
    uw = unwrap(vals)
    filt = list(uw)
    for i in range(1, len(uw) - 1):
        m = sorted((uw[i - 1], uw[i], uw[i + 1]))[1]
        if abs(wrap_pi(uw[i] - m)) > 0.15:
            filt[i] = m
    return filt

fa2d, sw2d, src_interior = {}, {}, {}
for side, pre in (("L", "l"), ("R", "r")):
    fa_vals, sw_vals, in_vals = [], [], []
    for f in CLIP:
        r = rows[f]
        fa_vals.append(seg_angle(float(r["%s_elbow_x" % pre]), float(r["%s_elbow_y" % pre]),
                                 float(r["%s_wrist_x" % pre]), float(r["%s_wrist_y" % pre])))
        sw_vals.append(seg_angle(float(r["%s_shoulder_x" % pre]), float(r["%s_shoulder_y" % pre]),
                                 float(r["%s_wrist_x" % pre]), float(r["%s_wrist_y" % pre])))
        v1 = np.array([float(r["%s_shoulder_x" % pre]) - float(r["%s_elbow_x" % pre]),
                       float(r["%s_shoulder_y" % pre]) - float(r["%s_elbow_y" % pre])])
        v2 = np.array([float(r["%s_wrist_x" % pre]) - float(r["%s_elbow_x" % pre]),
                       float(r["%s_wrist_y" % pre]) - float(r["%s_elbow_y" % pre])])
        c = float(np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2)))
        in_vals.append(math.degrees(math.acos(max(-1.0, min(1.0, c)))))
    fa2d[side] = {f: v for f, v in zip(CLIP, filt_series(fa_vals))}
    sw2d[side] = {f: v for f, v in zip(CLIP, filt_series(sw_vals))}
    src_interior[side] = {f: v for f, v in zip(CLIP, in_vals)}

# ---------------------------------------------------------------- eval dup (Mask removed)
dup = tsuyu.copy()
dup.data = tsuyu.data
dup.name = "tsuyu_eval_dup"
bpy.context.collection.objects.link(dup)
for mod in list(dup.modifiers):
    if mod.type == 'MASK':
        dup.modifiers.remove(mod)
bpy.context.view_layer.update()

# ---------------------------------------------------------------- 1. elbow per frame
arm.data.pose_position = "POSE"
arm.animation_data.action = bpy.data.actions.get(ACTIVE_ACTION)
elbow = {"L": [], "R": []}
torso_z = []
for f in CLIP:
    scene.frame_set(f)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ae = arm.evaluated_get(dg)
    cf = ae.pose.bones["spine.003"].matrix.to_3x3() @ Vector((0.0, 0.0, 1.0))
    for side in ("L", "R"):
        ua = ae.pose.bones["upper_arm.%s" % side]
        fa = ae.pose.bones["forearm.%s" % side]
        S, E, Wp = Vector(ua.head), Vector(fa.head), Vector(fa.tail)
        sw = Wp - S
        se = E - S
        t = max(0.0, min(1.0, se.dot(sw) / sw.length_squared)) if sw.length_squared > 0 else 0.0
        closest = S + t * sw
        p = E - closest
        ph = p.normalized() if p.length > 1e-9 else Vector((0, 0, 0))
        side_deg = math.degrees(ph.angle(cf)) if p.length > 1e-9 else 0.0
        v1 = S - E
        v2 = Wp - E
        interior = math.degrees(v1.angle(v2))
        fad = (Wp - E).normalized()
        fa_ang = math.atan2(fad.x, -fad.z)
        fa_err = abs(math.degrees(wrap_pi(fa_ang - fa2d[side][f])))
        swd = (Wp - S).normalized()
        sw_ang = math.atan2(swd.x, -swd.z)
        sw_err = abs(math.degrees(wrap_pi(sw_ang - sw2d[side][f])))
        elbow[side].append({"f": f, "side_deg": round(side_deg, 1),
                            "interior": round(interior, 1),
                            "src_interior": round(src_interior[side][f], 1),
                            "fa_err_deg": round(fa_err, 1),
                            "sw_err_deg": round(sw_err, 1),
                            "perp_mm": round(p.length * 1000.0, 1),
                            "ph": [round(v, 3) for v in ph]})
    pl = ae.pose.bones["pelvis.L"].head
    pr = ae.pose.bones["pelvis.R"].head
    sp = ae.pose.bones["spine.005"].head
    shl = ae.pose.bones["upper_arm.L"].head
    shr = ae.pose.bones["upper_arm.R"].head
    torso_z.append({"f": f, "pelvis_z": round(float((pl.z + pr.z) / 2), 3),
                    "spine005_z": round(float(sp.z), 3),
                    "shoulder_z": round(float((shl.z + shr.z) / 2), 3)})
for side in ("L", "R"):
    sd = np.array([e["side_deg"] for e in elbow[side]])
    it = np.array([e["interior"] for e in elbow[side]])
    si = np.array([e["src_interior"] for e in elbow[side]])
    fe = np.array([e["fa_err_deg"] for e in elbow[side]])
    se = np.array([e["sw_err_deg"] for e in elbow[side]])
    # smoothness: frame-to-frame change in the elbow offset direction + interior
    phs = [np.array(e["ph"]) for e in elbow[side]]
    dph = [math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(phs[i], phs[i + 1])))))) for i in range(len(phs) - 1)]
    dint = [abs(it[i + 1] - it[i]) for i in range(len(it) - 1)]
    log("ELBOW %s: side vs chest-forward min %.1f med %.1f max %.1f | frames <90 deg: %d | outside 130-170: %d" %
        (side, sd.min(), np.median(sd), sd.max(), int((sd < 90).sum()), int(((sd < 130) | (sd > 170)).sum())))
    log("ELBOW %s: interior med %.1f (src med %.1f) med|diff| %.1f | forearm dir err med %.1f p90 %.1f | S->W dir err med %.1f p90 %.1f" %
        (side, np.median(it), np.median(si), np.median(np.abs(it - si)), np.median(fe), np.percentile(fe, 90),
         np.median(se), np.percentile(se, 90)))
    log("ELBOW %s: smoothness max d(offset dir) %.1f deg/frame, max d(interior) %.1f deg/frame" %
        (side, max(dph), max(dint)))
    rep["elbow_%s" % side] = {
        "side_deg": {"min": round(float(sd.min()), 1), "median": round(float(np.median(sd)), 1),
                     "max": round(float(sd.max()), 1), "frames_below_90": int((sd < 90).sum()),
                     "frames_outside_130_170": int(((sd < 130) | (sd > 170)).sum())},
        "interior": {"median": round(float(np.median(it)), 1), "src_median": round(float(np.median(si)), 1),
                     "median_abs_diff": round(float(np.median(np.abs(it - si))), 1)},
        "forearm_dir_err_deg": {"median": round(float(np.median(fe)), 1), "p90": round(float(np.percentile(fe, 90)), 1)},
        "sw_dir_err_deg": {"median": round(float(np.median(se)), 1), "p90": round(float(np.percentile(se, 90)), 1)},
        "smoothness": {"max_d_offset_dir_deg": round(max(dph), 1), "max_d_interior_deg": round(max(dint), 1)}}
rep["elbow_frames"] = elbow

# ---------------------------------------------------------------- 2. window boundary check
# The correction lives in the active action (a v7 copy) ONLY inside f1868-2103.
# Outside the window the new action must be v7-exact: measure the elbow at
# f1867/f2104 with the new action active vs the ORIGINAL v7 action active.
def elbow_side_interior_at(fr):
    # force a real re-evaluation (visit another frame first) - switching the
    # active action alone does not always invalidate the depsgraph cache
    scene.frame_set(fr + 1)
    bpy.context.view_layer.update()
    scene.frame_set(fr)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ae = arm.evaluated_get(dg)
    cf = ae.pose.bones["spine.003"].matrix.to_3x3() @ Vector((0.0, 0.0, 1.0))
    out = {}
    for side in ("L", "R"):
        ua = ae.pose.bones["upper_arm.%s" % side]
        fa = ae.pose.bones["forearm.%s" % side]
        S, E, Wp = Vector(ua.head), Vector(fa.head), Vector(fa.tail)
        sw = Wp - S
        se = E - S
        t = max(0.0, min(1.0, se.dot(sw) / sw.length_squared)) if sw.length_squared > 0 else 0.0
        p = E - (S + t * sw)
        side_deg = round(math.degrees(p.normalized().angle(cf)), 1) if p.length > 1e-9 else 0.0
        interior = round(math.degrees((S - E).angle(Wp - E)), 1)
        out[side] = {"side": side_deg, "interior": interior}
    return out
arm.animation_data.action = bpy.data.actions.get(ACTIVE_ACTION)
bound_new = {f: elbow_side_interior_at(f) for f in (1867, 2104)}
arm.animation_data.action = bpy.data.actions.get(V7_ACTION)
bound_v7 = {f: elbow_side_interior_at(f) for f in (1867, 2104)}
arm.animation_data.action = bpy.data.actions.get(ACTIVE_ACTION)
log("BOUNDARY f1867 new-action %s vs v7 %s | f2104 new-action %s vs v7 %s (must match: correction is window-only)" %
    (bound_new[1867], bound_v7[1867], bound_new[2104], bound_v7[2104]))
rep["boundary_check"] = {"f1867_new": bound_new[1867], "f1867_v7": bound_v7[1867],
                         "f2104_new": bound_new[2104], "f2104_v7": bound_v7[2104],
                         "identical": bound_new == bound_v7}

# ---------------------------------------------------------------- 3. belly jiggle
belly_key = kb_map.get("BellyJiggle")
belly_vals = {}
for fr in (1868, 1885, 1902, 1954, 2005, 2057, 2090, 2103):
    scene.frame_set(fr)
    bpy.context.view_layer.update()
    belly_vals[fr] = round(belly_key.value, 3)
log("BELLY driver value: %s (expect 0 at 1868/2103, -1 at peaks 1902/1954/2005/2057)" % belly_vals)
bi_delta = np.array([v.co for v in kb_map["BellyInflate"].data], dtype=float) - basis
bi_mag = np.linalg.norm(bi_delta, axis=1) * 1000.0
belly_idx = np.where(bi_mag > 0.1)[0]

def belly_mesh_coords(fr):
    # force a real re-evaluation (visit another frame first) so a driver
    # mute/unmute is not read back stale
    scene.frame_set(fr + 1)
    bpy.context.view_layer.update()
    scene.frame_set(fr)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    obj_eval = dup.evaluated_get(dg)
    return np.array([v.co for v in obj_eval.data.vertices]) * 1000.0

# evaluated-mesh displacement at f1902, driver ON vs BellyJiggle driver muted.
# Two guards (both learned the hard way):
#  - disable the Wiggle sim during the measurement: the evaluated mesh is NOT
#    deterministic across evaluations with it on (ON-vs-ON-again differed by
#    up to 98 mm on chest verts), which swamps the 3 mm belly signal.
#  - measure the STOMACH only (BellyInflate verts with mesh Z < 2.6): the
#    upper BellyInflate region (Z 2.67-2.88, lower chest) is where the
#    evaluation noise concentrates; the max BellyJiggle vert (Z 2.493) is
#    inside the stomach set.
sc_wig, arm_wig = scene.wiggle_enable, arm.wiggle_enable
scene.wiggle_enable = False
arm.wiggle_enable = False
stomach_idx = belly_idx[basis[belly_idx, 2] < 2.6]
co_on = belly_mesh_coords(1902)
sk_ad = me.shape_keys.animation_data
belly_drv = None
for drv in sk_ad.drivers:
    if drv.data_path == 'key_blocks["BellyJiggle"].value':
        belly_drv = drv
belly_drv.mute = True
belly_key.value = 0.0
co_off = belly_mesh_coords(1902)
belly_drv.mute = False
bpy.context.view_layer.update()
disp = np.linalg.norm(co_on[stomach_idx] - co_off[stomach_idx], axis=1)
log("BELLY mesh disp at f1902 (driver ON vs muted, Wiggle off, stomach Z<2.6): max %.3f mm p90 %.3f median %.3f (bar 1-4, n=%d)" %
    (disp.max(), np.percentile(disp, 90), np.median(disp), len(stomach_idx)))
# determinism check: ON-vs-ON-again with Wiggle still off (should be ~0)
co_on2 = belly_mesh_coords(1902)
disp2 = np.linalg.norm(co_on[stomach_idx] - co_on2[stomach_idx], axis=1)
log("BELLY determinism (ON vs ON again, Wiggle off): max %.3f mm (should be ~0)" % disp2.max())
scene.wiggle_enable, arm.wiggle_enable = sc_wig, arm_wig
bpy.context.view_layer.update()
suit_key = suit.data.shape_keys.key_blocks.get("BellyJiggle") if suit.data.shape_keys else None
suit_val = None
if suit_key is not None:
    scene.frame_set(1902)
    bpy.context.view_layer.update()
    suit_val = round(suit_key.value, 3)
    log("BELLY suit key value at f1902: %s" % suit_val)
rep["belly"] = {"driver_values": belly_vals,
                "mesh_disp_mm": {"max": round(float(disp.max()), 3),
                                 "p90": round(float(np.percentile(disp, 90)), 3),
                                 "median": round(float(np.median(disp)), 3),
                                 "verts": int(len(stomach_idx)),
                                 "belly_verts_total": int(len(belly_idx))},
                "determinism_on_vs_on_again_max_mm": round(float(disp2.max()), 3),
                "suit_key_value_f1902": suit_val}

# ---------------------------------------------------------------- 4. muscle drivers
if sk_ad:
    for drv in sk_ad.drivers:
        drv.mute = False
muscle = ["BicepBulge_L", "BicepBulge_R", "ThighBulge_L", "ThighBulge_R",
          "GluteBulge_L", "GluteBulge_R"]
mus = {}
for name in muscle:
    k = kb_map.get(name)
    if k is None:
        mus[name] = {"present": False}
        continue
    vals = {}
    for fr in (1868, 1895, 1920, 1974, 1998, 2050, 2103):
        scene.frame_set(fr)
        bpy.context.view_layer.update()
        vals[fr] = round(k.value, 3)
    mus[name] = {"present": True, "values": vals,
                 "min": min(vals.values()), "max": max(vals.values())}
    log("MUSCLE %s: min %.3f max %.3f values %s" % (name, min(vals.values()), max(vals.values()), vals))
rep["muscle_drivers"] = mus

# ---------------------------------------------------------------- 5. sit-up spot check + face keys
def torso_angle(fr):
    scene.frame_set(fr)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ae = arm.evaluated_get(dg)
    pel = (ae.pose.bones["pelvis.L"].head + ae.pose.bones["pelvis.R"].head) / 2.0
    chest = ae.pose.bones["spine.005"].head
    d = chest - pel
    horiz = Vector((d.x, d.y, 0.0))
    return round(math.degrees(math.atan2(d.z, horiz.length)), 1)
sit = {"top_1895": torso_angle(1895), "bottom_1920": torso_angle(1920),
       "top_1998": torso_angle(1998), "bottom_2027": torso_angle(2027)}
log("SIT-UP torso angle: tops %s/%s bottoms %s/%s (life report: tops 18.7-21.8, bottoms 39.9-41.8)" %
    (sit["top_1895"], sit["top_1998"], sit["bottom_1920"], sit["bottom_2027"]))
fk = {}
for name in ("MouthPucker", "MouthPress", "MouthShrugLower", "MouthShrugUpper"):
    k = kb_map.get(name)
    if k is None:
        fk[name] = {"present": False}
        continue
    delta = np.array([v.co for v in k.data], dtype=float) - basis
    mag = np.linalg.norm(delta, axis=1) * 1000.0
    moved = np.where(mag > 0.1)[0]
    fk[name] = {"present": True, "moved_verts": int(len(moved)),
                "max_disp_mm": round(float(mag.max()), 3) if len(moved) else 0.0}
log("FACE keys: %s" % {n: (v.get("moved_verts"), v.get("max_disp_mm")) for n, v in fk.items()})
rep["sit_up"] = sit
rep["face_keys"] = fk

# ---------------------------------------------------------------- 6. pelvic gates + jiggle + presets
if sk_ad:
    for drv in sk_ad.drivers:
        drv.mute = True
for k in kb:
    k.value = 0.0
kb_map["LabiaClose"].value = 1.0
kb_map["AnusShut"].value = 1.0
kb_map["LabiaMajoraBulge"].value = 1.0

def gap_detail(frame, pose_pos, action_name=None):
    arm.data.pose_position = pose_pos
    if action_name:
        arm.animation_data.action = bpy.data.actions.get(action_name)
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    obj_eval = dup.evaluated_get(dg)
    co = np.array([v.co for v in obj_eval.data.vertices]) * 1000.0
    out = {}
    for name, idx in (("labia", labia_idx), ("anus", anus_idx)):
        bx = basis[idx, 0] * 1000.0
        maxx = np.abs(bx).max()
        mid = np.abs(bx) < 0.4 * maxx
        L = idx[mid & (bx < 0)]
        R = idx[mid & (bx > 0)]
        A = co[L]
        B = co[R]
        d2 = ((A[:, None, :] - B[None, :, :]) ** 2).sum(-1)
        out[name] = float(np.median(np.sqrt(d2.min(1))))
    return out

rest = gap_detail(1, "REST")
f1868 = gap_detail(1868, "POSE", ACTIVE_ACTION)
log("PELVIC rest: labia %.4f anus %.4f | f1868: labia %.4f anus %.4f (bar 0.5)" %
    (rest["labia"], rest["anus"], f1868["labia"], f1868["anus"]))
gate_pass = (rest["labia"] <= 0.5 and rest["anus"] <= 0.5
             and f1868["labia"] <= 0.5 and f1868["anus"] <= 0.5)

arm.data.pose_position = "POSE"
wact = bpy.data.actions.get("WiggleAction_PondPelvic")
arm.animation_data.action = wact
def get_fc(action, dp, comp=None):
    for layer in action.layers:
        for strip in layer.strips:
            for ch in strip.channelbags:
                for fc in ch.fcurves:
                    if fc.data_path == dp and (comp is None or fc.array_index == comp):
                        return fc
    return None
def quat_at(bn, f):
    return Quaternion(tuple(
        get_fc(wact, 'pose.bones["%s"].rotation_quaternion' % bn, c).evaluate(f)
        for c in range(4)))
def env(f):
    if f < 1885:
        return (f - F_START) / 17.0
    if f > 2090:
        return (F_END - f) / 13.0
    return 1.0
def theta(f):
    return -TH_MAX * env(f) * np.cos(2 * np.pi * (f - 1902) / PERIOD)
def measure_tips(mode):
    tips = {}
    for f in CLIP:
        scene.frame_set(f)
        for bn in WIG02:
            pb = arm.pose.bones[bn]
            q = quat_at(bn, f)
            if mode == "offset":
                q = q @ Quaternion((1, 0, 0), theta(f))
            pb.rotation_quaternion = q
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        arm_eval = arm.evaluated_get(dg)
        tips[f] = {bn: arm_eval.pose.bones[bn].tail.copy() for bn in WIG02}
    return tips
tips_off = measure_tips("offset")
tips_rig = measure_tips("orig")
worst = 0.0
per_bone = {}
for bn in WIG02:
    m = 0.0
    for f in CLIP:
        if f == F_START:
            continue
        d = (tips_off[f][bn] - tips_rig[f][bn]).length * 1000.0
        m = max(m, d)
    per_bone[bn] = round(m, 3)
    worst = max(worst, m)
log("PELVIC jiggle: max %.3f mm %s (target 1-4)" % (worst, per_bone))
jiggle_pass = 1.0 <= worst <= 4.0

kb_map["LabiaClose"].value = 0.0
kb_map["AnusShut"].value = 0.0
kb_map["PussyOpen"].value = 1.0
kb_map["LabiaMajoraBulge"].value = 1.0
open_gap = gap_detail(1, "REST")["labia"]
kb_map["PussyOpen"].value = 0.0
kb_map["AnusGape"].value = 1.0
pen_gap = gap_detail(1, "REST")["anus"]
log("PELVIC presets: open labia %.2f mm (followup 20.22) | penetration anus %.2f mm (followup 92.48)" %
    (open_gap, pen_gap))
rep["pelvic"] = {"rest": rest, "f1868": f1868, "gate_pass": gate_pass,
                 "jiggle_max_mm": round(worst, 3), "jiggle_per_bone": per_bone,
                 "jiggle_pass": jiggle_pass,
                 "preset_open_labia_mm": round(open_gap, 2),
                 "preset_penetration_anus_mm": round(pen_gap, 2)}

# ---------------------------------------------------------------- 7. integrity
arm.animation_data.action = bpy.data.actions.get(ACTIVE_ACTION)
arm.data.pose_position = "POSE"
def count_action_fcurves(act):
    if act is None:
        return 0
    n = 0
    for layer in act.layers:
        for strip in layer.strips:
            if strip.type == "KEYFRAME":
                for cb in strip.channelbags:
                    n += len(cb.fcurves)
    return n
v7 = bpy.data.actions.get(V7_ACTION)
nfc = count_action_fcurves(v7)
new_act = bpy.data.actions.get(ACTIVE_ACTION)
new_nfc = count_action_fcurves(new_act) if new_act else 0
tracks = [(t.name, round(s.influence, 2), s.blend_type) for t in arm.animation_data.nla_tracks for s in t.strips]
elbow_act = bpy.data.actions.get("ElbowFixAction")
breast_act = bpy.data.actions.get("JiggleAction_BreastHair")
log("INTEGRITY v7 fcurves=%d (371, untouched) | active action %s fcurves=%d (371) | shape keys=%d (86) | ElbowFixAction present=%s | NLA=%s" %
    (nfc, ACTIVE_ACTION, new_nfc, len(kb), elbow_act is not None, tracks))
rep["integrity"] = {"v7_fcurves": nfc, "active_action": ACTIVE_ACTION,
                    "active_action_fcurves": new_nfc, "shape_keys_tsuyu": len(kb),
                    "elbow_fix_action_present": elbow_act is not None,
                    "nla_tracks": tracks,
                    "breast_hair_action_present": breast_act is not None,
                    "breast_hair_action_fcurves": count_action_fcurves(breast_act) if breast_act else 0}

# ---------------------------------------------------------------- 8. floor assessment (torso Z vs source CSV)
sh_z = np.array([t["shoulder_z"] for t in torso_z])
pe_z = np.array([t["pelvis_z"] for t in torso_z])
sp_z = np.array([t["spine005_z"] for t in torso_z])
TOPS = [1895, 1945, 1998, 2046]
BOTS = [1870, 1925, 1976, 2027, 2078]
tz = {t["f"]: t for t in torso_z}
sh_top = np.median([tz[f]["shoulder_z"] for f in TOPS])
sh_bot = np.median([tz[f]["shoulder_z"] for f in BOTS])
pe_top = np.median([tz[f]["pelvis_z"] for f in TOPS])
pe_bot = np.median([tz[f]["pelvis_z"] for f in BOTS])
# source: shoulder-mid y + hip_cy (y DOWN, normalized, 1280 px tall)
src_sh = []
for f in CLIP:
    r = rows[f]
    src_sh.append((float(r["l_shoulder_y"]) + float(r["r_shoulder_y"])) / 2.0)
src_sh = np.array(src_sh)
sh_top_px = np.median([src_sh[CLIP.index(f)] for f in TOPS]) * 1280.0
sh_bot_px = np.median([src_sh[CLIP.index(f)] for f in BOTS]) * 1280.0
hip_top = np.median([float(rows[f]["hip_cy"]) for f in TOPS]) * 1280.0 if "hip_cy" in rows[TOPS[0]] else None
hip_bot = np.median([float(rows[f]["hip_cy"]) for f in BOTS]) * 1280.0 if "hip_cy" in rows[BOTS[0]] else None
log("FLOOR bake shoulder_z range %.0f mm (tops med %.3f bottoms med %.3f) | pelvis_z range %.0f mm (tops %.3f bottoms %.3f) | spine005_z range %.0f mm" %
    ((sh_z.max() - sh_z.min()) * 1000, sh_top, sh_bot, (pe_z.max() - pe_z.min()) * 1000, pe_top, pe_bot,
     (sp_z.max() - sp_z.min()) * 1000))
log("FLOOR source shoulder-mid y: tops %.1f px bottoms %.1f px (range %.1f px) | hip_cy tops %.1f px bottoms %.1f px" %
    (sh_top_px, sh_bot_px, float(src_sh.max() - src_sh.min()) * 1280.0, hip_top, hip_bot))
rep["floor"] = {
    "bake_shoulder_z_range_mm": round(float((sh_z.max() - sh_z.min()) * 1000), 0),
    "bake_shoulder_z_tops_median": round(float(sh_top), 3),
    "bake_shoulder_z_bottoms_median": round(float(sh_bot), 3),
    "bake_pelvis_z_range_mm": round(float((pe_z.max() - pe_z.min()) * 1000), 0),
    "bake_pelvis_z_tops_median": round(float(pe_top), 3),
    "bake_pelvis_z_bottoms_median": round(float(pe_bot), 3),
    "bake_spine005_z_range_mm": round(float((sp_z.max() - sp_z.min()) * 1000), 0),
    "source_shoulder_y_range_px": round(float((src_sh.max() - src_sh.min()) * 1280.0), 1),
    "source_shoulder_y_tops_px": round(float(sh_top_px), 1),
    "source_shoulder_y_bottoms_px": round(float(sh_bot_px), 1),
    "source_hip_cy_tops_px": round(float(hip_top), 1) if hip_top is not None else None,
    "source_hip_cy_bottoms_px": round(float(hip_bot), 1) if hip_bot is not None else None,
    "step_top_z": 0.9199, "floor_z": -0.2009}

json.dump(rep, open(OUT_JSON, "w"), indent=1)
bpy.data.objects.remove(dup, do_unlink=True)
log("REPORT %s" % OUT_JSON)
print("VERIFY_ELBOW_BELLY DONE")
