#!/usr/bin/env python3
"""Driver: standard v3 stages for video 898, per person (898_P1 / 898_P2).

Pose source is RTMO-m (see track898_rtmo.py + assign898_rtmo.py).
pose_recover is SKIPPED for both people: it re-runs MediaPipe pose, which
only ever finds the carrier and would corrupt P2's gaps.
Stages run: clean, recover (face-crop), regions, overlay, gate.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
sys.path.insert(0, PARENT)

import cv2

from mocap_pipeline import (stage_clean, stage_gate, stage_overlay,
                            stage_recover, stage_regions)

D = HERE
VID = "898"

# Pipeline-standard names are v<vid>_<kind>.csv, i.e. v898_P1_pose.csv.
# The track scripts wrote v898_pose_P1.csv — rename into place.
KINDS = ["pose", "face_mesh", "face_blendshapes", "eyes_lips", "hands", "body_params"]
for who in ("P1", "P2"):
    for kind in KINDS:
        src = os.path.join(D, f"v{VID}_{kind}_{who}.csv")
        dst = os.path.join(D, f"v{VID}_{who}_{kind}.csv")
        if os.path.exists(src) and not os.path.exists(dst):
            os.rename(src, dst)
        assert os.path.exists(dst), f"missing {dst}"
    for suffix in ("", "_h264"):
        link = os.path.join(D, f"v{VID}_{who}{suffix}.mp4")
        target = os.path.join(D, f"v{VID}{suffix}.mp4")
        if not os.path.exists(link):
            os.symlink(os.path.basename(target), link)

video_path = os.path.join(D, f"v{VID}_h264.mp4")
cap = cv2.VideoCapture(video_path)
W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
cap.release()
print(f"video {W}x{H}")

for vid in (f"{VID}_P1", f"{VID}_P2"):
    log_p = os.path.join(D, f"v{vid}_pipeline_v2.json")
    log = {"video": vid, "stages": {},
           "note": "pose source RTMO-m; pose_recover SKIPPED (MediaPipe pose "
                   "only ever finds the carrier and would corrupt P2 gaps)"}
    # Skip stages whose outputs already exist (never double-clean).
    if not os.path.exists(os.path.join(D, f"v{vid}_clean_v2.json")):
        print(f"== {vid} clean ==")
        log["stages"]["clean"] = stage_clean(D, vid, W, H)
    if not os.path.exists(os.path.join(D, f"v{vid}_face_recovery.json")):
        print(f"== {vid} recover ==")
        log["stages"]["recover"] = stage_recover(D, vid, W, H)
    if not os.path.exists(os.path.join(D, f"v{vid}_body_regions.csv")):
        print(f"== {vid} regions ==")
        log["stages"]["regions"] = stage_regions(D, vid, W, H)
    if not os.path.exists(os.path.join(D, f"v{vid}_overlay_v2.mp4")):
        print(f"== {vid} overlay ==")
        log["stages"]["overlay"] = stage_overlay(D, vid)
    print(f"== {vid} gate ==")
    g = stage_gate(D, vid, W, H)
    log["stages"]["gate"] = g
    print("GATE", vid, ":", g["verdict"], g.get("fail_reasons"))
    with open(log_p, "w") as f:
        json.dump(log, f, indent=1)
    print("pipeline log:", log_p)
