#!/usr/bin/env python3
"""Driver: standard v3 stages for video 2504, per person (2504_P1..2504_P4).

Pose source is RTMW (see track_rtmw.py --vid 2504 --persons 4 --mode
performance, outputs in video2504/rtmw/). pose_recover is SKIPPED: it
re-runs MediaPipe pose, which is the thin tracker this re-track replaces
and would corrupt RTMW's gaps. Stages run: clean, recover (face-crop),
regions, overlay, gate. Follows the run898_two.py / run903_rtmw.py pattern.

RTMW writes v2504_pose_P1.csv etc. into rtmw/; the pipeline stages expect
v2504_P1_pose.csv in the video dir root, so this driver copies the six
kinds per person into place first (rtmw/ stays the source of truth) and
symlinks v2504_P1_h264.mp4 -> v2504_h264.mp4 for the overlay stage.
"""
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
sys.path.insert(0, PARENT)

import cv2

from mocap_pipeline import (stage_clean, stage_gate, stage_overlay,
                            stage_recover, stage_regions)

D = HERE
VID = "2504"
PEOPLE = ("P1", "P2", "P3", "P4")
KINDS = ("pose", "face_mesh", "face_blendshapes", "eyes_lips", "hands", "body_params")
RTMW = os.path.join(D, "rtmw")

import shutil
for who in PEOPLE:
    for kind in KINDS:
        src = os.path.join(RTMW, f"v{VID}_{kind}_{who}.csv")
        dst = os.path.join(D, f"v{VID}_{who}_{kind}.csv")
        assert os.path.exists(src), f"missing {src}"
        if not os.path.exists(dst):
            shutil.copy2(src, dst)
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
print(f"video {W}x{H}", flush=True)

for who in PEOPLE:
    vid = f"{VID}_{who}"
    log_p = os.path.join(D, f"v{vid}_pipeline_v2.json")
    log = {"video": vid, "stages": {},
           "note": "pose source RTMW (rtmlib Wholebody performance, 4-person); "
                   "pose_recover SKIPPED (MediaPipe pose is the thin tracker "
                   "being replaced); face/hands/body_params from RTMW run"}
    if not os.path.exists(os.path.join(D, f"v{vid}_clean_v2.json")):
        print(f"== {vid} clean ==", flush=True)
        log["stages"]["clean"] = stage_clean(D, vid, W, H)
    if not os.path.exists(os.path.join(D, f"v{vid}_face_recovery.json")):
        print(f"== {vid} recover ==", flush=True)
        log["stages"]["recover"] = stage_recover(D, vid, W, H)
    if not os.path.exists(os.path.join(D, f"v{vid}_body_regions.csv")):
        print(f"== {vid} regions ==", flush=True)
        log["stages"]["regions"] = stage_regions(D, vid, W, H)
    if not os.path.exists(os.path.join(D, f"v{vid}_overlay_v2.mp4")):
        print(f"== {vid} overlay ==", flush=True)
        # mp4v VideoWriter open/finalise is flaky under VM load
        # (903: writer failed to open / file left with no moov).
        # Retry up to 3x, deleting any corrupt partial file first.
        last_exc = None
        for _attempt in range(1, 4):
            _op = os.path.join(D, f"v{vid}_overlay_v2.mp4")
            if os.path.exists(_op):
                os.remove(_op)
            try:
                log["stages"]["overlay"] = stage_overlay(D, vid)
                last_exc = None
                break
            except Exception as _e:
                last_exc = _e
                print(f"{vid} overlay attempt {_attempt}/3 FAILED: {type(_e).__name__}: {_e}", flush=True)
                if _attempt < 3:
                    time.sleep(10)
        if last_exc is not None:
            raise last_exc
    print(f"== {vid} gate ==", flush=True)
    g = stage_gate(D, vid, W, H)
    log["stages"]["gate"] = g
    print("GATE", vid, ":", g["verdict"], g.get("fail_reasons"), flush=True)
    with open(log_p, "w") as f:
        json.dump(log, f, indent=1)
    print("pipeline log:", log_p, flush=True)
print("STAGES ALL DONE", flush=True)
