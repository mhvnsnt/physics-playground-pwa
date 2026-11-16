#!/usr/bin/env python3
"""Adapted retarget for models-do-top15. RUNS INSIDE BLENDER ONLY — DO NOT
execute in this prep pass (Blender slots are occupied; see STATUS.md).

Adapted from ~/workspace/video-mocap/retarget.py (2D-plane proxy method):
  - Body: same 21-job segment-angle method, but frames are SOURCE frames + 1
    (no compression of undetected rows) and scene fps is 30 (source fps),
    so body and face stay in sync. Undetected pose rows are SKIPPED (no key),
    Blender interpolates between neighbouring keys — nothing is averaged
    across cuts/subjects, and each clip is one segment (see STATUS.md).
  - Face: NEW vs retarget.py. Reads <clip>_face_blendshapes.csv and keys
    only channels whose mapping kind is "mapped" in the model's mapping JSON
    (adri.json / kiriko-original.json / pond.json). Candidate channels are
    OFF by default (--include-candidates to key them, flagged in the log).
    Unmapped channels (cheekPuff on all three models) are NEVER keyed.
    tongueOut is mapped in the JSONs but ABSENT from every face CSV in this
    set, so the tongue is never keyed here — it stays at rest, not faked.
    PROVISIONAL: mapping docs state rotation axes/directions/weights are
    NOT verified. Face rotation here is axis-1 (Y) at 0.35 rad full-scale,
    clamped, and MUST be checked on a 1-frame test still (blink, jawOpen,
    smile) per model before any full bake is accepted.
  - Hands: the hands CSVs (2x21) are accepted and counted, but finger
    bones are NOT keyed by this script — the old 2D-plane method never
    keyed fingers. Wrists follow the lower-arm bones; fingers stay in the
    model's natural relaxed pose. A finger-curl extension is render-pass
    work, not claimed by this script.
  - Source: a .blend file opened in place (originals, own rig only).
    --hide lists mesh objects to hide from render (outfit/accessory
    meshes for the nude base, per STATUS.md). Hidden meshes are NOT
    deleted; the original file is never overwritten — output is a new
    .blend + rendered video in out/.
  - Bone maps: defaults below are PROVISIONAL where marked. The render
    pass MUST run --bone-check first (prints which map bones exist in the
    opened armature) and supply --bone-map JSON if any name differs.
    The script aborts if any body-map bone is missing (no silent rest pose).

Usage (inside Blender, one clip at a time, ONE Blender at a time):
  blender --background <blend> --python retarget_top15.py -- \
    --model adri --pose <pose.csv> --face <face_blendshapes.csv> \
    --hands <hands.csv> --mapping <adri.json> \
    --hide "Bottom,Bottom.001,Bra,Dress,Top,Pantie,Pastie,Necklace" \
    --action RETARGETED_TOP15_v301_adri --out-blend out/v301-adri.blend \
    --out-json out/v301-adri.json
  blender --background <blend> --python retarget_top15.py -- --bone-check \
    --model pond --mapping <pond.json>
"""
import argparse, csv, json, math, os, re, sys

import bpy
from mathutils import Euler, Matrix, Vector

# --- body bone maps: job -> bone name (PROVISIONAL except Kiriko Genesis,
# which is the established retarget.py map; see STATUS.md for provenance) ---
MAPS = {
    "adri": {  # from retarget.py (DEF Rigify-style names); VERIFY in render pass
        "hips": "hips", "hips_loc": "hips", "spine": "DEF-spine.001",
        "chest": "DEF-spine.003", "neck": "neck", "head": "head",
        "shoulder_L": "DEF-shoulder.L", "shoulder_R": "DEF-shoulder.R",
        "upperArm_L": "DEF-upper_arm.L", "upperArm_R": "DEF-upper_arm.R",
        "lowerArm_L": "DEF-forearm.L", "lowerArm_R": "DEF-forearm.R",
        "upperLeg_L": "DEF-thigh.L", "upperLeg_R": "DEF-thigh.R",
        "lowerLeg_L": "DEF-shin.L", "lowerLeg_R": "DEF-shin.R",
        "foot_L": "DEF-foot.L", "foot_R": "DEF-foot.R"},
    "kiriko-original": {  # Genesis map from retarget.py (Kiriko 246-bone rig)
        "hips": "hip", "hips_loc": "hip", "spine": "abdomenLower",
        "chest": "chestUpper", "neck": "neckLower", "head": "head",
        "shoulder_L": "lCollar", "shoulder_R": "rCollar",
        "upperArm_L": "lShldrBend", "upperArm_R": "rShldrBend",
        "lowerArm_L": "lForearmBend", "lowerArm_R": "rForearmBend",
        "upperLeg_L": "lThighBend", "upperLeg_R": "rThighBend",
        "lowerLeg_L": "lShin", "lowerLeg_R": "rShin",
        "foot_L": "lFoot", "foot_R": "rFoot"},
    "pond": {  # NEW, derived from pond_boots.glb node names; VERIFY in .blend
        "hips": "spine", "hips_loc": "Root", "spine": "spine.001",
        "chest": "spine.003", "neck": "spine.004", "head": "Face",
        "shoulder_L": "shoulder.L", "shoulder_R": "shoulder.R",
        "upperArm_L": "upper_arm.L", "upperArm_R": "upper_arm.R",
        "lowerArm_L": "forearm.L", "lowerArm_R": "forearm.R",
        "upperLeg_L": "thigh.L", "upperLeg_R": "thigh.R",
        "lowerLeg_L": "shin.L", "lowerLeg_R": "shin.R",
        "foot_L": "foot.L", "foot_R": "foot.R"},
}

ARMATURES = {"adri": "Adri Rig", "kiriko-original": "Kiriko",
             "pond": "tsuyu rig"}

# Limb swing axes, MEASURED per model (mesh-displacement probe:
# rotate a bone +/-0.35 rad on each local axis, watch its verts move).
# Local Y is ALWAYS the bone's long axis (pure twist) — the staged
# script's original axis=1 for limbs only twists them, which is why the
# first Pond bake rendered a T-pose. The swing axis is the one that moves
# the limb in the image plane: for Pond, arms (T-pose, pointing sideways)
# swing vertically on axis 0 and forward/back on axis 2; legs (pointing
# down) swing forward/back on axis 0 and sideways on axis 2; spine lean
# (side bend) is axis 2, bend (forward/back) is axis 0.
# Adri / Kiriko-original: Kiriko MEASURED 2026-11-05 (clip 151 probes):
# arms swing vertically on axis 2 (dZ 0.024 at 0.35 rad; axis 0 gives
# only dZ 0.005), legs swing sideways in the image plane on axis 2
# (thigh dX 0.049, shin dX 0.067 with STRETCH_TO muted), spine lean 2 /
# bend 0, neck/head 2. Adri still on the old axis-1 default — UNMEASURED.
# Face, Kiriko MEASURED 2026-11-05: axis 0, positive closes lids
# (tail dZ -0.0082) and opens the jaw (tail dZ -0.0215, 2.5 cm at
# 0.35 rad); axis 1 is pure twist (zero on every face bone).
LIMB_AXES = {
    "adri": {"upperArm_L": 1, "upperArm_R": 1, "lowerArm_L": 1,
             "lowerArm_R": 1, "upperLeg_L": 1, "upperLeg_R": 1,
             "lowerLeg_L": 1, "lowerLeg_R": 1, "foot_L": 1, "foot_R": 1,
             "spine_lean": 1, "spine_bend": 0, "neck": 1, "head": 1},
    "kiriko-original": {"upperArm_L": 2, "upperArm_R": 2, "lowerArm_L": 2,
                        "lowerArm_R": 2, "upperLeg_L": 2, "upperLeg_R": 2,
                        "lowerLeg_L": 2, "lowerLeg_R": 2,
                        "foot_L": 0, "foot_R": 0,
                        "spine_lean": 2, "spine_bend": 0,
                        "neck": 2, "head": 2},
    "pond": {"upperArm_L": 0, "upperArm_R": 0, "lowerArm_L": 0,
             "lowerArm_R": 0, "upperLeg_L": 2, "upperLeg_R": 2,
             "lowerLeg_L": 2, "lowerLeg_R": 2, "foot_L": 0, "foot_R": 0,
             "spine_lean": 2, "spine_bend": 0, "neck": 2, "head": 2},
}

# v4 FIX 2026-11-07 (295 standing check FAIL: v3 mirrors the arm swing).
# Per-bone sign of the keyed swing/bend deviation: the correct keyed local
# rotation is local = SIGN[job] * (deviation), where SIGN is measured per
# bone by rotating it +0.35 rad about its swing axis in the rest pose and
# watching the probe angle (bone world Y-axis, atan2(wx, -wz), the same
# convention as the source CSV): SIGN = +1 if the probe angle increases,
# -1 if it decreases (scripts/probe_sign.py). The sign is a property of
# the bone's roll (which way its swing axis points relative to the
# camera), NOT of arm-vs-leg: Pond's LEFT arm bones have their swing
# axis (local X) pointing AWAY from the camera (-Y), so +rotation
# increases the image angle (SIGN +1); the RIGHT arm bones have it
# pointing TOWARD the camera (+Y, opposite roll), and both legs have
# their swing axis (local Z) pointing toward the camera, so +rotation
# decreases the image angle (SIGN -1). v3 negated EVERYTHING (SIGN -1
# for all), which is correct for the legs and the right arm but mirrors
# the LEFT arm (295: source swing -46.4 deg, v3 +48.2 deg — opposite).
# The formula local = SIGN * (rel - rest_rel) is PROVEN by the numbers:
# 295 L upperArm f1/f45/f92 reproduces the source angle EXACTLY
# (-43.8 / -90.2 / -15.0 deg) with SIGN +1, and 471 thigh reproduces
# the source 115.8 deg with SIGN -1. Other models are UNMEASURED here
# (default -1 = v3 behaviour) — measure them with probe_sign.py before
# trusting v4 on them.
LIMB_SIGN = {
    "adri": {"upperArm_L": -1, "upperArm_R": -1, "lowerArm_L": -1,
             "lowerArm_R": -1, "upperLeg_L": -1, "upperLeg_R": -1,
             "lowerLeg_L": -1, "lowerLeg_R": -1},
    "kiriko-original": {"upperArm_L": -1, "upperArm_R": -1,
                        "lowerArm_L": -1, "lowerArm_R": -1,
                        "upperLeg_L": -1, "upperLeg_R": -1,
                        "lowerLeg_L": -1, "lowerLeg_R": -1},
    "pond": {"upperArm_L": 1, "upperArm_R": -1, "lowerArm_L": 1,
             "lowerArm_R": -1, "upperLeg_L": -1, "upperLeg_R": -1,
             "lowerLeg_L": -1, "lowerLeg_R": -1},
}


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True, choices=list(MAPS))
    p.add_argument("--pose"); p.add_argument("--face"); p.add_argument("--hands")
    p.add_argument("--mapping", required=True)
    p.add_argument("--hide", default="")
    p.add_argument("--action", default="RETARGETED_TOP15")
    p.add_argument("--out-blend"); p.add_argument("--out-json")
    p.add_argument("--bone-map", default="")
    p.add_argument("--bone-check", action="store_true")
    p.add_argument("--include-candidates", action="store_true")
    p.add_argument("--face-scale", type=float, default=0.35)
    p.add_argument("--face-axis", type=int, default=1,
                   choices=[0, 1, 2],
                   help="local rotation axis for mapped face bones "
                        "(measured per model; 1=Y was the provisional "
                        "guess and is WRONG for Pond's lids/jaw)")
    p.add_argument("--shape-map", default="",
                   help="JSON mapping ARKit channels to shape keys "
                        "(channel -> key on --shape-mesh). Used where "
                        "bones cannot move the face (Pond's lids/smile: "
                        "measured ~1mm at 0.35 rad).")
    p.add_argument("--shape-mesh", default="")
    return p.parse_args(argv)


def seg_angle(p1, p2):
    return math.atan2(p2[0] - p1[0], p2[1] - p1[1])


def main():
    a = parse_args()
    mp = dict(MAPS[a.model])
    lax = dict(LIMB_AXES[a.model])
    lsign = dict(LIMB_SIGN[a.model])
    if a.bone_map:
        mp.update(json.load(open(a.bone_map)))
    arm_name = ARMATURES[a.model]
    arm = bpy.data.objects.get(arm_name)
    if arm is None or arm.type != "ARMATURE":
        arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
    if arm is None:
        raise SystemExit("no armature found; expected %s" % arm_name)
    if a.bone_check:
        pb = arm.pose.bones
        print(json.dumps({"armature": arm.name,
                          "body_map": {k: (v in pb) for k, v in mp.items()},
                          "objects": sorted(o.name for o in bpy.data.objects
                                            if o.type == "MESH")}))
        return
    # hide outfit/accessory meshes for the nude base (hide_render only).
    # Some rigs (Pond) drive hide_render from rig custom props (e.g.
    # pose.bones["properties"]["[Hero] Suit"]) — a plain assignment is
    # overwritten by the driver on the next evaluation, so the driving
    # property is set False first (the rig's own undress toggle).
    hidden = []
    for name in [x.strip() for x in a.hide.split(",") if x.strip()]:
        o = bpy.data.objects.get(name)
        if o is None:
            continue
        if o.animation_data:
            for d in list(o.animation_data.drivers):
                if d.data_path != "hide_render":
                    continue
                for v in d.driver.variables:
                    for t in v.targets:
                        if (t.id is not None and t.id.type == "ARMATURE"
                                and t.data_path.startswith(
                                    'pose.bones["properties"]["')):
                            m = re.match(
                                r'pose\.bones\["properties"\]\["([^"]+)"\]',
                                t.data_path)
                            if m:
                                pb = t.id.pose.bones.get("properties")
                                if pb is not None:
                                    pb[m.group(1)] = False
        o.hide_render = True
        hidden.append(name)
    mapping = json.load(open(a.mapping))["mapping"]
    face_plan = {}
    for ch, spec in mapping.items():
        kind = spec.get("kind")
        if kind == "mapped" or (kind == "candidate" and a.include_candidates):
            face_plan[ch] = spec["targets"]
    skipped = [ch for ch, spec in mapping.items()
               if ch not in face_plan]
    # shape-key face path (Pond): channel -> shape key on the body mesh.
    # Only channels that are mapped in the JSON above are keyed.
    shape_map, shape_mesh_ob, shape_keys = {}, None, None
    if a.shape_map:
        sm = json.load(open(a.shape_map))
        shape_mesh_ob = bpy.data.objects.get(
            a.shape_mesh or sm.get("mesh", ""))
        if shape_mesh_ob is not None and shape_mesh_ob.data.shape_keys:
            shape_keys = shape_mesh_ob.data.shape_keys
            shape_map = {}
            for ch, spec in sm["map"].items():
                if ch in face_plan:
                    keys = spec["key"]
                    shape_map[ch] = [keys] if isinstance(keys, str) else keys
    shape_action = None
    if shape_keys is not None and shape_map:
        shape_action = bpy.data.actions.new(name=a.action + "_SHAPE")
        shape_keys.animation_data_create()
        shape_keys.animation_data.action = shape_action
    print(json.dumps({"shape_map_channels": sorted(shape_map),
                      "shape_keys_missing": sorted(
                          {k for keys in shape_map.values() for k in keys} -
                          {kb.name for kb in shape_keys.key_blocks})
                      if shape_keys is not None else "no-shape-keys"}))
    # ---- read pose rows (detected only, keyed at source frame + 1) ----
    rows = []
    with open(a.pose) as f:
        for r in csv.DictReader(f):
            if r.get("detected") != "1":
                continue
            try:
                hx, hy = float(r["hip_cx"]), float(r["hip_cy"])
            except (TypeError, ValueError):
                continue
            if not (0 <= hx <= 1 and 0 <= hy <= 1):
                continue
            rows.append(r)
    if not rows:
        raise SystemExit("no filtered pose rows")
    def med(vals):
        s = sorted(vals); n = len(s)
        return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2
    def col(k):
        out = []
        for r in rows:
            try:
                out.append(float(r[k]))
            except (TypeError, ValueError):
                pass
        return out
    med_hx, med_hy = med(col("hip_cx")), med(col("hip_cy"))
    med_shdy, med_lean = med(col("sh_hip_dy")), med(col("torso_lean_deg"))
    def seg_med(x, y):
        vals = []
        for r in rows:
            try:
                vals.append(seg_angle((float(r[x + "_x"]), float(r[x + "_y"])),
                                      (float(r[y + "_x"]), float(r[y + "_y"]))))
            except (TypeError, ValueError):
                pass
        return med(vals) if vals else 0.0
    # --- v2 FIXES (Kimiko 151: robotic / broke / mistargeted) ---
    # (a) WRAP: seg_angle is atan2 (radians, -pi..pi). The phone-arm
    # forearm crosses +/-pi (jumps +6.28 rad at f21, -6.28 at f55) and the
    # bake keyed it raw, then clamped to +/-1.2 rad — the elbow pinned at
    # max and spun through the wrap. Unwrap every limb series first.
    # (b) RELATIVE BEND: the bake keyed the forearm/shin ABSOLUTE image
    # angle as a parent-relative bone rotation — double-counting the
    # upper arm/thigh motion. The elbow/knee must be keyed as the RELATIVE
    # bend (child angle - parent angle, unwrapped, rest bend ~ 0).
    # (c) LEAN DOUBLED: full lean on spine AND chest. Halved below.
    def _wrap_pi(v):
        while v > math.pi:
            v -= 2.0 * math.pi
        while v < -math.pi:
            v += 2.0 * math.pi
        return v
    def _unwrap(vals):
        out = []
        prev = None
        off = 0.0
        for v in vals:
            if prev is None:
                out.append(v)
            else:
                d = v - prev
                if d > math.pi:
                    off -= 2.0 * math.pi
                elif d < -math.pi:
                    off += 2.0 * math.pi
                out.append(v + off)
            prev = v
        return out
    # v3 FIX 2026-11-07 (471 W1: global orientation): the torso's
    # ABSOLUTE image angle, unwrapped + median-3 filtered, as
    # {Blender frame: radians}. The Root rotation (per-frame loop
    # below) and the torso-relative limb angles both use THIS series,
    # so they agree. Upright = torso angle pi (standing clips: 295
    # circ-mean 178 deg, 333 -174 deg). A single-frame tracker jump
    # in the torso angle would wobble the whole body, so the median-3
    # filter runs here too (same 0.15 rad threshold as the swings).
    _torso_frames = []
    _torso_vals = []
    for _r in rows:
        try:
            _torso_vals.append(math.radians(float(_r["torso_lean_deg"])))
            _torso_frames.append(int(float(_r["frame"])) + 1)
        except (TypeError, ValueError):
            continue
    _torso_smooth = {}
    if _torso_vals:
        _tuw = _unwrap(_torso_vals)
        _tfilt = list(_tuw)
        _tnfix = 0
        for _i in range(1, len(_tuw) - 1):
            _m = sorted((_tuw[_i - 1], _tuw[_i], _tuw[_i + 1]))[1]
            if abs(_tuw[_i] - _m) > 0.15:
                _tfilt[_i] = _m
                _tnfix += 1
        if _tnfix:
            print("TORSO_FILTER: %d/%d frames median-filtered"
                  % (_tnfix, len(_tuw)))
        _torso_smooth = {f: v for f, v in zip(_torso_frames, _tfilt)}
    # v5 FIX 2026-11-07 (471 W2: standing + bending forward reads as
    # tipped over / lying down). The v3/v4 rule puts ALL torso lean into
    # the Root tip and none into the spine. Correct at the extremes
    # (upright standing: Root ~0; lying down: Root tips) but wrong for
    # standing + bending forward, where the correct pose is Root ~0 with
    # the spine pitched forward. W1 and W2 have nearly the SAME source
    # torso angle (~-114 deg) but opposite correct 3D poses, so the 2D
    # angle alone cannot distinguish them. The discriminator is the
    # pelvis height relative to the feet, measured from the source CSV:
    #   d_norm = (ankle_y - hip_y) / shoulder-to-ankle 2D distance
    # (image coords, y=0 top; ankle/shoulder visibility gate 0.1).
    # Measured medians: 295 standing 0.550, 333 standing 0.624,
    # 471 W1 lying 0.034, 471 W2 squat 0.557. So:
    #   stand = clamp((d_norm - 0.15) / 0.20, 0, 1)
    # stand=1 -> fully standing (Root ~0, spine bends); stand=0 ->
    # fully lying (Root tips, spine neutral). The blend zone 0.15-0.35
    # catches transitions and tracker noise; d_norm is median-3
    # filtered like the torso series. The pelvis image angle (the legs'
    # parent orientation) is pelvis_img = -(R_new + pi), where
    # R_new = (1-stand) * total_tip.
    _d_norm = {}
    for _r in rows:
        try:
            _fr = int(float(_r["frame"])) + 1
            _hy = float(_r["hip_cy"])
            _ay = [float(_r[k]) for k in ("l_ankle_y", "r_ankle_y")]
            _av = [float(_r[k]) for k in ("l_ankle_v", "r_ankle_v")]
            _ay_vis = [y for y, v in zip(_ay, _av) if v >= 0.1]
            if not _ay_vis:
                continue
            _ay_m = med(_ay_vis)
            _sx = [float(_r[k]) for k in ("l_shoulder_x", "r_shoulder_x")]
            _sy = [float(_r[k]) for k in ("l_shoulder_y", "r_shoulder_y")]
            _sv = [float(_r[k]) for k in ("l_shoulder_v", "r_shoulder_v")]
            _sx_vis = [x for x, v in zip(_sx, _sv) if v >= 0.1]
            _sy_vis = [y for y, v in zip(_sy, _sv) if v >= 0.1]
            _ax = [float(_r[k]) for k in ("l_ankle_x", "r_ankle_x")]
            _ax_vis = [x for x, v in zip(_ax, _av) if v >= 0.1]
            if not (_sx_vis and _sy_vis and _ax_vis):
                continue
            _s2a = math.hypot(med(_sx_vis) - med(_ax_vis),
                              med(_sy_vis) - _ay_m)
            if _s2a <= 0.05:
                continue
            _d_norm[_fr] = (_ay_m - _hy) / _s2a
        except (TypeError, ValueError, KeyError):
            continue
    # fill missing frames by nearest neighbour (forward then backward),
    # then median-3 filter, then the stand blend factor.
    _stand = {}
    if _d_norm and _torso_smooth:
        _frames_sorted = sorted(_torso_smooth)
        _dn_list = []
        _last = None
        for _f in _frames_sorted:
            if _f in _d_norm:
                _last = _d_norm[_f]
            _dn_list.append(_last)
        _next = None
        for _i in range(len(_dn_list) - 1, -1, -1):
            if _dn_list[_i] is None:
                _dn_list[_i] = _next
            else:
                _next = _dn_list[_i]
        _dn_filt = list(_dn_list)
        for _i in range(1, len(_dn_list) - 1):
            _m = sorted((_dn_list[_i - 1], _dn_list[_i], _dn_list[_i + 1]))[1]
            _dn_filt[_i] = _m
        _dn_present = [v for v in _dn_list if v is not None]
        _dn_med = med(_dn_present) if _dn_present else 0.55
        for _f, _dn in zip(_frames_sorted, _dn_filt):
            if _dn is None:
                _dn = _dn_med
            _stand[_f] = max(0.0, min(1.0, (_dn - 0.15) / 0.20))
        print("STAND: %d frames, stand median %.2f, min %.2f, max %.2f"
              % (len(_stand), med(list(_stand.values())),
                 min(_stand.values()), max(_stand.values())))
    # v7 FIX 2026-11-07 (471 W1: the v6 roll broke the legs/arms).
    # The v5/v6 limb keying is a SINGLE-AXIS euler swing about the bone's
    # local swing axis (lax). That works only while the swing axis points
    # along the camera axis (world Y) — true in the un-rolled rest pose.
    # The v6 Root roll (+90 deg about the body's long axis) rotates the
    # parent, so the thigh's local Z (the swing axis) now points into the
    # image plane instead of along the camera axis, and the same swing
    # value throws the thigh OUT of the image plane (away from the
    # camera, down — v6 f1985 thigh.L (0.421, 0.867, -0.267) vs source
    # (0.87, 0, 0.49)). No single-axis swing about a parent-fixed axis
    # can fix this: the target direction in parent space sits nearly
    # ALONG the hinge axis, so no swing about it can ever reach it (the
    # axis-swap idea fails too — the thigh's local X after the roll is
    # (0.45, 0.74, -0.50), not the camera axis).
    # v7 keys each limb bone as a QUATERNION built from its ABSOLUTE
    # target direction in the image plane: the bone's long axis (local Y)
    # is aimed at the source segment direction, and its swing axis (lax)
    # is pinned to the camera axis (world Y, same sign as at rest), so
    # the limb bends in the image plane whatever the parent's roll is.
    # At roll=0 this reduces EXACTLY to the v5 swing (same long-axis
    # target, same hinge axis — the rest-local chain telescopes to the
    # bone's rest world rotation, and the Root tip about Y preserves Y),
    # so standing clips (stand=1) are unchanged. The feet are keyed too
    # (v6 never keyed them — they dangled at rest): ankle->foot_index.
    # The absolute segment-angle series is unwrapped + median-3 filtered
    # (0.15 rad, same threshold as the v5 SWING_FILTER) because a
    # single-frame tracker spike in a joint position would spike the
    # bone direction. The old _unwrapped_dev/_bend/_pelvis_img machinery
    # is deleted — the aim solve uses absolute directions, not
    # torso-relative deviations or relative bends.
    _LIMB_JOBS = ("upperArm_L", "upperArm_R", "lowerArm_L", "lowerArm_R",
                  "upperLeg_L", "upperLeg_R", "lowerLeg_L", "lowerLeg_R",
                  "foot_L", "foot_R")
    _limb_seg = {"upperArm_L": ("l_shoulder", "l_elbow"),
                 "upperArm_R": ("r_shoulder", "r_elbow"),
                 "lowerArm_L": ("l_elbow", "l_wrist"),
                 "lowerArm_R": ("r_elbow", "r_wrist"),
                 "upperLeg_L": ("l_hip", "l_knee"),
                 "upperLeg_R": ("r_hip", "r_knee"),
                 "lowerLeg_L": ("l_knee", "l_ankle"),
                 "lowerLeg_R": ("r_knee", "r_ankle"),
                 "foot_L": ("l_ankle", "l_foot"),
                 "foot_R": ("r_ankle", "r_foot")}
    _limb_ang = {}
    for _job, (_x, _y) in _limb_seg.items():
        _vals = []
        _frames = []
        for _r in rows:
            try:
                if float(_r[_x + "_v"]) < 0.5 or float(_r[_y + "_v"]) < 0.5:
                    continue
                _vals.append(seg_angle((float(_r[_x + "_x"]), float(_r[_x + "_y"])),
                                       (float(_r[_y + "_x"]), float(_r[_y + "_y"]))))
                _frames.append(int(float(_r["frame"])) + 1)
            except (TypeError, ValueError):
                continue
        if _vals:
            _uw = _unwrap(_vals)
            _filt = list(_uw)
            _nfix = 0
            for _i in range(1, len(_uw) - 1):
                _m = sorted((_uw[_i - 1], _uw[_i], _uw[_i + 1]))[1]
                if abs(_wrap_pi(_uw[_i] - _m)) > 0.15:
                    _filt[_i] = _m
                    _nfix += 1
            if _nfix:
                print("LIMB_ANGLE_FILTER %s: %d/%d frames median-filtered"
                      % (_job, _nfix, len(_uw)))
            _limb_ang[_job] = {f: v for f, v in zip(_frames, _filt)}

    # face rows keyed by source frame
    face_rows = {}
    if a.face:
        with open(a.face) as f:
            for r in csv.DictReader(f):
                if r.get("detected") == "1":
                    try:
                        face_rows[int(float(r["frame"]))] = r
                    except (TypeError, ValueError):
                        pass
    # hands: counted only (finger driving is NOT in this script; see header)
    hand_rows = 0
    if a.hands:
        with open(a.hands) as f:
            hand_rows = sum(1 for r in csv.DictReader(f)
                            if r.get("detected") == "1")
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")
    pb = arm.pose.bones
    missing = [j for j, b in mp.items() if b not in pb]
    if missing:
        raise SystemExit("missing body bones, aborting (no silent rest pose): %s" % missing)
    # IK constraints (Pond: forearm/shin/hand/foot IK, chain 3) override
    # FK rotations on the whole limb chain — mute them so the baked FK
    # retarget actually moves the limbs. Render-time only in the baked
    # file; the original is never saved over. Recorded in the JSON.
    # Kiriko Genesis adds a second override layer: every deform bone
    # carries COPY_TRANSFORMS (+COPY_LOCATION) from the Rigify DEF bones,
    # and the shins carry STRETCH_TO (target DEF-shin.L.001) — with those
    # live, keyed Genesis rotations are cancelled (limb probe measured
    # ZERO movement until they were muted; shins stayed dead until
    # STRETCH_TO was muted too). Mute all transform-overriding
    # constraints, not just IK, and record them separately.
    ik_muted = []
    copy_muted = []
    for b in pb:
        for c in b.constraints:
            if c.type == "IK":
                c.mute = True
                ik_muted.append((b.name, c.name))
            elif c.type in ("COPY_TRANSFORMS", "COPY_LOCATION",
                            "COPY_ROTATION", "STRETCH_TO", "DAMPED_TRACK",
                            "TRACK_TO"):
                c.mute = True
                copy_muted.append((b.name, c.name, c.type))
    # ---- v7: limb aim-solve setup (rest-local rotations, hinge signs) ----
    # rest_local[bone] = parent rest world rot^-1 @ bone rest world rot
    # (the rotation the pose must be composed with). hinge_sign[job] =
    # the sign of the bone's swing-axis (lax) rest world direction along
    # the camera axis Y — the aim solve pins the swing axis to that
    # world direction, so the limb bends in the image plane. Feet: the
    # foot's local X is (1,0,0) at rest (dot with Y ~ 0), so the sign
    # is forced +1 — that puts the sole (local +Z) facing DOWN when the
    # foot points forward (+X, flat on the floor); -1 would put the sole
    # facing UP.
    _rest_local = {}
    _rest_local_inv = {}
    _bone_parent = {}
    for _b in arm.data.bones:
        _bone_parent[_b.name] = _b.parent.name if _b.parent else None
        _Rb = _b.matrix_local.to_3x3()
        if _b.parent is not None:
            _Rp = _b.parent.matrix_local.to_3x3()
            _rest_local[_b.name] = _Rp.inverted() @ _Rb
        else:
            _rest_local[_b.name] = _Rb
        _rest_local_inv[_b.name] = _rest_local[_b.name].inverted()
    _hinge_sign = {}
    for _job in _LIMB_JOBS:
        _bn = mp[_job]
        _Rb = arm.data.bones[_bn].matrix_local.to_3x3()
        _ax = Vector((1.0, 0.0, 0.0)) if lax[_job] == 0 else (
            Vector((0.0, 1.0, 0.0)) if lax[_job] == 1 else
            Vector((0.0, 0.0, 1.0)))
        _d = _Rb @ _ax
        _hinge_sign[_job] = 1 if _d[1] >= 0 else -1
        if _job.startswith("foot"):
            _hinge_sign[_job] = 1
    print("HINGE_SIGN: %s" % json.dumps(_hinge_sign))
    _last_pose = {}

    def _posed_world_rot(_name, _pose_rot, _posed_cache):
        # Posed world rotation of a bone: recurse up the parent chain.
        # _pose_rot holds this frame's local pose rotations (Root, spine,
        # chest, and limb bones as they are solved); unkeyed bones are
        # identity. Memoised per frame.
        if _name is None:
            return Matrix.Identity(3)
        if _name in _posed_cache:
            return _posed_cache[_name]
        _R = (_posed_world_rot(_bone_parent[_name], _pose_rot, _posed_cache)
              @ _rest_local[_name]
              @ _pose_rot.get(_name, Matrix.Identity(3)))
        _posed_cache[_name] = _R
        return _R

    def _aim_rot(_job, _ang, _pose_rot, _posed_cache):
        # Local (pose) rotation that aims the bone's long axis (local Y)
        # at the source segment direction in the image plane, with the
        # bone's swing axis (lax) pinned to the camera axis (world Y).
        # _ang = absolute image-plane angle (radians); world direction
        # is (sin, 0, -cos): image x -> world X, image y (down) -> -Z.
        _dt = Vector((math.sin(_ang), 0.0, -math.cos(_ang)))
        _bn = mp[_job]
        _Rp = _posed_world_rot(_bone_parent[_bn], _pose_rot, _posed_cache)
        _Yw = Vector((0.0, 1.0, 0.0))
        _s = _hinge_sign[_job]
        if lax[_job] == 2:      # swing axis is local Z
            _zcol = _s * _Yw
            _xcol = _dt.cross(_zcol)
            _xcol.normalize()
            _zcol = _xcol.cross(_dt)
            _zcol.normalize()
            _ycol = _dt
        elif lax[_job] == 0:    # swing axis is local X
            _xcol = _s * _Yw
            _zcol = _xcol.cross(_dt)
            _zcol.normalize()
            _xcol = _dt.cross(_zcol)
            _xcol.normalize()
            _ycol = _dt
        else:
            raise SystemExit("v7: lax==1 unsupported for %s" % _job)
        _Rb = Matrix((_xcol, _ycol, _zcol)).transposed()
        return _rest_local_inv[_bn] @ _Rp.inverted() @ _Rb

    action = bpy.data.actions.new(name=a.action)
    arm.animation_data_create()
    arm.animation_data.action = action
    scene = bpy.context.scene
    scene.render.fps = 30
    n_keys = 0
    for r in rows:
        frame = int(float(r["frame"])) + 1
        scene.frame_set(frame)
        # v2 FIX 2026-11-06 (471 frozen thighs): default clamp was 1.2 rad
        # (+/-68.8 deg). A swing deviation from the whole-clip median can
        # legitimately exceed that when one clip mixes standing and lying
        # poses — 471 hip thrusts sit +139 to +258 deg from the standing
        # median, so BOTH thighs pinned at -68.8 deg for the whole window.
        # The unwrapped series is continuous by construction, so a wide
        # clamp is safe; single-frame tracker spikes are removed upstream
        # by the median-3 SWING_FILTER. Bend jobs pass their own tighter
        # clamps (2.9/2.0 rad) — a real bend is bounded by anatomy.
        def set_loc(x, z):
            b = pb[mp["hips_loc"]]
            b.location[0] = x; b.location[2] = z
        set_loc((float(r["hip_cx"]) - med_hx) * 1.0,
                -(float(r["hip_cy"]) - med_hy) * 1.0)
        # v3 FIX 2026-11-07 (471 W1: global orientation): the torso's
        # ABSOLUTE image angle sets the ROOT rotation, so the whole
        # body tips to lie down instead of the spine folding. Root
        # rotation (local Y, axis 1 — probe measured it tips the body
        # sideways in the image plane; axis 0 = pitch, axis 2 = yaw)
        # = wrapped(pi - torso_angle). Upright torso = pi, so standing
        # clips get Root ~ 0 (backward compatible); W1 (torso ~ -114
        # deg) gets Root ~ -66 deg (lying down, head to image left).
        # The spine/chest/neck/head NO LONGER take the lean: the Root
        # carries the torso angle now, so keying it on the spine too
        # would double-count (that was the 65-deg fold). The spine
        # keeps only the local forward/back bend (sh_hip_dy), which is
        # a genuine local bend, not a global orientation. The old
        # lean-based twist heuristic is also gone (it turned the model
        # on a lean change — spurious for a lying clip; the CSV has no
        # yaw channel, so a turn is not faked from a tilt).
        _torso_now = _torso_smooth.get(frame)
        if _torso_now is None:
            try:
                _torso_now = math.radians(float(r["torso_lean_deg"]))
            except (TypeError, ValueError):
                _torso_now = math.pi
        # v5 FIX 2026-11-07 (471 W2: standing + bending forward): split
        # the torso lean between Root tip and spine bend. total_tip =
        # wrap(pi - torso) is the full image-plane tip. Root gets
        # (1-stand) of it; the spine (lean axis, lax["spine_lean"]) gets
        # -stand of it. The spine term is NEGATED: probe_spine_axis.py
        # measured that +rotation on the spine's lean axis (2, local Z
        # ~ world -Y) moves the spine probe angle OPPOSITE to +rotation
        # on the Root's axis 1 (Root +0.35 rad -> probe -20.05 deg;
        # spine axis 2 +0.35 rad -> probe +20.1 deg; equal magnitude).
        # stand=1 (standing): Root ~0, spine bends. stand=0 (lying):
        # Root tips, spine neutral. The torso's world orientation is
        # unchanged vs v4 (Root + spine = total_tip about the camera
        # axis). The v7 limb aim solve reads the exact parent rotation,
        # so arms and legs follow the torso/pelvis correctly.
        _total_tip = _wrap_pi(math.pi - _torso_now)
        _stand_now = _stand.get(frame, 1.0)
        # v6 FIX 2026-11-07 (471 W1: supine roll — she was lying ON HER
        # SIDE, back/ass facing away, belly facing the camera). The v3/v4/v5
        # Root tip rotates about the Root's local Y (the camera axis), which
        # tips the body in the image plane but NEVER changes the belly
        # direction — the belly stays facing the camera, so a lying body
        # lands on its side, not on its back. MEASURED (probe_roll.py,
        # probe_roll_axis.py, 2026-11-07): render belly 98.5 deg from up at
        # the f1985 thrust peak (spine local Z = the front), source belly
        # 21.8 deg from up (front = cross(long, leftRight) from the pose
        # CSV, camera coords -> Blender world). Roll offset about the long
        # axis = -90.1 deg at f1985 (-82.5..-90.6 across f1867/f1985/f2041/
        # f2102). The correction is a +90 deg roll about the body's long
        # axis. It CANNOT be an euler[2] in XYZ mode — that is a yaw about
        # world Z (belly stays horizontal, probe proved it). The roll is
        # R = Ry(tip) @ Rz(roll), which in euler terms is mode 'ZYX' with
        # euler = (0, tip, roll) (probe_roll_fix.py: ZYX +90 gives belly
        # 48.0 deg from up at f1985, 33.7 at f1867, torso image angle
        # unchanged within 2 deg; -90 puts the belly DOWN). Roll scales
        # with (1-stand) like the tip, so standing clips (stand=1) get
        # roll 0 and are unchanged; lying clips (stand=0) get the full
        # 90 deg. Residual: the chest front sits ~48 deg from up (the
        # spine's local bend), vs the source ~22 deg — the body reads
        # supine (belly up, back on the ground), not on its side.
        _tip = (1.0 - _stand_now) * _total_tip
        _roll = (1.0 - _stand_now) * (math.pi / 2.0)
        _rb = pb[mp["hips_loc"]]
        _rb.rotation_mode = "ZYX"
        _rb.rotation_euler = (0.0, _tip, _roll)
        try:
            bend = max(-1.0, min(1.0, (float(r["sh_hip_dy"]) - med_shdy) * 2.0))
        except (TypeError, ValueError):
            bend = 0.0
        # v7: spine/chest keep their v5/v6 euler rotations, but set as FULL
        # eulers so the analytic chain below matches the posed bones
        # exactly (set_rot only touched one component and left the others
        # at their evaluated values).
        _spine_e = (bend, 0.0, -_stand_now * _total_tip)
        _chest_e = (bend, 0.0, 0.0)
        _sb = pb[mp["spine"]]
        _sb.rotation_mode = "XYZ"
        _sb.rotation_euler = _spine_e
        _cb = pb[mp["chest"]]
        _cb.rotation_mode = "XYZ"
        _cb.rotation_euler = _chest_e
        # ---- v7: analytic posed-world-rotation chain + limb aim solve ----
        # _pose_rot holds this frame's local pose rotations; the aim solve
        # reads the PARENT's posed world rotation from it (parents are
        # solved before children: upperArm before forearm, thigh before
        # shin before foot).
        _pose_rot = {}
        _pose_rot[mp["hips_loc"]] = Euler((0.0, _tip, _roll), "ZYX").to_matrix()
        _pose_rot[mp["spine"]] = Euler(_spine_e, "XYZ").to_matrix()
        _pose_rot[mp["chest"]] = Euler(_chest_e, "XYZ").to_matrix()
        _posed_cache = {}
        for _job in _LIMB_JOBS:
            _ang = _limb_ang.get(_job, {}).get(frame)
            _bn = mp[_job]
            _b = pb[_bn]
            if _ang is None:
                # Gated this frame (an endpoint unseen): hold the last
                # computed pose — never key a guessed/interpolated pose
                # as if it were seen. (W1 has zero gated limb frames.)
                _Rm = _last_pose.get(_job, Matrix.Identity(3))
            else:
                _Rm = _aim_rot(_job, _ang, _pose_rot, _posed_cache)
                _last_pose[_job] = _Rm
            _pose_rot[_bn] = _Rm
            _b.rotation_mode = "QUATERNION"
            _b.rotation_quaternion = _Rm.to_quaternion()
        # face: only mapped channels present in this CSV row
        fr = face_rows.get(int(float(r["frame"])))
        shape_vals = {}
        if fr is not None:
            for ch, targets in face_plan.items():
                try:
                    v = float(fr[ch])
                except (TypeError, ValueError, KeyError):
                    continue
                for t in targets:
                    if t in pb:
                        b = pb[t]
                        b.rotation_mode = "XYZ"
                        b.rotation_euler[a.face_axis] = max(
                            -a.face_scale,
                            min(a.face_scale, v * a.face_scale))
                if ch in shape_map:
                    for key in shape_map[ch]:
                        shape_vals[key] = max(
                            shape_vals.get(key, 0.0),
                            max(0.0, min(1.0, v)))
            for key, val in shape_vals.items():
                kb = shape_keys.key_blocks.get(key) if shape_keys else None
                if kb is not None:
                    kb.value = val
        for job in mp:
            name = mp[job]
            if name in pb:
                if job in _LIMB_JOBS:
                    # v7: limbs are keyed as quaternions (aim solve)
                    pb[name].keyframe_insert(data_path="rotation_quaternion", frame=frame)
                else:
                    pb[name].keyframe_insert(data_path="rotation_euler", frame=frame)
                if job == "hips_loc":
                    pb[name].keyframe_insert(data_path="location", frame=frame)
        if fr is not None:
            for targets in face_plan.values():
                for t in targets:
                    if t in pb:
                        pb[t].keyframe_insert(data_path="rotation_euler", frame=frame)
            for key in shape_vals:
                kb = shape_keys.key_blocks.get(key) if shape_keys else None
                if kb is not None:
                    kb.keyframe_insert(data_path="value", frame=frame)
        n_keys += 1
    scene.frame_start = 1
    scene.frame_end = max(int(float(r["frame"])) + 1 for r in rows)
    bpy.ops.object.mode_set(mode="OBJECT")
    result = {"action": a.action, "model": a.model, "frames_keyed": n_keys,
              "frame_start": scene.frame_start, "frame_end": scene.frame_end,
              "armature": arm.name, "hidden_meshes": hidden,
              "face_channels_keyed": sorted(face_plan),
              "face_channels_skipped": sorted(skipped),
              "face_axis": a.face_axis, "face_scale": a.face_scale,
              "limb_axes": lax,
              "limb_mode": "v7-aim-quaternion",
              "limb_hinge_sign": _hinge_sign,
              "shape_map_channels": sorted(shape_map),
              "shape_action": shape_action.name if shape_action else None,
              "ik_constraints_muted": ik_muted,
              "override_constraints_muted": copy_muted,
              "face_rows_keyed": len(face_rows), "hand_rows_detected": hand_rows}
    if a.out_blend:
        bpy.ops.wm.save_as_mainfile(filepath=a.out_blend)
    if a.out_json:
        json.dump(result, open(a.out_json, "w"), indent=1)
    print(json.dumps(result))

main()
