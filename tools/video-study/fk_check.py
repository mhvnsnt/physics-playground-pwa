#!/usr/bin/env python3
"""fk_check.py - validate a BVH produced by study.py's bvh stage.

Parses the BVH, forward-kinematics every frame with the same rotation
convention the writer used (channels Z,Y,X composed as R = Ry @ Rx @ Rz),
and compares joint world positions against the MediaPipe landmark positions
it was built from. Reports mean/max joint error and renders stick-figure
proof frames (front + side orthographic) as PNGs.

Usage: fk_check.py --data ../../data/video-study --id v5 [--proof-dir DIR]
"""
import argparse, csv, gzip, json, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import study  # noqa: E402  (reuse joint definitions + position extraction)


def parse_bvh(path):
    """Brace-accurate parse: End Site blocks carry their own OFFSET and
    braces; popping the joint stack on every '}' desyncs the hierarchy
    after the first leaf (produced phantom ~1.1 m leg errors against a
    correct BVH during development - the checker, not the BVH, was wrong)."""
    joints = []  # (name, parent_idx, offset_cm, channels)
    stack = []
    blocks = []          # "joint" | "end" per open brace
    pending_block = None
    motion_start = None
    lines = open(path).read().splitlines()
    for i, ln in enumerate(lines):
        s = ln.strip()
        if s.startswith(("ROOT", "JOINT")):
            name = s.split()[-1]
            parent = stack[-1] if stack else -1
            joints.append([name, parent, None, None])
            stack.append(len(joints) - 1)
            pending_block = "joint"
        elif s.startswith("End Site"):
            pending_block = "end"
        elif s == "{":
            blocks.append(pending_block or "joint")
            pending_block = None
        elif s.startswith("OFFSET"):
            if blocks and blocks[-1] == "joint":
                joints[stack[-1]][2] = np.array([float(x) for x in s.split()[1:4]])
        elif s.startswith("CHANNELS"):
            joints[stack[-1]][3] = s.split()[2:]
        elif s == "}":
            kind = blocks.pop() if blocks else None
            if kind == "joint" and stack:
                stack.pop()
        elif s.startswith("Frames:"):
            motion_start = i
            break
    nframes = int(lines[motion_start].split(":")[1])
    frames = []
    for ln in lines[motion_start + 2: motion_start + 2 + nframes]:
        frames.append([float(x) for x in ln.split()])
    return joints, frames


def euler_mat_zxy(x_deg, y_deg, z_deg):
    x, y, z = np.radians([x_deg, y_deg, z_deg])
    Rx = np.array([[1, 0, 0], [0, np.cos(x), -np.sin(x)], [0, np.sin(x), np.cos(x)]])
    Ry = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]])
    Rz = np.array([[np.cos(z), -np.sin(z), 0], [np.sin(z), np.cos(z), 0], [0, 0, 1]])
    return Ry @ Rx @ Rz


def fk(joints, frame_values):
    """Return {name: world position (m)} for one motion frame."""
    pos = {}
    rot = {}
    ptr = 0
    for name, parent, offset, channels in joints:
        vals = frame_values[ptr: ptr + len(channels)]
        ptr += len(channels)
        ch = dict(zip(channels, vals))
        if parent < 0:
            p = np.array([ch.get("Xposition", 0), ch.get("Yposition", 0),
                          ch.get("Zposition", 0)]) / 100.0
            R = euler_mat_zxy(ch.get("Xrotation", 0), ch.get("Yrotation", 0),
                              ch.get("Zrotation", 0))
        else:
            pname = joints[parent][0]
            R = rot[pname] @ euler_mat_zxy(ch.get("Xrotation", 0),
                                           ch.get("Yrotation", 0),
                                           ch.get("Zrotation", 0))
            p = pos[pname] + rot[pname] @ (offset / 100.0)
        pos[name] = p
        rot[name] = R
    return pos


def draw_stick(ax_pos, joints, out_png, view="front"):
    import cv2
    img = np.full((640, 480, 3), 24, np.uint8)
    pts = {}
    allp = np.array(list(ax_pos.values()))
    c = allp.mean(axis=0)
    scale = 640 / (allp.max(axis=0) - allp.min(axis=0)).max() * 0.45
    for name, p in ax_pos.items():
        v = (p - c) * scale
        if view == "front":
            x, y = v[0], -v[1]
        else:
            x, y = v[2], -v[1]
        pts[name] = (int(240 + x), int(320 + y))
    for name, parent, _o, _c in joints:
        if parent >= 0:
            pn = joints[parent][0]
            cv2.line(img, pts[pn], pts[name], (110, 230, 130), 2)
    for name, (x, y) in pts.items():
        cv2.circle(img, (x, y), 3, (0, 200, 255), -1)
    cv2.imwrite(out_png, img)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.normpath(
        os.path.join(HERE, "..", "..", "data", "video-study")))
    ap.add_argument("--id", default="v5")
    ap.add_argument("--proof-dir", default=None)
    a = ap.parse_args()
    vdir = os.path.join(a.data, a.id)
    joints, frames = parse_bvh(os.path.join(vdir, f"{a.id}.bvh"))
    meta = json.load(open(os.path.join(vdir, "meta.json")))
    W, H = meta["width"], meta["height"]
    lm = {}
    with gzip.open(os.path.join(vdir, "landmarks.csv.gz"), "rt") as gz:
        for row in csv.DictReader(gz):
            f = int(row["frame"])
            lm.setdefault(f, {"img": {}, "wld": {}})
            lm[f]["img"][int(row["lm"])] = (float(row["x"]), float(row["y"]), float(row["z"]))
            lm[f]["wld"][int(row["lm"])] = (float(row["wx"]), float(row["wy"]), float(row["wz"]))
    fidx = sorted(lm)
    names = [j[0] for j in joints]
    errs = []
    check_frames = [fidx[len(fidx) // 4], fidx[len(fidx) // 2], fidx[3 * len(fidx) // 4]]
    proof_dir = a.proof_dir or os.path.join(vdir, "proof")
    os.makedirs(proof_dir, exist_ok=True)
    for fi, f in enumerate(fidx):
        if f >= len(frames):
            break
        pos = fk(joints, frames[f])
        raw = np.array([lm[f]["wld"][i] for i in range(33)])
        wld = np.stack([raw[:, 0], -raw[:, 1], raw[:, 2]], axis=1)  # match study.py arrays()
        img = np.array([lm[f]["img"][i] for i in range(33)])
        J, root = study._joint_positions(wld, img, W, H)
        for n in names:
            target = root + (J[n] - J["Hips"])  # J is hip-centred (MP world origin)
            errs.append(np.linalg.norm(pos[n] - target))
        if f in check_frames:
            draw_stick(pos, joints, os.path.join(proof_dir, f"fk_front_f{f}.png"), "front")
            draw_stick(pos, joints, os.path.join(proof_dir, f"fk_side_f{f}.png"), "side")
    errs = np.array(errs)
    out = {"frames_checked": int(min(len(fidx), len(frames))),
           "joints": len(names),
           "mean_joint_error_m": round(float(errs.mean()), 4),
           "p95_joint_error_m": round(float(np.percentile(errs, 95)), 4),
           "max_joint_error_m": round(float(errs.max()), 4)}
    study.write_json(os.path.join(vdir, "fk_check.json"), out)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
