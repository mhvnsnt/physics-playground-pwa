#!/usr/bin/env python3
"""Add body_vis_max + body_vis_frac_ge50 to audit_metrics.json.
body_vis_max = best-visible body landmark (median visibility over detected rows).
A face-only clip has NO body landmark ever confidently visible (max ~0.1);
a side-view clip has a visible near side (max ~1.0) even though the median is low.
"""
import json, os, csv
import numpy as np

VM = "/home/hatch/workspace/video-mocap"
AUD = "/home/hatch/workspace/video-mocap-audit"
m = json.load(open(os.path.join(AUD, "audit_metrics.json")))
s = json.load(open(os.path.join(AUD, "survey.json")))

FACE = {"nose", "l_eye_in", "l_eye", "l_eye_out", "r_eye_in", "r_eye",
        "r_eye_out", "l_ear", "r_ear", "l_mouth", "r_mouth"}
BODY = ["l_shoulder", "r_shoulder", "l_elbow", "r_elbow", "l_wrist", "r_wrist",
        "l_pinky", "r_pinky", "l_index", "r_index", "l_thumb", "r_thumb",
        "l_hip", "r_hip", "l_knee", "r_knee", "l_ankle", "r_ankle",
        "l_heel", "r_heel", "l_foot", "r_foot"]

for num_s, v in m.items():
    num = int(num_s)
    pose_csv = v.get("pose_csv")
    src = v.get("pose_src")
    if not pose_csv:
        continue
    if src == "folder":
        path = os.path.join(VM, f"video{num:03d}", pose_csv)
    else:
        path = os.path.join(VM, pose_csv)
    if not os.path.exists(path):
        continue
    try:
        with open(path, newline="") as f:
            r = csv.DictReader(f)
            fields = r.fieldnames or []
            rows = list(r)
    except Exception:
        continue
    if not rows:
        continue
    det = np.array([1 if str(x.get("detected", "0")) == "1" else 0 for x in rows])
    meds = {}
    for name in BODY:
        vc = f"{name}_v"
        if vc not in fields:
            continue
        vals = np.array([float(x[vc]) if x[vc] not in ("", None) else np.nan for x in rows])
        vals = vals[det == 1]
        vals = vals[np.isfinite(vals)]
        if len(vals):
            meds[name] = float(np.median(vals))
    if meds:
        vals = list(meds.values())
        v["body_vis_max"] = round(max(vals), 3)
        v["body_vis_frac_ge50"] = round(sum(1 for x in vals if x >= 0.5) / len(vals), 3)
        below = [meds[n] for n in meds if n not in ("l_shoulder", "r_shoulder")]
        v["below_shoulder_vis_max"] = round(max(below), 3) if below else None
        hips = [meds[n] for n in ("l_hip", "r_hip") if n in meds]
        v["hip_vis_med"] = round(float(np.median(hips)), 3) if hips else None
    if num % 100 == 0:
        print("done", num, flush=True)

json.dump(m, open(os.path.join(AUD, "audit_metrics.json"), "w"), indent=1, default=str)
print("wrote audit_metrics.json with body_vis_max/frac_ge50")
