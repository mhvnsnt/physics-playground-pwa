#!/usr/bin/env python3
"""Verify a pipeline output file. Hard rule: no deliverable without a real file.

Usage: verify_output.py <path> [--kind video|json|glb|any]
Writes a JSON validation record to stdout: path, exists, size, sha256,
and kind-specific checks. Exit 0 only if every applicable check passes.
Video check uses ffprobe (decodes the container header, does not claim
the video is good — visual QC is a separate gate in qc_animation.py).
GLB check reads the 12-byte header and compares total length to file size.
"""
import hashlib
import json
import struct
import subprocess
import sys
from pathlib import Path


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    if len(sys.argv) < 2:
        print("usage: verify_output.py <path> [--kind video|json|glb|any]",
              file=sys.stderr)
        return 2
    path = Path(sys.argv[1])
    kind = "any"
    if "--kind" in sys.argv:
        kind = sys.argv[sys.argv.index("--kind") + 1]
    rec = {"path": str(path), "kind": kind, "exists": path.exists(),
           "size": None, "sha256": None, "checks": {}, "passed": False}
    if not path.exists():
        print(json.dumps(rec, indent=2))
        return 1
    rec["size"] = path.stat().st_size
    rec["checks"]["non_empty"] = rec["size"] > 0
    rec["sha256"] = sha256(path)
    if kind == "json":
        try:
            json.loads(path.read_text(encoding="utf-8"))
            rec["checks"]["json_parses"] = True
        except Exception as e:  # noqa: BLE001 - record the failure
            rec["checks"]["json_parses"] = False
            rec["checks"]["json_error"] = str(e)
    elif kind == "glb":
        with open(path, "rb") as f:
            header = f.read(12)
        if len(header) == 12:
            magic, _ver, total = struct.unpack("<4sII", header)
            rec["checks"]["magic_glTF"] = magic == b"glTF"
            rec["checks"]["header_total_matches_size"] = total == rec["size"]
        else:
            rec["checks"]["magic_glTF"] = False
    elif kind == "video":
        try:
            out = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries",
                 "format=duration,size", "-show_entries",
                 "stream=codec_type,width,height,r_frame_rate",
                 "-of", "json", str(path)],
                capture_output=True, text=True, timeout=120, check=True)
            info = json.loads(out.stdout)
            rec["checks"]["ffprobe_ok"] = True
            rec["checks"]["duration"] = info.get("format", {}).get("duration")
            rec["checks"]["streams"] = [
                s.get("codec_type") for s in info.get("streams", [])]
            rec["checks"]["has_video_stream"] = "video" in rec["checks"]["streams"]
        except Exception as e:  # noqa: BLE001 - record the failure
            rec["checks"]["ffprobe_ok"] = False
            rec["checks"]["ffprobe_error"] = str(e)
    rec["passed"] = all(v is True for k, v in rec["checks"].items()
                        if isinstance(v, bool))
    print(json.dumps(rec, indent=2))
    return 0 if rec["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
