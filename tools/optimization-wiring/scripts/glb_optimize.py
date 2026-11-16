#!/usr/bin/env python3
"""glb_optimize.py — GLB optimization via the standard tool, or an honest
blocker. It does NOT hand-roll a compressor.

Rules from the deep-research pass (kept, not re-decided here):
  - meshopt = default for ANIMATED characters (quantization + meshopt
    compression via gltfpack).
  - Draco = geometry-only, static props only, never both on one primitive.
  - Neither touches textures or frame rate; textures are NEVER dropped
    to shrink (keep -> resize 1024^2, 2048^2 max hero -> re-encode).

If gltfpack is not installed, this script exits 2 with the install
command and does NOT produce a fake "optimized" file. The Blender glTF
exporter path (export with compression off, then gltfpack) is the
documented route until then.

Usage: glb_optimize.py --in <file.glb> --out <file.glb> [--draco]
"""
import argparse
import shutil
import subprocess
import sys


def main():
    ap = argparse.ArgumentParser(description="GLB optimization via gltfpack")
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--draco", action="store_true",
                    help="static props only; never for animated characters")
    args = ap.parse_args()
    gltfpack = shutil.which("gltfpack")
    if not gltfpack:
        print("BLOCKED: gltfpack (meshoptimizer) is not installed on this VM.",
              file=sys.stderr)
        print("Install: download the meshoptimizer release for linux-x64 "
              "and put gltfpack on PATH, then re-run. No file was written.",
              file=sys.stderr)
        return 2
    cmd = [gltfpack, "-i", args.inp, "-o", args.out, "-cc"]
    if args.draco:
        cmd.append("-c")
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1200)
    print(r.stdout[-2000:])
    if r.returncode != 0:
        print(r.stderr[-2000:], file=sys.stderr)
        return r.returncode
    print(f"OK: {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
