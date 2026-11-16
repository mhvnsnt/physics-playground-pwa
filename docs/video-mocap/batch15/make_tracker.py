#!/usr/bin/env python3
"""Generate trackNNN.py for a video folder from the proven track333.py template."""
import sys, os, re
src = "/home/hatch/workspace/video-mocap/video333/track333.py"
num = sys.argv[1]
dst_dir = f"/home/hatch/workspace/video-mocap/video{num}"
s = open(src).read()
s = s.replace("Video 333 full tracker", f"Video {num} full tracker")
# video file: prefer h264 working copy, else original
s = s.replace('VIDEO = os.path.join(BASE, "v333_h264.mp4")',
    f'VIDEO = os.path.join(BASE, "v{num}_h264.mp4") if os.path.exists(os.path.join(BASE, "v{num}_h264.mp4")) else os.path.join(BASE, "v{num}.mp4")')
for old, new in [("vpose.csv", f"v{num}_pose.csv"), ("vface_mesh.csv", f"v{num}_face_mesh.csv"),
                 ("vface_blendshapes.csv", f"v{num}_face_blendshapes.csv"), ("veyes_lips.csv", f"v{num}_eyes_lips.csv"),
                 ("vhands.csv", f"v{num}_hands.csv"), ("vbody_params.csv", f"v{num}_body_params.csv")]:
    s = s.replace(f'write("{old}"', f'write("{new}"')
s = s.replace('prow2["buttock_lobes_visible"] = "NOT VISIBLE as separation line in side profile"',
              'prow2["buttock_lobes_visible"] = "to be set from frame checks in REPORT.md"')
s = s.replace('prow2["buttock_crack_line_present"] = "NOT VISIBLE as separation line in side profile"',
              'prow2["buttock_crack_line_present"] = "to be set from frame checks in REPORT.md"')
open(os.path.join(dst_dir, f"track{num}.py"), "w").write(s)
print("wrote", os.path.join(dst_dir, f"track{num}.py"))
