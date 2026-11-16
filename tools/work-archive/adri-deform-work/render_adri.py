"""Render adri_deform_work.blend frames 1-240, skipping frames already on disk.
Usage: blender -b --python render_adri.py -- <work.blend> <frames_dir>
Cycles CPU, settings already in the blend (32 samples, denoise, 960x540)."""
import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:]
blend, fdir = argv[0], argv[1]
os.makedirs(fdir, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend)
scene = bpy.context.scene
scene.render.filepath = os.path.join(fdir, "f")
done = 0
for fr in range(scene.frame_start, scene.frame_end + 1):
    out = os.path.join(fdir, f"f{fr:04d}.png")
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        done += 1
        continue
    scene.frame_set(fr)
    scene.render.filepath = os.path.join(fdir, f"f{fr:04d}")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", fr)
print("RENDER_DONE skipped_existing", done)
