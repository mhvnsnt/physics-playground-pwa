#!/usr/bin/env python3
"""Sequential Blender rendering on a 7.7 GB, no-GPU VM. ONE job at a time.

Usage:
  render_sequential.py lock     # acquire the single-render lock (fails if held)
  render_sequential.py unlock   # release it
  render_sequential.py cmd --blend X.blend --script render.py [--preview]
      # print the Cycles CPU Lower-Memory command for that job
  render_sequential.py resume --frames-dir DIR --pattern 'frame_%04d.png'
      # print the highest verified frame number present on disk

Rules enforced by convention + lockfile (the caller must hold the lock
while Blender runs; a second caller exits non-zero instead of starting):
- Cycles, CPU, Lower Memory preset, tile 512.
- Preview: 50% resolution, 16-32 samples. Final samples only after preview passes.
- Frames sequential, each saved immediately, resume from last verified frame.
- Never load multiple copies of the same character; downscale oversized
  textures in a light working copy; originals untouched.
- Eevee/Workbench fail headless here (EGL, no GPU). Untextured/flat renders
  are NEVER proof — textures stay on.
"""
import os
import re
import sys
from pathlib import Path

LOCK = Path(os.environ.get("PIPELINE_RENDER_LOCK",
                           "/tmp/production-pipeline-render.lock"))
BLENDER = Path.home() / "workspace/blender/blender-5.2.0-linux-x64/blender"


def lock(_args=None):
    try:
        fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, str(os.getpid()).encode())
        os.close(fd)
        print(f"lock acquired: {LOCK}")
        return 0
    except FileExistsError:
        print(f"REFUSED: another render holds the lock: {LOCK} "
              f"(pid {LOCK.read_text().strip() if LOCK.exists() else '?'}) "
              "- wait for it, do not start a second Blender job.",
              file=sys.stderr)
        return 1


def unlock(_args=None):
    try:
        LOCK.unlink()
        print("lock released")
    except FileNotFoundError:
        print("no lock held")
    return 0


def cmd(args):
    blend = script = None
    preview = "--preview" in args
    for i, a in enumerate(args):
        if a == "--blend":
            blend = args[i + 1]
        if a == "--script":
            script = args[i + 1]
    if not blend or not script:
        print("usage: cmd --blend X.blend --script render.py [--preview]",
              file=sys.stderr)
        return 2
    # The render script itself must set: engine CYCLES, device CPU,
    # Cycles preset Lower Memory (use_preview / use_adaptive_sampling off,
    # tile 512 via render.tile_x/tile_y), resolution_percentage 50 + samples
    # 16-32 for previews, full resolution + final samples only after preview.
    print(" ".join([str(BLENDER), "--background", blend, "--python", script,
                    "--", "preview" if preview else "final"]))
    print("# Caller MUST hold the lock (render_sequential.py lock) while "
          "this runs, and must save each frame immediately.")
    return 0


def resume(args):
    d = pat = None
    for i, a in enumerate(args):
        if a == "--frames-dir":
            d = Path(args[i + 1])
        if a == "--pattern":
            pat = args[i + 1]
    if not d or not pat:
        print("usage: resume --frames-dir DIR --pattern 'frame_%04d.png'",
              file=sys.stderr)
        return 2
    # Convert a printf-style pattern to a regex for the numeric field.
    rx = re.compile("^" + re.escape(pat).replace(r"\%04d", r"(\d+)") + "$")
    nums = []
    for f in d.iterdir():
        m = rx.match(f.name)
        if m and f.stat().st_size > 0:
            nums.append(int(m.group(1)))
    print(f"last verified frame: {max(nums) if nums else 0} "
          f"(resume from next frame; {len(nums)} non-empty frames on disk)")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        raise SystemExit(2)
    fn = {"lock": lock, "unlock": unlock, "cmd": cmd,
          "resume": resume}[sys.argv[1]]
    raise SystemExit(fn(sys.argv[2:]))
