#!/usr/bin/env python3
"""Set up one batch-4 video folder: verify source size, copy, sha, models, adapted tracker, frames dir.
Refuses to overwrite an existing vNNN.mp4. Usage: setup_video.py N SRCFILE EXPECTED_BYTES"""
import os, shutil, sys, hashlib

SRC_DIR = "/home/hatch/workspace/browser_downloads/sess-2053880685"
VM = "/home/hatch/workspace/video-mocap"

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def main():
    num, fname, expected = int(sys.argv[1]), sys.argv[2], int(sys.argv[3])
    src = os.path.join(SRC_DIR, fname)
    assert os.path.getsize(src) == expected, f"v{num} size mismatch"
    folder = os.path.join(VM, f"video{num:03d}")
    dst = os.path.join(folder, f"v{num}.mp4")
    assert not os.path.exists(dst), f"CONFLICT: {dst} already exists — refusing to overwrite"
    os.makedirs(os.path.join(folder, "frames"), exist_ok=True)
    shutil.copyfile(src, dst)
    print(f"v{num}: copied {expected} B sha256={sha256(dst)}")
    for mf in ["face_landmarker.task", "hand_landmarker.task", "selfie_segmenter.tflite"]:
        shutil.copyfile(os.path.join(VM, "video142", mf), os.path.join(folder, mf))
    with open(os.path.join(VM, "video142", "track142.py")) as f:
        tpl = f.read()
    tpl = tpl.replace('"buttock_lobes_visible"] = "NOT VISIBLE as separation line in side profile"',
                      '"buttock_lobes_visible"] = "see REPORT.md (2D video only; no 3D depth claimed)"')
    tpl = tpl.replace('"buttock_crack_line_present"] = "NOT VISIBLE as separation line in side profile"',
                      '"buttock_crack_line_present"] = "see REPORT.md (2D video only; no 3D depth claimed)"')
    tpl = tpl.replace('"buttock_view"] = "side profile (group, two subjects facing each other); single-pose tracker = lead subject only"',
                      '"buttock_view"] = "see REPORT.md; single-pose tracker = lead subject only"')
    tpl = tpl.replace("            # buttocks: side-profile group video (two subjects facing each other).\n"
                      "            # Buttock profile is visible in side view, but no lobe separation /\n"
                      "            # crack line is discernible in side profile — never inferred as 3D depth.\n", "")
    tpl = tpl.replace("v142", f"v{num}").replace("Video 142", f"Video {num}")
    with open(os.path.join(folder, f"track{num}.py"), "w") as f:
        f.write(tpl)
    print(f"v{num}: setup done")

if __name__ == "__main__":
    main()
