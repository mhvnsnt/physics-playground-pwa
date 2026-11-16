#!/usr/bin/env bash
# End-to-end smoke proof: build the neutral scene, render it through BOTH
# tiers (chunked/resumable), assemble both MP4s, ffprobe-verify them, and
# write measured timings to proof/timings.json. Requires bootstrap.sh first.
set -euo pipefail
cd "$(dirname "$0")"
BLENDER_BIN_PATH="$(ls -d "$PWD"/vendor/blender-*/blender 2>/dev/null | head -1 || true)"
[ -n "$BLENDER_BIN_PATH" ] || { echo "run ./bootstrap.sh first" >&2; exit 1; }
export BLENDER_BIN="$BLENDER_BIN_PATH"

xvfb-run -a env -u PYTHONPATH "$BLENDER_BIN" -b --python scenes/make_smoke_scene.py -- scenes/smoke.blend

python3 - <<'PYEOF'
import json, subprocess, time
tiers = [("eevee", "proof/smoke_eevee.mp4"), ("cycles", "proof/smoke_cycles.mp4")]
results = {}
for tier, mp4 in tiers:
    out = f"proof/frames_{tier}"
    t0 = time.perf_counter()
    subprocess.run(["python3", "render.py", "--scene", "scenes/smoke.blend",
                    "--tier", tier, "--out", out, "--start", "1", "--end", "24",
                    "--chunk", "8", "--xvfb"], check=True)
    wall = time.perf_counter() - t0
    state = json.load(open(f"{out}/render_state.json"))
    probe = subprocess.run(["python3", "assemble.py", "--frames", out,
                            "--fps", "24", "--out", mp4],
                           capture_output=True, text=True, check=True)
    info = json.loads(probe.stdout[: probe.stdout.index("assemble:")].strip())
    results[tier] = {"wall_seconds_this_run": round(wall, 2),
                     "frames": info["frames"], "video": info,
                     "chunk_seconds": [c["seconds"] for c in state["chunks"]]}
    print(f"{tier}: {wall:.1f}s wall, {info['frames']} frames verified")
json.dump(results, open("proof/timings.json", "w"), indent=2)
print("smoke: timings -> proof/timings.json")
PYEOF
echo "smoke: PASS (both tiers rendered, assembled, ffprobe-verified)"
