#!/usr/bin/env python3
"""Chunked face render driver (plain Python, runs on the GPU host).

Runs render_lowmem_gpu_v2.py once per frame (one Blender process per
frame) — the pattern that won job 1 on Colab (153 frames, 0 failures,
69 min) after Kaggle's backend killed every long single-process run
at ~60 s. Resumable: frames whose PNG already exists are skipped.

Usage:
  python3 render_chunked.py --blend /content/job_v2.blend \
    --script /content/render_lowmem_gpu_v2.py --object "Adri Mesh" \
    --outdir /content/frames_v2 --logdir /content/logs_v2 \
    --log /content/render_log_v2.json --blender /content/blender-5.2.0-linux-x64/blender \
    [--frames 1,4,7,...] [--res 384] [--samples 24] [--denoise] [--front -Y]
If --frames is omitted, renders every 3rd scene frame (1..457).
Writes a summary log JSON: frames_requested/rendered/failed,
device_used (from the first per-frame log), total/seconds_per_frame.
"""
import argparse, json, os, subprocess, sys, time

ap = argparse.ArgumentParser()
ap.add_argument("--blend", required=True)
ap.add_argument("--script", required=True)
ap.add_argument("--object", required=True)
ap.add_argument("--outdir", required=True)
ap.add_argument("--logdir", required=True)
ap.add_argument("--log", required=True)
ap.add_argument("--blender", required=True)
ap.add_argument("--frames", default="")
ap.add_argument("--front", default="-Y")
ap.add_argument("--res", type=int, default=384)
ap.add_argument("--samples", type=int, default=24)
ap.add_argument("--denoise", action="store_true")
args = ap.parse_args()

os.makedirs(args.outdir, exist_ok=True)
os.makedirs(args.logdir, exist_ok=True)
if args.frames:
    todo = [int(x) for x in args.frames.split(",") if x.strip()]
else:
    todo = list(range(1, 458, 3))
print(f"CHUNKED frames={len(todo)} outdir={args.outdir}", flush=True)
t0 = time.time()
rendered, failed, skipped = [], [], []
device_used = None
for f in todo:
    png = os.path.join(args.outdir, f"f{f:04d}.png")
    if os.path.exists(png):
        skipped.append(f)
        continue
    flog = os.path.join(args.logdir, f"render_log_f{f:04d}.json")
    cmd = [args.blender, "-b", args.blend, "--python", args.script, "--",
           "--object", args.object, "--outdir", args.outdir, "--front", args.front,
           "--res", str(args.res), "--samples", str(args.samples),
           "--log", flog, "--frames", str(f), "--surgery", "none"]
    if args.denoise:
        cmd.append("--denoise")
    r = subprocess.run(cmd, capture_output=True, text=True)
    ok = os.path.exists(png) and r.returncode == 0
    # last lines carry RENDERED / GPU_RENDER_LOG
    tail = (r.stdout or "")[-1500:]
    if ok:
        rendered.append(f)
        if device_used is None:
            try:
                device_used = json.load(open(flog)).get("device_used")
            except Exception:
                pass
    else:
        failed.append(f)
        print(f"FRAME {f} FAILED rc={r.returncode}\n{tail}", flush=True)
    print(f"FRAME {f} {'OK' if ok else 'FAIL'} "
          f"done={len(rendered)} failed={len(failed)} "
          f"elapsed={time.time() - t0:.0f}s", flush=True)
summary = {
    "blend": args.blend,
    "frames_requested": len(todo),
    "frames_rendered": len(rendered),
    "frames_skipped_existing": len(skipped),
    "failed_frames": failed,
    "device_used": device_used,
    "total_seconds": round(time.time() - t0, 1),
    "seconds_per_frame": round((time.time() - t0) / max(1, len(rendered)), 2),
    "outdir": args.outdir,
}
json.dump(summary, open(args.log, "w"), indent=2)
print("CHUNKED_LOG:", json.dumps(summary), flush=True)
