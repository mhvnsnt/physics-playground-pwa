#!/usr/bin/env python3
"""Generate a proper bare segments.json for a video dir via ffmpeg scene detection.

The pipeline's read_segments() reads ONLY bare segments.json and takes cuts
from cuts_frames / cuts / scene_cuts_true. The numbered vNNN_segments.json
files in the old clips are UNUSABLE for this: their `cuts` are segment
indices (1,2,3,4...) and their `segments` are single-frame placeholders
plus one big segment — copying them would corrupt the boundaries.

This script runs ffmpeg select='gt(scene,0.35)' + showinfo, converts
pts_time to frame numbers via fps, excludes frame 0 (clip start), and
writes bare segments.json in the 482 format:
  {file, fps, frames, threshold, cuts_frames, segments, method}

Usage:
  python3 make_segments.py <video_dir> [--threshold 0.35] [--force]
  - video_dir must contain vNNN.mp4 (or vNNN-h264.mp4 as fallback).
  - Skips (does not overwrite) an existing bare segments.json unless --force.
  - Prints the cuts found and the segments.json path.
"""
import json, os, re, subprocess, sys

def ffprobe_info(mp4):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=r_frame_rate,nb_frames,width,height",
         "-show_entries", "format=duration",
         "-of", "json", mp4],
        capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    st = j["streams"][0]
    num, den = st["r_frame_rate"].split("/")
    fps = float(num) / float(den)
    n = int(st.get("nb_frames") or 0)
    if not n:
        n = int(round(float(j["format"]["duration"]) * fps))
    return fps, n

def scene_cuts(mp4, threshold):
    # select scene changes, showinfo prints pts_time per selected frame.
    # showinfo's n: is the SELECTED-stream index, not the source frame —
    # so use pts_time and convert via fps.
    cmd = ["ffmpeg", "-v", "info", "-i", mp4,
           "-vf", "select='gt(scene,%s)',showinfo" % threshold,
           "-f", "null", "-"]
    p = subprocess.run(cmd, capture_output=True, text=True)
    log = p.stderr + p.stdout
    fps, n_frames = ffprobe_info(mp4)
    cuts = []
    for m in re.finditer(r"showinfo.*?pts_time:([0-9.]+)", log):
        f = int(round(float(m.group(1)) * fps))
        if f <= 0:
            continue  # clip start, not a cut
        if f >= n_frames:
            continue
        if not cuts or cuts[-1] != f:
            cuts.append(f)
    return sorted(set(cuts)), fps, n_frames

def main():
    d = sys.argv[1]
    threshold = 0.35
    force = False
    args = sys.argv[2:]
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--force":
            force = True
        elif a == "--threshold" and i + 1 < len(args):
            threshold = float(args[i + 1])
            i += 1
        elif a.startswith("--threshold="):
            threshold = float(a.split("=", 1)[1])
        i += 1
    out_p = os.path.join(d, "segments.json")
    if os.path.exists(out_p) and not force:
        print("SKIP %s: segments.json already exists" % d)
        return 0
    # find the mp4: prefer the source vNNN.mp4, fall back to -h264 copy
    mp4 = None
    for f in sorted(os.listdir(d)):
        if re.match(r"v\d+\.mp4$", f):
            mp4 = os.path.join(d, f)
            break
    if not mp4:
        for f in sorted(os.listdir(d)):
            if re.match(r"v\d+-h264\.mp4$", f):
                mp4 = os.path.join(d, f)
                break
    if not mp4:
        print("FAIL %s: no vNNN.mp4 found" % d)
        return 1
    cuts, fps, n_frames = scene_cuts(mp4, threshold)
    bounds = [0] + cuts + [n_frames]
    segments = []
    for i in range(len(bounds) - 1):
        segments.append({
            "id": i,
            "start_frame": bounds[i],
            "end_frame": bounds[i + 1] - 1,
            "start_s": round(bounds[i] / fps, 3),
            "end_s": round((bounds[i + 1] - 1) / fps, 3),
            "label": "scene segment %d (ffmpeg scene detection)" % i,
        })
    doc = {
        "file": os.path.basename(mp4),
        "fps": fps,
        "frames": n_frames,
        "threshold": threshold,
        "method": "ffmpeg scene detection gt(scene,%s) on %s; first detected frame excluded as clip start" % (threshold, os.path.basename(mp4)),
        "cuts_frames": cuts,
        "segments": segments,
    }
    with open(out_p, "w") as fh:
        json.dump(doc, fh, indent=2)
    print("WROTE %s: %d cuts %s (fps %.2f, %d frames)" % (out_p, len(cuts), cuts, fps, n_frames))
    return 0

if __name__ == "__main__":
    sys.exit(main())
