#!/usr/bin/env python3
"""Lane 4 prep: copy task files + tracker into video392-396, adapted from track380.py."""
import os, shutil, re
BASE = os.path.expanduser("~/workspace/video-mocap")
SRC = open(os.path.join(BASE, "video380", "track380.py")).read()
for n in (392, 393, 394, 395, 396):
    d = os.path.join(BASE, f"video{n}")
    for fn in ("face_landmarker.task", "hand_landmarker.task", "selfie_segmenter.tflite"):
        shutil.copy(os.path.join(BASE, "video380", fn), os.path.join(d, fn))
    s = SRC.replace("v380", f"v{n}").replace("380", str(n))
    # track380.py VIDEO line uses v380_h264.mp4 / v380.mp4 pattern; after replace it uses vNNN_h264.mp4
    s = s.replace(f'"""Video {n} full tracker', f'"""Video {n} full tracker (Acts-25 lane 4 gaping)')
    open(os.path.join(d, f"track{n}.py"), "w").write(s)
    print(n, "written", os.path.getsize(os.path.join(d, f"track{n}.py")))
