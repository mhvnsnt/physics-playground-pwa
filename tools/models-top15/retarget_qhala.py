#!/usr/bin/env python3
"""Qhala lane Phase B retarget — RUNS INSIDE BLENDER ONLY, when the slot is free.

Usage:
  blender -b -t 2 -noaudio --python retarget_qhala.py -- \
      <video_folder> <csv_prefix> <out_blend> <run_log.json>
  e.g. csv_prefix "v153" for video153 (files v153_pose.csv ...) or "v"
  for folders using vpose.csv / vface_blendshapes.csv (331, 367).

Design (fixed at prep; see STATUS-QHALA.md):
- Source: a COPY of ~/workspace/bare-base-work/qhala/qhala_bare.blend
  (qhala_rig, 1463 bones). The original is never opened for writing.
- Body: IK targets from pose-CSV 3D landmarks (hand_ik, foot_ik, poles),
  pelvis/spine/head from hip centre + torso lean. FK limb bones are NOT
  driven (they stay T-posed and do not drive Qhala's mesh).
- Face: blendshape CSV -> mappings/qhala.json, rotation_euler axis Y,
  0.35 rad scale (the face_test.py provisional convention), summed per
  bone and clamped. Candidate channels only through their shared mapped
  control. No tongue column exists in these clips, tongue stays still.
- Fingers: hand-landmark curl proxy -> bip_* finger bones, X axis
  (the frontback build_fix.py pattern). Provisional; stills review judges.
- Gaps: undetected frames HOLD the last good value (keyed every frame,
  never interpolated across a cut). All 5 picks are single-take.
- Scale: model shoulder width (probe.json rest measurements) / median
  source shoulder width in px. Landmarks converted px first (x*W, y*H),
  then scaled. Anchor: median source hip centre -> model pelvis rest pos.
- Axes (verify on stills before rendering a full clip):
  world X = image x (camera at -Y looking +Y, image right = +X);
  world Z up = (hip_cy_med - y_px) * scale; world Y depth = pelvis_y +
  MediaPipe z (negative = toward camera = -Y) * W * scale.
- No depsgraph evaluation while keying: driven bones' parents are
  unkeyed, so basis = bone.matrix_local^-1 @ M_des (armature space).
"""
import csv, json, math, os, shutil, sys
from mathutils import Vector, Matrix

LANE = "/home/hatch/workspace/models-do-top15/qhala-lane"
BARE = "/home/hatch/workspace/bare-base-work/qhala/qhala_bare.blend"
MAP_PATH = "/home/hatch/workspace/face-tongue-wiring/mappings/qhala.json"
PROBE_PATH = os.path.join(LANE, "probe.json")

# --- provisional face conventions (face_test.py): verify on stills ---
FACE_AXIS = 1            # rotation_euler index (Y)
FACE_SCALE = 0.35        # rad at blendshape value 1.0
FACE_CLAMP = 0.5         # rad, summed per bone
EYE_SCALE = 0.25         # rad at look value 1.0
FINGER_SCALE = 0.8
# Sibling-lane lesson: fingers are NOT keyed by this method — wrists follow
# the arms, fingers stay relaxed. Never claim a clip as finger-retargeted.
FINGER_KEYING = False
# Relaxed-arm fallback (armfix v2, world): hands at side plane, poles behind.
RELAX_HAND = {'l': (0.200, -0.010, 0.995), 'r': (-0.200, -0.010, 0.995)}
RELAX_POLE = {'l': (0.270, 0.170, 1.230), 'r': (-0.270, 0.170, 1.230)}

def log(*a):
    print(*a, flush=True)

def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))

def csv_path(folder, prefix, kind):
    """kind e.g. 'pose' -> v153_pose.csv, or vpose.csv for 331/367 folders."""
    for cand in (f"{prefix}_{kind}.csv", f"v{kind}.csv"):
        p = os.path.join(folder, cand)
        if os.path.exists(p):
            return p
    return os.path.join(folder, f"{prefix}_{kind}.csv")

def fval(row, key, default=None):
    try:
        v = float(row[key])
        return v
    except Exception:
        return default

def median(vals):
    s = sorted(vals); n = len(s)
    if n == 0: return 0.0
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2

EDGE_GATED = {}
def lm(row, name, edge=0.0):
    """(x, y, z) normalized landmark or None.

    Sibling-lane lesson: key a limb only when the endpoint is really seen
    (visibility >= 0.5); otherwise None so the caller holds rest.
    Frame-bounds lesson (153, found on re-test 2026-11-05): a landmark
    OUTSIDE the frame (or within `edge` of its border) is NOT seen,
    however confident MediaPipe claims to be — it extrapolates landmarks
    past the frame edge, and the fixed-scale 2D->3D map turns those into
    floating feet / folded legs. In 153 the ankles are never clearly
    in-frame (0/1905 frames with either ankle at y<0.95 and v>=0.5), yet
    926 frames drove feet from y>1 ankles to z~0.74 m, a deep crouch the
    source (standing dance, feet on the floor) never shows. Legs
    (ankle/knee/heel) therefore use edge=0.05; arms/face use edge=0.
    """
    x, y, z = fval(row, name + "_x"), fval(row, name + "_y"), fval(row, name + "_z")
    v = fval(row, name + "_v")
    if x is None or y is None or z is None:
        return None
    if v is not None and v < 0.5:
        return None
    if x < edge or x > 1.0 - edge or y < edge or y > 1.0 - edge:
        if v is not None and v >= 0.5:
            EDGE_GATED[name] = EDGE_GATED.get(name, 0) + 1
        return None
    return (x, y, z)

def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    folder, prefix, out_blend, run_log = argv[0], argv[1], argv[2], argv[3]
    probe = json.load(open(PROBE_PATH))
    mapping = json.load(open(MAP_PATH))["mapping"]
    candidates = set(json.load(open(MAP_PATH)).get("candidates", []))

    pose_rows = read_csv(csv_path(folder, prefix, "pose"))
    bs_rows = read_csv(csv_path(folder, prefix, "face_blendshapes"))
    hand_rows = read_csv(csv_path(folder, prefix, "hands"))
    bp_rows = read_csv(csv_path(folder, prefix, "body_params"))
    n = len(pose_rows)
    log("CLIP", folder, "frames", n)

    # --- frame size + scale from medians over detected pose rows ---
    W = fval(bp_rows[0], "frame_w_px") or 720
    H = fval(bp_rows[0], "frame_h_px") or 1280
    det_pose = [r for r in pose_rows if r.get("detected") == "1"]
    sh_px = [fval(r, "shoulder_width") * W for r in det_pose
             if fval(r, "shoulder_width") is not None]
    med_sh_px = median(sh_px)
    model_sh_m = probe["rest_measurements"]["shoulder_width_m"]
    scale = model_sh_m / med_sh_px if med_sh_px else 0.0
    hip_cx_med = median([fval(r, "hip_cx") * W for r in det_pose])
    hip_cy_med = median([fval(r, "hip_cy") * H for r in det_pose])
    log("SCALE px_w", W, "px_h", H, "med_shoulder_px", round(med_sh_px, 1),
        "model_shoulder_m", model_sh_m, "scale_m_per_px", round(scale, 6),
        "hip_cx_med_px", round(hip_cx_med, 1), "hip_cy_med_px", round(hip_cy_med, 1))

    rest = probe["rest_world"]
    pelvis_rest = Vector(rest["hips"])
    # Rest foot-IK positions (probe rest_world) — feet hold REST here when
    # the ankle is not seen (vis >= 0.5 gate in lm()), per sibling lesson.
    # Rest knee-pole positions likewise (rig rest: y -0.88, in front).
    foot_rest = {}
    pole_rest = {}
    for side in ("l", "r"):
        p = rest.get(f"bip_foot_ik_{side}")
        foot_rest[side] = Vector(p) if p else None
        q = rest.get(f"bip_hip_ik_target_{side}")
        pole_rest[side] = Vector(q) if q else None
    log("PELVIS_REST", list(pelvis_rest), "FOOT_REST", {k: (list(v) if v else None) for k, v in foot_rest.items()},
        "KNEE_POLE_REST", {k: (list(v) if v else None) for k, v in pole_rest.items()})

    def to_world(nx, ny, nz):
        """Normalized MediaPipe landmark -> model world (metres)."""
        x = pelvis_rest.x + (nx * W - hip_cx_med) * scale
        z = pelvis_rest.z + (hip_cy_med - ny * H) * scale
        y = pelvis_rest.y + (nz or 0.0) * W * scale
        return Vector((x, y, z))

    # --- open a copy of the bare file ---
    shutil.copyfile(BARE, out_blend)
    import bpy
    bpy.ops.wm.open_mainfile(filepath=out_blend)
    sc = bpy.context.scene
    rig = bpy.data.objects["qhala_rig"]
    rig_mw_inv = rig.matrix_world.inverted()
    pb = rig.pose.bones
    bones = set(rig.data.bones.keys())

    def pick(names):
        for nm in names:
            if nm in bones:
                return nm
        return None

    pelvis_bone = pick(["hips", "torso", "root"])
    # VERIFIED drive path (bone_dump2.json): hips -> MCH-bip_pelvis /
    # MCH-bip_spine_0; torso -> MCH-bip_spine_0/1 (parent); chest ->
    # MCH-bip_spine_1/2. The bip_spine_*_fk bones drive NOTHING (no
    # constraint copies from them) — they are dead-end FK controls, so
    # they are NOT keyed. Torso + chest are the real spine drivers.
    spine_bones = [b for b in ["torso", "chest"] if b in bones]
    head_bone = pick(["head", "bip_head"])
    neck_bone = pick(["neck", "bip_neck"])
    log("BONES pelvis", pelvis_bone, "spine", spine_bones,
        "head", head_bone, "neck", neck_bone)
    # IK targets / poles present?
    ik = {}
    for side in ("l", "r"):
        ik[("hand", side)] = pick([f"bip_hand_ik_{side}"])
        # VERIFIED pole_subtarget of the MCH-bip_lowerArm_ik IK constraint
        # (bone_dump2.json): the elbow pole IS bip_UpperArm_ik_target_*.
        # The MCH-*.parent bone is a mechanism parent, NOT the pole.
        ik[("hand_pole", side)] = pick([f"bip_UpperArm_ik_target_{side}"])
        ik[("foot", side)] = pick([f"bip_foot_ik_{side}"])
        # VERIFIED pole_subtarget of the MCH-bip_knee_ik IK constraint:
        # the knee pole IS bip_hip_ik_target_* (rest: y -0.88, in front).
        ik[("foot_pole", side)] = pick([f"bip_hip_ik_target_{side}"])
        ik[("heel", side)] = pick([f"bip_foot_heel_ik_{side}"])
        ik[("spin", side)] = pick([f"bip_foot_spin_ik_{side}"])
    log("IK", {f"{k[0]}_{k[1]}": v for k, v in ik.items()})

    # --- basis helper: desired armature-space matrix -> pose location/quat ---
    # Parents are unkeyed, so basis = bone.matrix_local^-1 @ M_des.
    def set_bone_matrix(bname, M_des_world, rot_only=False):
        b = pb.get(bname)
        if b is None:
            return False
        M_des = rig_mw_inv @ M_des_world
        basis = rig.data.bones[bname].matrix_local.inverted() @ M_des
        if not rot_only:
            b.location = basis.translation
        b.rotation_mode = "QUATERNION"
        b.rotation_quaternion = basis.to_quaternion()
        return True

    def set_bone_loc(bname, pos_world):
        b = pb.get(bname)
        if b is None:
            return False
        M_rest = rig.data.bones[bname].matrix_local
        des = rig_mw_inv @ Vector(pos_world)
        # keep rest rotation: M_des = T(des) @ R(rest)
        M_des = Matrix.Translation(des) @ M_rest.to_3x3().to_4x4()
        basis = M_rest.inverted() @ M_des
        b.location = basis.translation
        b.rotation_mode = "QUATERNION"
        b.rotation_quaternion = basis.to_quaternion()
        return True

    def key(bname, path, fr):
        b = pb.get(bname)
        if b is None:
            return
        try:
            b.keyframe_insert(data_path=path, frame=fr)
        except Exception as e:
            log("KEY_FAIL", bname, path, repr(e))

    # face bones: rotation_mode XYZ, axis FACE_AXIS
    face_bones = set()
    for ch, spec in mapping.items():
        face_bones.update(spec["targets"])
    for fb in face_bones:
        if fb in pb:
            pb[fb].rotation_mode = "XYZ"
    if head_bone and head_bone in pb:
        pb[head_bone].rotation_mode = "XYZ"
    for sb in spine_bones:
        pb[sb].rotation_mode = "XYZ"

    # --- medians for lean/bend reference ---
    med_lean = median([fval(r, "torso_lean_deg") or 0.0 for r in det_pose])
    med_shdy = median([fval(r, "sh_hip_dy") or 0.0 for r in det_pose])

    # --- per-frame state (held values) ---
    held = {"pose": None, "bs": None, "hands": None}
    held_counts = {"pose": 0, "bs": 0, "hands": 0}
    cand_used = set()
    n_keys = 0
    sc.render.fps = 30
    sc.frame_start = 1
    sc.frame_end = n

    for i in range(n):
        fr = i + 1
        prow = pose_rows[i]
        bsrow = bs_rows[i] if i < len(bs_rows) else {}
        hrow = hand_rows[i] if i < len(hand_rows) else {}
        if prow.get("detected") == "1":
            held["pose"] = prow
        else:
            held_counts["pose"] += 1
        if bsrow.get("detected") == "1":
            held["bs"] = bsrow
        else:
            held_counts["bs"] += 1
        if hrow.get("detected") == "1":
            held["hands"] = hrow
        else:
            held_counts["hands"] += 1
        if held["pose"] is None:
            continue  # no good pose yet; nothing to key
        pr = held["pose"]

        # ---- pelvis location from hip centre ----
        hip_cx = fval(pr, "hip_cx", 0.5) * W
        hip_cy = fval(pr, "hip_cy", 0.5) * H
        hip_z = median([v for v in (fval(pr, "l_hip_z"), fval(pr, "r_hip_z"))
                        if v is not None] or [0.0])
        pelvis_pos = Vector((
            pelvis_rest.x + (hip_cx - hip_cx_med) * scale,
            pelvis_rest.y + hip_z * W * scale,
            pelvis_rest.z + (hip_cy_med - hip_cy) * scale))
        if pelvis_bone:
            set_bone_loc(pelvis_bone, pelvis_pos)
            key(pelvis_bone, "location", fr)

        # ---- spine / head from torso lean + ear line ----
        # Sibling-lane lesson: torso_lean_deg wraps at +-180 (median ~171
        # in 153, 61 jumps >90 deg). Wrap the deviation to [-180, 180]
        # BEFORE keying, or the spine/head spin wildly at every wrap.
        lean_raw = (fval(pr, "torso_lean_deg") or med_lean) - med_lean
        lean = math.radians((lean_raw + 180.0) % 360.0 - 180.0)
        bend = max(-1.0, min(1.0, ((fval(pr, "sh_hip_dy") or med_shdy) - med_shdy) * 2.0))
        for sb in spine_bones:
            b = pb[sb]
            b.rotation_euler[1] = lean * (1.0 / max(1, len(spine_bones)))
            b.rotation_euler[0] = bend * 0.5 * (1.0 / max(1, len(spine_bones)))
            key(sb, "rotation_euler", fr)
        # head tilt from ear line; pitch from nose vs ear-mid height
        l_ear, r_ear, nose = lm(pr, "l_ear"), lm(pr, "r_ear"), lm(pr, "nose")
        if head_bone and l_ear and r_ear:
            dx = l_ear[0] - r_ear[0]
            dy = l_ear[1] - r_ear[1]
            tilt = math.atan2(dy, dx)  # image-plane roll of the head
            b = pb[head_bone]
            b.rotation_euler[2] = -tilt * 0.5
            b.rotation_euler[1] = lean * 0.6
            if nose:
                ear_mid_y = (l_ear[1] + r_ear[1]) / 2
                b.rotation_euler[0] = max(-0.4, min(0.4, (nose[1] - ear_mid_y) * 2.0))
            key(head_bone, "rotation_euler", fr)

        # ---- IK limbs ----
        for side, wkey, ekey, akey in (("l", "l_wrist", "l_elbow", "l_ankle"),
                                      ("r", "r_wrist", "r_elbow", "r_ankle")):
            w = lm(pr, wkey)
            if w and ik[("hand", side)]:
                set_bone_loc(ik[("hand", side)], to_world(*w))
                key(ik[("hand", side)], "location", fr)
                key(ik[("hand", side)], "rotation_quaternion", fr)
            elif ik[("hand", side)]:
                set_bone_loc(ik[("hand", side)], RELAX_HAND[side])
                key(ik[("hand", side)], "location", fr)
            e = lm(pr, ekey)
            if e and ik[("hand_pole", side)]:
                ep = to_world(*e)
                # elbow poles sit behind the model (+Y); knees in front (-Y)
                ep.y += 0.15
                ep.x += 0.05 if side == "l" else -0.05
                set_bone_loc(ik[("hand_pole", side)], ep)
                key(ik[("hand_pole", side)], "location", fr)
            elif ik[("hand_pole", side)]:
                set_bone_loc(ik[("hand_pole", side)], RELAX_POLE[side])
                key(ik[("hand_pole", side)], "location", fr)
            a = lm(pr, akey, edge=0.05)
            if a and ik[("foot", side)]:
                set_bone_loc(ik[("foot", side)], to_world(*a))
                key(ik[("foot", side)], "location", fr)
                key(ik[("foot", side)], "rotation_quaternion", fr)
            elif ik[("foot", side)] and foot_rest[side] is not None:
                # Ankle not seen: hold rest (feet planted), never invented.
                set_bone_loc(ik[("foot", side)], foot_rest[side])
                key(ik[("foot", side)], "location", fr)
            k = lm(pr, "l_knee" if side == "l" else "r_knee", edge=0.05)
            if k and ik[("foot_pole", side)]:
                kp = to_world(*k)
                kp.y -= 0.15  # knee pole in front of the knee (-Y)
                set_bone_loc(ik[("foot_pole", side)], kp)
                key(ik[("foot_pole", side)], "location", fr)
            elif ik[("foot_pole", side)] and pole_rest[side] is not None:
                # Knee not seen: hold the rig's rest pole, never invented.
                set_bone_loc(ik[("foot_pole", side)], pole_rest[side])
                key(ik[("foot_pole", side)], "location", fr)
            heel = lm(pr, "l_heel" if side == "l" else "r_heel", edge=0.05)
            if heel and ik[("heel", side)]:
                set_bone_loc(ik[("heel", side)], to_world(*heel))
                key(ik[("heel", side)], "location", fr)
        n_keys += 1

        # ---- face ----
        if held["bs"] is not None:
            br = held["bs"]
            acc = {}
            for ch, spec in mapping.items():
                if ch.startswith("eyeLook"):
                    continue
                v = fval(br, ch)
                if v is None or v == 0.0:
                    continue
                if ch in candidates:
                    cand_used.add(ch)
                for t in spec["targets"]:
                    if t in pb:
                        acc[t] = acc.get(t, 0.0) + v * FACE_SCALE
            for t, val in acc.items():
                pb[t].rotation_euler[FACE_AXIS] = max(-FACE_CLAMP, min(FACE_CLAMP, val))
                key(t, "rotation_euler", fr)
            # eyes: look channels onto eye.l / eye.r (provisional axes)
            for side, suf in (("l", "Left"), ("r", "Right")):
                up = fval(br, "eyeLookUp" + suf) or 0.0
                down = fval(br, "eyeLookDown" + suf) or 0.0
                out = fval(br, "eyeLookOut" + suf) or 0.0
                inn = fval(br, "eyeLookIn" + suf) or 0.0
                eb = pb.get("eye." + side)
                if eb is not None:
                    eb.rotation_euler[0] = (down - up) * EYE_SCALE
                    eb.rotation_euler[1] = ((out - inn) if side == "l" else (inn - out)) * EYE_SCALE
                    key("eye." + side, "rotation_euler", fr)
            # fingers from hand landmarks (curl proxy), when hands held
            # DISABLED per sibling-lane lesson (FINGER_KEYING=False):
            # fingers stay relaxed; never claimed as finger-retargeted.
            if FINGER_KEYING and held["hands"] is not None:
                hr = held["hands"]
                # assign each detected hand to nearest pose wrist
                lw, rw = lm(pr, "l_wrist"), lm(pr, "r_wrist")
                for h in (0, 1):
                    label = hr.get(f"hand{h}_label")
                    try:
                        wx = float(hr[f"hand{h}_lm0_x"]); wy = float(hr[f"hand{h}_lm0_y"])
                    except Exception:
                        continue
                    d_l = ((wx - lw[0]) ** 2 + (wy - lw[1]) ** 2) if lw else 9
                    d_r = ((wx - rw[0]) ** 2 + (wy - rw[1]) ** 2) if rw else 9
                    side = "l" if d_l <= d_r else "r"
                    # finger curl: angle between MCP->PIP and PIP->tip segments
                    finger_lms = {"thumb": (1, 2, 4), "index": (5, 6, 8),
                                  "middle": (9, 10, 12), "ring": (13, 14, 16),
                                  "pinky": (17, 18, 20)}
                    for fname, (a, b, c) in finger_lms.items():
                        try:
                            pa = Vector((float(hr[f"hand{h}_lm{a}_x"]),
                                         float(hr[f"hand{h}_lm{a}_y"]),
                                         float(hr[f"hand{h}_lm{a}_z"])))
                            pbv = Vector((float(hr[f"hand{h}_lm{b}_x"]),
                                          float(hr[f"hand{h}_lm{b}_y"]),
                                          float(hr[f"hand{h}_lm{b}_z"])))
                            pc = Vector((float(hr[f"hand{h}_lm{c}_x"]),
                                         float(hr[f"hand{h}_lm{c}_y"]),
                                         float(hr[f"hand{h}_lm{c}_z"])))
                        except Exception:
                            continue
                        v1 = (pbv - pa); v2 = (pc - pbv)
                        if v1.length == 0 or v2.length == 0:
                            continue
                        ang = v1.angle(v2)  # 0 straight .. ~1.5 curled
                        for idx, fac in ((0, 0.4), (1, 0.7), (2, 1.0)):
                            bn = f"bip_{fname}_{idx}_{side}"
                            if bn in pb:
                                pb[bn].rotation_mode = "XYZ"
                                pb[bn].rotation_euler[0] = ang * fac * FINGER_SCALE
                                key(bn, "rotation_euler", fr)
        if fr % 200 == 0:
            log("KEYED", fr, "/", n)

    bpy.ops.wm.save_mainfile()
    log("RETARGET_SAVED", out_blend, "frames_keyed", n_keys)
    with open(run_log, "w") as f:
        json.dump({"clip_folder": folder, "frames": n, "frames_keyed": n_keys,
                   "scale_m_per_px": scale, "med_shoulder_px": med_sh_px,
                   "hip_cx_med_px": hip_cx_med, "hip_cy_med_px": hip_cy_med,
                   "pelvis_bone": pelvis_bone, "spine_bones": spine_bones,
                   "head_bone": head_bone, "neck_bone": neck_bone,
                   "ik": {f"{k[0]}_{k[1]}": v for k, v in ik.items()},
                   "held_counts": held_counts,
                   "candidate_channels_used": sorted(cand_used),
                   "lean_wrapped_deg": True,
                   "visibility_gate": 0.5,
                   "edge_gate": 0.05,
                   "edge_gated": EDGE_GATED,
                   "fingers_keyed": FINGER_KEYING,
                   "ik_constraints_muted": False,
                   "ik_constraints_note": "IK targets drive the mesh through "
                   "the live IK constraints; muting them would freeze the "
                   "limbs in T-pose. This lane keys IK target locations, "
                   "not FK rotations, so the sibling mute-FK lesson does "
                   "not apply here; constraints stay live by design. "
                   "Verified: MCH-bip_lowerArm_ik IK-targets "
                   "MCH-bip_UpperArm_ik_target (child of bip_hand_ik), "
                   "pole bip_UpperArm_ik_target; MCH-bip_knee_ik "
                   "IK-targets MCH-bip_hip_ik_target, pole "
                   "bip_hip_ik_target; ORG limbs COPY_TRANSFORMS from "
                   "the MCH/IK chain; DEF bones deform the mesh.",
                   "basis_note": "set_bone_loc assumes unkeyed parents; "
                   "hips/chest are children of the keyed torso, so pelvis "
                   "and chest positions carry a small torso-rotation "
                   "approximation (bounded ~4 cm at extreme lean). "
                   "Stills check judges it.",
                   "out_blend": out_blend}, f, indent=1)
    log("RUN_LOG", run_log)

main()
