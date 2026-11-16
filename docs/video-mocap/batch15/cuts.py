#!/usr/bin/env python3
"""Scene cuts by pts_time (correct method): ffmpeg select gt(scene,0.35) + showinfo,
cut frame = round(pts_time * fps). Usage: cuts.py <num> [threshold]"""
import sys, subprocess, re
num = sys.argv[1]; thr = sys.argv[2] if len(sys.argv) > 2 else "0.35"
import os
base = f"/home/hatch/workspace/video-mocap/video{num}"
src = f"{base}/v{num}_h264.mp4" if os.path.exists(f"{base}/v{num}_h264.mp4") else f"{base}/v{num}.mp4"
r = subprocess.run(["ffmpeg", "-v", "info", "-i", src, "-filter:v", f"select='gt(scene,{thr})',showinfo", "-f", "null", "-"],
                   capture_output=True, text=True, timeout=300)
cuts = []
for line in (r.stderr or "").splitlines():
    if "Parsed_showinfo" in line and "pts_time:" in line:
        m = re.search(r"pts_time:\s*([0-9.]+)", line)
        if m: cuts.append(round(float(m.group(1)) * 30))
print(f"video {num} cuts@>{thr}: {cuts}")
