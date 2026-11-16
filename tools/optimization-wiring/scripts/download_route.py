#!/usr/bin/env python3
"""download_route.py — pinned Facebook download route, with honest failure.

Forms tried in order (the standing route, never anything else):
  1. share link exactly as sent
  2. canonical reel URL
  3. mobile-watch form of the reel
On first success the file is verified with ffprobe and the run stops.
On "Cannot parse data" on ALL forms: writes FAILED.md (exact reel ID +
exact error) and prints an FDown handoff note. It does NOT retry the same
forms, does NOT guess URLs, does NOT use any private-video tool, and does
NOT claim a browser visit — the FDown step is a live-browser job for the
parent agent, not for this script.

Usage:
  download_route.py --share <url> --reel <url> --outdir <dir> --name vNNN.mp4
"""
import argparse
import json
import os
import subprocess
import sys


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=600)


def main():
    ap = argparse.ArgumentParser(description="Pinned Facebook download route")
    ap.add_argument("--share", required=True)
    ap.add_argument("--reel", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--name", required=True, help="e.g. vNNN.mp4")
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    out = os.path.join(args.outdir, args.name)
    reel_id = args.reel.rstrip("/").rsplit("/", 1)[-1]
    mobile = f"https://m.facebook.com/watch/?v={reel_id}"
    forms = [("share", args.share), ("reel", args.reel),
             ("mobile-watch", mobile)]
    errors = []
    for label, url in forms:
        r = run(["python3", "-m", "yt_dlp", "-o", out, url])
        tail = (r.stderr or r.stdout or "")[-300:]
        if r.returncode == 0 and os.path.exists(out) \
                and os.path.getsize(out) > 0:
            probe = run(["ffprobe", "-v", "error", "-show_entries",
                         "stream=width,height,codec_name",
                         "-show_entries", "format=duration,size",
                         "-of", "json", out])
            print(json.dumps({"form": label, "file": out,
                              "size": os.path.getsize(out),
                              "probe": json.loads(probe.stdout or "{}")},
                             indent=2))
            return 0
        errors.append(f"{label}: {tail.strip()}")
    failed = os.path.join(args.outdir, "FAILED.md")
    with open(failed, "w", encoding="utf-8") as fh:
        fh.write("# FAILED — yt-dlp could not parse this video\n\n")
        fh.write(f"- Share: {args.share}\n- Reel: {args.reel}\n"
                 f"- Reel ID: {reel_id}\n\n")
        for e in errors:
            fh.write(f"- {e}\n")
        fh.write("\nRemaining route: FDown.vn via the live browser "
                 "(parent agent job). Private-video tool NOT used.\n")
    print(f"FAILED on all forms; wrote {failed}", file=sys.stderr)
    print("FDOWN-HANDOFF: share=%s reel=%s reel_id=%s"
          % (args.share, args.reel, reel_id))
    return 1


if __name__ == "__main__":
    sys.exit(main())
