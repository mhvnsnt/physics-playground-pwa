#!/usr/bin/env python3
"""Overlay for video 483: original footage + pose skeleton + face dots + hand dots.
Uses the shared draw routine from make_overlays_job1.py (same style as 473)."""
import sys
sys.path.insert(0, "/home/hatch/workspace/video-mocap")
from make_overlays_job1 import run

run("/home/hatch/workspace/video-mocap/video483/v483_h264.mp4",
    "video483", "v483", 0, 944,
    "VIDEO 483 - WWE GROUP - DEVIL'S KISS SPOT (LEAD SUBJECT ONLY)",
    [0, 210, 450, 690, 900], "v483_overlay.mp4")
