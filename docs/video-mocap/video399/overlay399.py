#!/usr/bin/env python3
"""Lane 2 / video399 overlay driver. Uses the library overlay routine
(make_overlays_job1.py): pose skeleton + face-mesh dots + hand dots.
Stills are chosen from measured peaks (see analyze399.py output).
Usage: python3 overlay399.py <still1> <still2> ... (frame numbers in v399.mp4 local frames)
"""
import os, sys
sys.path.insert(0, "/home/hatch/workspace/video-mocap")
from make_overlays_job1 import run

BASE = "/home/hatch/workspace/video-mocap/video399"
stills = [int(a) for a in sys.argv[1:]] or [0]
run(os.path.join(BASE, "v399.mp4"), "video399", "v399",
    0, 2099, "VIDEO 399 - ORAL - FEMALE LEAD",
    stills, "v399_overlay.mp4")
