#!/usr/bin/env python3
"""Merge orientation audit files (sequential + parallel runs) and report counts.

Reads orientation_audit.jsonl and orientation_audit_par.jsonl, dedupes by
video (first complete record wins), and prints portrait/landscape/square/
error counts plus the landscape and square lists. Exit 0 even with errors
present — errors are reported, not hidden.
"""
import json
import os
import sys
from collections import Counter

BASE = os.path.expanduser("~/workspace/fullstack-wiring")


def main():
    merged = {}
    for fname in ("orientation_audit.jsonl", "orientation_audit_par.jsonl"):
        path = os.path.join(BASE, fname)
        if not os.path.exists(path):
            continue
        for line in open(path):
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            vid = row.get("video")
            if vid and vid not in merged:
                merged[vid] = row
    counts = Counter(r.get("orient", "error") for r in merged.values())
    print(json.dumps({
        "total_videos_seen": len(merged),
        "counts": dict(counts),
        "landscape": sorted(
            (r["video"], r["w"], r["h"]) for r in merged.values()
            if r.get("orient") == "landscape"),
        "square": sorted(
            (r["video"], r["w"], r["h"]) for r in merged.values()
            if r.get("orient") == "square"),
        "errors": sorted(
            (r["video"], r.get("error", "")) for r in merged.values()
            if "orient" not in r),
    }, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
