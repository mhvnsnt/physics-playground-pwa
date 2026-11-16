#!/usr/bin/env python3
"""Driver: standard v3 stages for RTMW tracks (clean, recover, regions,
overlay, gate) — pose_recover SKIPPED (it re-runs MediaPipe pose and
would corrupt the RTMW track). Same meters, same bars as v3.

Expects video<vid>/rtmw/ to hold the track_rtmw.py outputs
(v<vid>_pose.csv + face_mesh, face_blendshapes, eyes_lips, hands,
body_params; for 2-person, v<vid>_pose_P1.csv style — renamed here
into the pipeline-standard v<vid>_P1_pose.csv form).

Usage:
  venv/bin/python run_rtmw.py --vid 897
  venv/bin/python run_rtmw.py --vid 898 --persons 2
"""
import argparse, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cv2

from mocap_pipeline import (stage_clean, stage_gate, stage_overlay,
                            stage_recover, stage_regions)

MODELS = ["face_landmarker.task", "hand_landmarker.task", "selfie_segmenter.tflite"]
KINDS = ["pose", "face_mesh", "face_blendshapes", "eyes_lips", "hands", "body_params"]


def link_retry(link, target, attempts=30, delay=15):
    """Symlink with retries: home quota flaps with transient Errno 122
    (2026-11-08, 895 driver run died on the very first symlink)."""
    for attempt in range(attempts):
        try:
            os.symlink(target, link)
            return
        except OSError as e:
            print(f"symlink {link} attempt {attempt+1}/{attempts} failed: {e}; "
                  f"retrying in {delay}s", flush=True)
            time.sleep(delay)
    raise OSError(f"symlink {link} -> {target} failed after {attempts} attempts")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vid", required=True)
    ap.add_argument("--persons", type=int, default=1)
    args = ap.parse_args()

    VID = args.vid
    D = os.path.join(HERE, f"video{VID}")
    OUT = os.path.join(D, "rtmw")

    # video + models into the rtmw dir (stages look in D first)
    # NOTE: symlink target must be the ABSOLUTE path — a bare basename
    # resolves relative to the link's own dir and self-loops (bug found
    # 2026-11-08 on the 897 60-frame driver test: stage_recover crashed
    # FileNotFoundError on face_landmarker.task).
    for suffix in ("", "_h264"):
        link = os.path.join(OUT, f"v{VID}{suffix}.mp4")
        target = os.path.join(D, f"v{VID}{suffix}.mp4")
        if not os.path.exists(link) and os.path.exists(target):
            link_retry(link, target)
    for m in MODELS:
        link = os.path.join(OUT, m)
        target = os.path.join(D, m)
        if not os.path.exists(link) and os.path.exists(target):
            link_retry(link, target)
    if args.persons > 1:
        # BUGFIX 2026-11-08: stage_recover / stage_regions / stage_overlay
        # all read v{vid}_h264.mp4 with vid=898_P1 / 898_P2 — the base
        # v898_h264.mp4 symlink is NOT enough. Without the per-person
        # links, VideoCapture opens nothing (W/H 0), the overlay writer
        # never opens, no mp4 is written and ffprobe fails; regions come
        # back all-zero and recover finds nothing. Same layout the v3
        # two-person driver creates (v898_P1.mp4 / v898_P1_h264.mp4).
        for i in range(args.persons):
            for suffix in ("", "_h264"):
                link = os.path.join(OUT, f"v{VID}_P{i+1}{suffix}.mp4")
                target = os.path.join(D, f"v{VID}{suffix}.mp4")
                if not os.path.exists(link) and os.path.exists(target):
                    link_retry(link, target)

    vids = [VID] if args.persons == 1 else [f"{VID}_P{i+1}" for i in range(args.persons)]
    if args.persons > 1:
        # rename v<vid>_<kind>_P1.csv -> v<vid>_P1_<kind>.csv
        for who in [f"P{i+1}" for i in range(args.persons)]:
            for kind in KINDS:
                src = os.path.join(OUT, f"v{VID}_{kind}_{who}.csv")
                dst = os.path.join(OUT, f"v{VID}_{who}_{kind}.csv")
                if os.path.exists(src) and not os.path.exists(dst):
                    os.rename(src, dst)
                assert os.path.exists(dst), f"missing {dst}"

    video_path = os.path.join(OUT, f"v{VID}_h264.mp4")
    cap = cv2.VideoCapture(video_path)
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()
    print(f"video {W}x{H}")
    # HARD CHECK (bug found 2026-11-08): the first 897 driver run read W/H
    # from a broken self-loop video symlink and got garbage (-1x-1); the
    # clean stage then used jump threshold ~0 and rejected 1414/1980 joints,
    # poisoning the gate (ok-rate 0.0 on a good track). Never run stages on
    # invalid dimensions — fail loudly instead.
    if W <= 0 or H <= 0:
        raise SystemExit(f"cannot read video dimensions from {video_path} "
                         f"(got {W}x{H}) — check the video symlink")

    for vid in vids:
        log_p = os.path.join(OUT, f"v{vid}_pipeline_rtmw.json")
        log = {"video": vid, "pose_source": "RTMW (rtmlib Wholebody)",
               "stages": {},
               "note": "pose_recover SKIPPED (MediaPipe pose would corrupt "
                       "the RTMW track); face-crop recover kept"}
        if not os.path.exists(os.path.join(OUT, f"v{vid}_clean_v2.json")):
            print(f"== {vid} clean ==")
            log["stages"]["clean"] = stage_clean(OUT, vid, W, H)
        if not os.path.exists(os.path.join(OUT, f"v{vid}_face_recovery.json")):
            print(f"== {vid} recover ==")
            log["stages"]["recover"] = stage_recover(OUT, vid, W, H)
        if not os.path.exists(os.path.join(OUT, f"v{vid}_body_regions.csv")):
            print(f"== {vid} regions ==")
            log["stages"]["regions"] = stage_regions(OUT, vid, W, H)
        if not os.path.exists(os.path.join(OUT, f"v{vid}_overlay_v2.mp4")):
            print(f"== {vid} overlay ==")
            log["stages"]["overlay"] = stage_overlay(OUT, vid)
        print(f"== {vid} gate ==")
        g = stage_gate(OUT, vid, W, H)
        log["stages"]["gate"] = g
        print("GATE", vid, ":", g["verdict"], g.get("fail_reasons"))
        with open(log_p, "w") as f:
            json.dump(log, f, indent=1)
        print("pipeline log:", log_p)


if __name__ == "__main__":
    main()
