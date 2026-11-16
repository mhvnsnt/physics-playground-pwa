#!/usr/bin/env python3
"""mdown watch — the EYES + 60 Hz viewing chain, wired to the download.

Chain (one command, honest at every step):
  mdown download  ->  probe source fps  ->  extract frames at
  min(source fps, 60)  ->  MediaPipe track (pose 33, face 478 + 52
  blendshapes, eyes/lips, hands 2x21, silhouette/body params)
  ->  motion-notes JSON + CSVs in the output folder.

Honesty rules, enforced in code and in the notes:
- If source fps < 60, extraction at 60 fps only DUPLICATES frames: the
  notes record source_fps and extracted_fps separately and flag
  `fps60_claim: false` unless source fps >= 60. Never claim 60 fps
  viewing where the source is 30 fps.
- Gaps are marked, never filled: a frame with no detection is a
  detected=0 row, not an interpolated value.
- Units are normalised/pixel only, never cm; no 3D depth; no ARKit /
  Rokoko claims; group videos are lead-subject-only for pose.
- AV1 originals need an H.264 working copy for OpenCV (OpenCV reads 0
  frames from AV1 here); watch.py makes that copy automatically and
  records it.

Usage:
  python3 watch.py <file.mp4> --out DIR [--stem STEM] [--skip-track]
  python3 watch.py --reuse <file.mp4> --csvs DIR --out DIR
      # reuse: build motion-notes from already-tracked CSVs without
      # re-running MediaPipe (used for testing on tracked videos).

Working combination on this VM: LD_LIBRARY_PATH=~/workspace/video-mocap/lib
with the venv python that carries mediapipe (see README). watch.py sets
LD_LIBRARY_PATH itself when re-executing the tracker.
"""
import csv
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIBDIR = "/home/hatch/workspace/video-mocap"
VENV_PY = os.path.join(LIBDIR, "venv/bin/python")


def run(cmd, env=None):
    e = dict(os.environ)
    if env:
        e.update(env)
    return subprocess.run(cmd, capture_output=True, text=True, env=e)


def probe(path):
    r = run(["ffprobe", "-v", "error",
             "-show_entries", "format=duration,size",
             "-show_entries", "stream=codec_name,width,height,r_frame_rate,avg_frame_rate",
             "-of", "json", path])
    if r.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {r.stderr.strip()[-400:]}")
    return json.loads(r.stdout)


def fps_of(probe_data):
    video = next((s for s in probe_data.get("streams", []) if s.get("width")), {})
    for key in ("avg_frame_rate", "r_frame_rate"):
        v = video.get(key)
        if v and "/" in v:
            num, den = v.split("/")
            if int(den):
                return round(int(num) / int(den), 3)
    return None


def count_detected(csv_path, col="detected"):
    if not os.path.exists(csv_path):
        return 0, 0
    with open(csv_path) as fh:
        rows = list(csv.DictReader(fh))
    total = len(rows)
    det = sum(1 for r in rows if r.get(col) == "1")
    return det, total


def summarize(outdir, stem, source_fps, extracted_fps):
    files = {
        "pose": f"{stem}_pose.csv", "face": f"{stem}_face_mesh.csv",
        "blendshapes": f"{stem}_face_blendshapes.csv",
        "eyes_lips": f"{stem}_eyes_lips.csv", "hands": f"{stem}_hands.csv",
        "body_params": f"{stem}_body_params.csv",
    }
    counts = {}
    for key, fn in files.items():
        col = "pose_detected" if key == "body_params" else "detected"
        det, total = count_detected(os.path.join(outdir, fn), col)
        counts[key + "_detected"] = det
        counts[key + "_frames"] = total
    notes = {
        "tool": "mdown watch", "stem": stem,
        "source_fps": source_fps, "extracted_fps": extracted_fps,
        "fps60_claim": bool(source_fps and source_fps >= 60),
        "fps_note": ("true 60 fps source" if source_fps and source_fps >= 60
                     else "source fps below 60: extraction at 60 would only duplicate frames; extracted at source fps"),
        "counts": counts,
        "units": "normalised / pixel only, never cm; no 3D depth; no ARKit/Rokoko claims",
        "gaps": "detected=0 rows are gaps, never filled or interpolated",
    }
    with open(os.path.join(outdir, stem + "_motion_notes.json"), "w") as fh:
        json.dump(notes, fh, indent=2)
    return notes


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    reuse = argv[1] == "--reuse"
    args = argv[2:] if reuse else argv[1:]
    if not args:
        print(__doc__); return 2
    src = args[0]
    outdir, stem, skip_track, csvdir = ".", None, False, None
    i = 1
    while i < len(args):
        if args[i] == "--out": outdir = args[i + 1]; i += 2
        elif args[i] == "--stem": stem = args[i + 1]; i += 2
        elif args[i] == "--skip-track": skip_track = True; i += 1
        elif args[i] == "--csvs": csvdir = args[i + 1]; i += 2
        else: i += 1
    if stem is None:
        stem = os.path.splitext(os.path.basename(src))[0]
    os.makedirs(outdir, exist_ok=True)
    p = probe(src)
    source_fps = fps_of(p)
    video = next((s for s in p.get("streams", []) if s.get("width")), {})
    codec = video.get("codec_name")
    # H.264 working copy for AV1 (OpenCV reads 0 frames from AV1 here).
    work = src
    if codec == "av1":
        work = os.path.join(outdir, stem + "-h264.mp4")
        if not os.path.exists(work):
            r = run(["ffmpeg", "-y", "-v", "error", "-i", src, "-c:v", "libx264",
                     "-pix_fmt", "yuv420p", "-c:a", "copy", work])
            if r.returncode != 0:
                print(f"[mdown watch] h264 copy failed: {r.stderr[-400:]}", file=sys.stderr)
                return 1
    extracted_fps = min(source_fps, 60) if source_fps else None
    frames_dir = os.path.join(outdir, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    if not skip_track:
        # Extract viewing frames at the extracted fps (for the eyes' record).
        r = run(["ffmpeg", "-y", "-v", "error", "-i", work, "-vf", f"fps={extracted_fps}",
                 os.path.join(frames_dir, "frame_%05d.jpg")])
        if r.returncode != 0:
            print(f"[mdown watch] frame extraction failed: {r.stderr[-400:]}", file=sys.stderr)
            return 1
    if reuse and csvdir:
        for fn in os.listdir(csvdir):
            if fn.endswith(".csv"):
                import shutil
                shutil.copy(os.path.join(csvdir, fn), os.path.join(outdir, fn))
    elif not skip_track:
        env = {"LD_LIBRARY_PATH": os.path.join(LIBDIR, "lib")}
        r = run([VENV_PY, os.path.join(HERE, "track.py"), work, outdir, stem], env=env)
        print(r.stdout[-2000:])
        if r.returncode != 0:
            print(f"[mdown watch] tracking failed: {r.stderr[-800:]}", file=sys.stderr)
            return 1
    notes = summarize(outdir, stem, source_fps, extracted_fps)
    print(json.dumps(notes, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
