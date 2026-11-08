#!/usr/bin/env python3
"""Batch 3 resume driver (post-reboot rebuild). Runs v51..v98 in order, one at a time.
Resume-safe: if vNNN.mp4 already exists in its folder, it is REUSED only if its size
and SHA-256 match the verified source exactly; otherwise that video is SKIPPED as a
conflict and reported (never overwritten). v51's copy is this job's own pre-reboot
copy, verified post-reboot by size+SHA. Log lives in batch3-work/batch3.log (workspace,
survives reboots). Never touches MASTER-INDEX, video 148, or video 44. Never re-downloads."""
import os, shutil, subprocess, hashlib, json, sys

SRC_DIR = "/home/hatch/workspace/browser_downloads/sess-2053880685"
BASE = "/home/hatch/workspace/video-mocap"
WORK = "/home/hatch/workspace/batch3-work"
LOG = os.path.join(WORK, "batch3.log")
TEMPLATE = open(os.path.join(BASE, "video135", "track135.py")).read()

VIDEOS = [
    (51, "browser-download-20261104T212123.308422777Z-26-FDown.vn_Tai_video_Facebook_720p__HD__2794.mp4", 9568406),
    (52, "browser-download-20261104T212241.780080646Z-27-FDown.vn_Tai_video_Facebook_720p__HD__e783.mp4", 16323554),
    (54, "browser-download-20261104T212330.083260794Z-28-FDown.vn_Tai_video_Facebook_720p__HD__bc85.mp4", 2015851),
    (57, "browser-download-20261104T212410.277000124Z-29-FDown.vn_Tai_video_Facebook_720p__HD__ae1a.mp4", 1415773),
    (59, "browser-download-20261104T212451.501960895Z-30-FDown.vn_Tai_video_Facebook_720p__HD__5c33.mp4", 2377822),
    (70, "browser-download-20261104T212533.386764974Z-31-FDown.vn_Tai_video_Facebook_720p__HD__b92b.mp4", 654067),
    (85, "browser-download-20261104T212622.091879711Z-32-FDown.vn_Tai_video_Facebook_720p__HD__7ad3.mp4", 2437941),
    (89, "browser-download-20261104T212711.793551714Z-33-FDown.vn_Tai_video_Facebook_720p__HD__26e9.mp4", 1502652),
    (94, "browser-download-20261104T212808.327410361Z-34-FDown.vn_Tai_video_Facebook_720p__HD__285f.mp4", 1113814),
    (98, "browser-download-20261104T212856.006574070Z-35-FDown.vn_Tai_video_Facebook_720p__HD__7c0a.mp4", 1298635),
]

def log(msg):
    print(msg, flush=True)
    with open(LOG, "a") as f:
        f.write(msg + "\n")

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def ffprobe(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=codec_name,width,height,avg_frame_rate,r_frame_rate",
        "-show_entries", "format=duration", "-of", "json", path], text=True)
    return json.loads(out)

def make_tracker(num):
    n = f"{num:03d}"
    s = TEMPLATE.replace("Video 135", f"Video {num}").replace("v135", f"v{n}")
    old_block = '''            # buttocks: side-profile group video (two subjects facing each other).
            # Buttock profile is visible in side view, but no lobe separation /
            # crack line is discernible in side profile — never inferred as 3D depth.
            prow2["buttock_lobes_visible"] = "NOT VISIBLE as separation line in side profile"
            prow2["buttock_crack_line_present"] = "NOT VISIBLE as separation line in side profile"
            prow2["buttock_view"] = "side profile (group, two subjects facing each other); single-pose tracker = lead subject only"'''
    new_block = '''            # Buttock annotation is view-specific and is finalised in REPORT.md
            # from the frame checks; the CSV carries the neutral annotation
            # below and must not be read as a 3D measurement.
            prow2["buttock_lobes_visible"] = "NOT MEASURED in 2D tracking; see REPORT.md for view-specific note"
            prow2["buttock_crack_line_present"] = "NOT MEASURED in 2D tracking; see REPORT.md for view-specific note"
            prow2["buttock_view"] = "lead subject only (single-pose tracker); see REPORT.md"'''
    assert old_block in s, "buttock block not found in template"
    return s.replace(old_block, new_block)

def main():
    only = [int(x) for x in sys.argv[1:]] or None
    for num, srcfile, exp_bytes in VIDEOS:
        if only and num not in only:
            continue
        n = f"{num:03d}"
        folder = os.path.join(BASE, f"video{n}")
        src = os.path.join(SRC_DIR, srcfile)
        actual = os.path.getsize(src)
        assert actual == exp_bytes, f"v{num} source size mismatch {actual} != {exp_bytes}"
        src_sha = sha256(src)
        os.makedirs(folder, exist_ok=True)
        dest = os.path.join(folder, f"v{n}.mp4")
        if os.path.exists(dest):
            dsize, dsha = os.path.getsize(dest), sha256(dest)
            if dsize == exp_bytes and dsha == src_sha:
                log(f"v{num}: REUSE existing {dest} (size+SHA verified identical to source, not overwritten)")
            else:
                log(f"v{num}: CONFLICT — existing {dest} size={dsize} sha={dsha} != source; SKIPPED, not overwritten")
                continue
        else:
            shutil.copyfile(src, dest)
        probe = ffprobe(dest)
        st = probe["streams"][0]
        log(f"v{num}: bytes={actual} sha256={src_sha} codec={st['codec_name']} "
            f"{st['width']}x{st['height']} fps={st['avg_frame_rate']} dur={probe['format']['duration']}")
        for asset in ["face_landmarker.task", "hand_landmarker.task", "selfie_segmenter.tflite"]:
            shutil.copyfile(os.path.join(BASE, "video135", asset), os.path.join(folder, asset))
        trackpath = os.path.join(folder, f"track{num}.py")
        if not os.path.exists(trackpath):
            with open(trackpath, "w") as f:
                f.write(make_tracker(num))
        else:
            log(f"v{num}: REUSE existing tracker {trackpath}")
        # skip tracking if all CSVs already complete? Only if pose csv exists with rows;
        # otherwise (re)run tracker. Never partially trust: if any CSV missing, rerun fully.
        csvs = [os.path.join(folder, f"v{n}_{k}.csv") for k in
                ["pose", "face_mesh", "face_blendshapes", "eyes_lips", "hands", "body_params"]]
        if all(os.path.exists(c) and os.path.getsize(c) > 0 for c in csvs):
            log(f"v{num}: CSVs already present — skipping tracker rerun")
        else:
            env = dict(os.environ)
            env["LD_LIBRARY_PATH"] = os.path.join(BASE, "lib")
            logpath = os.path.join(folder, f"track{num}.log")
            if os.path.exists(logpath):
                shutil.move(logpath, logpath + ".prev")
            with open(logpath, "w") as lf:
                r = subprocess.run([os.path.join(BASE, "venv", "bin", "python"), trackpath],
                                   cwd=folder, env=env, stdout=lf, stderr=subprocess.STDOUT)
            log(f"v{num}: tracker exit={r.returncode} (log {logpath})")
            if r.returncode != 0:
                log(f"v{num}: TRACKER FAILED — see log; stopping this video, continuing to next")
                continue
        for script in ["batch3_stats.py", "batch3_write.py"]:
            r = subprocess.run([sys.executable, os.path.join(WORK, script), str(num)],
                               cwd=WORK, capture_output=True, text=True)
            log(f"v{num}: {script} exit={r.returncode} :: {(r.stdout or '').strip().splitlines()[-1] if r.stdout.strip() else ''} {(r.stderr or '').strip()[-300:] if r.returncode else ''}")
            if r.returncode != 0:
                log(f"v{num}: {script} FAILED — output:\n{r.stdout}\n{r.stderr}")
                break

if __name__ == "__main__":
    main()
