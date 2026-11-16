#!/usr/bin/env python3
"""Lane 4 (Acts-25 gaping) overlay video + peak stills.
Usage: lane4_overlay.py <num> <start_frame> <end_frame> <comma-separated still frames>
Reuses draw()/load_rows() from make_overlays_job1.py. Reads the lane-4 CSV names
v<num>_pose.csv / v<num>_face_mesh.csv / v<num>_hands.csv.
Draws pose skeleton + face-mesh dots + hand dots over the tracked frame range only
(full video for 428; episode window for 429/431/432).
Output: <folder>/overlays/v<num>_overlay.mp4 and v<num>_overlay_f<frame>.png
No tongue points are ever drawn: no tongue channel exists in these trackers.
"""
import importlib.util, os, sys
import cv2

BASE = "/home/hatch/workspace/video-mocap"
SPEC = importlib.util.spec_from_file_location("ov", os.path.join(BASE, "make_overlays_job1.py"))
OV = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(OV)

def main():
    num = int(sys.argv[1])
    start = int(sys.argv[2]); end = int(sys.argv[3])
    stills = [int(x) for x in sys.argv[4].split(",") if x.strip()] if len(sys.argv) > 4 and sys.argv[4] else []
    folder = os.path.join(BASE, f"video{num}")
    prefix = f"v{num}"
    src = os.path.join(folder, f"{prefix}_h264.mp4") if os.path.exists(os.path.join(folder, f"{prefix}_h264.mp4")) else os.path.join(folder, f"{prefix}.mp4")
    pose = OV.load_rows(os.path.join(folder, f"{prefix}_pose.csv"))
    face = OV.load_rows(os.path.join(folder, f"{prefix}_face_mesh.csv"))
    hands = OV.load_rows(os.path.join(folder, f"{prefix}_hands.csv"))
    print(f"rows pose={len(pose)} face={len(face)} hands={len(hands)}")
    outdir = os.path.join(folder, "overlays")
    os.makedirs(outdir, exist_ok=True)
    label = f"VIDEO {num} - ACTS-25 LANE 4 - GAPING"
    cap = cv2.VideoCapture(src)
    if not cap.isOpened():
        print("FAIL open", src); return
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    out_video = os.path.join(outdir, f"{prefix}_overlay.mp4")
    vw = cv2.VideoWriter(out_video, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    fi = 0; written = 0; saved = []
    still_set = set(stills)
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if start <= fi <= end:
            frame = OV.draw(frame, fi, pose, face, hands, label)
            vw.write(frame); written += 1
            if fi in still_set:
                p = os.path.join(outdir, f"{prefix}_overlay_f{fi:04d}.png")
                cv2.imwrite(p, frame); saved.append(p)
        fi += 1
    cap.release(); vw.release()
    print(f"DONE video{num} video_frames={written} stills={saved} size={w}x{h} range={start}-{end}")

if __name__ == "__main__":
    main()
