#!/usr/bin/env python3
"""Lane 2 / video401 overlay driver. Uses the library overlay routine
(make_overlays_job1.py): pose skeleton + face-mesh dots + hand dots.
Stills are chosen from measured peaks (see analyze401.py output).
Usage: python3 overlay401.py <still1> <still2> ... (frame numbers in v401.mp4 local frames)
"""
import os, sys
sys.path.insert(0, "/home/hatch/workspace/video-mocap")
from make_overlays_job1 import run

BASE = "/home/hatch/workspace/video-mocap/video401"
stills = [int(a) for a in sys.argv[1:]] or [0]
run(os.path.join(BASE, "v401.mp4"), "video401", "v401",
    0, 1349, "VIDEO 401 - ORAL - FEMALE LEAD",
    stills, "v401_overlay.mp4")
