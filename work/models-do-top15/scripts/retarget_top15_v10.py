#!/usr/bin/env python3
"""v10 — copy of retarget_top15_v9.py for the Pond W1 full-body life pass
(FULLBODY-DIAGNOSIS-2026-11-08.md + FULLBODY-RESEARCH-2026-11-08.md).
v9 is untouched. Everything except the items below is EXACTLY v9.

NEW in v10 (retarget level — the base the life layers build on):
 1. ELBOW POLE (FOOT-GROUND-SYSTEM.md L8, research §1): after the v9
    forearm aim, a twist correction about the shoulder->wrist axis rolls
    the elbow toward the pole direction. The wrist target NEVER moves
    (rotation about the aim axis only). Pole direction: the source's own
    2D elbow offset from the shoulder->wrist line (image plane) + an
    anatomical depth component (elbows point out-back, away from the
    chest front, +Y in the retarget world frame when supine). Falls back
    to the anatomical pole alone when the source offset is ~0.
    Per-frame twist degrees are logged (pole_twist_deg) for verification.
 2. FINGER KEYS (research §2): bone-aim mapping (three-mediapipe-rig
    MIT pattern — orient each finger bone at the next landmark in its
    chain via the same shortest-arc aim as the forearms). Joint-angle
    curl (open-source-hands MIT pattern) is computed and logged per
    frame for verification, but the AIM is what keys the bones (it needs
    no per-bone bend-axis probe). Only detected frames are aimed;
    undetected frames HOLD the last detected value (keyed every frame —
    no invented finger poses in the 137 undetected frames).
 3. FOOT KEYS (FOOT-GROUND-SYSTEM.md §1.1 root cause #1): foot.L/R
    ROTATION is OVERWRITTEN (probe 2026-11-08: the v7 bake DOES key
    foot.L/R rotation_quaternion, 3,615 frames each — the "v5-v9 never
    keyed feet" claim was wrong; what is missing is foot LOCATION and
    toe keys, and the keyed rotation is 31 deg wrong in side view).
    Swing from the tracked heel->foot direction; when --ground says the
    foot is in contact, the foot is clamped FLAT on the contact plane
    (the tracked foot angle is 31 deg wrong in side view — flat-on-surface
    is the truth, source frames are the proof).
 4. SIT-UP + PELVIS DIAGNOSTICS: per-frame _stand / _total_tip /
    _torso_now / Root loc Z / spine euler are logged to the JSON so the
    probe can say whether the sit-up and the pelvis rise survive the
    retarget. --hip-z-scale (default 1.0) scales the Root Z from
    hip_cy. SET AFTER the Blender probe answers why the pelvis sags —
    it defaults to v9, not to a guessed fix.
 5. SUPINE ROLL RESTORED (v10 FIX 2026-11-10, v10 bake agent): the v6
    roll was lost in the v7->v8 rewrite — v8/v9 key the Root tip only
    (XYZ axis 1), so the v8 bake lies on its side (Root euler Z 0 deg
    at f1896, spine head Z 0.5900 m) where v7 lies supine (ZYX euler
    (0, tip, +90 deg), spine head Z 0.7427 m). Restored verbatim from
    v7, with the roll (1-stand)*90 deg independent of the tip.
 6. SHAREFIX (v10 FIX 2026-11-10, sharefix agent): --situp-share is
    REMOVED. Measured (BAKE-V10-REPORT + BAKE-V10-SHARE0-REPORT): no
    single share value reproduces v7 — 0.5 gets the legs right and
    the torso wrong (sits up 44-53 deg, pelvis head 1.72 m), 0.0 gets
    the torso right and the legs wrong (raised foot 0.48-1.02 m vs
    v7 1.97-2.37 m). Root cause: the v8/v9 rewrite replaced v7's
    quaternion limb aim with single-axis euler swings, and no
    single-axis swing about a parent-fixed axis can reach the target
    direction once the Root roll (+90 deg) moves the swing axis out
    of the camera axis (v7 header: "the target direction in parent
    space sits nearly ALONG the hinge axis"). The fix restores v7's
    limb aim VERBATIM (_limb_ang absolute angles + _aim_rot +
    _hinge_sign) for upperArm/upperLeg/lowerLeg (forearms keep the
    v9 3D aim, feet keep the v10 keys). The Root carries the FULL tip
    again (share-0.0 behaviour) and spine.001 keeps only bend + the
    standing lean, as in v7. The pelvis inversion stays at v7's
    -0.23 m (the share was meant to fix it, but it cannot without
    breaking the pose).

SEQUENCING (parent decision, see FULLBODY-BUILD-REPORT-2026-11-08.md):
the pelvic build (build_pond_pelvic.py) runs on a COPY of a bake. If the
parent orders fresh-retarget-first, this script produces the v10 bake and
the pelvic build re-runs on it (its --probe/--out args support that; the
thigh dead-zone angle must be re-measured from the v10 bake). If the
parent orders layers-on-v8closed, the v10 retarget changes land instead
as post-bake curve surgery in life_layers_v10.py. Either way there is
ONE life system and ONE combined re-render — never two competing clips.
RUNS INSIDE BLENDER ONLY — DO NOT execute in this prep pass (RAM 562 MB
available at write time; Blender lock FREE but the queue is Daldri side
view first, then Jay's likeness-vs-Adri call).

Adapted retarget for models-do-top15. RUNS INSIDE BLENDER ONLY — DO NOT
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
    p.add_argument("--ground", default="",
                   help="v10: ground.json (FOOT-GROUND-SYSTEM L0/L1) — "
                        "per-foot contact states; feet clamp flat in contact.")
    p.add_argument("--hip-z-scale", type=float, default=1.0,
                   help="v10: scales Root Z from hip_cy. Default 1.0 = v9. "
                        "SET AFTER the probe answers the pelvis sag.")
    return p.parse_args(argv)


def seg_angle(p1, p2):
    return math.atan2(p2[0] - p1[0], p2[1] - p1[1])


# --- v9: OneEuro adaptive low-pass (Casiez, Roussel & Vogel, CHI 2012).
# Copied from the mocap pipeline's tracklib_v2.OneEuro (same class, same
# defaults) — the standard tool already wired into this project. Used here
# ONLY on the pose z column (the noisiest channel) before the 3D aim solve.
class _OneEuro:
    def __init__(self, min_cutoff=1.0, beta=0.0, d_cutoff=1.0):
        self.min_cutoff, self.beta, self.d_cutoff = min_cutoff, beta, d_cutoff
        self.x_prev, self.dx_prev, self.t_prev = None, 0.0, None

    def _alpha(self, cutoff, dt):
        tau = 1.0 / (2.0 * math.pi * cutoff)
        return 1.0 / (1.0 + tau / dt)

    def __call__(self, x, t):
        if self.t_prev is None:
            self.t_prev, self.x_prev = t, x
            return x
        dt = max(1e-6, t - self.t_prev)
        dx = (x - self.x_prev) / dt
        a_d = self._alpha(self.d_cutoff, dt)
        dx_hat = a_d * dx + (1 - a_d) * self.dx_prev
        cutoff = self.min_cutoff + self.beta * abs(dx_hat)
        a = self._alpha(cutoff, dt)
        x_hat = a * x + (1 - a) * self.x_prev
        self.x_prev, self.dx_prev, self.t_prev = x_hat, dx_hat, t
        return x_hat


# v9 aim constants (measured in probe_v9_dir3d.py, 2026-11-07):
#   z OneEuro 0.4/0.02: 3D forearm direction change max 3.7 deg (L) /
#   4.7 deg (R) per frame, snap window 0.8-4.4 deg — vs the 2D bend's
#   63 deg (L) / 25.8 deg (R) and the raw-3D 16/27.5 deg. Wrist lands
#   within 0.004-0.025 (norm units) of the tracked wrist in f18-21.
_V9_Z_CUTOFF = 0.4
_V9_Z_BETA = 0.02
# Source frame size (aspect only matters: x scaled by W, y by H).
# v333.mp4 is 1080x1920 (9:16); 540x960 is the same aspect.
_V9_SRC_W = 540.0
_V9_SRC_H = 960.0
# Forearm aim jobs (v7-style quaternion aim, 3D target direction).
_V9_AIM_JOBS = {"lowerArm_L": ("l_elbow", "l_wrist"),
                "lowerArm_R": ("r_elbow", "r_wrist")}

# --- v10: finger chains (MediaPipe hand landmark indices -> Pond bones).
# Landmarks: wrist 0; thumb CMC/MCP/IP/tip 1/2/3/4; fingers MCP/PIP/DIP/tip
# index 5/6/7/8, middle 9/10/11/12, ring 13/14/15/16, pinky 17/18/19/20.
# Bones exist in pond_boots.glb (333 report §1 F2: all 32). Bone names are
# VERIFIED at bake time against the armature (missing bone = abort, same
# rule as the body map) — the probe (probe_fullbody_v10.py) lists them.
_V10_FINGER_CHAINS = {
    "thumb": (("thumb.01", 1, 2), ("thumb.02", 2, 3), ("thumb.03", 3, 4)),
    "index": (("f_index.01", 5, 6), ("f_index.02", 6, 7), ("f_index.03", 7, 8)),
    "middle": (("f_middle.01", 9, 10), ("f_middle.02", 10, 11), ("f_middle.03", 11, 12)),
    "ring": (("f_ring.01", 13, 14), ("f_ring.02", 14, 15), ("f_ring.03", 15, 16)),
    "pinky": (("f_pinky.01", 17, 18), ("f_pinky.02", 18, 19), ("f_pinky.03", 19, 20)),
}
# Elbow pole (v10 item 1): anatomical depth component of the desired elbow
# direction, as a fraction of the image-plane offset length. Elbows point
# out-back (away from the chest front, +Y world when supine) and slightly
# down. TUNING, not a published number — the watch + the per-frame twist
# log decide whether it moves. Twist clamp: never roll the elbow more
# than 120 deg from the aimed pose.
_V10_POLE_DEPTH = 0.5
_V10_TWIST_CLAMP_DEG = 120.0
# Foot flat clamp (v10 item 3): foot swing sign is UNMEASURED (probe_sign.py
# never ran on foot.L/R) — legs use -1, feet inherit it; verify by watch
# after the bake and flip if the airborne foot mirrors the source.
_V10_FOOT_SIGN = -1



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
    # v9: OneEuro-smooth the pose z column (elbow + wrist, both arms)
    # before the 3D aim solve. z is the noisiest channel (wrist z p95
    # step 0.10-0.16, vs x/y smooth) — it breathes while the hand sits
    # still (R f58-62: z +0.12 -> +0.37 with wrist y constant 0.581).
    # Smoothed per joint, in frame order, t = frame/30. Keyed by Blender
    # frame (source frame + 1), like the rest of this script.
    _zsm = {}
    for _jn in ("l_elbow", "l_wrist", "r_elbow", "r_wrist"):
        _f = _OneEuro(min_cutoff=_V9_Z_CUTOFF, beta=_V9_Z_BETA)
        for _r in rows:
            try:
                _fr = int(float(_r["frame"])) + 1
                _zsm[(_fr, _jn)] = _f(float(_r[_jn + "_z"]), _fr / 30.0)
            except (TypeError, ValueError):
                pass
    print("V9_ZSMOOTH: %d smoothed z values (cutoff %.2f beta %.2f)"
          % (len(_zsm), _V9_Z_CUTOFF, _V9_Z_BETA))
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
    _pelvis_img = {}
    for _f, _t in _torso_smooth.items():
        _st = _stand.get(_f, 1.0)
        _tip = _wrap_pi(math.pi - _t)
        _pelvis_img[_f] = -((1.0 - _st) * _tip + math.pi)
    _limb_pairs = {"upperArm_L": ("l_shoulder", "l_elbow"),
                   "upperArm_R": ("r_shoulder", "r_elbow"),
                   "lowerArm_L": ("l_elbow", "l_wrist"),
                   "lowerArm_R": ("r_elbow", "r_wrist"),
                   "upperLeg_L": ("l_hip", "l_knee"),
                   "upperLeg_R": ("r_hip", "r_knee"),
                   "lowerLeg_L": ("l_knee", "l_ankle"),
                   "lowerLeg_R": ("r_knee", "r_ankle")}
    _unwrapped_dev = {}
    for _job, (_x, _y) in _limb_pairs.items():
        _vals = []
        _frames = []
        for _r in rows:
            try:
                if float(_r[_x + "_v"]) < 0.5 or float(_r[_y + "_v"]) < 0.5:
                    continue
                # v3: limb angle RELATIVE to the torso — the absolute
                # image angle of a limb includes the body's global
                # orientation, which the Root now carries. Keying the
                # absolute angle as a local rotation double-counts the
                # global tip (a lying body folds). For standing clips
                # the torso angle is ~constant, so the relative
                # deviation equals the old absolute deviation
                # (backward compatible). The bend series is already
                # relative (child-parent), so it needs no change.
                _fr = int(float(_r["frame"])) + 1
                _ang = seg_angle((float(_r[_x + "_x"]), float(_r[_x + "_y"])),
                                 (float(_r[_y + "_x"]), float(_r[_y + "_y"])))
                # v5: legs are children of the pelvis (Root), whose image
                # angle is _pelvis_img (Root tip only); arms are children
                # of the torso (Root + spine tip), whose image angle is
                # the torso angle. In v4 both were the torso angle because
                # the Root carried the full lean. The rest_rel is the same
                # for both (pelvis rest = torso rest = pi, pointing up).
                # (The lowerArm/lowerLeg entries built here are unused —
                # the keying loop prefers _bend for them — but the same
                # rule is applied for consistency.)
                if _job.startswith("upperLeg") or _job.startswith("lowerLeg"):
                    _ref = _pelvis_img.get(_fr)
                else:
                    _ref = _torso_smooth.get(_fr)
                if _ref is None:
                    continue
                _vals.append(_wrap_pi(_ang - _ref))
                _frames.append(_fr)
            except (TypeError, ValueError):
                continue
        if _vals:
            # v3 FIX 2026-11-07 (471 W1: legs vertically mirrored — knee
            # lowest, ankle highest, opposite of the source where the
            # knee is the highest point). The deviation reference must
            # be the REST relative angle (limb rest image angle minus
            # torso rest image angle), NOT the clip's circular mean or
            # median — the mean/median of a clip mixing standing and
            # lying is neither the rest pose nor a real angle (thigh
            # keyed +19 deg instead of the correct +50 deg, so the leg
            # pointed down instead of up-right and the shin folded the
            # wrong way). Rest angles measured from Pond's bind pose
            # (rest_pose_probe 2026-11-07, armature space = world):
            # upper_arm.L +90 deg, upper_arm.R -90 deg, thigh.L/R ~0
            # deg (down), spine +180 deg (up). So rest relative:
            # legs 0-180 = -180 deg; upperArm_L 90-180 = -90 deg;
            # upperArm_R -90-180 = -270 = +90 deg. Other models need
            # their own bind-pose measurement before using v3.
            _REST_REL = {"upperArm_L": math.radians(-90),
                         "upperArm_R": math.radians(90),
                         "lowerArm_L": math.radians(-90),
                         "lowerArm_R": math.radians(90),
                         "upperLeg_L": math.radians(-180),
                         "upperLeg_R": math.radians(-180),
                         "lowerLeg_L": math.radians(-180),
                         "lowerLeg_R": math.radians(-180)}
            _ref = _REST_REL[_job]
            _devs = [_wrap_pi(v - _ref) for v in _vals]
            _filt = list(_devs)
            _nfix = 0
            for _i in range(1, len(_devs) - 1):
                _m = sorted((_devs[_i - 1], _devs[_i], _devs[_i + 1]))[1]
                if abs(_wrap_pi(_devs[_i] - _m)) > 0.15:
                    _filt[_i] = _m
                    _nfix += 1
            if _nfix:
                print("SWING_FILTER %s: %d/%d frames median-filtered"
                      % (_job, _nfix, len(_devs)))
            # v3 FIX 2026-11-07 (471 W1: thigh world angle 13 deg vs
            # source 115.8 deg): the image-angle convention is MIRRORED
            # relative to the bone-rotation convention: image_angle =
            # -(Root + local + rest). Proof from the torso: Root -66 deg
            # + spine rest 180 deg = 114 deg, negated = -114 deg = the
            # source torso angle. For the thigh: local must be -T - R =
            # -115.8 + 66 = -49.8 deg, i.e. MINUS the relative deviation
            # (+49.8). Keying +52 deg gave a thigh world angle of 13 deg
            # (mirrored); -52 deg gives ~118 deg = the source.
            # v4 FIX 2026-11-07 (295 standing check FAIL: v3 mirrors the
            # LEFT arm swing): the negation is NOT universal — it is the
            # per-bone sign LIMB_SIGN (measured by probe_sign.py). The
            # correct keyed local is local = SIGN * (rel - rest_rel):
            # SIGN +1 for Pond's left arm bones (their swing axis points
            # away from the camera), SIGN -1 for the right arm and both
            # legs (axis points toward the camera). v3 negated everything,
            # which mirrors the left arm (295 source swing -46.4 deg, v3
            # +48.2 deg). With SIGN +1 the 295 L upperArm reproduces the
            # source angle EXACTLY at f1/f45/f92; with SIGN -1 the 471
            # thigh reproduces the source 115.8 deg. Legs and the right
            # arm are UNCHANGED vs v3 (SIGN -1).
            _unwrapped_dev[_job] = {f: lsign[_job] * v
                                    for f, v in zip(_frames, _filt)}
    # relative bend series: child segment angle - parent segment angle,
    # wrapped to [-pi, pi]. Rest bend ~ 0, so no median is subtracted —
    # the value IS the bend from straight.
    # v8 FIX 2026-11-07 (333 f19->f20 forearm snap — foreshortening-aware
    # bend). v5 keyed the WRAPPED bend, median-3 filtered on the WRAPPED
    # values, and that breaks two ways when a forearm/shin points at the
    # camera (foreshortened, 2D length collapses to ~0.01):
    #   (a) the median filter misfires at the +/-pi wrap: at the crossing
    #       the wrapped values straddle +180/-180, so the median of three
    #       neighbours is a value from the WRONG side and the filter
    #       replaces a good value with it (333 forearm.L f18: 162.9
    #       replaced by 101.6; f19: -134.8 replaced by -73.4 — the keyed
    #       euler jumps +101.6 -> -73.4 in one frame = the snap).
    #   (b) the 2D angle itself sweeps ~250 deg in 4 frames through the
    #       crossing (the wrist passes within ~0.01 of the elbow, so the
    #       angle is ill-conditioned) — keying that sweep spins the
    #       forearm like a propeller. The source WRIST positions are
    #       smooth there; only the ANGLE is wild.
    # The 3D bend (z column) was measured and REJECTED as a substitute:
    # it agrees with |bend2D| only for the right forearm (6.8 deg
    # median where long) and disagrees by 70-90 deg for the shins
    # (the knee's z-offset dominates), and it is noisy (22-32 deg/frame
    # spikes). See compare_bend3d_v8.py. So v8 keeps the 2D bend and
    # repairs it in three steps, bend jobs only:
    #   1. UNWRAP the wrapped bend (existing _unwrap) so the series is
    #      continuous across +/-pi. A >170 deg step in the unwrapped
    #      series is a tracker teleport, not motion — hold the previous
    #      value there and log it. (This is NOT the v2 unwrap failure:
    #      v2 unwrapped a bend series with tracker jumps at f606/f675
    #      and accumulated a permanent +720 deg offset; the teleport
    #      guard below stops exactly that, and the rate limit caps
    #      any residual runaway.)
    #   2. RATE-LIMIT where foreshortened: if the child segment's 2D
    #      length is < 0.5x its clip median, cap the per-frame bend
    #      change at 10 deg/frame. The cap stays on while the series
    #      is behind the raw target (catch-up), so a boundary flicker
    #      in the length gate cannot re-open the snap. A 30 deg/frame
    #      cap was tried first (2026-11-07): the bake meter improved
    #      (175 deg -> 30 deg max) but the RENDER still snapped at
    #      f20->f21 — a 30 deg forearm rotation moves the hand at the
    #      end of a full-length forearm too far in one frame. The cap
    #      is set by the HAND's visible displacement, not the bend
    #      angle: 10 deg/frame keeps the hand moving smoothly. The
    #      cost is lag (the 180 deg bend change takes ~18 frames, so
    #      the hands reach the down pose a few frames later than the
    #      source) — a smooth slow lower, not a snap.
    #   3. MEDIAN-3 filter the unwrapped, rate-limited series (same
    #      0.15 rad threshold as v5) — now safe, because the series is
    #      continuous, so the filter can no longer misfire at a wrap.
    # The keyed value is SIGN * unwrapped bend, clamped to +/-20*pi
    # (10 turns: runaway guard only — the unwrapped image-plane bend
    # legitimately accumulates full turns over a long clip, 471
    # forearm.L reaching -941 deg, so a 2*pi clamp pins it and freezes
    # the arm; the v2-runaway protection is the BEND_TELEPORT guard,
    # not the clamp). Swing jobs, Root, spine, face: EXACTLY as v5.
    # v9: forearms are NOT bend jobs any more — they are aim jobs (see
    # _aim_rot below). v10 SHAREFIX: the shins are aim jobs too now (v7
    # _aim_rot) — the _bend series below is retained as a diagnostic
    # only, no longer keyed (see the _limb_ang pre-pass).
    _bend_pairs = {"lowerLeg_L": (("l_knee", "l_ankle"),
                                  ("l_hip", "l_knee")),
                   "lowerLeg_R": (("r_knee", "r_ankle"),
                                  ("r_hip", "r_knee"))}
    _V8_MAX_RATE = math.radians(10.0)
    _V8_LEN_FRAC = 0.5
    _V8_TELEPORT = math.radians(170.0)
    _bend = {}
    for _job, ((_cx, _cy), (_px, _py)) in _bend_pairs.items():
        _vals = []
        _frames = []
        _lens = []
        for _r in rows:
            try:
                if (float(_r[_cx + "_v"]) < 0.5 or float(_r[_cy + "_v"]) < 0.5
                        or float(_r[_px + "_v"]) < 0.5 or float(_r[_py + "_v"]) < 0.5):
                    continue
                _child = seg_angle((float(_r[_cx + "_x"]), float(_r[_cx + "_y"])),
                                   (float(_r[_cy + "_x"]), float(_r[_cy + "_y"])))
                _par = seg_angle((float(_r[_px + "_x"]), float(_r[_px + "_y"])),
                                 (float(_r[_py + "_x"]), float(_r[_py + "_y"])))
                _vals.append(_wrap_pi(_child - _par))
                _frames.append(int(float(_r["frame"])) + 1)
                _lens.append(math.hypot(float(_r[_cy + "_x"]) - float(_r[_cx + "_x"]),
                                        float(_r[_cy + "_y"]) - float(_r[_cx + "_y"])))
            except (TypeError, ValueError):
                continue
        if _vals:
            _unw = _unwrap(_vals)
            _ntele = 0
            for _i in range(1, len(_unw)):
                if abs(_unw[_i] - _unw[_i - 1]) > _V8_TELEPORT:
                    _unw[_i] = _unw[_i - 1]
                    _ntele += 1
            if _ntele:
                print("BEND_TELEPORT %s: %d frames held (unwrapped step >170 deg)"
                      % (_job, _ntele))
            _srt = sorted(_lens)
            _med_len = _srt[len(_srt) // 2]
            _lim = []
            _nlim = 0
            for _i, _u in enumerate(_unw):
                if not _lim:
                    _lim.append(_u)
                    continue
                _step = _u - _lim[-1]
                _behind = abs(_lim[-1] - _unw[_i - 1]) > 1e-9
                if abs(_step) > _V8_MAX_RATE and (
                        _lens[_i] < _V8_LEN_FRAC * _med_len or _behind):
                    _lim.append(_lim[-1] + math.copysign(_V8_MAX_RATE, _step))
                    _nlim += 1
                else:
                    _lim.append(_u)
            if _nlim:
                print("BEND_RATELIMIT %s: %d/%d frames capped at 10 deg/frame "
                      "(median child len %.4f)" % (_job, _nlim, len(_unw), _med_len))
            _filt = list(_lim)
            _nfix = 0
            for _i in range(1, len(_lim) - 1):
                _m = sorted((_lim[_i - 1], _lim[_i], _lim[_i + 1]))[1]
                if abs(_lim[_i] - _m) > 0.15:
                    _filt[_i] = _m
                    _nfix += 1
            if _nfix:
                print("BEND_FILTER %s: %d/%d frames median-filtered"
                      % (_job, _nfix, len(_filt)))
            # v3 FIX 2026-11-07 (same mirrored convention as the swing):
            # the image bend (child angle - parent angle) equals
            # MINUS the shin/forearm local rotation, so the keyed bend
            # is the negated image bend. (With the thigh fixed, keying
            # the bend as-is gives a shin world angle of -145 deg
            # instead of the source +19 deg; negated it is +21 deg.)
            # v4 FIX 2026-11-07 (same per-bone sign as the swing):
            # the bend's sign is the CHILD bone's sign (LIMB_SIGN of
            # the bend job itself). The shin (SIGN -1) is negated, as
            # in v3 (471 proved); the LEFT forearm (SIGN +1, its swing
            # axis points away from the camera) is NOT negated — v3
            # mirrored it along with the left upper arm. The right
            # forearm (SIGN -1) is negated, as in v3.
            _bend[_job] = {f: lsign[_job] * v
                           for f, v in zip(_frames, _filt)}
    # v10 SHAREFIX (2026-11-10): v7 limb aim — ABSOLUTE segment angles.
    # The v8/v9 single-axis euler swing cannot reach the target limb
    # direction once the Root roll moves the swing axis out of the
    # camera axis (v7 header). Restores v7's _limb_ang + _aim_rot
    # verbatim for the swing/bend limbs (upperArm, upperLeg,
    # lowerLeg); forearms keep the v9 3D aim, feet keep the v10 keys.
    # Absolute angles, unwrapped + median-3 filtered (0.15 rad, same
    # threshold as the v5 SWING_FILTER); gated on both endpoints
    # visible (v>=0.5), held (never guessed) where gated. The
    # _unwrapped_dev/_bend series above are retained as diagnostics
    # only — the limb loop no longer keys them.
    _V7_AIM_JOBS = ("upperArm_L", "upperArm_R",
                    "upperLeg_L", "upperLeg_R",
                    "lowerLeg_L", "lowerLeg_R")
    _limb_seg = {"upperArm_L": ("l_shoulder", "l_elbow"),
                 "upperArm_R": ("r_shoulder", "r_elbow"),
                 "upperLeg_L": ("l_hip", "l_knee"),
                 "upperLeg_R": ("r_hip", "r_knee"),
                 "lowerLeg_L": ("l_knee", "l_ankle"),
                 "lowerLeg_R": ("r_knee", "r_ankle")}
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
    meds = {
        "upperArm_L": seg_med("l_shoulder", "l_elbow"),
        "upperArm_R": seg_med("r_shoulder", "r_elbow"),
        "lowerArm_L": seg_med("l_elbow", "l_wrist"),
        "lowerArm_R": seg_med("r_elbow", "r_wrist"),
        "upperLeg_L": seg_med("l_hip", "l_knee"),
        "upperLeg_R": seg_med("r_hip", "r_knee"),
        "lowerLeg_L": seg_med("l_knee", "l_ankle"),
        "lowerLeg_R": seg_med("r_knee", "r_ankle")}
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
    # v9 face filter (MotionBuilder-style spike removal, standard):
    # (a) DROP the first detected frame after a gap — it is a tracker
    # lock-on artifact, not a real expression. 333 f29: smile 0.63/0.76
    # + lookInR 1.00, then f30 settles to smile 0.12/pucker 0.86/look
    # 0.17. Dropping it lets f0-29 hold f30's settled values instead.
    # (b) MEDIAN-3 per channel across the kept rows (same 0.15 rad
    # threshold family as the body filters) — kills 1-frame spikes.
    if face_rows:
        _fr_sorted = sorted(face_rows)
        _dropped_gap = [f for f in _fr_sorted if (f - 1) not in face_rows]
        for _f in _dropped_gap:
            del face_rows[_f]
        _kept = sorted(face_rows)
        _chans = set()
        for _r in face_rows.values():
            _chans.update(_r.keys())
        _nmed = 0
        for _ch in _chans:
            if _ch in ("frame", "detected"):
                continue
            _vals = {}
            for _f in _kept:
                try:
                    _vals[_f] = float(face_rows[_f][_ch])
                except (TypeError, ValueError, KeyError):
                    pass
            for _i in range(1, len(_kept) - 1):
                _f0, _f1, _f2 = _kept[_i - 1], _kept[_i], _kept[_i + 1]
                if _f0 not in _vals or _f1 not in _vals or _f2 not in _vals:
                    continue
                if _f1 - _f0 != 1 or _f2 - _f1 != 1:
                    continue
                _m = sorted((_vals[_f0], _vals[_f1], _vals[_f2]))[1]
                if abs(_vals[_f1] - _m) > 0.15:
                    face_rows[_f1][_ch] = _m
                    _nmed += 1
        print("V9_FACE_FILTER: dropped %d first-after-gap frames %s, "
              "median-3 fixed %d channel values"
              % (len(_dropped_gap), _dropped_gap, _nmed))
    # v10: hands — LOAD the landmarks (v9 only counted them). hand_rows is
    # the v9 count; hand_data maps Blender frame -> {label: {lm: (x,y,z)}}.
    # Labels are MediaPipe handedness (subject's Left/Right). A frame where
    # both hands carry the SAME label is a hand-swap glitch — finger keys
    # are HELD there, never aimed from swapped landmarks. Landmark z is
    # OneEuro-smoothed (0.4/0.02, same as the forearm aim); x/y are used
    # raw (wrist steps max 0.025/frame in the source — smooth already).
    hand_rows = 0
    hand_data = {}
    if a.hands:
        with open(a.hands) as f:
            _hrows = [r for r in csv.DictReader(f) if r.get("detected") == "1"]
        hand_rows = len(_hrows)
        _zfilts = {}
        for _r in _hrows:
            try:
                _fr = int(float(_r["frame"])) + 1
            except (TypeError, ValueError):
                continue
            for _h in (0, 1):
                _lab = _r.get("hand%d_label" % _h, "").strip()
                if not _lab:
                    continue
                _pts = {}
                for _i in range(21):
                    try:
                        _x = float(_r["hand%d_lm%d_x" % (_h, _i)])
                        _y = float(_r["hand%d_lm%d_y" % (_h, _i)])
                        _z = float(_r["hand%d_lm%d_z" % (_h, _i)])
                    except (TypeError, ValueError, KeyError):
                        _pts = None
                        break
                    _key = (_h, _i)
                    if _key not in _zfilts:
                        _zfilts[_key] = _OneEuro(min_cutoff=_V9_Z_CUTOFF,
                                                 beta=_V9_Z_BETA)
                    _pts[_i] = (_x, _y, _zfilts[_key](_z, _fr / 30.0))
                if _pts is None:
                    continue
                hand_data.setdefault(_fr, {})[_lab] = _pts
        print("V10_HANDS: %d detected rows, %d frames with landmarks"
              % (hand_rows, len(hand_data)))
    # v10: ground contact states (FOOT-GROUND-SYSTEM L0/L1). ground.json
    # segments hold per-foot "states" lists aligned to "state_frames".
    # contact[frame]["L"/"R"] = 1 grounded / 0 airborne. Missing file or
    # missing frame -> no clamp (v9 behaviour), logged.
    contact = {}
    if a.ground:
        try:
            _g = json.load(open(a.ground))
            for _seg in _g.get("segments", []):
                for _side, _key in (("L", "l"), ("R", "r")):
                    _fd = _seg.get("feet", {}).get(_key, {})
                    for _f, _s in zip(_fd.get("state_frames", []),
                                      _fd.get("states", [])):
                        contact.setdefault(int(_f) + 1, {})[_side] = int(_s)
            print("V10_GROUND: %d frames with contact states from %s"
                  % (len(contact), a.ground))
        except Exception as e:
            print("V10_GROUND FAILED (%s) — no foot clamp" % e)
    # v10: finger joint-angle curl (open-source-hands pattern) — computed
    # for the LOG only (the aim keys the bones; the curl numbers verify
    # the aim reads as a grip/open palm). 180 deg = straight.
    def _joint_angle(_a, _b, _c):
        _v1 = Vector(_a) - Vector(_b)
        _v2 = Vector(_c) - Vector(_b)
        if _v1.length < 1e-9 or _v2.length < 1e-9:
            return None
        _d = max(-1.0, min(1.0, _v1.dot(_v2) / (_v1.length * _v2.length)))
        return math.degrees(math.acos(_d))
    finger_curl_log = {}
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
    # ---- v9: aim machinery (pattern from v7, adapted to a 3D target) ----
    # Rest local rotations + parent map, for the analytic parent
    # composition. _pose_rot (per frame) holds this frame's local pose
    # rotations as 3x3 matrices, filled by set_rot / the aim setter as
    # bones are keyed in the loop below.
    _bone_parent = {}
    for _bn in arm.data.bones:
        _bone_parent[_bn.name] = (_bn.parent.name
                                  if _bn.parent is not None else None)
    _rest_local = {}
    _rest_local_inv = {}
    for _bn in arm.data.bones:
        _Rb = _bn.matrix_local.to_3x3()
        if _bn.parent is not None:
            _Rp = _bn.parent.matrix_local.to_3x3()
            _rest_local[_bn.name] = _Rp.inverted() @ _Rb
        else:
            _rest_local[_bn.name] = _Rb
        _rest_local_inv[_bn.name] = _rest_local[_bn.name].inverted()
    # v10 SHAREFIX: v7 hinge signs for the aim jobs — the sign of the
    # bone's swing-axis (lax) rest world direction along the camera
    # axis Y. The aim solve pins the swing axis to that world
    # direction, so the limb bends in the image plane (v7 header).
    _hinge_sign = {}
    for _job in _V7_AIM_JOBS:
        _bn = mp[_job]
        _Rb = arm.data.bones[_bn].matrix_local.to_3x3()
        _ax = Vector((1.0, 0.0, 0.0)) if lax[_job] == 0 else (
            Vector((0.0, 1.0, 0.0)) if lax[_job] == 1 else
            Vector((0.0, 0.0, 1.0)))
        _d = _Rb @ _ax
        _hinge_sign[_job] = 1 if _d[1] >= 0 else -1
    print("HINGE_SIGN: %s" % json.dumps(_hinge_sign))
    _last_pose = {}
    # Rest world long-axis direction (local Y) per aim bone.
    _aim_rest_dir = {}
    for _job in _V9_AIM_JOBS:
        _bn = mp[_job]
        _Rb = arm.data.bones[_bn].matrix_local.to_3x3()
        _aim_rest_dir[_job] = (_Rb @ Vector((0.0, 1.0, 0.0))).normalized()
    # v10: same rest dirs for every finger bone (bone-aim needs no bend
    # axis). Missing finger bone = abort (no silent rest pose).
    _finger_bones = []
    for _chain in _V10_FINGER_CHAINS.values():
        for _bname, _a, _b in _chain:
            _finger_bones.append(_bname)
    _missing_fingers = [b for b in set(_finger_bones)
                        if b + ".L" not in pb and b + ".R" not in pb
                        and b not in pb]
    # Pond finger bones carry the side suffix (.L/.R) on the bone name.
    _finger_rest_dir = {}
    for _side in ("L", "R"):
        for _bname in set(_finger_bones):
            _full = "%s.%s" % (_bname, _side)
            if _full not in arm.data.bones:
                continue
            _Rb = arm.data.bones[_full].matrix_local.to_3x3()
            _finger_rest_dir[_full] = (_Rb @ Vector((0.0, 1.0, 0.0))).normalized()
    _missing_fingers = [b for b in set(_finger_bones)
                        if ("%s.L" % b) not in _finger_rest_dir
                        and ("%s.R" % b) not in _finger_rest_dir]
    if _missing_fingers:
        raise SystemExit("missing finger bones, aborting (no silent rest pose): %s"
                         % _missing_fingers)
    print("V10_FINGERS: %d finger bones with rest dirs" % len(_finger_rest_dir))
    # v10: last aimed finger quaternions (hold values for undetected frames).
    _finger_hold = {}
    _pole_twist_log = {}
    _v10_diag = {}

    def _posed_world_rot(_name, _pose_rot, _posed_cache):
        # Posed world rotation of a bone: recurse up the parent chain.
        # _pose_rot holds this frame's local pose rotations; unkeyed
        # bones are identity. Memoised per frame. (v7 pattern.)
        if _name is None:
            return Matrix.Identity(3)
        if _name in _posed_cache:
            return _posed_cache[_name]
        _R = (_posed_world_rot(_bone_parent[_name], _pose_rot, _posed_cache)
              @ _rest_local[_name]
              @ _pose_rot.get(_name, Matrix.Identity(3)))
        _posed_cache[_name] = _R
        return _R

    def _aim_quat(_job, _d, _pose_rot, _posed_cache):
        # Local pose rotation (quaternion) aiming the bone's long axis
        # (local Y) at the 3D target direction _d (Blender world: X =
        # image right, Y = toward camera, Z = image up). Shortest-arc
        # aim: minimal twist, deterministic and smooth. Parent's posed
        # rotation composed analytically (v7 pattern).
        _bn = mp[_job]
        _Rp = _posed_world_rot(_bone_parent[_bn], _pose_rot, _posed_cache)
        _q = _aim_rest_dir[_job].rotation_difference(_d)
        _Rt = _q.to_matrix() @ arm.data.bones[_bn].matrix_local.to_3x3()
        return (_rest_local_inv[_bn] @ _Rp.inverted() @ _Rt).to_quaternion()

    def _aim_rot(_job, _ang, _pose_rot, _posed_cache):
        # v10 SHAREFIX: v7 limb aim, verbatim. Local (pose) rotation
        # (3x3 matrix) aiming the bone's long axis (local Y) at the
        # source segment direction in the image plane, with the bone's
        # swing axis (lax) pinned to the camera axis (world Y). _ang =
        # absolute image-plane angle (radians); world direction is
        # (sin, 0, -cos): image x -> world X, image y (down) -> -Z.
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
            raise SystemExit("v7 aim: lax==1 unsupported for %s" % _job)
        _Rb = Matrix((_xcol, _ycol, _zcol)).transposed()
        return _rest_local_inv[_bn] @ _Rp.inverted() @ _Rb
    # v10: median heel->foot angle per side (foot swing reference) + the
    # flat target: a flat foot's heel->toe line is horizontal in the image
    # (the camera is not rolled), so the flat seg_angle is +pi/2 or -pi/2
    # by the foot's own facing (sign of median dx). Levelling to horizontal
    # removes the 31-deg side-view tracking artifact in the image plane.
    _foot_med = {}
    _foot_flat = {}
    for _side, _pfx in (("L", "l"), ("R", "r")):
        _angs = []
        _dxs = []
        for _r in rows:
            try:
                _angs.append(seg_angle((float(_r[_pfx + "_heel_x"]), float(_r[_pfx + "_heel_y"])),
                                       (float(_r[_pfx + "_foot_x"]), float(_r[_pfx + "_foot_y"]))))
                _dxs.append(float(_r[_pfx + "_foot_x"]) - float(_r[_pfx + "_heel_x"]))
            except (TypeError, ValueError, KeyError):
                pass
        if _angs:
            _foot_med[_side] = med(_angs)
            _foot_flat[_side] = math.pi / 2 if med(_dxs) >= 0 else -math.pi / 2
    print("V10_FEET: median heel->foot deg L=%s R=%s, flat targets L=%s R=%s"
          % (round(math.degrees(_foot_med["L"]), 1) if "L" in _foot_med else None,
             round(math.degrees(_foot_med["R"]), 1) if "R" in _foot_med else None,
             round(math.degrees(_foot_flat["L"]), 1) if "L" in _foot_flat else None,
             round(math.degrees(_foot_flat["R"]), 1) if "R" in _foot_flat else None))
    action = bpy.data.actions.new(name=a.action)
    arm.animation_data_create()
    arm.animation_data.action = action
    scene = bpy.context.scene
    scene.render.fps = 30
    n_keys = 0
    for r in rows:
        frame = int(float(r["frame"])) + 1
        scene.frame_set(frame)
        # v9: per-frame local pose rotations (for the aim parent chain).
        _pose_rot = {}
        _posed_cache = {}
        # v2 FIX 2026-11-06 (471 frozen thighs): default clamp was 1.2 rad
        # (+/-68.8 deg). A swing deviation from the whole-clip median can
        # legitimately exceed that when one clip mixes standing and lying
        # poses — 471 hip thrusts sit +139 to +258 deg from the standing
        # median, so BOTH thighs pinned at -68.8 deg for the whole window.
        # The unwrapped series is continuous by construction, so a wide
        # clamp is safe; single-frame tracker spikes are removed upstream
        # by the median-3 SWING_FILTER. Bend jobs pass their own tighter
        # clamps (2.9/2.0 rad) — a real bend is bounded by anatomy.
        def set_rot(job, val, axis=1, clamp=2.0 * math.pi):
            b = pb[mp[job]]
            b.rotation_mode = "XYZ"
            b.rotation_euler[axis] = max(-clamp, min(clamp, val))
            # v9: record the bone's FULL current euler (all axes set so
            # far this frame) for the aim parent chain.
            _pose_rot[mp[job]] = Euler(tuple(b.rotation_euler), "XYZ").to_matrix()
        def set_loc(x, z):
            b = pb[mp["hips_loc"]]
            b.location[0] = x; b.location[2] = z
        set_loc((float(r["hip_cx"]) - med_hx) * 1.0,
                -(float(r["hip_cy"]) - med_hy) * a.hip_z_scale)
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
        # axis), so the arms (torso-relative) are unchanged; the legs
        # are pelvis-relative (see _unwrapped_dev) and compensate.
        _total_tip = _wrap_pi(math.pi - _torso_now)
        _stand_now = _stand.get(frame, 1.0)
        # v10 SHAREFIX (2026-11-10): the situp-share is GONE — the Root
        # carries the FULL tip again, as in v7. Measured: no share value
        # reproduces v7 (0.5: torso sits up, pelvis 1.72 m; 0.0: legs
        # collapse), because the legs' defect was never the share — it
        # was the v8/v9 euler limb swing, now replaced by the v7 aim
        # below. The roll is independent of the tip (the spine cannot
        # roll the whole body). _pose_rot is set to the same ZYX
        # matrix, as in v7, so the aim parent chain reads the true
        # Root orientation.
        # v10 FIX 2026-11-10 (v10 bake agent): restore the v6 supine roll.
        # v7 keyed the Root as ZYX euler (0, tip, roll) with roll =
        # (1-stand)*90 deg — the MEASURED fix (probe_roll.py,
        # probe_roll_axis.py, 2026-11-07) that puts a lying body on its
        # BACK (belly up, ~22-48 deg from up) instead of on its SIDE
        # (belly facing the camera, 98.5 deg from up). The roll was LOST
        # in the v7->v8 rewrite (v8/v9 use set_rot axis=1 only) — the v8
        # bake proves it: Root euler Z 0.00 deg at f1896 vs v7's +90.00
        # deg, spine head Z 0.5900 m vs v7's 0.7427 m. Baking v10
        # without it would regress W1 to side-lying.
        _tip10 = (1.0 - _stand_now) * _total_tip
        _roll10 = (1.0 - _stand_now) * (math.pi / 2.0)
        _rb = pb[mp["hips_loc"]]
        _rb.rotation_mode = "ZYX"
        _rb.rotation_euler = (0.0, _tip10, _roll10)
        _pose_rot[mp["hips_loc"]] = Euler((0.0, _tip10, _roll10), "ZYX").to_matrix()
        try:
            bend = max(-1.0, min(1.0, (float(r["sh_hip_dy"]) - med_shdy) * 2.0))
        except (TypeError, ValueError):
            bend = 0.0
        set_rot("spine", bend, axis=lax["spine_bend"])
        set_rot("spine", -_stand_now * _total_tip, axis=lax["spine_lean"])
        # v10 diagnostics (probe input): stand / tip / torso / Root loc Z.
        _v10_diag[frame] = {"stand": round(_stand_now, 3),
                            "total_tip_deg": round(math.degrees(_total_tip), 2),
                            "torso_deg": round(math.degrees(_torso_now), 2),
                            "limb_aim": "v7",
                            "root_loc": [round((float(r["hip_cx"]) - med_hx), 4),
                                         round(-(float(r["hip_cy"]) - med_hy) * a.hip_z_scale, 4)]}
        set_rot("chest", bend, axis=lax["spine_bend"])
        pairs = [("upperArm_L", "l_shoulder", "l_elbow"),
                 ("upperArm_R", "r_shoulder", "r_elbow"),
                 ("lowerArm_L", "l_elbow", "l_wrist"),
                 ("lowerArm_R", "r_elbow", "r_wrist"),
                 ("upperLeg_L", "l_hip", "l_knee"),
                 ("upperLeg_R", "r_hip", "r_knee"),
                 ("lowerLeg_L", "l_knee", "l_ankle"),
                 ("lowerLeg_R", "r_knee", "r_ankle")]
        for job, x, y in pairs:
            # Visibility gate (threshold 0.5, as in the clip REPORTs):
            # a limb segment is keyed ONLY when both endpoints are seen.
            # Otherwise the bone holds its previous key — extrapolated
            # ankle/knee positions are never keyed as if they were seen.
            # (v7 aim jobs use their own gate below: _limb_ang holds the
            # last computed pose where an endpoint is unseen.)
            try:
                if job in _V7_AIM_JOBS:
                    # v10 SHAREFIX: v7 quaternion aim (absolute segment
                    # angle, swing axis pinned to the camera axis) —
                    # the v8/v9 euler swing cannot reach the target
                    # direction under the Root roll. Hold the last
                    # computed pose where gated, never a guess.
                    _ang = _limb_ang.get(job, {}).get(frame)
                    if _ang is None:
                        _Rm = _last_pose.get(job, Matrix.Identity(3))
                    else:
                        _Rm = _aim_rot(job, _ang, _pose_rot, _posed_cache)
                        _last_pose[job] = _Rm
                    _pose_rot[mp[job]] = _Rm
                    _b = pb[mp[job]]
                    _b.rotation_mode = "QUATERNION"
                    _b.rotation_quaternion = _Rm.to_quaternion()
                    continue
                if float(r[x + "_v"]) < 0.5 or float(r[y + "_v"]) < 0.5:
                    continue
                # v9 AIM (forearms only): aim the bone's long axis at the
                # tracked 3D elbow->wrist direction (z OneEuro-smoothed).
                # Replaces the 2D bend for forearms: the bend angle spins
                # ~250 deg through a foreshortening crossing (the wrist
                # passes within ~0.01 of the elbow), but the 3D direction
                # changes at most 3.7/4.7 deg/frame (probe_v9_dir3d.py)
                # and the wrist lands within 0.004-0.025 of the tracked
                # wrist in f18-21. World: X = image right, Y = toward
                # camera, Z = image up; z is width-normalized (x*W, y*H,
                # z*W). Keyed as rotation_quaternion (v7 pattern).
                if job in _V9_AIM_JOBS:
                    _ez = _zsm.get((frame, x))
                    _wz = _zsm.get((frame, y))
                    if _ez is None or _wz is None:
                        continue
                    _dx = (float(r[y + "_x"]) - float(r[x + "_x"])) * _V9_SRC_W
                    _dy = (float(r[y + "_y"]) - float(r[x + "_y"])) * _V9_SRC_H
                    _dz = (_wz - _ez) * _V9_SRC_W
                    _d = Vector((_dx, -_dz, -_dy))
                    if _d.length < 1e-9:
                        continue
                    _d.normalize()
                    # Anti-parallel guard: rotation_difference picks an
                    # arbitrary axis near 180 deg — hold the previous
                    # frame instead (the loop's keyframe still writes
                    # the bone's current quaternion, i.e. the hold).
                    if _aim_rest_dir[job].angle(_d) > math.radians(170.0):
                        print("V9_AIM_FLIP %s f%d: holding" % (job, frame))
                        continue
                    _q = _aim_quat(job, _d, _pose_rot, _posed_cache)
                    # v10 ELBOW POLE (L8): twist about the shoulder->wrist
                    # axis _d. The wrist sits ON _d, so this cannot move it
                    # — it only decides where the elbow points. Desired
                    # elbow direction = the source's own 2D elbow offset
                    # from the shoulder->wrist line (image plane) + an
                    # anatomical depth component (out-back, +Y world when
                    # supine). Falls back to the anatomical pole alone
                    # when the source offset is ~0.
                    _twist_deg = 0.0
                    try:
                        _side = job[-1]  # "L" or "R"
                        _up_bone = mp["upperArm_%s" % _side]
                        _Ru = _posed_world_rot(_up_bone, _pose_rot, _posed_cache)
                        _elbow_dir = (_Ru @ Vector((0.0, 1.0, 0.0))).normalized()
                        _cur_off = _elbow_dir - _d * _elbow_dir.dot(_d)
                        # source 2D elbow offset (image coords, y down)
                        _sx, _sy = float(r["%s_shoulder_x" % ("l" if _side == "L" else "r")]), float(r["%s_shoulder_y" % ("l" if _side == "L" else "r")])
                        _ex, _ey = float(r["%s_elbow_x" % ("l" if _side == "L" else "r")]), float(r["%s_elbow_y" % ("l" if _side == "L" else "r")])
                        _wx, _wy = float(r["%s_wrist_x" % ("l" if _side == "L" else "r")]), float(r["%s_wrist_y" % ("l" if _side == "L" else "r")])
                        _ax, _ay = _wx - _sx, _wy - _sy
                        _al = math.hypot(_ax, _ay) or 1e-9
                        _t = ((_ex - _sx) * _ax + (_ey - _sy) * _ay) / (_al * _al)
                        _ox, _oy = (_ex - _sx) - _t * _ax, (_ey - _sy) - _t * _ay
                        _olen = math.hypot(_ox, _oy)
                        if _olen > 0.004 and _cur_off.length > 1e-6:
                            _des = Vector((_ox * _V9_SRC_W, 0.0, -_oy * _V9_SRC_H))
                            _des = _des + Vector((0.0, _V10_POLE_DEPTH * _olen * _V9_SRC_W, 0.0))
                            _des = _des - _d * _des.dot(_d)
                            if _des.length > 1e-9:
                                _des.normalize()
                                _cur = _cur_off.normalized()
                                _ang = math.acos(max(-1.0, min(1.0, _cur.dot(_des))))
                                _sign = 1.0 if _d.dot(_cur.cross(_des)) >= 0 else -1.0
                                _twist_deg = math.degrees(_sign * _ang)
                                _twist_deg = max(-_V10_TWIST_CLAMP_DEG,
                                                 min(_V10_TWIST_CLAMP_DEG, _twist_deg))
                                from mathutils import Quaternion as _Quat
                                _q = _Quat(_d, math.radians(_twist_deg)) @ _q
                    except (TypeError, ValueError, KeyError, ZeroDivisionError):
                        _twist_deg = 0.0
                    _pole_twist_log[frame] = _pole_twist_log.get(frame, {})
                    _pole_twist_log[frame][job] = round(_twist_deg, 2)
                    _b = pb[mp[job]]
                    _b.rotation_mode = "QUATERNION"
                    _b.rotation_quaternion = _q
                    _pose_rot[mp[job]] = _q.to_matrix()
                # v2 FIX: bend jobs (forearm/shin) key the RELATIVE bend
                # (child - parent, unwrapped); swing jobs key the unwrapped
                # deviation from the median. The raw wrapped angle is never
                # keyed — that was the spinning/clamped elbow.
                elif job in _bend:
                    _bv = _bend[job].get(frame)
                    if _bv is None:
                        continue
                    # v8: bend jobs key the UNWRAPPED bend. The unwrapped
                    # image-plane bend legitimately accumulates full turns
                    # over a long clip (471 forearm.L reaches -941 deg,
                    # 3.2 turns) — a 2*pi clamp PINNED it at -360 deg
                    # and froze the arm in W2 (measured 2026-11-07).
                    # So the bend clamp is 20*pi (10 turns: runaway
                    # guard only). The real v2-runaway protection is the
                    # BEND_TELEPORT guard (>170 deg unwrapped step ->
                    # hold), not the clamp.
                    _cl = 20.0 * math.pi
                    set_rot(job, _bv, axis=lax[job], clamp=_cl)
                else:
                    _dv = _unwrapped_dev.get(job, {}).get(frame)
                    if _dv is None:
                        continue
                    set_rot(job, _dv, axis=lax[job])
            except (TypeError, ValueError):
                pass
        # v10: FINGER AIM (research §2, three-mediapipe-rig bone-aim pattern).
        # Only detected frames are aimed; undetected frames HOLD the last
        # aimed value (keyed every frame below — no invented finger poses).
        # A frame where both hands carry the SAME label is a hand-swap
        # glitch — held, never aimed.
        _hands_now = hand_data.get(frame, {})
        _labels = set(_hands_now.keys())
        if len(_hands_now) == 2 and len(_labels) == 1:
            print("V10_HAND_SWAP f%d: both hands labelled %s — holding fingers"
                  % (frame, list(_labels)[0]))
            _hands_now = {}
        # v10 sanity guard (diagnosis §2): a fingertip more than ~2.5 palm
        # lengths from the wrist is a hand-swap/occlusion tracking failure
        # (real ratios reach 8.8x in this CSV) — hold, never aim from it.
        for _lab in list(_hands_now.keys()):
            _pts = _hands_now[_lab]
            try:
                _w = Vector(_pts[0])
                _palm = (Vector(_pts[9]) - _w).length
                _bad = any((Vector(_pts[_t]) - _w).length > 2.5 * _palm
                           for _t in (4, 8, 12, 16, 20))
            except (KeyError, TypeError):
                _bad = True
            if _bad:
                print("V10_HAND_BAD f%d %s: fingertip/palm ratio > 2.5 — holding"
                      % (frame, _lab))
                del _hands_now[_lab]
        for _lab, _pts in _hands_now.items():
            _side = "L" if _lab == "Left" else "R"
            for _finger, _segs in _V10_FINGER_CHAINS.items():
                _curls = []
                for _bname, _ia, _ib in _segs:
                    _full = "%s.%s" % (_bname, _side)
                    try:
                        _pa = _pts[_ia]
                        _pb2 = _pts[_ib]
                    except KeyError:
                        continue
                    _dx = (_pb2[0] - _pa[0]) * _V9_SRC_W
                    _dy = (_pb2[1] - _pa[1]) * _V9_SRC_H
                    _dz = (_pb2[2] - _pa[2]) * _V9_SRC_W
                    _d = Vector((_dx, -_dz, -_dy))
                    if _d.length < 1e-9:
                        continue
                    _d.normalize()
                    _Rp = _posed_world_rot(_bone_parent[_full], _pose_rot, _posed_cache)
                    _q = _finger_rest_dir[_full].rotation_difference(_d)
                    _Rt = _q.to_matrix() @ arm.data.bones[_full].matrix_local.to_3x3()
                    _q_local = (_rest_local_inv[_full] @ _Rp.inverted() @ _Rt).to_quaternion()
                    _b = pb[_full]
                    _b.rotation_mode = "QUATERNION"
                    _b.rotation_quaternion = _q_local
                    _pose_rot[_full] = _q_local.to_matrix()
                    _finger_hold[_full] = _q_local
                # curl log (open-source-hands joint-angle pattern): PIP/DIP
                # per finger, 180 deg = straight. Logged, not keyed.
                try:
                    _chain_idx = {"thumb": (1, 2, 3, 4), "index": (5, 6, 7, 8),
                                  "middle": (9, 10, 11, 12), "ring": (13, 14, 15, 16),
                                  "pinky": (17, 18, 19, 20)}[_finger]
                    _mcp, _pip, _dip, _tip = (_pts[i] for i in _chain_idx)
                    _curls = [_joint_angle(_mcp, _pip, _dip),
                              _joint_angle(_pip, _dip, _tip)]
                except (KeyError, TypeError):
                    _curls = [None, None]
                finger_curl_log.setdefault(frame, {}).setdefault(_lab, {})[_finger] = [
                    round(c, 1) if c is not None else None for c in _curls]
        # v10: FOOT KEYS (FOOT-GROUND-SYSTEM §1.1 — v7 keys foot rotation
        # already (3,615 frames each); v10 OVERWRITES it flat in contact).
        # Swing from the tracked heel->foot direction; in contact (ground
        # states) the foot is clamped FLAT (heel->toe horizontal in the
        # image). Sign -1 (legs' sign) — UNMEASURED, verify by watch.
        for _side, _pfx in (("L", "l"), ("R", "r")):
            try:
                if float(r[_pfx + "_heel_v"]) < 0.5 or float(r[_pfx + "_foot_v"]) < 0.5:
                    continue
                _fa = seg_angle((float(r[_pfx + "_heel_x"]), float(r[_pfx + "_heel_y"])),
                                (float(r[_pfx + "_foot_x"]), float(r[_pfx + "_foot_y"])))
                _dev = _fa - _foot_med[_side]
                if contact.get(frame, {}).get(_side) == 1:
                    _dev = _foot_flat[_side] - _foot_med[_side]
                set_rot("foot_%s" % _side, _V10_FOOT_SIGN * _dev, axis=lax["foot_%s" % _side])
            except (TypeError, ValueError, KeyError):
                pass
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
                # v9/v10 SHAREFIX: aim bones are quaternion-keyed (v7
                # pattern); the euler curve would be a stale leftover —
                # do not write it.
                if job in _V9_AIM_JOBS or job in _V7_AIM_JOBS:
                    pb[name].keyframe_insert(data_path="rotation_quaternion", frame=frame)
                else:
                    pb[name].keyframe_insert(data_path="rotation_euler", frame=frame)
                if job == "hips_loc":
                    pb[name].keyframe_insert(data_path="location", frame=frame)
        # v10: finger bones keyed EVERY frame (quaternion). Detected
        # frames carry the aimed value; undetected frames carry the HOLD
        # (last aimed value) — Blender never interpolates an invented
        # finger pose across a gap. Before the first detection the bone
        # stays in the model's rest pose (same as v9).
        for _full, _q_hold in _finger_hold.items():
            _b = pb[_full]
            _b.rotation_mode = "QUATERNION"
            _b.rotation_quaternion = _q_hold
            _b.keyframe_insert(data_path="rotation_quaternion", frame=frame)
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
              "limb_mode": "v10-pole-fingers-feet-v7aim",
              "aim_z_cutoff": _V9_Z_CUTOFF, "aim_z_beta": _V9_Z_BETA,
              "aim_src_size": [_V9_SRC_W, _V9_SRC_H],
              "face_channels_keyed": sorted(face_plan),
              "face_channels_skipped": sorted(skipped),
              "face_axis": a.face_axis, "face_scale": a.face_scale,
              "limb_axes": lax,
              "shape_map_channels": sorted(shape_map),
              "shape_action": shape_action.name if shape_action else None,
              "ik_constraints_muted": ik_muted,
              "override_constraints_muted": copy_muted,
              "face_rows_keyed": len(face_rows), "hand_rows_detected": hand_rows,
              "v10": {
                  "pole_depth": _V10_POLE_DEPTH,
                  "twist_clamp_deg": _V10_TWIST_CLAMP_DEG,
                  "pole_twist_deg": _pole_twist_log,
                  "finger_frames_aimed": len(finger_curl_log),
                  "finger_curl_log": finger_curl_log,
                  "finger_bones_keyed": sorted(_finger_hold),
                  "foot_median_deg": {k: round(math.degrees(v), 2)
                                      for k, v in _foot_med.items()},
                  "foot_flat_deg": {k: round(math.degrees(v), 2)
                                    for k, v in _foot_flat.items()},
                  "foot_sign": _V10_FOOT_SIGN,
                  "limb_aim_jobs": sorted(_V7_AIM_JOBS),
                  "limb_hinge_sign": _hinge_sign,
                  "hip_z_scale": a.hip_z_scale,
                  "diagnostics": _v10_diag}}
    if a.out_blend:
        bpy.ops.wm.save_as_mainfile(filepath=a.out_blend)
    if a.out_json:
        json.dump(result, open(a.out_json, "w"), indent=1)
    print(json.dumps(result))

main()
