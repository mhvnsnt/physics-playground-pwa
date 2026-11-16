#!/usr/bin/env python3
"""Chunked, resumable frame renderer for the Physique Lab render stack.

Drives the pinned Blender headless. Frames are rendered in chunks; a frame
that already exists on disk as a valid PNG is never re-rendered, so a killed
or crashed run resumes where it stopped instead of starting over
(no-restart-from-zero rule). A state file (render_state.json in the output
dir) records per-chunk timings and the frames proven complete.

Usage:
  python3 render.py --scene scenes/smoke.blend --tier cycles \
      --out out/cycles --start 1 --end 24 [--chunk 8] [--width 640 --height 360]

Tiers:
  cycles  final quality: Cycles, 128 samples, denoising, GPU (CUDA/OPTIX)
          when Blender can see one, CPU otherwise.
  eevee   draft quality: EEVEE, 64 TAA samples. Fast layout/anim checks.

Blender binary resolution order: $BLENDER_BIN, ./vendor/blender-<ver>-linux-x64/blender
(produced by bootstrap.sh), then `blender` on PATH.
On this VM Blender must run under: xvfb-run -a env -u PYTHONPATH (see README).
Pass --xvfb to have render.py wrap the Blender calls that way automatically.
"""
import argparse, json, os, struct, subprocess, sys, time

STACK_DIR = os.path.dirname(os.path.abspath(__file__))

TIER_CONFIG = {
    "cycles": """
import bpy
s = bpy.context.scene
s.render.engine = 'CYCLES'
s.cycles.samples = 128
s.cycles.use_denoising = True
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for backend in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            if any(d.type in ('CUDA', 'OPTIX') for d in prefs.devices):
                for d in prefs.devices:
                    d.use = True
                s.cycles.device = 'GPU'
                break
        except Exception:
            pass
    else:
        s.cycles.device = 'CPU'
except Exception:
    s.cycles.device = 'CPU'
""",
    "eevee": """
import bpy
s = bpy.context.scene
s.render.engine = 'BLENDER_EEVEE'
s.eevee.taa_render_samples = 64
""",
}

def find_blender():
    env = os.environ.get("BLENDER_BIN")
    if env and os.path.isfile(env):
        return env
    pin = json.load(open(os.path.join(STACK_DIR, "blender-pin.json")))
    cand = os.path.join(STACK_DIR, "vendor", f"blender-{pin['version']}-linux-x64", "blender")
    if os.path.isfile(cand):
        return cand
    return "blender"

def png_ok(path):
    try:
        with open(path, "rb") as f:
            head = f.read(24)
        if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
            return False
        w, h = struct.unpack(">II", head[16:24])
        return w > 0 and h > 0 and os.path.getsize(path) > 100
    except OSError:
        return False

def frame_path(out, n):
    return os.path.join(out, f"frame_{n:04d}.png")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scene", required=True)
    ap.add_argument("--tier", choices=sorted(TIER_CONFIG), required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, required=True)
    ap.add_argument("--chunk", type=int, default=8)
    ap.add_argument("--width", type=int)
    ap.add_argument("--height", type=int)
    ap.add_argument("--xvfb", action="store_true",
                    help="wrap Blender in xvfb-run (required on the owner's VM)")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    blender = find_blender()

    cfg = os.path.join(args.out, f"_tier_{args.tier}.py")
    body = TIER_CONFIG[args.tier]
    if args.width and args.height:
        body += f"\nbpy.context.scene.render.resolution_x = {args.width}\n"
        body += f"bpy.context.scene.render.resolution_y = {args.height}\n"
        body += "bpy.context.scene.render.resolution_percentage = 100\n"
    with open(cfg, "w") as f:
        f.write(body)

    state_path = os.path.join(args.out, "render_state.json")
    state = {"scene": os.path.abspath(args.scene), "tier": args.tier,
             "range": [args.start, args.end], "chunks": []}
    if os.path.exists(state_path):
        try:
            old = json.load(open(state_path))
            if old.get("scene") == state["scene"] and old.get("tier") == state["tier"]:
                state = old
        except Exception:
            pass

    total = args.end - args.start + 1
    done_before = sum(1 for n in range(args.start, args.end + 1) if png_ok(frame_path(args.out, n)))
    print(f"render: {args.tier} frames {args.start}-{args.end} "
          f"({done_before}/{total} already on disk, resuming)", flush=True)

    t_all = time.perf_counter()
    n = args.start
    while n <= args.end:
        chunk_end = min(n + args.chunk - 1, args.end)
        missing = [f for f in range(n, chunk_end + 1) if not png_ok(frame_path(args.out, f))]
        if not missing:
            print(f"render: chunk {n}-{chunk_end} complete on disk, skipped", flush=True)
            n = chunk_end + 1
            continue
        lo, hi = missing[0], missing[-1]
        cmd = []
        if args.xvfb:
            cmd += ["xvfb-run", "-a", "env", "-u", "PYTHONPATH"]
        cmd += [blender, "-b", args.scene, "-P", cfg,
                "-o", os.path.join(args.out, "frame_####"),
                "-F", "PNG", "-s", str(lo), "-e", str(hi), "-a"]
        print(f"render: chunk frames {lo}-{hi} via {args.tier}", flush=True)
        env = dict(os.environ)
        egl_lib = os.path.join(STACK_DIR, "vendor", "egl", "usr", "lib", "x86_64-linux-gnu")
        if os.path.isdir(egl_lib):
            # Headless EEVEE needs libEGL.so.1; bootstrap.sh stages a local
            # copy under vendor/egl on hosts that lack the system package.
            env["LD_LIBRARY_PATH"] = egl_lib + os.pathsep + env.get("LD_LIBRARY_PATH", "")
            env["__EGL_VENDOR_LIBRARY_DIRS"] = os.path.join(
                STACK_DIR, "vendor", "egl", "usr", "share", "glvnd", "egl_vendor.d")
            env.setdefault("LIBGL_ALWAYS_SOFTWARE", "1")
        t0 = time.perf_counter()
        rc = subprocess.run(cmd, env=env).returncode
        dt = time.perf_counter() - t0
        got = [f for f in missing if png_ok(frame_path(args.out, f))]
        state["chunks"].append({"frames": [lo, hi], "seconds": round(dt, 2),
                                "rc": rc, "produced": got})
        with open(state_path, "w") as f:
            json.dump(state, f, indent=2)
        if len(got) < len(missing):
            print(f"render: ERROR chunk {lo}-{hi} produced {len(got)}/{len(missing)} "
                  f"frames (blender rc={rc}). State saved; re-run to resume.", flush=True)
            sys.exit(1)
        print(f"render: chunk {lo}-{hi} done in {dt:.1f}s", flush=True)
        n = chunk_end + 1

    wall = time.perf_counter() - t_all
    done = sum(1 for i in range(args.start, args.end + 1) if png_ok(frame_path(args.out, i)))
    print(f"render: COMPLETE {done}/{total} frames, wall {wall:.1f}s "
          f"this run ({wall / max(total - done_before, 1):.2f}s per newly rendered frame)")
    if done != total:
        sys.exit(1)

if __name__ == "__main__":
    main()
