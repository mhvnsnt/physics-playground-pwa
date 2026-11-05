#!/usr/bin/env python3
"""split_piece.py — split oversize files under git's 100 MB per-file limit.

Splits into <=95 MB pieces (margin under the limit), writes a manifest
with the SHA-256 of the original and of every piece, and can verify a
reassembly: `split_piece.py --verify <manifest.json> <reassembled-file>`.
Landing is only honest when verify passes — a piece claimed landed
without reassembly proof is not landed.

Usage:
  split_piece.py --split <file> --outdir <dir> [--piece-mb 95]
  split_piece.py --verify <manifest.json> <reassembled-file>
"""
import argparse
import hashlib
import json
import os
import sys

PIECE = 95 * 1024 * 1024


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description="Split / verify oversize files")
    ap.add_argument("--split")
    ap.add_argument("--outdir")
    ap.add_argument("--piece-mb", type=float, default=95.0)
    ap.add_argument("--verify")
    ap.add_argument("reassembled", nargs="?")
    args = ap.parse_args()
    if args.verify:
        with open(args.verify, encoding="utf-8") as fh:
            man = json.load(fh)
        if not args.reassembled:
            print("verify needs a reassembled file", file=sys.stderr)
            return 2
        got = sha256(args.reassembled)
        ok = got == man["original_sha256"]
        print(json.dumps({"expected": man["original_sha256"], "got": got,
                          "match": ok}, indent=2))
        return 0 if ok else 1
    if not args.split or not args.outdir:
        print("need --split and --outdir, or --verify", file=sys.stderr)
        return 2
    os.makedirs(args.outdir, exist_ok=True)
    size = int(args.piece_mb * 1024 * 1024)
    pieces = []
    base = os.path.basename(args.split)
    with open(args.split, "rb") as fh:
        i = 0
        while True:
            data = fh.read(size)
            if not data:
                break
            name = f"{base}.part{i:03d}"
            p = os.path.join(args.outdir, name)
            with open(p, "wb") as out:
                out.write(data)
            pieces.append({"file": name, "bytes": len(data),
                           "sha256": hashlib.sha256(data).hexdigest()})
            i += 1
    man = {"original": base, "original_bytes": os.path.getsize(args.split),
           "original_sha256": sha256(args.split), "pieces": pieces}
    mp = os.path.join(args.outdir, base + ".manifest.json")
    with open(mp, "w", encoding="utf-8") as fh:
        json.dump(man, fh, indent=2)
    print(json.dumps({"manifest": mp, "pieces": len(pieces),
                      "original_sha256": man["original_sha256"]}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
