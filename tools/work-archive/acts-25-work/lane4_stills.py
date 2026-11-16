#!/usr/bin/env python3
"""Lane 4 peak stills only (no video re-encode).
Usage: lane4_stills.py <num> <comma-separated frames>
Seeks to each frame in the source video, draws pose/face/hands with the same
draw() as lane4_overlay.py, saves overlays/v<num>_overlay_f<frame>.png.
"""
import importlib.util, os, sys
import cv2

BASE = "/home/hatch/workspace/video-mocap"
SPEC = importlib.util.spec_from_file_location("ov", os.path.join(BASE, "make_overlays_job1.py"))
OV = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(OV)

def main():
    num = int(sys.argv[1])
    frames = [int(x) for x in sys.argv[2].split(",") if x.strip()]
    folder = os.path.join(BASE, f"video{num}")
    prefix = f"v{num}"
    src = os.path.join(folder, f"{prefix}_h264.mp4") if os.path.exists(os.path.join(folder, f"{prefix}_h264.mp4")) else os.path.join(folder, f"{prefix}.mp4")
    pose = OV.load_rows(os.path.join(folder, f"{prefix}_pose.csv"))
    face = OV.load_rows(os.path.join(folder, f"{prefix}_face_mesh.csv"))
    hands = OV.load_rows(os.path.join(folder, f"{prefix}_hands.csv"))
    outdir = os.path.join(folder, "overlays")
    os.makedirs(outdir, exist_ok=True)
    label = f"VIDEO {num} - ACTS-25 LANE 4 - GAPING"
    cap = cv2.VideoCapture(src)
    if not cap.isOpened():
        print("FAIL open", src); return
    for fi in frames:
        cap.set(cv2.CAP_PROP_POS_FRAMES, fi)
        ok, frame = cap.read()
        if not ok:
            print(f"FAIL read frame {fi}"); continue
        frame = OV.draw(frame, fi, pose, face, hands, label)
        p = os.path.join(outdir, f"{prefix}_overlay_f{fi:04d}.png")
        cv2.imwrite(p, frame)
        print("saved", p)
    cap.release()

if __name__ == "__main__":
    main()
