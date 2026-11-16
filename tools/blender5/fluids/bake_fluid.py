"""Physique Lab fluid stack — bake + render (Mantaflow FLIP).

Opens a scene built by fluid_setup.py, bakes the fluid cache, renders a
short frame range to a PNG sequence, and (when ffmpeg is on PATH) encodes
an MP4 proof clip. This is the one-command bake+export step of the fluid
workflow: setup -> bake -> mesh sequence -> render.

Run:
  blender -b fluids_pour.blend --python tools/blender5/fluids/bake_fluid.py -- \
      --frames 24 60 --outdir renders/pour --mp4 pour_bake.mp4

Notes:
  - The fluid cache lives next to the .blend (fluid_cache_<preset>/); a
    finished bake makes re-renders cheap. Delete the cache to re-bake.
  - Whitewater/foam is a BAKE-side option of the solver (domain setting
    use_whitewater) — see presets.json notes; it is not part of the PWA's
    runtime XPBD tier and is never faked there.
"""
import argparse
import os
import subprocess
import sys

import bpy


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--frames", nargs=2, type=int, default=[24, 60])
    p.add_argument("--outdir", default="renders")
    p.add_argument("--mp4", default="")
    p.add_argument("--res-x", type=int, default=480)
    p.add_argument("--res-y", type=int, default=360)
    p.add_argument("--no-bake", action="store_true",
                   help="render only (cache must already exist)")
    return p.parse_args(argv)


def bake():
    # select the domain so the fluid bake operator has its context
    domain = next((o for o in bpy.context.scene.objects
                   if any(m.type == "FLUID" and m.fluid_type == "DOMAIN"
                          for m in o.modifiers)), None)
    if domain is None:
        raise RuntimeError("no fluid DOMAIN in scene — run fluid_setup.py")
    bpy.context.view_layer.objects.active = domain
    domain.select_set(True)
    bpy.ops.fluid.bake_all()
    print("bake_fluid: bake complete")


def render(args):
    scene = bpy.context.scene
    # Cycles CPU at low samples renders anywhere (no GPU dependency)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 16
    scene.cycles.device = "CPU"
    scene.render.resolution_x = args.res_x
    scene.render.resolution_y = args.res_y
    scene.render.image_settings.file_format = "PNG"
    os.makedirs(args.outdir, exist_ok=True)
    start, end = args.frames
    written = []
    for f in range(start, end + 1):
        scene.frame_set(f)
        path = os.path.join(args.outdir, "frame_%04d.png" % f)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        written.append(path)
        print("bake_fluid: rendered", path)
    return written


def encode_mp4(frames_dir, mp4, fps=24, start=1):
    if not mp4:
        return None
    import shutil
    if not shutil.which("ffmpeg"):
        print("bake_fluid: ffmpeg not on PATH — PNG sequence kept, no MP4")
        return None
    cmd = ["ffmpeg", "-y", "-framerate", str(fps),
           "-start_number", str(start),
           "-i", os.path.join(frames_dir, "frame_%04d.png"),
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", mp4]
    rc = subprocess.call(cmd)
    print("bake_fluid: ffmpeg rc", rc, "->", mp4)
    return mp4 if rc == 0 else None


def main():
    args = parse_args()
    if not args.no_bake:
        bake()
    frames = render(args)
    mp4 = encode_mp4(args.outdir, args.mp4, start=args.frames[0])
    print("bake_fluid: DONE frames=%d mp4=%s" % (len(frames), mp4))


if __name__ == "__main__":
    main()
