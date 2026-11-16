#!/usr/bin/env python3
"""Driver: standard v3 stages for the 903 batting segments (RTMW pose source).

Pose source is RTMW (see track903_rtmw.py). pose_recover is SKIPPED: it
re-runs MediaPipe pose, which is the thin tracker this re-track replaces
and would corrupt RTMW's gaps. Stages run: clean, recover (face-crop),
regions, overlay, gate. Follows the run898_two.py pattern.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, PARENT)

import cv2

from mocap_pipeline import (stage_clean, stage_gate, stage_overlay,
                            stage_recover, stage_regions)

S = HERE
SEGS = ["B1", "B2", "B3", "B4", "B5"]

for seg in SEGS:
    vid = f"903_{seg}"
    for kind in ("pose", "face_mesh", "face_blendshapes", "eyes_lips", "hands", "body_params"):
        p = os.path.join(S, f"v{vid}_{kind}.csv")
        assert os.path.exists(p), f"missing {p}"
    video_path = os.path.join(S, f"v903_{seg}_h264.mp4")
    cap = cv2.VideoCapture(video_path)
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()
    log_p = os.path.join(S, f"v{vid}_pipeline_v2.json")
    log = {"video": vid, "stages": {},
           "note": "pose source RTMW (rtmlib Wholebody balanced); "
                   "pose_recover SKIPPED (MediaPipe pose is the thin tracker "
                   "being replaced); face/hands/body_params sliced from the "
                   "whole-file v3 run, re-indexed to segment-local frames"}
    if not os.path.exists(os.path.join(S, f"v{vid}_clean_v2.json")):
        print(f"== {vid} clean ==", flush=True)
        log["stages"]["clean"] = stage_clean(S, vid, W, H)
    if not os.path.exists(os.path.join(S, f"v{vid}_face_recovery.json")):
        print(f"== {vid} recover ==", flush=True)
        log["stages"]["recover"] = stage_recover(S, vid, W, H)
    if not os.path.exists(os.path.join(S, f"v{vid}_body_regions.csv")):
        print(f"== {vid} regions ==", flush=True)
        log["stages"]["regions"] = stage_regions(S, vid, W, H)
    if not os.path.exists(os.path.join(S, f"v{vid}_overlay_v2.mp4")):
        print(f"== {vid} overlay ==", flush=True)
        # The mp4v VideoWriter open/finalise is flaky under VM load
        # (02:31-02:36: writer failed to open / file left with no moov).
        # Retry up to 3x, deleting any corrupt partial file first.
        import time as _time
        last_exc = None
        for _attempt in range(1, 4):
            _op = os.path.join(S, f"v{vid}_overlay_v2.mp4")
            if os.path.exists(_op):
                os.remove(_op)
            try:
                log["stages"]["overlay"] = stage_overlay(S, vid)
                last_exc = None
                break
            except Exception as _e:
                last_exc = _e
                print(f"{vid} overlay attempt {_attempt}/3 FAILED: {type(_e).__name__}: {_e}", flush=True)
                if _attempt < 3:
                    _time.sleep(10)
        if last_exc is not None:
            raise last_exc
    print(f"== {vid} gate ==", flush=True)
    g = stage_gate(S, vid, W, H)
    log["stages"]["gate"] = g
    print("GATE", vid, ":", g["verdict"], g.get("fail_reasons"), flush=True)
    with open(log_p, "w") as f:
        json.dump(log, f, indent=1)
    print("pipeline log:", log_p, flush=True)
print("STAGES ALL DONE", flush=True)
