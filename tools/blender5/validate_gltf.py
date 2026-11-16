"""glTF validation gate — Khronos glTF-Validator wrapper (Top-50 #12).

Wraps the official Khronos glTF Validator (Apache-2.0) so every GLB that
heads for the PWA passes a real spec check first. The validator also knows
the KHR_physics_rigid_bodies extension (Top-50 #50), so collider authoring
errors are caught here too.

Binary lookup order:
  1. $GLTF_VALIDATOR (explicit path)
  2. ~/workspace/model-intake/top50-assets/tools/gltf_validator (staged by
     the Top-50 lane, release 2.0.0-dev.3.10 linux64)
  3. `gltf_validator` on PATH

If no binary is found the script prints exact acquisition steps and exits 2
(it never silently passes). Exit codes: 0 = no errors, 1 = errors found
(or warnings with --strict), 2 = validator unavailable / bad input.

Usage (standalone):
    python3 tools/blender5/validate_gltf.py model.glb [--strict]
Inside Blender scripts:  from validate_gltf import validate; validate(path)
"""
import json
import os
import shutil
import subprocess
import sys

STAGED = os.path.expanduser(
    "~/workspace/model-intake/top50-assets/tools/gltf_validator")

ACQUIRE = """glTF Validator binary not found. Get it (free, Apache-2.0):
  https://github.com/KhronosGroup/glTF-Validator/releases
  -> gltf_validator-2.0.0-dev.3.10-linux64.tar.xz (or your platform)
  Extract, then either put `gltf_validator` on PATH or set
  GLTF_VALIDATOR=/path/to/gltf_validator. The Top-50 lane staged one at
  ~/workspace/model-intake/top50-assets/tools/gltf_validator."""


def find_validator():
    env = os.environ.get("GLTF_VALIDATOR")
    if env and os.path.isfile(env):
        return env
    if os.path.isfile(STAGED):
        return STAGED
    return shutil.which("gltf_validator")


def validate(path, strict=False):
    """Validate one .glb/.gltf. Returns (ok, summary_dict)."""
    binary = find_validator()
    if not binary:
        print(ACQUIRE, file=sys.stderr)
        return False, {"error": "validator-not-found"}
    if not os.path.isfile(path):
        print("validate_gltf: no such file:", path, file=sys.stderr)
        return False, {"error": "input-not-found"}
    proc = subprocess.run([binary, "-m", path],
                          capture_output=True, text=True)
    report_path = path + ".report.json"
    summary = {}
    if os.path.isfile(report_path):
        with open(report_path) as fh:
            rep = json.load(fh)
        iss = rep.get("issues", {})
        summary = {
            "errors": iss.get("numErrors", 0),
            "warnings": iss.get("numWarnings", 0),
            "infos": iss.get("numInfos", 0),
            "hints": iss.get("numHints", 0),
            "messages": iss.get("messages", [])[:20],
            "report": report_path,
        }
    else:  # validator failed hard (not a glTF at all, etc.)
        summary = {"errors": -1, "stderr": (proc.stderr or "")[-800:]}
    ok = summary.get("errors", 1) == 0 and not (
        strict and summary.get("warnings", 0) > 0)
    print("validate_gltf: %s -> errors=%s warnings=%s infos=%s %s"
          % (os.path.basename(path), summary.get("errors"),
             summary.get("warnings"), summary.get("infos"),
             "OK" if ok else "FAILED"))
    for m in summary.get("messages", []):
        if m.get("severity", 0) <= 1:
            print("   ", m.get("code"), m.get("message", "")[:160])
    return ok, summary


def main(argv):
    strict = "--strict" in argv
    files = [a for a in argv if not a.startswith("--")]
    if not files:
        print(__doc__)
        return 2
    if not find_validator():
        print(ACQUIRE, file=sys.stderr)
        return 2
    ok_all = True
    for f in files:
        ok, _ = validate(f, strict=strict)
        ok_all = ok_all and ok
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
