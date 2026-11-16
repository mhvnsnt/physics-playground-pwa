#!/usr/bin/env python3
"""Assemble rendered PNGs into an mp4, whatever Blender actually named them.

Usage:  python3 assemble_video.py <frames_dir> <output.mp4> [fps]
Plain words: finds every .png in frames_dir, sorts them, copies them to
frame_0001.png, frame_0002.png, ... in a temp folder, then runs ffmpeg.
This sidesteps Blender's #### filename quirk (some builds save the
literal '####' in the name) — the video order is always the sorted order.
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile


def main():
    frames_dir, out_mp4 = sys.argv[1], sys.argv[2]
    fps = sys.argv[3] if len(sys.argv) > 3 else "24"
    pngs = sorted(glob.glob(os.path.join(frames_dir, "*.png")))
    if not pngs:
        print("NO FRAMES FOUND in", frames_dir)
        raise SystemExit(1)
    print(f"Found {len(pngs)} frames, first: {pngs[0]}, last: {pngs[-1]}")
    with tempfile.TemporaryDirectory() as tmp:
        for i, src in enumerate(pngs, 1):
            shutil.copy(src, os.path.join(tmp, f"frame_{i:04d}.png"))
        subprocess.run(
            ["ffmpeg", "-y", "-framerate", fps, "-i", os.path.join(tmp, "frame_%04d.png"),
             "-c:v", "libx264", "-pix_fmt", "yuv420p", out_mp4],
            check=True,
        )
    print("Wrote", out_mp4, os.path.getsize(out_mp4), "bytes")


if __name__ == "__main__":
    main()
