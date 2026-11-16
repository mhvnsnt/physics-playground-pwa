#!/usr/bin/env python3
"""Batch 1 SHA inventory — SHA-256 of every Batch 1 per-video TEXT file
(vNNN_body_regions.csv + vNNN_body_regions_summary.json) plus the spec,
the batch log, the driver log jsonl, and the index-update entries file.
Writes ~/workspace/body-mocap/batch1-top100/SHA-INVENTORY.json, then
re-reads it and re-hashes every listed file to verify.
"""
import hashlib, json, os, sys

HOME = os.path.expanduser("~")
VM = os.path.join(HOME, "workspace", "video-mocap")
BM = os.path.join(HOME, "workspace", "body-mocap")
OUT = os.path.join(BM, "batch1-top100")

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    entries = json.load(open(os.path.join(OUT, "index_update_entries.json")))
    done = [e for e in entries if e["status"] == "DONE"]
    skipped = [e for e in entries if e["status"] == "SKIPPED"]
    files = []
    missing = []
    for e in sorted(done, key=lambda x: x["number"]):
        num = e["number"]
        folder = e["folder"]
        d = os.path.join(VM, folder)
        for fname in e.get("files_added", []):
            if not (fname.endswith("_body_regions.csv") or
                    fname.endswith("_body_regions_summary.json")):
                continue  # text files only; overlay mp4s excluded by design
            p = os.path.join(d, fname)
            if not os.path.exists(p):
                missing.append(p)
                continue
            files.append({"video": num, "folder": folder, "file": fname,
                          "path": os.path.relpath(p, HOME),
                          "size_bytes": os.path.getsize(p),
                          "sha256": sha256(p)})
    # batch-level text files
    for fname in ("BODY-CHANNELS-SPEC.md",):
        p = os.path.join(BM, fname)
        files.append({"video": None, "folder": None, "file": fname,
                      "path": os.path.relpath(p, HOME),
                      "size_bytes": os.path.getsize(p), "sha256": sha256(p)})
    for fname in ("BATCH-LOG.md", "batch1_log.jsonl",
                  "index_update_entries.json"):
        p = os.path.join(OUT, fname)
        files.append({"video": None, "folder": None, "file": fname,
                      "path": os.path.relpath(p, HOME),
                      "size_bytes": os.path.getsize(p), "sha256": sha256(p)})
    inv = {"batch": "batch1-top100",
           "spec": "BODY-CHANNELS-SPEC.md v1.0",
           "videos_done": len(done),
           "videos_skipped": len(skipped),
           "skipped": [{"number": e.get("number"), "folder": e["folder"],
                        "reason": e.get("reason")} for e in skipped],
           "files": files,
           "missing": missing}
    out_path = os.path.join(OUT, "SHA-INVENTORY.json")
    json.dump(inv, open(out_path, "w"), indent=1)
    print(f"wrote {out_path}: {len(files)} files hashed, "
          f"{len(done)} videos done, {len(skipped)} skipped, "
          f"{len(missing)} missing")
    if missing:
        print("MISSING:", *missing, sep="\n  ")
        sys.exit(1)
    # verify: re-read inventory, re-hash every file
    inv2 = json.load(open(out_path))
    bad = []
    for rec in inv2["files"]:
        p = os.path.join(HOME, rec["path"])
        if not os.path.exists(p) or sha256(p) != rec["sha256"]:
            bad.append(rec["path"])
    if bad:
        print("VERIFY FAILED:", *bad, sep="\n  ")
        sys.exit(1)
    print(f"VERIFY OK: all {len(inv2['files'])} hashes match on re-read")

if __name__ == "__main__":
    main()
