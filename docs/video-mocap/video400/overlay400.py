#!/usr/bin/env python3
"""Lane 2 / video400 overlay driver. Uses the library overlay routine
(make_overlays_job1.py): pose skeleton + face-mesh dots + hand dots.
Stills are chosen from measured peaks (see analyze400.py output).
Usage: python3 overlay400.py <still1> <still2> ... (frame numbers in v400.mp4 local frames)
"""
import os, sys
sys.path.insert(0, "/home/hatch/workspace/video-mocap")
from make_overlays_job1 import run

BASE = "/home/hatch/workspace/video-mocap/video400"
stills = [int(a) for a in sys.argv[1:]] or [0]
run(os.path.join(BASE, "v400.mp4"), "video400", "v400",
    0, 2099, "VIDEO 400 - ORAL - FEMALE LEAD",
    stills, "v400_overlay.mp4")
