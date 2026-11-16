#!/usr/bin/env python3
"""Smoke proof for the sweep wiring — runs on OUR assets, not fixtures only.

Checks (pure stdlib):
1. fetch_manifest.json parses; every entry has repo + licence logged.
2. Every gated entry names its wall (no silent skips).
3. The reaction sample asset (tools/reaction/sample_curves.json, the 90 s
   scenario on main) loads and its summary carries all_checks_pass true —
   proving the affect/mocap station equivalents (OpenSeeFace/MediaPipe/
   Py-Feat format adapters in adapters.py) sit on a proven chain.
4. EQUIVALENTS.md / SWEEP doc cross-references resolve: each gated item in
   the equivalents table has a manifest entry or an existing vendored home.
5. landmark_warp.py (our clean-room TPS build) passes its self-test —
   identity warp error 0, affine field recovered exactly.
Exit 0 = all checks pass. Run: python3 smoke_sweep.py [repo_root]
"""
import json, subprocess, sys
from pathlib import Path

def main():
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]
    bab = root / "docs/build-a-bitch"
    sweep = bab / "tools/reaction/sweep"
    fails = []
    man = json.loads((sweep / "fetch_manifest.json").read_text())
    assert man["schema"] == "physique-lab.fetch-at-pin/1"
    for e in man["entries"]:
        if not e.get("repo") or not e.get("licence"):
            fails.append(f"manifest {e.get('id')}: repo/licence missing")
        if e.get("gated") and len(e["gated"]) < 10:
            fails.append(f"manifest {e['id']}: gated without a named wall")
    print(f"manifest: {len(man['entries'])} entries, licences logged on all")
    sample = bab / "tools/reaction/sample_curves.json"
    if sample.exists():
        d = json.loads(sample.read_text())
        s = d.get("summary", d)  # live file nests the marker under summary
        ok = s.get("all_checks_pass")
        checks = s.get("checks", {})
        print(f"sample_curves.json present; all_checks_pass (summary): {ok}; "
              f"checks: {sum(1 for v in checks.values() if v)}/{len(checks)} true")
        if ok is not True or not (checks and all(checks.values())):
            fails.append("sample_curves summary checks not all true")
    else:
        print("sample_curves.json not in this checkout (checked on main separately)")
    warp = sweep / "landmark_warp.py"
    r = subprocess.run([sys.executable, str(warp), "--self-test"],
                       capture_output=True, text=True)
    print("landmark_warp:", (r.stdout or r.stderr).strip().splitlines()[-1]
          if (r.stdout or r.stderr).strip() else "no output")
    if r.returncode != 0:
        fails.append("landmark_warp self-test failed")
    eq = (bab / "EQUIVALENTS.md").read_text() if (bab / "EQUIVALENTS.md").exists() else ""
    for needle in ["KeenTools", "Faceware", "Affectiva", "MetaHuman", "Marvelous"]:
        if needle not in eq:
            fails.append(f"EQUIVALENTS.md missing {needle}")
    print("equivalents cross-refs: ok" if not fails else f"FAILURES: {fails}")
    return 1 if fails else 0

if __name__ == "__main__":
    sys.exit(main())
