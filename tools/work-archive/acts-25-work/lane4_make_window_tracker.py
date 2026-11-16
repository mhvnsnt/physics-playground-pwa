#!/usr/bin/env python3
"""Make a windowed tracker from a full tracker: track only source frames [START, END).
Usage: lane4_make_window_tracker.py <video> <start_frame> <end_frame>
Reads ~/workspace/video-mocap/video<N>/track<N>.py, writes track<N>_win.py in same folder.
Frame numbers in CSVs stay SOURCE frame numbers; header docstring notes the window."""
import re, sys, os
BASE = os.path.expanduser("~/workspace/video-mocap")
n, start, end = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
folder = os.path.join(BASE, f"video{n}")
src = open(os.path.join(folder, f"track{n}.py")).read()
src = src.replace(f"Video {n} full tracker", f"Video {n} WINDOW tracker (frames {start}-{end})")
# seek before loop
src = src.replace("        i = 0\n        while True:",
 f"        i = {start}\n        cap.set(cv2.CAP_PROP_POS_FRAMES, {start})\n        while True:\n            if i >= {end}: break")
open(os.path.join(folder, f"track{n}_win.py"), "w").write(src)
print(f"wrote track{n}_win.py frames {start}-{end}")
