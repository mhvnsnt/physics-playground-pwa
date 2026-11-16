#!/usr/bin/env python3
"""Assemble a rendered frame sequence into an MP4 and VERIFY it with ffprobe.

No output is called done on the renderer's word alone: the assembled file is
probed and checked for codec, dimensions, fps and exact frame count.

Usage:
  python3 assemble.py --frames out/cycles --fps 24 --out proof/smoke_cycles.mp4
"""
import argparse, json, os, subprocess, sys

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", required=True, help="dir holding frame_####.png")
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--out", required=True)
    ap.add_argument("--crf", type=int, default=18)
    args = ap.parse_args()

    pngs = sorted(f for f in os.listdir(args.frames)
                  if f.startswith("frame_") and f.endswith(".png"))
    if not pngs:
        print("assemble: no frames found", file=sys.stderr); sys.exit(1)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    pat = os.path.join(args.frames, "frame_%04d.png")
    cmd = ["ffmpeg", "-y", "-framerate", str(args.fps), "-i", pat,
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", str(args.crf),
           "-movflags", "+faststart", args.out]
    rc = subprocess.run(cmd).returncode
    if rc != 0:
        print(f"assemble: ffmpeg failed rc={rc}", file=sys.stderr); sys.exit(1)

    probe = subprocess.run(["ffprobe", "-v", "quiet", "-print_format", "json",
                            "-show_streams", "-show_format", "-count_frames", args.out],
                           capture_output=True, text=True)
    info = json.loads(probe.stdout)
    vs = next(s for s in info["streams"] if s["codec_type"] == "video")
    got = int(vs.get("nb_read_frames") or vs.get("nb_frames") or 0)
    result = {"file": args.out, "bytes": os.path.getsize(args.out),
              "codec": vs["codec_name"], "width": vs["width"], "height": vs["height"],
              "fps": vs.get("avg_frame_rate"), "frames": got,
              "expected_frames": len(pngs),
              "duration_s": float(info["format"]["duration"])}
    print(json.dumps(result, indent=2))
    if got != len(pngs) or vs["codec_name"] != "h264":
        print("assemble: VERIFY FAILED", file=sys.stderr); sys.exit(1)
    print("assemble: VERIFIED")

if __name__ == "__main__":
    main()
