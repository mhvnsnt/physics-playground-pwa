"""Probe stills from the work blend: argv blend, outdir, frames..."""
import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:]
blend, outdir = argv[0], argv[1]
frames = [int(x) for x in argv[2:]]
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend)
scene = bpy.context.scene
for fr in frames:
    out = os.path.join(outdir, f"probe_{fr:04d}.png")
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        print("PROBE_SKIP", fr); continue
    scene.frame_set(fr)
    scene.render.filepath = os.path.join(outdir, f"probe_{fr:04d}")
    bpy.ops.render.render(write_still=True)
    print("PROBE_DONE", fr)
