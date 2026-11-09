#!/usr/bin/env python3
"""Fetch-at-pin for the licence-hold sweep.

Reads fetch_manifest.json (same folder), clones/fetches each entry into a
local cache OUTSIDE git (default: ~/.cache/physique-lab-sweep/), records
the resolved upstream HEAD commit per entry into fetch_log.json, and never
vendors weights/binaries into the repo. Licence per entry is in the
manifest and is logged, never used as a gate (owner law 2026-11-09).

Usage: python3 fetch_sweep.py [--only id,id] [--cache DIR]
Registration-gated entries (manifest field "gated") are reported as walls
with the equivalent named — no circumvention is attempted.
"""
import argparse, json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "fetch_manifest.json"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--cache", default=str(Path.home() / ".cache/physique-lab-sweep"))
    a = ap.parse_args()
    data = json.loads(MANIFEST.read_text())
    cache = Path(a.cache); cache.mkdir(parents=True, exist_ok=True)
    only = set(x for x in a.only.split(",") if x)
    log = {}
    for e in data["entries"]:
        if only and e["id"] not in only:
            continue
        if e.get("gated"):
            log[e["id"]] = {"status": "wall", "note": e["gated"], "repo": e["repo"]}
            print(f"WALL  {e['id']}: {e['gated']}")
            continue
        dest = cache / e["id"]
        try:
            if not dest.exists():
                subprocess.run(["git", "clone", "--depth", "1", e["repo"], str(dest)],
                               check=True, capture_output=True, text=True, timeout=600)
            head = subprocess.check_output(["git", "-C", str(dest), "rev-parse", "HEAD"],
                                           text=True).strip()
            log[e["id"]] = {"status": "fetched", "head": head, "repo": e["repo"],
                            "licence": e["licence"]}
            print(f"OK    {e['id']} @ {head[:10]}")
        except Exception as ex:  # network/tool failure is a named gap, not a fake success
            log[e["id"]] = {"status": "fetch-failed", "error": str(ex)[:300], "repo": e["repo"]}
            print(f"FAIL  {e['id']}: {ex}")
    (cache / "fetch_log.json").write_text(json.dumps(log, indent=2))
    print(f"log -> {cache/'fetch_log.json'}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
