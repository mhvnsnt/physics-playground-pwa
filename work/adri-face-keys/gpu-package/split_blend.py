#!/usr/bin/env python3
"""Split adri_face_keys.blend into ~40 MB parts for browser upload grants.

Copied method from the Daldri tail package (free-gpu-work/more-gpu/):
40 MiB parts (41,943,040 B) — browser grants cap at ~80 MB a batch, so
grant 2 parts per batch. Reassembly is plain `cat` in sorted order, then
SHA-256 verification against the original.

Usage:  python3 split_blend.py
Writes the parts into this package dir + prints a manifest table.
Verifies the split by reassembling to /tmp and hashing (must match).
"""
import hashlib
import json
import os
import string

SRC = "/home/hatch/workspace/adri-face-keys/adri_face_keys.blend"
SRC_SHA = "1ce202fb85b3290ec6e163b2590ca182fdcb4a39bc9ddf37a1635a61cfcbedda"
SRC_SIZE = 355696902
CHUNK = 41943040  # 40 MiB, same as the tail package
OUTDIR = os.path.dirname(os.path.abspath(__file__))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    assert os.path.getsize(SRC) == SRC_SIZE, "source size changed — STOP"
    assert sha256_file(SRC) == SRC_SHA, "source SHA changed — STOP"
    print("source verified:", SRC_SIZE, "B, sha", SRC_SHA[:12])

    parts = []
    with open(SRC, "rb") as f:
        for i in string.ascii_lowercase:
            data = f.read(CHUNK)
            if not data:
                break
            name = "adri_face_keys.blend.part%s" % i
            path = os.path.join(OUTDIR, name)
            with open(path, "wb") as out:
                out.write(data)
            entry = {"name": name, "size": len(data),
                     "sha256": hashlib.sha256(data).hexdigest()}
            parts.append(entry)
            print("wrote", name, len(data), "B, sha", entry["sha256"][:12])
    print("parts:", len(parts))

    # Verify: stream-hash the parts in order (no temp file — /tmp is a
    # 512 MB tmpfs and cannot hold a 356 MB reassembled copy). The hash of
    # the concatenation must equal the original's SHA.
    h = hashlib.sha256()
    total = 0
    for p in parts:
        with open(os.path.join(OUTDIR, p["name"]), "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
                total += len(b)
    assert total == SRC_SIZE, "streamed size mismatch"
    assert h.hexdigest() == SRC_SHA, "streamed SHA mismatch — STOP"
    print("REASSEMBLY VERIFIED (streamed) — parts reproduce the blend exactly")

    manifest = {"source_blend": "adri_face_keys.blend",
                "source_size": SRC_SIZE, "source_sha256": SRC_SHA,
                "chunk_bytes": CHUNK, "parts": parts}
    with open(os.path.join(OUTDIR, "split_manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print("manifest written: split_manifest.json")


if __name__ == "__main__":
    main()
