#!/usr/bin/env python3
"""BVH / GLB -> body-solve JSON adapter — the missing input door of the
R4 gated pipeline (own-build item 4).

The cleanup stack takes body-solve JSON only. LAFAN1 clips (BVH) and
retargeted GLB clips could not even enter it — that is an input-format
gap, not a quality gap. This adapter closes it: BVH or GLB animation in,
body-solve JSON out, in the exact schema cleanup_pipeline.py consumes
(frames[] with root/ankL/ankR/kneeL/kneeR, ua*/fa*/hd* arm dirs,
pelvis/chest/head {L,U,F} bases, plantL/plantR, vis).

BVH notes:
  - Positions are in CENTIMETRES in LAFAN1 files; output is METRES.
  - Euler channels compose in the order listed per joint (LAFAN1 lists
    Zrotation Yrotation Xrotation -> R = Rz @ Ry @ Rx, intrinsic).
  - vis is 1.0 everywhere: optical BVH carries no per-frame confidence.
    That is recorded, not hidden — a BVH clip's pops can only be caught
    by the jump detector, never by confidence.
  - plant flags are DERIVED (ankle within 30 mm of that foot's clip-min
    height AND horizontal speed < 0.15 m/s) and reported per foot.
GLB notes:
  - Minimal self-contained reader (JSON chunk + BIN chunk, float
    SCALAR/VEC3/VEC4 accessors, LINEAR + CUBICSPLINE rotation tracks).
    Node scales are assumed 1 (recorded if a scale != 1 is seen).
  - Joint roles are matched by name against the mixamorig / DEF-bip /
    LAFAN1 patterns in ROLE_PATTERNS; a clip whose roles do not map
    raises instead of guessing.
"""
import json
import math
import re
import struct
import sys

import numpy as np

# LAFAN1 22-joint role map (BVH joint names).
BVH_ROLES = {
    "root": "Hips",
    "pelvis": "Hips", "chest": "Spine1", "head": "Head",
    "kneeL": "LeftLeg", "kneeR": "RightLeg",
    "ankL": "LeftFoot", "ankR": "RightFoot",
    "shoulderL": "LeftShoulder", "shoulderR": "RightShoulder",
    "elbowL": "LeftForeArm", "elbowR": "RightForeArm",
    "wristL": "LeftHand", "wristR": "RightHand",
}

# GLB node-name patterns per role (mixamorig first, then DEF-bip, then
# plain LAFAN1-style names). First match wins.
ROLE_PATTERNS = {
    "root": [r"(mixamorig:)?Hips$", r"DEF-bip_pelvis$", r"^Hips$"],
    "pelvis": [r"(mixamorig:)?Hips$", r"DEF-bip_pelvis$", r"^Hips$"],
    "chest": [r"(mixamorig:)?Spine1$", r"DEF-bip_spine_1$", r"^Spine1$"],
    "head": [r"(mixamorig:)?Head$", r"DEF-bip_head$", r"^Head$"],
    "kneeL": [r"(mixamorig:)?LeftLeg$", r"DEF-bip_knee_l$",
              r"DEF-shin\.L$", r"^LeftLeg$"],
    "kneeR": [r"(mixamorig:)?RightLeg$", r"DEF-bip_knee_r$",
              r"DEF-shin\.R$", r"^RightLeg$"],
    "ankL": [r"(mixamorig:)?LeftFoot$", r"DEF-bip_foot_l$",
             r"DEF-foot\.L$", r"^LeftFoot$"],
    "ankR": [r"(mixamorig:)?RightFoot$", r"DEF-bip_foot_r$",
             r"DEF-foot\.R$", r"^RightFoot$"],
    "shoulderL": [r"(mixamorig:)?LeftShoulder$", r"DEF-bip_collar_l$",
                  r"^LeftShoulder$"],
    "shoulderR": [r"(mixamorig:)?RightShoulder$", r"DEF-bip_collar_r$",
                  r"^RightShoulder$"],
    "elbowL": [r"(mixamorig:)?LeftForeArm$", r"DEF-bip_lowerArm_l$",
               r"DEF-forearm\.L$", r"^LeftForeArm$"],
    "elbowR": [r"(mixamorig:)?RightForeArm$", r"DEF-bip_lowerArm_r$",
               r"DEF-forearm\.R$", r"^RightForeArm$"],
    "wristL": [r"(mixamorig:)?LeftHand$", r"DEF-bip_hand_l$",
               r"DEF-hand\.L$", r"^LeftHand$"],
    "wristR": [r"(mixamorig:)?RightHand$", r"DEF-bip_hand_r$",
               r"DEF-hand\.R$", r"^RightHand$"],
}


def _rot(axis, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    if axis == "X":
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == "Y":
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


class BvhJoint:
    __slots__ = ("name", "offset", "channels", "children", "parent")

    def __init__(self, name):
        self.name = name
        self.offset = np.zeros(3)
        self.channels = []
        self.children = []
        self.parent = None


def parse_bvh(path):
    """Parse a BVH file -> (root_joint, frames (T, C), fps, joint_order)."""
    lines = open(path, errors="replace").read().splitlines()
    i = 0
    stack = []
    root = None
    order = []

    def _parse_joint(first_line):
        nonlocal i
        parts = first_line.split()
        name = parts[1]
        j = BvhJoint(name)
        order.append(j)
        assert lines[i].strip() == "{", f"expected {{ at line {i}"
        i += 1
        while True:
            tok = lines[i].strip()
            i += 1
            if tok.startswith("OFFSET"):
                j.offset = np.array([float(v) for v in tok.split()[1:4]])
            elif tok.startswith("CHANNELS"):
                p = tok.split()
                j.channels = p[2:]
            elif tok.startswith("JOINT"):
                child = _parse_joint(tok)
                child.parent = j
                j.children.append(child)
            elif tok.startswith("End Site"):
                while lines[i].strip() != "}":
                    i += 1
                i += 1  # consume the End Site closing brace
            elif tok == "}":
                return j
            else:
                raise ValueError(f"unparsed BVH token {tok!r} at line {i}")

    while i < len(lines):
        tok = lines[i].strip()
        i += 1
        if tok.startswith("ROOT"):
            root = _parse_joint(tok)
        elif tok == "MOTION":
            break
    frames = int(lines[i].split(":")[1]); i += 1
    frame_time = float(lines[i].split(":")[1]); i += 1
    data = []
    for _ in range(frames):
        while i < len(lines) and not lines[i].strip():
            i += 1
        data.append([float(v) for v in lines[i].split()])
        i += 1
    return root, np.array(data), 1.0 / frame_time, order


def bvh_fk(root, order, frame_values):
    """Forward kinematics for one BVH frame -> {joint_name: (pos_m, R)}.

    Positions come out in METRES (BVH offsets/positions are cm).
    """
    out = {}
    idx = 0
    for j in order:
        n_ch = len(j.channels)
        vals = frame_values[idx:idx + n_ch]
        idx += n_ch
        pos = np.zeros(3)
        R = np.eye(3)
        ci = 0
        for ch in j.channels:
            if ch.endswith("position"):
                ax = ch[0].lower()
                pos["xyz".index(ax)] = vals[ci] / 100.0
            else:
                ax = ch[0].upper()
                R = R @ _rot(ax, vals[ci])
            ci += 1
        if j.parent is None:
            # ROOT: BVH position channels are ABSOLUTE world positions —
            # the root OFFSET is the rest-pose position and must NOT be
            # added (adding it put the LAFAN1 hips at 1.81 m and the head
            # at 2.49 m; without it they read 0.89 m / 1.58 m, human).
            wpos = pos
            wR = R
        else:
            ppos, pR = out[j.parent.name]
            wpos = ppos + pR @ (j.offset / 100.0)
            wR = pR @ R
        out[j.name] = (wpos, wR)
    return out


def _derive_plants(ank_xyz, fps, min_run=4):
    """Plant flags from ankle height + horizontal speed (BVH/GLB clips
    carry no contact flags). Planted = within 30 mm of the foot's clip
    minimum height AND horizontal speed < 0.15 m/s.

    Runs shorter than min_run are dropped back to swing: a 1-frame
    "plant" is a threshold-crossing artifact, not a contact — the
    LAFAN1 walk's frame 0 flagged planted for exactly one frame (the
    clip starts mid-swing) and that single frame split the opening
    swing into a 5-frame segment whose One Euro fallback lagged the
    fast Z motion by ~37 mm, spiking the ankle jerk to 2191 mm/s^3
    at frame 0. A real foot plant lasts many frames; a 1-frame flag
    is noise.
    """
    a = np.asarray(ank_xyz, dtype=float)
    h_min = a[:, 1].min()
    speed = np.linalg.norm(np.diff(a[:, [0, 2]], axis=0), axis=1) * fps
    speed = np.concatenate([[0.0], speed])
    flags = [bool((a[t, 1] - h_min) < 0.030 and speed[t] < 0.15)
             for t in range(len(a))]
    n = len(flags)
    i = 0
    while i < n:
        if flags[i]:
            s = i
            while i < n and flags[i]:
                i += 1
            if i - s < min_run:
                for t in range(s, i):
                    flags[t] = False
        else:
            i += 1
    return flags


def build_body_solve(joint_series, fps, source):
    """joint_series: list per frame of {role: (pos_m, R)} -> body-solve doc.

    Roles needed: root, pelvis, chest, head, kneeL/R, ankL/R, shoulderL/R,
    elbowL/R, wristL/R. Missing roles raise — never guessed.
    """
    need = ["root", "pelvis", "chest", "head", "kneeL", "kneeR", "ankL",
            "ankR", "shoulderL", "shoulderR", "elbowL", "elbowR",
            "wristL", "wristR"]
    for role in need:
        if role not in joint_series[0]:
            raise ValueError(f"role {role!r} missing from joint series "
                             f"(source {source})")
    frames = []
    for fr in joint_series:
        def _pos(role):
            return [float(v) for v in fr[role][0]]
        def _dir(a, b):
            d = fr[b][0] - fr[a][0]
            d = d / (np.linalg.norm(d) or 1.0)
            return [float(v) for v in d]
        def _basis(role):
            R = fr[role][1]
            return {"L": [float(v) for v in R[:, 0]],
                    "U": [float(v) for v in R[:, 1]],
                    "F": [float(v) for v in R[:, 2]]}
        # Hand direction: the wrist joint's world forward (local +Z).
        def _hand_dir(role):
            R = fr[role][1]
            d = R @ np.array([0.0, 0.0, 1.0])
            return [float(v) for v in d]
        frames.append({
            "root": _pos("root"),
            "pelvis": _basis("pelvis"), "chest": _basis("chest"),
            "head": _basis("head"),
            "uaL": _dir("shoulderL", "elbowL"),
            "faL": _dir("elbowL", "wristL"),
            "hdL": _hand_dir("wristL"),
            "uaR": _dir("shoulderR", "elbowR"),
            "faR": _dir("elbowR", "wristR"),
            "hdR": _hand_dir("wristR"),
            "ankL": _pos("ankL"), "ankR": _pos("ankR"),
            "kneeL": _pos("kneeL"), "kneeR": _pos("kneeR"),
            "refWristL": _pos("wristL"), "refWristR": _pos("wristR"),
            "vis": {k: 1.0 for k in
                    ("ankL", "ankR", "kneeL", "kneeR", "wristL", "wristR")},
        })
    for side in ("L", "R"):
        ank = np.array([f["ank" + side] for f in frames])
        plant = _derive_plants(ank, fps)
        for f, p in zip(frames, plant):
            f["plant" + side] = bool(p)
    return {"fps": float(fps), "frames": frames,
            "source": source, "adapter": "bvh_glb_adapter.py"}


def bvh_to_body_solve(path):
    root, data, fps, order = parse_bvh(path)
    series = []
    for t in range(len(data)):
        fk = bvh_fk(root, order, data[t])
        series.append({role: fk[name] for role, name in BVH_ROLES.items()})
    return build_body_solve(series, fps, f"bvh:{path}")


# ---- GLB ----
def _glb_load(path):
    raw = open(path, "rb").read()
    assert raw[:4] == b"glTF", "not a GLB file"
    jlen = struct.unpack("<I", raw[12:16])[0]
    js = json.loads(raw[20:20 + jlen])
    off = 20 + jlen
    blen = struct.unpack("<I", raw[off:off + 4])[0]
    binb = raw[off + 8:off + 8 + blen]
    return js, binb


def _acc(js, binb, idx):
    a = js["accessors"][idx]
    bv = js["bufferViews"][a["bufferView"]]
    off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4,
             "MAT4": 16}[a["type"]]
    fmt = {5126: "f", 5123: "H", 5125: "I"}[a["componentType"]]
    size = struct.calcsize("<" + fmt)
    count = a["count"]
    flat = struct.unpack("<" + fmt * (count * ncomp),
                         binb[off:off + size * count * ncomp])
    return np.array(flat, dtype=float).reshape(count, ncomp)


def _quat_to_R(q):
    x, y, z, w = q
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w),
         1 - 2 * (x * x + y * y)]])


def _node_local(js, node):
    n = js["nodes"][node]
    if "matrix" in n:
        m = np.array(n["matrix"], dtype=float).reshape(4, 4).T
        return m[:3, 3], m[:3, :3]
    t = np.array(n.get("translation", [0, 0, 0]), dtype=float)
    q = np.array(n.get("rotation", [0, 0, 0, 1]), dtype=float)
    if "scale" in n and any(abs(s - 1.0) > 1e-6 for s in n["scale"]):
        print(f"WARNING: node {node} has non-unit scale {n['scale']} "
              f"— GLB adapter assumes scale 1", file=sys.stderr)
    return t, _quat_to_R(q)


def glb_to_body_solve(path, clip_name=None):
    js, binb = _glb_load(path)
    nodes = js["nodes"]
    parent = {}
    for i, n in enumerate(nodes):
        for c in n.get("children", []):
            parent[c] = i
    anims = js.get("animations", [])
    if not anims:
        raise ValueError(f"{path}: no animations in GLB")
    anim = anims[0]
    if clip_name:
        anim = next(a for a in anims if a.get("name") == clip_name)
    # Sample rotation (+translation) tracks per node.
    tracks = {}
    times = None
    for ch in anim["channels"]:
        if ch["target"]["path"] not in ("rotation", "translation"):
            continue
        sm = anim["samplers"][ch["sampler"]]
        t = _acc(js, binb, sm["input"])[:, 0]
        v = _acc(js, binb, sm["output"])
        if sm.get("interpolation") == "CUBICSPLINE":
            v = v.reshape(len(t), 3, v.shape[1])[:, 1]
        if times is None:
            times = t
        tracks.setdefault(ch["target"]["node"], {})[ch["target"]["path"]] = (t, v)
    if times is None:
        raise ValueError(f"{path}#{anim.get('name')}: no rotation tracks")
    fps = (len(times) - 1) / (times[-1] - times[0]) if times[-1] > 0 else 30.0
    # Role -> node index by name patterns.
    by_name = {}
    for i, n in enumerate(nodes):
        by_name.setdefault(n.get("name", ""), []).append(i)
    role_node = {}
    for role, pats in ROLE_PATTERNS.items():
        for p in pats:
            for name, idxs in by_name.items():
                if re.fullmatch(p, name):
                    role_node[role] = idxs[0]
                    break
            if role in role_node:
                break
    missing = [r for r in BVH_ROLES if r not in role_node]
    if missing:
        raise ValueError(f"{path}: roles unmapped by name: {missing}")

    def _sample(node, path, t):
        tr = tracks.get(node, {}).get(path)
        if tr is None:
            return None
        tt, vv = tr
        out = np.empty((len(times), vv.shape[1]))
        for c in range(vv.shape[1]):
            out[:, c] = np.interp(times, tt, vv[:, c])
        if path == "rotation":
            out /= np.linalg.norm(out, axis=1, keepdims=True)
        return out

    # Pre-sample every tracked node's local rotation per frame.
    rot_tracks = {}
    for node in set(list(tracks.keys()) + list(role_node.values())):
        rot_tracks[node] = _sample(node, "rotation", times)

    def _world(node, f):
        chain = []
        j = node
        while j is not None:
            chain.append(j)
            j = parent.get(j)
        p = np.zeros(3)
        R = np.eye(3)
        for j in reversed(chain):
            t0, R0 = _node_local(js, j)
            rt = rot_tracks.get(j)
            if rt is not None:
                R0 = _quat_to_R(rt[f])
            p = p + R @ t0
            R = R @ R0
        return p, R

    series = []
    for f in range(len(times)):
        series.append({role: _world(ni, f)
                       for role, ni in role_node.items()})
    return build_body_solve(series, fps, f"glb:{path}#{anim.get('name')}")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--clip", default=None)
    a = ap.parse_args()
    if a.src.lower().endswith(".bvh"):
        doc = bvh_to_body_solve(a.src)
    elif a.src.lower().endswith(".glb"):
        doc = glb_to_body_solve(a.src, a.clip)
    else:
        raise SystemExit("src must be .bvh or .glb")
    json.dump(doc, open(a.dst, "w"))
    print(f"adapter -> {a.dst}: {len(doc['frames'])} frames @ {doc['fps']:.2f} fps")
