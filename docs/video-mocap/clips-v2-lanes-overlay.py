#!/usr/bin/env python3
"""Stars v2 lanes — overlay video + peak stills for one video.
Usage: python3 clips-v2-lanes-overlay.py <num> <comma-separated still frames>
Reuses draw()/load_rows() from make_overlays_job1.py, but reads the track211
CSV names (vpose.csv / vface_mesh.csv / vhands.csv). Output:
  <folder>/overlays/v<num>_overlay.mp4 and v<num>_overlay_f<frame>.png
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
    stills = [int(x) for x in sys.argv[2].split(",") if x.strip() != ""] if len(sys.argv) > 2 else []
    folder = os.path.join(BASE, f"video{num}")
    import json
    summary = json.load(open(os.path.join(BASE, "clips-v2-lanes-summary.json")))
    entry = next(r for r in summary if r["video"] == num)
    src = os.path.join(folder, entry.get("tracking_source") or entry["mp4"])
    pose = OV.load_rows(os.path.join(folder, "vpose.csv"))
    face = OV.load_rows(os.path.join(folder, "vface_mesh.csv"))
    hands = OV.load_rows(os.path.join(folder, "vhands.csv"))
    outdir = os.path.join(folder, "overlays")
    os.makedirs(outdir, exist_ok=True)
    label = f"VIDEO {num} - {str(entry.get('lane', '')).upper()}"
    cap = cv2.VideoCapture(src)
    if not cap.isOpened():
        print("FAIL open", src)
        return
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    out_video = os.path.join(outdir, f"v{num}_overlay.mp4")
    vw = cv2.VideoWriter(out_video, cv2.VideoWriter_fourcc(*"mp4v"), 30.0, (w, h))
    fi = 0; written = 0; saved = []
    still_set = set(stills)
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame = OV.draw(frame, fi, pose, face, hands, label)
        vw.write(frame); written += 1
        if fi in still_set:
            p = os.path.join(outdir, f"v{num}_overlay_f{fi:04d}.png")
            cv2.imwrite(p, frame); saved.append(p)
        fi += 1
    cap.release(); vw.release()
    print(f"DONE video{num} video_frames={written} stills={saved} size={w}x{h}")

if __name__ == "__main__":
    main()
