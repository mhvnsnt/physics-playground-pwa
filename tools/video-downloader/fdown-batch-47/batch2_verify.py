#!/usr/bin/env python3
"""Verify every batch-2 video: CSV rows vs ffprobe frame count."""
import csv, json, subprocess, sys
VM = "/home/hatch/workspace/video-mocap"
for n in ["030","031","032","033","034","035","040","041","042","045","046","047"]:
    d = f"{VM}/video{n}"
    try:
        probe = subprocess.run(["ffprobe","-v","error","-count_frames","-select_streams","v:0",
            "-show_entries","stream=nb_read_frames","-of","csv=p=0", f"{d}/v{n}.mp4"],
            capture_output=True, text=True, timeout=300).stdout.strip()
    except Exception as e:
        probe = f"ERR {e}"
    try:
        with open(f"{d}/v{n}_pose.csv") as f: rows = sum(1 for _ in f) - 1
    except FileNotFoundError:
        rows = "MISSING"
    print(f"v{n}: ffprobe_frames={probe} pose_csv_rows={rows}")
