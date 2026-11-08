#!/usr/bin/env python3
"""Per-video stats + segments skeleton for batch 470-474.
Usage: python3 stats_segments.py NUM
Writes statsNNN.json, maximaNNN_true.json, segments.json (labels placeholder - fill after viewing boundary frames).
Run with plain python3 (no venv needed except overlay step, which is separate).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from batch_common import csv_counts, scene_cuts_true, extract_frames

BASE = "/home/hatch/workspace/video-mocap"

def main():
    num = int(sys.argv[1])
    folder = os.path.join(BASE, f"video{num}")
    src = os.path.join(folder, f"v{num}.mp4")
    stats, maxima, jiggle = csv_counts(folder, num)
    json.dump({"stats": stats, "maxima": maxima, "jiggle": jiggle}, open(os.path.join(folder, f"stats{num}.json"), "w"), indent=2)
    json.dump(maxima, open(os.path.join(folder, f"maxima{num}_true.json"), "w"), indent=2)
    # fps from pose rows count vs duration is unreliable; read via ffprobe
    import subprocess
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=r_frame_rate,nb_frames", "-show_entries", "format=duration",
                        "-of", "json", src], capture_output=True, text=True)
    info = json.loads(p.stdout)
    st = info["streams"][0]
    a, b = st["r_frame_rate"].split("/")
    fps = float(a) / float(b)
    frames = stats["frames"]
    cuts = scene_cuts_true(src, folder, fps)
    segs = []
    starts = [0] + cuts
    for i, s in enumerate(starts):
        e = (starts[i + 1] - 1) if i + 1 < len(starts) else frames - 1
        segs.append({"id": i, "start_frame": s, "end_frame": e,
                     "start_s": round(s / fps, 2), "end_s": round(e / fps, 2),
                     "label": "TODO - view boundary frames"})
    json.dump({"file": f"v{num}.mp4", "fps": fps, "frames": frames, "method": "ffmpeg scene gt(scene,0.35), pts_time x fps",
               "threshold": 0.35, "cuts_frames": cuts, "segments": segs},
              open(os.path.join(folder, "segments.json"), "w"), indent=2)
    extract_frames(src, folder, frames)
    print(f"video{num}: frames={frames} fps={fps} cuts={cuts}")
    print("stats:", stats)
    print("maxima:", json.dumps(maxima))

if __name__ == "__main__":
    main()
