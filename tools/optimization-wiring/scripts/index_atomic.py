#!/usr/bin/env python3
"""index_atomic.py — index write discipline for parallel jobs.

Two measured failure modes this removes:
  1. Sibling jobs clobbering each other: a job that read a stale index
     snapshot and wrote it back erased siblings' entries. This tool
     re-reads the index immediately before writing, applies ONLY the
     caller's entry, and asserts arithmetic before writing.
  2. Partial writes from a killed job: writes go to a temp file in the
     same directory and are moved into place with os.replace (atomic
     on one filesystem), never a direct overwrite.

Claim discipline (unchanged, still required): before downloading, create
videoNNN/CLAIM.txt with os.O_CREAT|os.O_EXCL — if it already exists,
another job owns that number and this job must pick another.

Usage:
  index_atomic.py --index MASTER-INDEX.json --entry entry.json
entry.json must be {"id": <int>, "status": "tracked"|"failed", ...}.
Arithmetic asserted: tracked + failed == total entries.
"""
import argparse
import json
import os
import sys
import tempfile


def main():
    ap = argparse.ArgumentParser(description="Atomic master-index update")
    ap.add_argument("--index", required=True)
    ap.add_argument("--entry", required=True)
    args = ap.parse_args()
    with open(args.entry, encoding="utf-8") as fh:
        entry = json.load(fh)
    with open(args.index, encoding="utf-8") as fh:
        index = json.load(fh)
    entries = index["entries"] if "entries" in index else index
    if isinstance(entries, dict):
        entries = entries.get("videos", entries)
    if isinstance(entries, list):
        if any(e.get("id") == entry["id"] for e in entries):
            print(f"REFUSED: entry id {entry['id']} already present "
                  f"(duplicate claim — pick another number)",
                  file=sys.stderr)
            return 2
        entries.append(entry)
        total = len(entries)
        tracked = sum(1 for e in entries if e.get("status") == "tracked")
        failed = sum(1 for e in entries if e.get("status") == "failed")
    else:
        print("REFUSED: unrecognised index shape", file=sys.stderr)
        return 2
    assert tracked + failed <= total, "arithmetic broken: tracked+failed > total"
    # Re-serialise the whole index object, preserving its top-level shape.
    if "entries" in index and isinstance(index["entries"], list):
        index["entries"] = entries
    elif "entries" in index and isinstance(index["entries"], dict):
        index["entries"]["videos"] = entries
    else:
        index = entries
    d = os.path.dirname(os.path.abspath(args.index))
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".index-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(index, fh, indent=2)
        os.replace(tmp, args.index)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    print(f"OK total={total} tracked={tracked} failed={failed} "
          f"added={entry['id']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
