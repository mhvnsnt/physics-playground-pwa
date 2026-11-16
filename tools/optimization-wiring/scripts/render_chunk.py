"""render_chunk.py — chunked, resume-safe Blender render (run INSIDE Blender).

Fixes the three measured render failure modes on this VM:
  1. libEGL abort (exit 134): caller must set LD_LIBRARY_PATH to a dir
     containing libEGL.so.1 (symlink to the system libEGL_mesa) plus the
     Blender lib dir. This script does not install system libraries.
  2. Grease-pencil GPU context: GREASEPENCIL objects are hidden in memory
     only (never saved back over the original blend).
  3. OOM / restart loss: renders only missing frames, in a bounded time
     budget (default 25 min), so a later run resumes instead of restarting.

Usage (from Blender):
  blender -b <blend> --python render_chunk.py -- \
      --outdir <dir> --frames 1,4,7,... --samples 32 --budget-min 25

Frames are written as fNNNN.png. A frame already present in --outdir is
skipped. CPU Cycles only on this GPU-less VM; the GPU variant lives in
gpu/render_on_gpu.py and falls back to CPU when no CUDA device exists.
"""
import argparse
import os
import sys
import time


def missing_frames(wanted, outdir):
    """Pure function: which wanted frames are not yet rendered. Testable
    without Blender (no bpy import here)."""
    have = set()
    if os.path.isdir(outdir):
        for fn in os.listdir(outdir):
            if fn.startswith("f") and fn.endswith(".png"):
                try:
                    have.add(int(fn[1:-4]))
                except ValueError:
                    continue
    return [f for f in wanted if f not in have]


def parse_args(argv):
    p = argparse.ArgumentParser(description="Chunked resume-safe Blender render")
    p.add_argument("--outdir", required=True)
    p.add_argument("--frames", required=True,
                   help="comma-separated frame numbers, e.g. 1,4,7")
    p.add_argument("--samples", type=int, default=32)
    p.add_argument("--budget-min", type=float, default=25.0)
    p.add_argument("--width", type=int, default=0, help="0 = keep scene value")
    p.add_argument("--height", type=int, default=0, help="0 = keep scene value")
    return p.parse_args(argv)


def main(argv):
    import bpy  # only inside Blender; never imported at module import time

    args = parse_args(argv)
    os.makedirs(args.outdir, exist_ok=True)
    wanted = [int(x) for x in args.frames.split(",") if x.strip()]
    todo = missing_frames(wanted, args.outdir)
    print(f"render_chunk: wanted={len(wanted)} missing={len(todo)}")
    if not todo:
        print("render_chunk: nothing to do")
        return 0
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = args.samples
    sc.cycles.use_denoising = True
    if args.width:
        sc.render.resolution_x = args.width
    if args.height:
        sc.render.resolution_y = args.height
    # Hide grease-pencil objects in memory only: they force a GPU context
    # and trigger the post-restart libEGL abort. Original file untouched.
    for obj in bpy.data.objects:
        if obj.type == "GREASEPENCIL":
            obj.hide_render = True
    deadline = time.time() + args.budget_min * 60.0
    done = 0
    for frame in todo:
        if time.time() > deadline and done > 0:
            print(f"render_chunk: budget reached after {done} frames; "
                  f"{len(todo) - done} remain for the next chunk")
            break
        sc.frame_set(frame)
        sc.render.filepath = os.path.join(args.outdir, f"f{frame:04d}.png")
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"FRAME {frame} SECONDS {time.time() - t0:.1f} "
              f"OUT {sc.render.filepath}")
        done += 1
    print(f"render_chunk: done={done} remaining={len(todo) - done}")
    return 0


if __name__ == "__main__":
    # Blender passes its own argv; ours follow the "--" separator.
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    sys.exit(main(argv))
