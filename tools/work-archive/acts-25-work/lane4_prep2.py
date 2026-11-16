import os, shutil
BASE = os.path.expanduser("~/workspace/video-mocap")
SRC = open(os.path.join(BASE, "video380", "track380.py")).read()
for n in (428, 429, 430, 431, 432):
    d = os.path.join(BASE, f"video{n}")
    os.makedirs(d, exist_ok=True)
    for fn in ("face_landmarker.task", "hand_landmarker.task", "selfie_segmenter.tflite"):
        shutil.copy(os.path.join(BASE, "video380", fn), os.path.join(d, fn))
    s = SRC.replace("v380", f"v{n}").replace("380", str(n))
    open(os.path.join(d, f"track{n}.py"), "w").write(s)
    print(n, "ok")
