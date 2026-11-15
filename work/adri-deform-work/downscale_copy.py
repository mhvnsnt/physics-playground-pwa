#!/usr/bin/env python3
"""A3: build a RENDER COPY of adri_deform_work5.blend with packed images
downscaled to 512 (one image at a time: load, scale, re-pack, next).
File-based big images are repointed (metadata only) at tex/ copies,
same as render_v3.py. The source blend is NEVER touched; output is a
new .blend saved uncompressed. Progress goes to a file with flush after
every line (buffered stdout does not survive SIGKILL).
Usage: blender -b -noaudio --python downscale_copy.py -- <src> <dst> [max]
Writes: downscale_progress.txt next to this script; prints DOWNSCALE_DONE.
"""
import bpy
import os
import resource
import sys

W = "/home/hatch/workspace/adri-deform-work"
PROG = os.path.join(W, "downscale_progress.txt")


def log(msg):
    with open(PROG, "a") as f:
        f.write(msg + "\n")
        f.flush()
    print(msg, flush=True)


def rss_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024


argv = sys.argv[sys.argv.index("--") + 1:]
src, dst = argv[0], argv[1]
maxdim = int(argv[2]) if len(argv) > 2 else 512
TEXDIR = os.path.join(W, "tex")

open(PROG, "w").close()
log("DOWNSCALE_START src=%s dst=%s max=%d rss=%dMB" % (src, dst, maxdim, rss_mb()))
bpy.ops.wm.open_mainfile(filepath=src)
log("OPENED rss=%dMB images=%d" % (rss_mb(), len(bpy.data.images)))

n_scaled = n_repoint = n_skip = n_fail = 0
for img in list(bpy.data.images):
    try:
        w, h = img.size[0], img.size[1]
        packed = img.packed_file is not None
        big = max(w, h) > maxdim
        if packed and big:
            nw = max(1, int(w * maxdim / max(w, h)))
            nh = max(1, int(h * maxdim / max(w, h)))
            img.scale(nw, nh)
            img.pack()
            n_scaled += 1
            log("SCALED %r %dx%d -> %dx%d rss=%dMB" % (img.name, w, h, nw, nh, rss_mb()))
        elif (not packed) and max(w, h) > 1024:
            base = os.path.basename(bpy.path.abspath(img.filepath)) if img.filepath else ""
            cand = os.path.join(TEXDIR, base)
            if base and os.path.exists(cand):
                img.filepath = cand
                n_repoint += 1
                log("REPOINT %r -> tex/%s" % (img.name, base))
            else:
                n_skip += 1
                log("REPOINT_SKIP %r %dx%d src=%r" % (img.name, w, h, img.filepath[:60]))
        else:
            n_skip += 1
    except Exception as e:
        n_fail += 1
        log("IMG_FAIL %r %r rss=%dMB" % (img.name, e, rss_mb()))

log("SUMMARY scaled=%d repointed=%d skipped=%d failed=%d rss=%dMB"
    % (n_scaled, n_repoint, n_skip, n_fail, rss_mb()))
# keep render settings visible for the log
sc = bpy.context.scene
log("SCENE engine=%s samples=%s denoise=%s res=%dx%d comp=%s"
    % (sc.render.engine, getattr(sc.cycles, "samples", "?"),
       getattr(sc.cycles, "use_denoising", "?"),
       sc.render.resolution_x, sc.render.resolution_y,
       sc.render.use_compositing))
bpy.ops.wm.save_as_mainfile(filepath=dst, compress=False)
log("SAVED dst=%s bytes=%d rss=%dMB" % (dst, os.path.getsize(dst), rss_mb()))
log("DOWNSCALE_DONE scaled=%d repointed=%d failed=%d" % (n_scaled, n_repoint, n_fail))
