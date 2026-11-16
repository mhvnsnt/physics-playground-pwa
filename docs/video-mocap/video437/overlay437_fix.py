#!/usr/bin/env python3
"""Video 437 CORRECTED overlay from the fix CSVs.

The original overlay (clips-v2-lanes-overlay.py + make_overlays_job1.draw)
looked rows up by the read-frame counter, but the CSV rows are keyed by
SEGMENT frame (0,2,4,...498). Result: the old overlay covered only the first
10 s of the 20 s segment and drew landmarks on only every other frame.
This builder reads every 2nd segment frame and draws row 2*i onto overlay
frame i, so all 250 sampled rows appear, time-aligned, over the full 20 s.
Output: overlays/v437_overlay_fix.mp4 (250 frames @ 12.5 fps = real-time)
plus peak stills at segment frames 42, 94, 100, 125, 166 and check stills
at 172, 200, 216, 220.
"""
import importlib.util, os
import cv2

BASE = "/home/hatch/workspace/video-mocap"
FOLDER = os.path.join(BASE, "video437")
SPEC = importlib.util.spec_from_file_location("ov", os.path.join(BASE, "make_overlays_job1.py"))
OV = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(OV)

def main():
    pose = OV.load_rows(os.path.join(FOLDER, "v437_pose_fix.csv"))
    face = OV.load_rows(os.path.join(FOLDER, "v437_face_mesh_fix.csv"))
    hands = OV.load_rows(os.path.join(FOLDER, "v437_hands_fix.csv"))
    cap = cv2.VideoCapture(os.path.join(FOLDER, "v437_seg.mp4"))
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    outdir = os.path.join(FOLDER, "overlays")
    out = os.path.join(outdir, "v437_overlay_fix.mp4")
    vw = cv2.VideoWriter(out, cv2.VideoWriter_fourcc(*"mp4v"), 12.5, (w, h))
    stills = {42, 94, 100, 125, 166, 172, 200, 216, 220}
    label = "VIDEO 437 - RIMMING-ANILINGUS - MOCAP OVERLAY"
    i = 0; written = 0; saved = []
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if i % 2 == 1:
            i += 1
            continue
        frame = OV.draw(frame, i, pose, face, hands, label)
        vw.write(frame); written += 1
        if i in stills:
            p = os.path.join(outdir, f"v437_overlay_fix_f{i:04d}.png")
            cv2.imwrite(p, frame); saved.append(p)
        i += 1
    cap.release(); vw.release()
    print(f"DONE frames={written} stills={saved}")

if __name__ == "__main__":
    main()
