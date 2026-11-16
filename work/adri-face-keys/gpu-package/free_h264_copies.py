#!/usr/bin/env python3
"""Free disk by deleting verified-regenerable *_h264.mp4 working copies.

Same rule the parent used twice today (2026-11-08): a *_h264.mp4 is deleted
ONLY if the kept source vNNN.mp4 exists in the same folder AND ffprobe shows
the same duration (within 0.1 s) and the same resolution. The _h264 is a
working transcode — ffmpeg can remake it from the kept source, so deleting
it loses nothing. Never delete a _h264 whose source is missing or differs.

Stops once FREED_TARGET bytes are freed. Logs every deletion.
Usage: python3 free_h264_copies.py
"""
import json
import os
import subprocess

ROOT = "/home/hatch/workspace/video-mocap"
FREED_TARGET = 500 * 1024 * 1024  # 500 MB — enough for the Adri split + headroom
LOG = "/home/hatch/workspace/adri-face-keys/gpu-package/h264_cleanup_log.json"


def probe(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height",
         "-show_entries", "format=duration",
         "-of", "json", path],
        capture_output=True, text=True)
    if r.returncode != 0:
        return None
    d = json.loads(r.stdout)
    try:
        s = d["streams"][0]
        return (float(d["format"]["duration"]), int(s["width"]), int(s["height"]))
    except (KeyError, IndexError, ValueError):
        return None


def main():
    freed = 0
    deleted = []
    kept = []
    candidates = []
    for dirpath, _dirs, files in os.walk(ROOT):
        for fn in files:
            if fn.endswith("_h264.mp4"):
                candidates.append(os.path.join(dirpath, fn))
    candidates.sort()
    print("candidates:", len(candidates))
    for h264 in candidates:
        if freed >= FREED_TARGET:
            break
        base = os.path.basename(h264).replace("_h264.mp4", ".mp4")
        src = os.path.join(os.path.dirname(h264), base)
        if not os.path.exists(src):
            kept.append((h264, "no kept source"))
            continue
        a = probe(h264)
        b = probe(src)
        if a is None or b is None:
            kept.append((h264, "ffprobe failed"))
            continue
        if abs(a[0] - b[0]) <= 0.1 and a[1] == b[1] and a[2] == b[2]:
            size = os.path.getsize(h264)
            os.remove(h264)
            freed += size
            deleted.append({"file": h264, "size": size,
                            "duration": a[0], "resolution": [a[1], a[2]]})
            print("deleted", h264, size, "B  (freed so far: %.1f MB)"
                  % (freed / 1048576))
        else:
            kept.append((h264, "differs: h264 %s vs src %s" % (a, b)))
    print("FREED %.1f MB in %d files; kept %d"
          % (freed / 1048576, len(deleted), len(kept)))
    with open(LOG, "w") as f:
        json.dump({"freed_bytes": freed, "deleted": deleted,
                   "kept": kept}, f, indent=2)
    print("log written:", LOG)


if __name__ == "__main__":
    main()
