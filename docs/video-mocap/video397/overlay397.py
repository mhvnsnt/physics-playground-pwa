#!/usr/bin/env python3
"""Lane 2 / video397 overlay driver. Uses the library overlay routine
(make_overlays_job1.py): pose skeleton + face-mesh dots + hand dots.
Stills are chosen from measured peaks (see analyze397.py output).
Usage: python3 overlay397.py <still1> <still2> ... (frame numbers in v397.mp4 local frames)
"""
import os, sys
sys.path.insert(0, "/home/hatch/workspace/video-mocap")
from make_overlays_job1 import run

BASE = "/home/hatch/workspace/video-mocap/video397"
stills = [int(a) for a in sys.argv[1:]] or [0]
run(os.path.join(BASE, "v397.mp4"), "video397", "v397",
    0, 2251, "VIDEO 397 - ORAL - FEMALE LEAD",
    stills, "v397_overlay.mp4")
