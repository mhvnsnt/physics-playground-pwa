#!/usr/bin/env python3
"""Batch 2 SHA-256 inventory (text files only; overlay mp4s excluded by design —
landing is text-only, overlays stay on disk).

Files: 91 vNNN_body_regions.csv + 91 vNNN_body_regions_summary.json (in
~/workspace/video-mocap/videoNNN/) + queue.json + batch2_log.jsonl +
index_update_entries.json + BATCH-LOG.md + INDEX-UPDATE.md = 187 files.
Verifies every listed file exists and re-reads/hashes it.
"""
import hashlib
import json
import os

VM = os.path.join(os.path.expanduser("~"), "workspace", "video-mocap")
B2 = os.path.join(os.path.expanduser("~"), "workspace", "body-mocap", "batch2-rest")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    queue = json.load(open(os.path.join(B2, "queue.json")))["queue"]
    files = []
    for v in queue:
        files.append(os.path.join(VM, f"video{v}", f"v{v}_body_regions.csv"))
        files.append(os.path.join(VM, f"video{v}", f"v{v}_body_regions_summary.json"))
    for name in ("queue.json", "batch2_log.jsonl", "index_update_entries.json",
                 "BATCH-LOG.md", "INDEX-UPDATE.md"):
        files.append(os.path.join(B2, name))
    entries = []
    total = 0
    missing = []
    for path in files:
        if not os.path.exists(path):
            missing.append(path)
            continue
        size = os.path.getsize(path)
        total += size
        entries.append({"path": os.path.relpath(path, os.path.expanduser("~")),
                        "sha256": sha256(path), "bytes": size})
    # verify pass: re-read and compare
    bad = [e for e in entries if sha256(os.path.join(os.path.expanduser("~"), e["path"])) != e["sha256"]]
    out = {"batch": "batch2-rest", "files": len(entries), "missing": missing,
           "total_bytes": total, "verify": "OK" if not missing and not bad else "FAIL",
           "bad_hashes": [e["path"] for e in bad], "entries": entries}
    json.dump(out, open(os.path.join(B2, "SHA-INVENTORY.json"), "w"), indent=1)
    print(f"files: {len(entries)}, missing: {len(missing)}, bad: {len(bad)}, "
          f"total_bytes: {total}, verify: {out['verify']}")


if __name__ == "__main__":
    main()
