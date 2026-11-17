#!/usr/bin/env python3
"""No-AMP primary-only retargeter — THE DEFAULT retargeter of the R4
gated pipeline (own-build item 5, W5/W6/W11/W13/W14).

This module REPLACES tools/roster/retarget_inject.py as the retarget of
record. The upstream tool carries two measured defects (R4 §1 stage 3,
wiring-lan1 README):
  1. AMP slerp-amplification: any primary swinging <~23 deg total was
     amplified 1.3-1.6x (walk neck 13 deg -> 1.6x, chest 9.7 deg -> 1.4x).
  2. 68 invented procedural SECONDARY_EXPAND channels on Kiriko, incl. a
     sin-phase finger curl — procedural motion presented as mocap.
The noamp patch (content/animations/lafan1/scripts/retarget_inject_noamp.py)
zeroed AMP_KEYS but KEPT the whole secondary-expand machinery, so any
lane running it still shipped invented finger curl unless it also ran
strip_secondary.py. This module removes both defects structurally:
  - There is NO amplification code path at all. No AMP_KEYS, no slerp
    scaling, no "near-frozen primary" branch. AMP cannot be re-enabled
    by a flag — it does not exist in this file.
  - Primaries only, by default. Twist/spine follow secondaries need an
    explicit --allow-twist-follow (logged + recorded in the animation
    extras). Finger/toe secondaries are NEVER generated here: fingers
    come from hands_solve.py (MediaPipe Hands, real data) or not at all.
    A target with finger bones and no hand data ships STILL fingers —
    honest, not curled by a sine wave.
  - The lost template->final arm conversion is not called anywhere in
    this chain. Arm data flows BVH/GLB -> bvh_glb_adapter -> pop_repair
    -> filter -> plant/IK -> this retargeter. The conversion that caused
    the wrist teleports is dead; pop_repair is its replacement.

Method (FK chain mode). Three frames, selected by --frame:
  world (default, stock behaviour — Adri/Kiriko/W11 validated):
    Q_target_world(t) = Q_src_world(t) * inv(Q_src_rest_world) * A *
                        Q_target_rest_world
    where A swings the target's rest bone direction onto the source's
    rest bone direction (fixes A-pose vs T-pose).
  mean (added W16, Mae Okyra): mean-pose-reference transfer:
    Q_target_world(t) = Q_target_rest_world *
                        inv(mean_t(Q_src_world(t))) * Q_src_world(t)
    The per-bone frame map M = Rt * inv(Wmean) maps the source's MEAN
    pose over the clip (sign-aligned quaternion average) onto the
    target's rest pose, and the clip's deviations from its mean transfer
    through it. This is the correct form when the source's rest pose is
    degenerate and cannot serve as the reference.
    WHY IT EXISTS (W16, measured 2026-11-16): the LAFAN1->Mixamo source
    GLB's rest skeleton is degenerate in POSITION space — every rest
    bone direction (hips->spine, thigh, upperarm, ...) is +X in world
    space, so the position-based A aligns every target bone to +X and
    the world-frame delta is applied in the wrong frame. Adri survived
    it (her rest world orientations happen to absorb it); Mae Okyra did
    not — stock world-frame retarget laid her skeleton ~90 deg on its
    side (stick figure + mesh render, foot world Y 1.58 m vs 0.07 m
    rest). A rest-frame relative transfer (Q = Rt * inv(Rs) * Ws) was
    tried first and FAILED: torso upright but limbs in a full split
    (foot Y 1.37-1.66 m) — the source's rest-to-first-frame delta
    carries a ~90-126 deg "uncollapse" rotation that must not be
    transferred. The mean reference fixes the base orientation AND the
    swing axes: Mae feet land at 0.07-0.37 m (source 0.07-0.25 m),
    hips->foot angular swing 30.2 deg vs source 30.1 deg, and the same
    mode reproduces Adri's validated walk (feet 0.07-0.29 m).
    MEASURED FIDELITY (walk1): bone-orientation excursion from the clip
    mean matches the source to 0.0 deg on all 20 mapped bones — the mean
    frame preserves the angular motion exactly. Segment-direction swings
    differ slightly by proportion (shin segment 28.5 deg vs source
    34.1 deg) because Mae's leg proportions differ, not from lost
    rotation. Gait FFT 0.66 Hz = source; foot min heights 0.072/0.074 m;
    drive speed 1.91 m/s vs source 1.08 m/s — the scale effect of her
    2.26 m frame at the same angular swing, not an error.
    Default stays world so every validated Adri/Kiriko lane reproduces
    bit-identical output unless --frame mean is passed.
  hybrid (added 2026-11-17, Stream C, measured): per-bone split — the
    AXIAL chain (hips/spine1/spine2/chest/neck/head) uses the mean
    formula, the LIMBS use the world formula. WHY (measured on LAFAN1
    walk3_subject4, retarget onto Kiriko): the source GLB's rest pose
    is degenerate — every rest bone direction is +X (the LAFAN1 BVH is
    X-up; the BVH import/export leaves the skeleton lying flat along
    +X) — so the world frame's A = qbetween(dt, ds) is a bogus ~90 deg
    rotation on the whole axial chain (spine1/spine2/chest/neck A =
    90.0 deg exactly, hips 105.4 deg), and the per-bone A mismatches
    bake in as constant local rotations (head 58-69 deg, neck 43-49
    deg, abdomenLower 87.2 deg — the held defective proof video).
    Mean mode fixes the axial chain (constant component of head/neck
    local deltas 0.86/0.13 deg, world-orientation excursions matching
    the source) but leaves the limbs in the target's rest pose —
    Kiriko's rest is A-pose (upperarm 42 deg out), so mean-mode arms
    stay out ~42 deg instead of hanging down and swinging like the
    source. World mode gets the limbs right (segment directions match
    the source exactly, arms down and swinging in the render) and the
    axial chain wrong; hybrid takes each from the mode that is right
    for it. Per-bone world orientations are set independently by each
    formula and locals are derived top-down in ORDER, so the split is
    exact — no merge step. Gate a hybrid retarget on: absolute-pose
    CONSTANT component < 10 deg on axial bones, limb bone-direction
    medians < 5 deg, MAX RESIDUAL <= ~3 deg, gait FFT match.
Local rotation = inv(parent_world(t)) * Q_target_world(t). Root
translation is not transferred (in-place clip — drive the character at
foot-derived speeds, not source root speeds, or feet slide).

Twin drive (--twins FILE): some Rigify rigs (Mae Okyra) deform through
PARALLEL mechanism branches — the mapped stretch bone (thigh_stretch.l)
carries the mesh weights but the FK chain the foot/hand hangs from
(c_thigh_fk.l / c_leg_fk.l / foot.l, arm.l / forearm.l / hand.l) is a
separate branch that the stock retarget never animates, so feet/hands
stay at rest while the limbs swing. A twins file maps a primary role to
the parallel-branch nodes that must receive the SAME source world-delta:
  {"upperarm.L": ["arm.l"], "forearm.L": ["forearm.l"],
   "thigh.L": ["c_thigh_fk.l"], "shin.L": ["c_leg_fk.l"], ...}
Each twin's local track is computed from the same source world-delta
with the twin's OWN rest orientation, inside the existing per-frame
loop, in role order — so a twin's parent world is already animated when
a later twin/primary needs it (hand.l's parent forearm.l is a twin
computed earlier in the same frame). Twins are recorded in the
animation extras. No --twins file -> identical behaviour to stock.
Twins receive no invented motion: same delta, own rest frame.

Optional hand-plant IK (--plants FILE): for planted frame ranges the
wrist is pinned to its anchor and the elbow is re-solved with the
analytic two-bone IK in footlock.py (solve_arm_chain). Plants file:
{"L": [{"start": 100, "end": 140, "anchor": [x, y, z]}, ...], "R": [...]}
with anchors in the TARGET model's space. No plants file -> no IK pass.

Usage:
  retarget_noamp.py <source.glb> <clip name> <target.glb> <out.glb>
      [--fps 30] [--name NAME] [--allow-twist-follow] [--plants FILE]
      [--drop-frozen] [--frame {world,mean,hybrid}] [--twins FILE]
"""
import json
import re
import struct
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import footlock

# ---- quaternion helpers (x, y, z, w like glTF) ----
def qmul(a, b):
    ax, ay, az, aw = np.moveaxis(a, -1, 0)
    bx, by, bz, bw = np.moveaxis(b, -1, 0)
    return np.stack([aw * bx + ax * bw + ay * bz - az * by,
                     aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw,
                     aw * bw - ax * bx - ay * by - az * bz], -1)


def qinv(q):
    return q * np.array([-1, -1, -1, 1.0])


def qrot(q, v):
    p = np.concatenate([v, [0.0]])
    return qmul(qmul(q, p), qinv(q))[:3]


def qbetween(u, v):
    u = u / np.linalg.norm(u)
    v = v / np.linalg.norm(v)
    c = np.dot(u, v)
    if c < -0.999999:
        ax = np.cross(u, [1, 0, 0])
        if np.linalg.norm(ax) < 1e-6:
            ax = np.cross(u, [0, 1, 0])
        ax /= np.linalg.norm(ax)
        return np.array([*ax, 0.0])
    w = np.cross(u, v)
    q = np.array([*w, 1 + c])
    return q / np.linalg.norm(q)


def mat2q(m):
    m = m[:3, :3] / np.linalg.norm(m[:3, :3], axis=0)
    t = np.trace(m)
    if t > 0:
        s = np.sqrt(t + 1) * 2
        return np.array([(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s,
                         (m[1, 0] - m[0, 1]) / s, s / 4])
    i = np.argmax(np.diag(m))
    if i == 0:
        s = np.sqrt(1 + m[0, 0] - m[1, 1] - m[2, 2]) * 2
        return np.array([s / 4, (m[0, 1] + m[1, 0]) / s,
                         (m[0, 2] + m[2, 0]) / s, (m[2, 1] - m[1, 2]) / s])
    if i == 1:
        s = np.sqrt(1 + m[1, 1] - m[0, 0] - m[2, 2]) * 2
        return np.array([(m[0, 1] + m[1, 0]) / s, s / 4,
                         (m[1, 2] + m[2, 1]) / s, (m[0, 2] - m[2, 0]) / s])
    s = np.sqrt(1 + m[2, 2] - m[0, 0] - m[1, 1]) * 2
    return np.array([(m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s,
                     s / 4, (m[1, 0] - m[0, 1]) / s])


def _qslerp(a, b, t):
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)
    if np.dot(a, b) < 0:
        b = -b
    d = np.dot(a, b)
    if d > 0.9995:
        q = a + t * (b - a)
        return q / np.linalg.norm(q)
    th = np.arccos(np.clip(d, -1, 1))
    s = np.sin(th)
    return (np.sin((1 - t) * th) * a + np.sin(t * th) * b) / s


# ---- GLB io (self-contained; mirrors tools/roster/measure_glb.py) ----
def load(path):
    raw = open(path, "rb").read()
    assert raw[:4] == b"glTF", "not a GLB file"
    jlen = struct.unpack("<I", raw[12:16])[0]
    js = json.loads(raw[20:20 + jlen])
    off = 20 + jlen
    blen = struct.unpack("<I", raw[off:off + 4])[0]
    return js, raw[off + 8:off + 8 + blen]


def acc(js, b, idx):
    a = js["accessors"][idx]
    bv = js["bufferViews"][a["bufferView"]]
    off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
    fmt = {5126: "f", 5123: "H", 5125: "I"}[a["componentType"]]
    size = struct.calcsize("<" + fmt)
    flat = struct.unpack("<" + fmt * (a["count"] * ncomp),
                         b[off:off + size * a["count"] * ncomp])
    return np.array(flat, dtype=float).reshape(a["count"], ncomp)


class Rig:
    def __init__(s, js):
        s.js = js
        s.nodes = js["nodes"]
        s.parent = {}
        for i, n in enumerate(s.nodes):
            for c in n.get("children", []):
                s.parent[c] = i

    def local(s, i):
        n = s.nodes[i]
        if "matrix" in n:
            m = np.array(n["matrix"]).reshape(4, 4).T
            return m[:3, 3].copy(), mat2q(m)
        return (np.array(n.get("translation", [0, 0, 0.0])),
                np.array(n.get("rotation", [0, 0, 0, 1.0])))

    def world(s, i, rot_override=None):
        chain = []
        j = i
        while j is not None:
            chain.append(j)
            j = s.parent.get(j)
        p = np.zeros(3)
        q = np.array([0, 0, 0, 1.0])
        for j in reversed(chain):
            t, r = s.local(j)
            if rot_override and j in rot_override:
                r = rot_override[j]
            p = p + qrot(q, t)
            q = qmul(q, r)
        return p, q


def pats(key, sd=None):
    L = {"L": ["l", "Left", ".L", "_l", "_L"],
         "R": ["r", "Right", ".R", "_r", "_R"]}
    c = {
        "hips": [r"DEF-bip_pelvis", r"^hips$", r"DEF-hips", r"DEF-spine$",
                 r"(mixamorig:)?Hips", r"^hip$", r"pelvis", r"root\.x",
                 r"bip_pelvis", r"^spine$"],
        "spine1": [r"DEF-bip_spine_0", r"DEF-spine\.001",
                   r"(mixamorig:)?Spine$", r"abdomenLower", r"spine_?01",
                   r"spine_01\.x", r"bip_spine_0", r"spine\.001$"],
        "spine2": [r"DEF-bip_spine_1", r"DEF-spine\.002",
                   r"(mixamorig:)?Spine1", r"abdomenUpper", r"spine_?02",
                   r"spine_02\.x", r"bip_spine_1", r"spine\.002$"],
        "chest": [r"DEF-bip_spine_2", r"DEF-bip_spine_3", r"DEF-spine\.003",
                  r"(mixamorig:)?Spine2", r"^chest$", r"chestLower",
                  r"spine_?03", r"spine_03\.x", r"bip_spine_2",
                  r"bip_spine_3", r"spine\.003$"],
        "neck": [r"DEF-bip_neck$", r"DEF-bip_neck_2", r"DEF-neck",
                 r"DEF-spine\.004", r"(mixamorig:)?Neck", r"^neck$",
                 r"neckLower", r"neck_?01", r"neck\.x", r"bip_neck",
                 r"bip_neck_2", r"spine\.004$"],
        "head": [r"DEF-bip_head", r"DEF-head", r"DEF-spine\.006",
                 r"(mixamorig:)?Head$", r"bip_head", r"^head$", r"head\.x",
                 r"spine\.005$", r"spine\.006$"],
    }
    if key in c:
        return c[key]
    side = {"L": ("L", "Left", "l"), "R": ("R", "Right", "r")}[sd]
    X, W, x = side
    return {
        "shoulder": [rf"DEF-bip_collar_{x}$", rf"DEF-shoulder\.{X}",
                     rf"(mixamorig:)?{W}Shoulder", rf"{x}Collar",
                     rf"clavicle_{x}", rf"shoulder\.{x}", rf"shoulder\.{X}",
                     rf"bip_collar_{x}$"],
        "upperarm": [rf"DEF-bip_UpperArm_{x}$", rf"DEF-upper_arm\.{X}",
                     rf"(mixamorig:)?{W}Arm", rf"{x}ShldrBend",
                     rf"upperarm_{x}", rf"arm_stretch\.{x}",
                     rf"bip_UpperArm_{x}$", rf"upper_arm\.{X}"],
        "forearm": [rf"DEF-bip_lowerArm_{x}$", rf"DEF-forearm\.{X}",
                    rf"(mixamorig:)?{W}ForeArm", rf"{x}ForearmBend",
                    rf"lowerarm_{x}", rf"forearm_stretch\.{x}",
                    rf"bip_lowerArm_{x}$", rf"forearm\.{X}"],
        "hand": [rf"DEF-bip_hand_{x}$", rf"DEF-hand\.{X}",
                 rf"(mixamorig:)?{W}Hand", rf"{x}Hand", rf"hand_{x}",
                 rf"hand\.{x}", rf"hand\.{X}", rf"bip_hand_{x}$"],
        "thigh": [rf"DEF-bip_hip_{x}$", rf"DEF-thigh\.{X}",
                  rf"(mixamorig:)?{W}UpLeg", rf"{x}ThighBend",
                  rf"thigh_{x}", rf"thigh_stretch\.{x}", rf"bip_hip_{x}$",
                  rf"thigh\.{X}$"],
        "shin": [rf"DEF-bip_knee_{x}$", rf"DEF-shin\.{X}",
                 rf"(mixamorig:)?{W}Leg", rf"{x}Shin", rf"calf_{x}",
                 rf"leg_stretch\.{x}", rf"bip_knee_{x}$", rf"shin\.{X}$"],
        "foot": [rf"DEF-bip_foot_{x}$", rf"DEF-foot\.{X}",
                 rf"(mixamorig:)?{W}Foot", rf"{x}Foot", rf"foot_{x}",
                 rf"foot\.{x}", rf"foot\.{X}$", rf"bip_foot_{x}$"],
    }[key]


ORDER = ["hips", "spine1", "spine2", "chest", "neck", "head"] + \
    [f"{k}.{s}" for s in "LR" for k in
     ["shoulder", "upperarm", "forearm", "hand", "thigh", "shin", "foot"]]
CHILD = {"hips": "spine1", "spine1": "spine2", "spine2": "chest",
         "chest": "neck", "neck": "head", "shoulder": "upperarm",
         "upperarm": "forearm", "forearm": "hand", "thigh": "shin",
         "shin": "foot"}


def _root_of(rig, i):
    while i in rig.parent:
        i = rig.parent[i]
    return i


def build_map(rig, joints):
    by_name = {}
    for i in joints:
        n = rig.nodes[i].get("name", "") or ""
        by_name.setdefault(n, []).append(i)
    m = {}
    preferred_root = None
    for k in ORDER:
        base, _, sd = k.partition(".")
        chosen = None
        for p in pats(base, sd or None):
            hits = []
            for n, idxs in by_name.items():
                if re.fullmatch(p, n):
                    hits.extend(idxs)
            if not hits:
                continue

            def _pref(n):
                n = n or ""
                if n.startswith("DEF-bip_") and not n.endswith((".001", ".002")):
                    return 0
                if n.startswith("DEF-") and "bip_" in n:
                    return 1
                if n.startswith("bip_") and "_fk" not in n and "_ik" not in n:
                    return 2
                if n in ("hips", "chest", "head", "neck"):
                    return 3
                return 9

            ranked = sorted(hits, key=lambda i: (_pref(rig.nodes[i].get("name")), i))
            pool = ranked
            if preferred_root is not None:
                same = [i for i in pool if _root_of(rig, i) == preferred_root]
                if same:
                    pool = same
            chosen = sorted(pool)[0]
            break
        if chosen is not None:
            m[k] = chosen
            if k == "hips":
                preferred_root = _root_of(rig, chosen)
    return m


def sample(js, b, anim, nodes, fps):
    tr = {}
    dur = 0
    for ch in anim["channels"]:
        if ch["target"]["path"] != "rotation" or ch["target"].get("node") not in nodes:
            continue
        sm = anim["samplers"][ch["sampler"]]
        t = acc(js, b, sm["input"])[:, 0]
        v = acc(js, b, sm["output"])
        if sm.get("interpolation") == "CUBICSPLINE":
            v = v.reshape(len(t), 3, 4)[:, 1]
        tr[ch["target"]["node"]] = (t, v)
        dur = max(dur, t.max())
    n = max(2, int(round(dur * fps)) + 1)
    T = np.linspace(0, dur, n)
    out = {}
    for nd, (t, v) in tr.items():
        res = np.empty((n, 4))
        for c in range(4):
            res[:, c] = np.interp(T, t, v[:, c])
        out[nd] = res / np.linalg.norm(res, axis=1, keepdims=True)
    return T, out


def _find_named(rig, joints, patterns):
    by = {}
    for i in joints:
        n = rig.nodes[i].get("name", "") or ""
        by.setdefault(n, []).append(i)
    for p in patterns:
        for n, idxs in by.items():
            if re.fullmatch(p, n):
                return sorted(idxs)[0]
    return None


def _delta_from_rest(rest_q, local_q):
    return qmul(local_q, qinv(rest_q))


def apply_hand_ik(Tg, tm, out, plants, T):
    """Pin planted wrists and re-solve elbows (two-bone IK).

    plants: {"L": [{"start","end","anchor"}], "R": [...]} — frame ranges
    are indices into the resampled clip, anchors are target-model-space
    positions. For each planted frame: FK the arm chain, pin the wrist
    to the anchor, re-solve the elbow from the rest segment lengths,
    and write the corrected upperarm/forearm local rotations back.
    The correction is a world-space delta rotation per bone (qbetween
    current bone direction and solved bone direction), converted back
    to a local rotation through the (already corrected) parent — so the
    upperarm correction propagates into the forearm solve in the same
    frame.
    """
    pole = {"L": np.array([0.0, -0.3, -1.0]), "R": np.array([0.0, -0.3, 1.0])}
    for side, runs in (plants or {}).items():
        uk, fk_, hk = f"upperarm.{side}", f"forearm.{side}", f"hand.{side}"
        if uk not in tm or fk_ not in tm or hk not in tm:
            continue
        s_ni, e_ni, w_ni = tm[f"shoulder.{side}"], tm[uk], tm[fk_]
        rest_S = Tg.world(s_ni)[0]
        rest_E = Tg.world(e_ni)[0]
        rest_W = Tg.world(w_ni)[0]
        l1 = float(np.linalg.norm(rest_E - rest_S))
        l2 = float(np.linalg.norm(rest_W - rest_E))
        for run in runs:
            anchor = np.array(run["anchor"], dtype=float)
            for f in range(int(run["start"]), int(run["end"]) + 1):
                if f < 0 or f >= len(T):
                    continue
                tover = {n: out[n][f] for n in out}
                S = Tg.world(s_ni, tover)[0]
                E = Tg.world(e_ni, tover)[0]
                W = Tg.world(w_ni, tover)[0]
                E2, W2 = footlock.solve_arm_chain(S, E, W, anchor, pole[side])
                # Correct upperarm, then forearm (parent already corrected:
                # each bone's CURRENT end is re-read from the chain after
                # the previous correction, so the forearm delta is measured
                # from the post-upperarm wrist, not the stale one).
                for bone_key, new_end in ((uk, E2), (fk_, W2)):
                    bone_ni = tm[bone_key]
                    child_ni = e_ni if bone_key == uk else w_ni
                    p0 = Tg.world(bone_ni, tover)[0]
                    cur_end = Tg.world(child_ni, tover)[0]
                    d_cur = cur_end - p0
                    d_cur = d_cur / (np.linalg.norm(d_cur) or 1.0)
                    d_new = new_end - p0
                    d_new = d_new / (np.linalg.norm(d_new) or 1.0)
                    D = qbetween(d_cur, d_new)
                    Qw = Tg.world(bone_ni, tover)[1]
                    Qw2 = qmul(D, Qw)
                    par = Tg.parent.get(bone_ni)
                    Pw = Tg.world(par, tover)[1] if par is not None else \
                        np.array([0, 0, 0, 1.0])
                    L2 = qmul(qinv(Pw), Qw2)
                    L2 = L2 / np.linalg.norm(L2)
                    out[bone_ni][f] = L2
                    tover[bone_ni] = L2
    return out


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("clip")
    ap.add_argument("tgt")
    ap.add_argument("out")
    ap.add_argument("--fps", type=float, default=30)
    ap.add_argument("--name")
    ap.add_argument("--drop-frozen", action="store_true")
    ap.add_argument("--allow-twist-follow", action="store_true",
                    help="ALSO write twist/spine follow secondaries "
                         "(partial copy of a primary's delta). "
                         "Finger/toe secondaries are NEVER generated: "
                         "fingers come from hands_solve.py or not at all.")
    ap.add_argument("--plants", default=None,
                    help="JSON file of hand-plant ranges + anchors "
                         "for the two-bone IK pass")
    ap.add_argument("--frame", choices=["world", "mean", "hybrid"],
                    default="world",
                    help="retarget frame: world = stock world-space rest-delta "
                         "(Adri/Kiriko validated default); mean = mean-pose "
                         "reference transfer (required when the source rest "
                         "pose is degenerate / the target rest does not "
                         "coincide with the source rest in world space — "
                         "Mae Okyra); hybrid = axial chain (hips/spine/neck/"
                         "head) by mean, limbs by world (Stream C LAFAN1: "
                         "world A is bogus ~90 deg on the axial chain "
                         "because the source rest is degenerate +X, but "
                         "world gets limb directions exactly right)")
    ap.add_argument("--twins", default=None,
                    help="JSON file mapping a primary role to parallel-branch "
                         "node names that receive the same source world-delta "
                         "(Rigify FK branches, e.g. Mae Okyra arm.l/c_thigh_fk.l)")
    a = ap.parse_args()
    sj, sb = load(a.src)
    tj, tb_ = load(a.tgt)
    raw = open(a.tgt, "rb").read()
    S = Rig(sj)
    Tg = Rig(tj)
    sjoints = sj["skins"][0]["joints"]
    tjoints = sorted({j for s in tj["skins"] for j in s["joints"]})
    sm = build_map(S, sjoints)
    tm = build_map(Tg, tjoints)
    keys = [k for k in ORDER if k in sm and k in tm]
    if len(keys) < 12:
        raise SystemExit(f"BLOCKED: only {len(keys)} of {len(ORDER)} body "
                         f"bones map on {a.tgt}: {keys}")
    # -- Twin drive: parallel Rigify branches receiving the same delta.
    twins = {}
    if a.twins:
        twins_raw = json.load(open(a.twins))
        tname = {n.get("name"): i for i, n in enumerate(tj["nodes"])}
        for role, names in twins_raw.items():
            if role not in tm:
                raise SystemExit(f"BLOCKED: --twins role {role!r} has no "
                                 f"mapped primary on {a.tgt}")
            for nm in names:
                if nm not in tname:
                    raise SystemExit(f"BLOCKED: --twins node {nm!r} not "
                                     f"found in {a.tgt}")
                if tname[nm] in tm.values():
                    raise SystemExit(f"BLOCKED: --twins node {nm!r} is "
                                     f"already a mapped primary")
            twins[role] = [tname[nm] for nm in names]
        print(f"twin drive: {sum(len(v) for v in twins.values())} twin "
              f"nodes on {len(twins)} roles: "
              f"{ {r: [tj['nodes'][i].get('name') for i in ns] for r, ns in twins.items()} }")
    anim = next(x for x in sj["animations"] if x.get("name") == a.clip)
    T, srot = sample(sj, sb, anim, set(sm.values()), a.fps)

    def restdir(R, m, k, i):
        base, _, sd = k.partition(".")
        ck = CHILD.get(base)
        ck = (ck + ("." + sd if sd else "")) if ck else None
        if ck and ck in m:
            return R.world(m[ck])[0] - R.world(i)[0]
        return None

    def twin_restdir(tn):
        # Rest direction of a twin node from its first hierarchy child
        # (the role-child direction is meaningless for a parallel branch).
        kids = Tg.js["nodes"][tn].get("children") or []
        if kids:
            return Tg.world(kids[0])[0] - Tg.world(tn)[0]
        return None

    def qmean(arr):
        # Sign-aligned quaternion average (double cover: flip signs to
        # match frame 0 before averaging).
        ref = arr[0]
        a = arr.copy()
        a[np.einsum("ij,j->i", a, ref) < 0] *= -1
        m = a.mean(axis=0)
        return m / np.linalg.norm(m)

    # Mean-pose reference: source world orientations for every frame,
    # per mapped bone, averaged. Computed once here (the main loop
    # recomputes Ws per frame; this pass only builds the reference).
    # Needed for --frame mean (all bones) and --frame hybrid (axial only).
    AXIAL_KEYS = {"hips", "spine1", "spine2", "chest", "neck", "head"}
    Wmean = {}
    if a.frame in ("mean", "hybrid"):
        for k in keys:
            si = sm[k]
            arr = np.empty((len(T), 4))
            for f in range(len(T)):
                sover = {n: srot[n][f] for n in srot}
                arr[f] = S.world(si, sover)[1]
            Wmean[k] = qmean(arr)

    pre = {}
    for k in keys:
        si, ti = sm[k], tm[k]
        Rs = S.world(si)[1]
        Rt = Tg.world(ti)[1]
        # Per-bone frame: mean for axial keys under hybrid (world A is
        # bogus ~90 deg there), world for limbs (A maps the rest pose
        # onto the source directions exactly). Pure mean => mean for
        # all; pure world => world for all. M set => mean formula for
        # this bone; M None => world formula.
        use_mean = (a.frame == "mean" or
                    (a.frame == "hybrid" and k in AXIAL_KEYS))
        if use_mean:
            # Frame map M = Rt * inv(Wmean); A unused (identity).
            A = np.array([0, 0, 0, 1.0])
            M = qmul(Rt, qinv(Wmean[k]))
        else:
            ds, dt = restdir(S, sm, k, si), restdir(Tg, tm, k, ti)
            A = qbetween(dt, ds) if ds is not None and dt is not None and \
                np.linalg.norm(ds) > 1e-6 and np.linalg.norm(dt) > 1e-6 \
                else np.array([0, 0, 0, 1.0])
            M = None
        tw = []
        for tn in twins.get(k, []):
            Rt_t = Tg.world(tn)[1]
            if use_mean:
                A_t = np.array([0, 0, 0, 1.0])
                M_t = qmul(Rt_t, qinv(Wmean[k]))
            else:
                ds = restdir(S, sm, k, si)
                dt_t = twin_restdir(tn)
                A_t = qbetween(dt_t, ds) if ds is not None and \
                    dt_t is not None and np.linalg.norm(ds) > 1e-6 and \
                    np.linalg.norm(dt_t) > 1e-6 \
                    else np.array([0, 0, 0, 1.0])
                M_t = None
            tw.append((tn, A_t, Rt_t, M_t))
        pre[k] = (Rs, A, Rt, M, tw)
    tnodes = []
    for k in keys:
        tnodes.append(tm[k])
        tnodes.extend(tn for tn, _, _, _ in pre[k][4])
    out = {n: np.empty((len(T), 4)) for n in tnodes}
    for f in range(len(T)):
        sover = {n: srot[n][f] for n in srot}
        tover = {}
        for k in keys:  # ORDER is parent-first
            si, ti = sm[k], tm[k]
            Rs, A, Rt, M, tw = pre[k]
            Ws = S.world(si, sover)[1]
            if M is not None:
                Q = qmul(M, Ws)
            else:
                Q = qmul(qmul(qmul(Ws, qinv(Rs)), A), Rt)
            par = Tg.parent.get(ti)
            Pw = Tg.world(par, tover)[1] if par is not None else \
                np.array([0, 0, 0, 1.0])
            L = qmul(qinv(Pw), Q)
            L /= np.linalg.norm(L)
            if f and np.dot(L, out[ti][f - 1]) < 0:
                L = -L
            tover[ti] = L
            out[ti][f] = L
            # Twin drive: same source world-delta, twin's own rest frame.
            # Twins are computed in role order, so a twin's parent world
            # already includes any earlier twin/primary (e.g. hand.l's
            # parent forearm.l is a twin computed earlier this frame).
            for tn, A_t, Rt_t, M_t in tw:
                if M_t is not None:
                    Q_t = qmul(M_t, Ws)
                else:
                    Q_t = qmul(qmul(qmul(Ws, qinv(Rs)), A_t), Rt_t)
                par_t = Tg.parent.get(tn)
                Pw_t = Tg.world(par_t, tover)[1] if par_t is not None else \
                    np.array([0, 0, 0, 1.0])
                L_t = qmul(qinv(Pw_t), Q_t)
                L_t /= np.linalg.norm(L_t)
                if f and np.dot(L_t, out[tn][f - 1]) < 0:
                    L_t = -L_t
                tover[tn] = L_t
                out[tn][f] = L_t

    extras_secondary = {"secondary": 0, "secondary_modes": [],
                        "amp": "OFF (no amplification code path exists "
                               "in retarget_noamp.py)"}
    # -- Twist / spine follow ONLY, behind an explicit flag. Finger/toe
    # procedural secondaries are never generated by this module.
    if a.allow_twist_follow:
        print("WARNING: --allow-twist-follow: writing twist/spine follow "
              "secondaries (partial primary-delta copies). These are "
              "derived motion, not captured motion, and are recorded as "
              "such in the animation extras.", file=sys.stderr)
        primary_rest = {tm[k]: Tg.local(tm[k])[1].copy() for k in keys}
        sec_specs = []
        twist_map = [
            ("upperarm.L", [r"lShldrTwist", r"DEF-upper_arm\.L\.001",
                            r"upperarm_twist_l", r"DEF-upper_arm_twist\.L",
                            r"armtwist1\.L", r"armtwist2\.L"]),
            ("upperarm.R", [r"rShldrTwist", r"DEF-upper_arm\.R\.001",
                            r"upperarm_twist_r", r"DEF-upper_arm_twist\.R",
                            r"armtwist1\.R", r"armtwist2\.R"]),
            ("forearm.L", [r"lForearmTwist", r"DEF-forearm\.L\.001",
                           r"lowerarm_twist_l", r"DEF-forearm_twist\.L",
                           r"armtwist3\.L"]),
            ("forearm.R", [r"rForearmTwist", r"DEF-forearm\.R\.001",
                           r"lowerarm_twist_r", r"DEF-forearm_twist\.R",
                           r"armtwist3\.R"]),
            ("thigh.L", [r"lThighTwist", r"DEF-thigh\.L\.001",
                         r"thigh_twist_l", r"DEF-thigh_twist\.L"]),
            ("thigh.R", [r"rThighTwist", r"DEF-thigh\.R\.001",
                         r"thigh_twist_r", r"DEF-thigh_twist\.R"]),
        ]
        for pk, pats_ in twist_map:
            if pk not in tm:
                continue
            for pat in pats_:
                ni = _find_named(Tg, tjoints, [pat])
                if ni is not None and ni not in out:
                    sec_specs.append((ni, pk, "twist", 0.55))
        for role, pats_, src_key, amt in [
                ("chestUpper", [r"^chestUpper$", r"DEF-spine\.004$",
                                r"chest_upper"], "chest", 0.65),
                ("neckUpper", [r"^neckUpper$", r"DEF-spine\.005$",
                               r"neck_upper"], "neck", 0.7),
                ("abdomenUpper", [r"^abdomenUpper$"], "spine1", 0.5)]:
            if src_key not in tm:
                continue
            ni = _find_named(Tg, tjoints, pats_)
            if ni is not None and ni not in out and ni not in tm.values():
                sec_specs.append((ni, src_key, "follow", amt))
        sec_rest = {ni: Tg.local(ni)[1].copy() for ni, _, _, _ in sec_specs}
        for ni, pk, mode, amt in sec_specs:
            rest = sec_rest[ni]
            parent_ni = tm[pk]
            par_rest = primary_rest[parent_ni]
            arr = np.empty((len(T), 4))
            for f in range(len(T)):
                pdelta = _delta_from_rest(par_rest, out[parent_ni][f])
                scaled = _qslerp(np.array([0., 0., 0., 1.]), pdelta, amt)
                L = qmul(scaled, rest)
                L /= np.linalg.norm(L)
                if f and np.dot(L, arr[f - 1]) < 0:
                    L = -L
                arr[f] = L
            out[ni] = arr
            tnodes.append(ni)
        extras_secondary = {"secondary": len(sec_specs),
                            "secondary_modes": ["twist", "follow"],
                            "amp": "OFF (no amplification code path exists "
                                   "in retarget_noamp.py)",
                            "warning": "twist/spine follow secondaries are "
                                       "derived motion, not captured motion; "
                                       "no finger/toe secondaries generated"}

    # -- Hand-plant IK pass (two-bone arm IK to a planted wrist).
    if a.plants:
        plants = json.load(open(a.plants))
        out = apply_hand_ik(Tg, tm, out, plants, T)
        print(f"hand-plant IK applied: sides {sorted(plants)}")

    # De-dupe tnodes preserving order.
    seen = set()
    tnodes[:] = [n for n in tnodes if not (n in seen or seen.add(n))]

    # ---- append to target GLB ----
    js = tj
    binb = bytearray(tb_)

    def add(arr, typ, mn=None, mx=None):
        while len(binb) % 4:
            binb.append(0)
        off = len(binb)
        data = arr.astype("<f4").tobytes()
        binb.extend(data)
        js["bufferViews"].append({"buffer": 0, "byteOffset": off,
                                  "byteLength": len(data)})
        acc_ = {"bufferView": len(js["bufferViews"]) - 1,
                "componentType": 5126, "count": len(arr), "type": typ}
        if mn is not None:
            acc_["min"] = mn
            acc_["max"] = mx
        js["accessors"].append(acc_)
        return len(js["accessors"]) - 1

    ti_ = add(T.reshape(-1, 1), "SCALAR", [float(T.min())], [float(T.max())])
    an = {"name": a.name or f"{a.clip}__retarget_noamp",
          "channels": [], "samplers": [],
          "extras": {"source": f"{a.src}#{a.clip}",
                     "method": "docs/build-a-bitch/tools/mocap-cleanup/"
                               "retarget_noamp.py " +
                               {"world": "world-space rest-delta",
                                "mean": "mean-pose-reference transfer",
                                "hybrid": "hybrid frame (axial chain by "
                                          "mean-pose-reference, limbs by "
                                          "world-space rest-delta)"}[a.frame] +
                               ", AMP OFF, primary-only",
                     "frame": a.frame,
                     "twins": {k: [tj["nodes"][i].get("name") for i in ns]
                               for k, ns in twins.items()},
                     "mapped": {k: tj["nodes"][tm[k]].get("name")
                                for k in keys},
                     "secondary": extras_secondary}}
    for n in tnodes:
        oi = add(out[n], "VEC4")
        an["samplers"].append({"input": ti_, "output": oi,
                               "interpolation": "LINEAR"})
        an["channels"].append({"sampler": len(an["samplers"]) - 1,
                               "target": {"node": n, "path": "rotation"}})
    if a.drop_frozen and js.get("animations"):
        frozen = set()
        js["animations"] = [x for x in js["animations"]
                            if x.get("name") not in frozen]
    js.setdefault("animations", []).insert(0, an)
    while len(binb) % 4:
        binb.append(0)
    js["buffers"][0]["byteLength"] = len(binb)
    jb = json.dumps(js, separators=(",", ":")).encode()
    while len(jb) % 4:
        jb += b" "
    total = 12 + 8 + len(jb) + 8 + len(binb)
    with open(a.out, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<II", len(jb), 0x4E4F534A))
        f.write(jb)
        f.write(struct.pack("<II", len(binb), 0x004E4942))
        f.write(binb)
    print("RETARGET-NOAMP", a.tgt, "->", a.out, "mapped", len(keys), "/",
          len(ORDER), "channels", len(tnodes),
          "secondary", extras_secondary["secondary"],
          "frame", a.frame,
          "twins", sum(len(v) for v in twins.values()))


if __name__ == "__main__":
    main()
