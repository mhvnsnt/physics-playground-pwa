#!/usr/bin/env python3
"""Batch 4/4 driver: copy verified FDown files, adapt track142.py, run tracker, extract frame checks.
Does NOT touch MASTER-INDEX, video 148, or video 44. Does NOT re-download."""
import os, shutil, subprocess, hashlib, sys, json

SRC_DIR = "/home/hatch/workspace/browser_downloads/sess-2053880685"
VM = "/home/hatch/workspace/video-mocap"
VIDEOS = [
    (99, "browser-download-20261104T212938.602063017Z-36-FDown.vn_Tai_video_Facebook_720p__HD__f093.mp4", 11136405),
    (111, "browser-download-20261104T213031.014299505Z-37-FDown.vn_Tai_video_Facebook_720p__HD__4643.mp4", 3748474),
    (112, "browser-download-20261104T213120.486277732Z-38-FDown.vn_Tai_video_Facebook_720p__HD__f35d.mp4", 3883330),
    (113, "browser-download-20261104T213210.980080341Z-39-FDown.vn_Tai_video_Facebook_720p__HD__5394.mp4", 1156107),
    (119, "browser-download-20261104T213247.349457403Z-40-FDown.vn_Tai_video_Facebook_720p__HD__a76d.mp4", 746013),
    (120, "browser-download-20261104T213330.274539252Z-42-FDown.vn_Tai_video_Facebook_720p__HD__0d95.mp4", 593479),
    (121, "browser-download-20261104T213421.074401296Z-43-FDown.vn_Tai_video_Facebook_720p__HD__edc6.mp4", 2259938),
    (124, "browser-download-20261104T213510.796095300Z-44-FDown.vn_Tai_video_Facebook_720p__HD__7418.mp4", 4341641),
    (126, "browser-download-20261104T213619.709021900Z-45-FDown.vn_Tai_video_Facebook_720p__HD__ef9a.mp4", 735298),
    (128, "browser-download-20261104T213710.383138255Z-46-FDown.vn_Tai_video_Facebook_720p__HD__9168.mp4", 2275974),
    (130, "browser-download-20261104T213811.499826012Z-47-FDown.vn_Tai_video_Facebook_720p__HD__d6a9.mp4", 1847681),
]

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def main():
    only = [int(x) for x in sys.argv[1:]] or None
    with open(os.path.join(VM, "video142", "track142.py")) as f:
        tpl = f.read()
    # generic buttock wording (per-video truth goes in REPORT.md, not hardcoded in CSV)
    tpl = tpl.replace(
        '"buttock_lobes_visible"] = "NOT VISIBLE as separation line in side profile"',
        '"buttock_lobes_visible"] = "see REPORT.md (2D video only; no 3D depth claimed)"')
    tpl = tpl.replace(
        '"buttock_crack_line_present"] = "NOT VISIBLE as separation line in side profile"',
        '"buttock_crack_line_present"] = "see REPORT.md (2D video only; no 3D depth claimed)"')
    tpl = tpl.replace(
        '"buttock_view"] = "side profile (group, two subjects facing each other); single-pose tracker = lead subject only"',
        '"buttock_view"] = "see REPORT.md; single-pose tracker = lead subject only"')
    # remove the stale group comment lines about buttocks
    tpl = tpl.replace(
        "            # buttocks: side-profile group video (two subjects facing each other).\n"
        "            # Buttock profile is visible in side view, but no lobe separation /\n"
        "            # crack line is discernible in side profile — never inferred as 3D depth.\n", "")
    results = {}
    for num, fname, expected in VIDEOS:
        if only and num not in only:
            continue
        src = os.path.join(SRC_DIR, fname)
        assert os.path.getsize(src) == expected, f"v{num} size mismatch {os.path.getsize(src)} != {expected}"
        folder = os.path.join(VM, f"video{num:03d}")
        dst = os.path.join(folder, f"v{num}.mp4")
        if os.path.exists(dst):
            print(f"v{num}: CONFLICT existing {dst} — SKIPPED, not overwritten")
            results[num] = {"conflict": True}
            continue
        os.makedirs(os.path.join(folder, "frames"), exist_ok=True)
        shutil.copyfile(src, dst)
        h = sha256(dst)
        print(f"v{num}: copied {expected} B sha256={h}")
        for mf in ["face_landmarker.task", "hand_landmarker.task", "selfie_segmenter.tflite"]:
            shutil.copyfile(os.path.join(VM, "video142", mf), os.path.join(folder, mf))
        script = tpl.replace("v142", f"v{num}").replace("Video 142", f"Video {num}")
        sp = os.path.join(folder, f"track{num}.py")
        with open(sp, "w") as f:
            f.write(script)
        env = dict(os.environ)
        env["LD_LIBRARY_PATH"] = os.path.join(VM, "lib")
        print(f"v{num}: tracking…", flush=True)
        r = subprocess.run([os.path.join(VM, "venv", "bin", "python"), sp],
                           cwd=folder, env=env, capture_output=True, text=True)
        print(r.stdout[-2000:])
        if r.returncode != 0:
            print(f"v{num}: TRACKER FAILED\n", r.stderr[-3000:])
            results[num] = {"tracker_failed": True, "sha256": h}
            continue
        # frame checks: 5 evenly spaced frames, scaled to 480 wide
        import cv2
        cap = cv2.VideoCapture(dst)
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        for k, frac in enumerate([0.1, 0.3, 0.5, 0.7, 0.9], 1):
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(total * frac))
            ok, fr = cap.read()
            if ok:
                sc = 480 / fr.shape[1]
                fr2 = cv2.resize(fr, (480, int(fr.shape[0] * sc)))
                cv2.imwrite(os.path.join(folder, "frames", f"check_{k}.jpg"), fr2, [cv2.IMWRITE_JPEG_QUALITY, 85])
        cap.release()
        print(f"v{num}: frames={total} checks written")
        results[num] = {"sha256": h, "frames_probe": total}
    with open("/home/hatch/workspace/fdown-batch-47/batch4_track_results.json", "w") as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    main()
