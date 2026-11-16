#!/usr/bin/env python3
"""Depth proxy (STUB until first real use — it refuses to fake depth).

Wiring for rank-6 tool (Depth Anything V2 SMALL, Apache-2.0 only):
- Refuses any model name that is not exactly a *-small variant.
- If transformers/onnxruntime are not installed, exits with a clear
  NOT-INSTALLED message instead of printing invented depth values.
- When run with the small model present, it writes a relative inverse-depth
  map (unit-less, per-image normalised) — NEVER metres, NEVER a volume.
  A volume estimate from this map still needs a calibrated scale (see
  JIGGLE-VOLUME-MASS.md); this script does not invent one.

First real use (after install_free_tools.sh step 3):
  python3 scripts/depth_proxy.py --model depth-anything-v2-small frame.png
"""
import argparse
import sys

ALLOWED_SUFFIX = "-small"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("image")
    ap.add_argument("--model", default="depth-anything-v2-small")
    args = ap.parse_args(argv)
    if not args.model.endswith(ALLOWED_SUFFIX):
        print(f"REFUSED: model '{args.model}' is not a -small variant. "
              "Base/Large/Giant are CC-BY-NC-4.0 and must never be used.",
              file=sys.stderr)
        return 2
    try:
        import transformers  # noqa: F401
    except ImportError:
        print("NOT-INSTALLED: transformers/onnxruntime not present. "
              "Run scripts/install_free_tools.sh step 3 first; no depth "
              "values are printed by this stub.", file=sys.stderr)
        return 3
    print("Model plumbing present; full inference is a first-use step and "
          "is not run here (no GPU on this VM, no invented output).",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
