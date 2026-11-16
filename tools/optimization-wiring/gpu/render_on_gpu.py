"""render_on_gpu.py — Blender render that uses a GPU when one exists and
falls back to CPU otherwise. Run INSIDE Blender (Kaggle/Colab notebook or
local). It never assumes a GPU: it checks cycles device availability and
prints the device actually used, so the log proves which path ran.

Usage (Blender):
  blender -b <blend> --python render_on_gpu.py -- \
      --outdir <dir> --frames 1,4,7 --samples 32
Frames already present in --outdir are skipped (resume-safe). Grease-pencil
objects are hidden in memory only. Original blend never overwritten.
"""
import argparse
import os
import sys


def missing_frames(wanted, outdir):
    have = set()
    if os.path.isdir(outdir):
        for fn in os.listdir(outdir):
            if fn.startswith("f") and fn.endswith(".png"):
                try:
                    have.add(int(fn[1:-4]))
                except ValueError:
                    continue
    return [f for f in wanted if f not in have]


def main(argv):
    import bpy

    p = argparse.ArgumentParser(description="GPU-or-CPU Blender render")
    p.add_argument("--outdir", required=True)
    p.add_argument("--frames", required=True)
    p.add_argument("--samples", type=int, default=32)
    args = p.parse_args(argv)
    os.makedirs(args.outdir, exist_ok=True)
    wanted = [int(x) for x in args.frames.split(",") if x.strip()]
    todo = missing_frames(wanted, args.outdir)
    print(f"render_on_gpu: wanted={len(wanted)} missing={len(todo)}")
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = args.samples
    sc.cycles.use_denoising = True
    device = "CPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "CUDA"
        prefs.get_devices()
        gpu_devices = [d for d in prefs.devices if d.type == "CUDA"]
        if gpu_devices:
            for d in gpu_devices:
                d.use = True
            sc.cycles.device = "GPU"
            device = "GPU"
            print(f"render_on_gpu: using GPU devices "
                  f"{[d.name for d in gpu_devices]}")
    except Exception as exc:  # noqa: BLE001 — fallback must never crash
        print(f"render_on_gpu: GPU unavailable ({exc}); using CPU")
    if device == "CPU":
        sc.cycles.device = "CPU"
        print("render_on_gpu: using CPU (fallback)")
    for obj in bpy.data.objects:
        if obj.type == "GREASEPENCIL":
            obj.hide_render = True
    for frame in todo:
        sc.frame_set(frame)
        sc.render.filepath = os.path.join(args.outdir, f"f{frame:04d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"FRAME {frame} DEVICE {device} OUT {sc.render.filepath}")
    print(f"render_on_gpu: done device={device} rendered={len(todo)}")
    return 0


if __name__ == "__main__":
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    sys.exit(main(argv))
