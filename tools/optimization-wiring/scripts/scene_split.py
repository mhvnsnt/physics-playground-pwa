#!/usr/bin/env python3
"""scene_split.py — industry-standard scene-cut detection, no hand-cutting.

Primary: PySceneDetect (pip package `scenedetect`, ContentDetector) when
importable. Fallback: ffmpeg's own scene filter (proven on video 153:
`select='gt(scene,0.4)'`), which needs no extra install. Either way the
output is a list of cut timestamps/frame numbers — the caller then splits
per-segment CSVs from the existing full-video tracks (no re-tracking, no
invented values, originals never overwritten), labelled male / female /
group / non-person per Jay's segment rule.

Usage:
  scene_split.py --video <mp4> [--threshold 0.4] [--method auto|pyscenedetect|ffmpeg]
"""
import argparse
import json
import subprocess
import sys


def via_ffmpeg(video, threshold):
    cmd = ["ffmpeg", "-i", video, "-filter:v",
           f"select='gt(scene,{threshold})',showinfo", "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1200)
    cuts = []
    for line in (r.stderr or "").splitlines():
        if "showinfo" in line and "pts_time:" in line:
            try:
                t = float(line.split("pts_time:")[1].split()[0])
                cuts.append(round(t, 3))
            except (ValueError, IndexError):
                continue
    return cuts


def via_pyscenedetect(video, threshold):
    from scenedetect import detect, ContentDetector
    scenes = detect(video, ContentDetector(threshold=threshold * 100.0))
    return [round(s[0].get_seconds(), 3) for s in scenes]


def main():
    ap = argparse.ArgumentParser(description="Scene-cut detection")
    ap.add_argument("--video", required=True)
    ap.add_argument("--threshold", type=float, default=0.4)
    ap.add_argument("--method", default="auto",
                    choices=["auto", "pyscenedetect", "ffmpeg"])
    args = ap.parse_args()
    method = args.method
    if method == "auto":
        try:
            import scenedetect  # noqa: F401
            method = "pyscenedetect"
        except ImportError:
            method = "ffmpeg"
    cuts = via_pyscenedetect(args.video, args.threshold) \
        if method == "pyscenedetect" else via_ffmpeg(args.video,
                                                     args.threshold)
    print(json.dumps({"video": args.video, "method": method,
                      "threshold": args.threshold, "cuts_seconds": cuts,
                      "segments": len(cuts) + 1}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
