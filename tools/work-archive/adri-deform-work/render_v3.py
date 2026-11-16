"""Render probe/full frames from adri_deform_work3.blend (no saves).
Steps before rendering (metadata only, no pixel loads, no unpack):
 - file-based images with max(size) > 1024 are repointed at the tex/ copy
   (same basename) when one exists; packed images are left alone (v1's
   scale already capped packed data to <=1024 — a packed+big count is
   printed as a warning, those would load full-res at render).
 - compositor is left as saved unless --no-comp is passed (in-memory only).
Render env must be noegl (env -u LD_LIBRARY_PATH): the local libEGL stub
crashes Cycles at render start (EGL_BAD_PARAMETER x4, probe.log/cli84.log);
the noegl run reached image loading (cli84_noegl.log).
Usage: blender -b -t 2 -noaudio --python render_v3.py -- <blend> <outdir>
  <f1> <f2> ... [--no-comp]
Skips frames already on disk (>1000 bytes). Prints RENDERED per frame."""
import bpy, sys, os

argv = sys.argv[sys.argv.index("--") + 1:]
blend, outdir = argv[0], argv[1]
frames = []
no_comp = False
for a in argv[2:]:
    if a == "--no-comp":
        no_comp = True
    else:
        frames.append(int(a))
os.makedirs(outdir, exist_ok=True)
W = "/home/hatch/workspace/adri-deform-work"
TEXDIR = os.path.join(W, "tex")

bpy.ops.wm.open_mainfile(filepath=blend)
scene = bpy.context.scene
# image repoint (metadata only)
n_repoint = n_packed_big = n_missing = 0
for img in list(bpy.data.images):
    try:
        packed = img.packed_file is not None
        big = max(img.size[0], img.size[1]) > 1024
        if packed and big:
            n_packed_big += 1
            print("IMG_WARN packed+big", repr(img.name), img.size[:])
            continue
        if (not packed) and big:
            src = bpy.path.abspath(img.filepath) if img.filepath else ""
            base = os.path.basename(src)
            dst = os.path.join(TEXDIR, base)
            if os.path.exists(dst):
                img.filepath = dst
                n_repoint += 1
            else:
                n_missing += 1
                print("IMG_TEX_MISSING", repr(img.name), img.size[:], repr(src)[:80])
    except Exception as e:
        print("IMG_FAIL", img.name, repr(e))
print("IMG_REPOINT file_big->tex", n_repoint, "packed_big_warn", n_packed_big,
      "tex_missing", n_missing)
if no_comp:
    scene.render.use_compositing = False
    print("COMPOSITOR_OFF (in-memory only)")
print("RENDER_SETTINGS engine", scene.render.engine, "samples",
      scene.cycles.samples, "denoise", scene.cycles.use_denoising,
      "compositing", scene.render.use_compositing,
      "res", scene.render.resolution_x, scene.render.resolution_y)
done = 0
for fr in sorted(set(frames)):
    out = os.path.join(outdir, f"f{fr:04d}.png")
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        done += 1
        print("RENDER_SKIP", fr)
        continue
    scene.frame_set(fr)
    scene.render.filepath = os.path.join(outdir, f"f{fr:04d}")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", fr)
print("RENDER_DONE skipped_existing", done, "rendered", len(frames) - done)
