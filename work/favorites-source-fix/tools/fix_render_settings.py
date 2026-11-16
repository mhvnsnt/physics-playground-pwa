#!/usr/bin/env python3
# Fix STORED render settings in a work blend (run inside Blender):
# Cycles device GPU -> CPU, denoiser -> OpenImageDenoise,
# use_compositing/use_sequencer -> False.
# Why: DAZ originals store device=GPU + denoiser=2 (invalid in 5.2) +
# use_compositing=True. The compositor (empty node tree) inits the GPU/EGL
# backend at render start and aborts with "Couldn't open libEGL.so.1" on
# this GPU-less box (bisected 2026-11-06: compositing ON aborts, OFF
# renders; runtime device/denoiser sets alone do NOT fix it).
# Usage: blender -b --python fix_render_settings.py -- <blend>
import bpy, sys
path = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.open_mainfile(filepath=path)
sc = bpy.context.scene
print('FIX before: device=', sc.cycles.device, 'denoiser=', sc.cycles.denoiser,
      'compositing=', sc.render.use_compositing,
      'sequencer=', sc.render.use_sequencer, flush=True)
sc.cycles.device = 'CPU'
try:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception as e:
    print('FIX denoiser fail', e, flush=True)
sc.render.use_compositing = False
sc.render.use_sequencer = False
print('FIX after: device=', sc.cycles.device, 'denoiser=', sc.cycles.denoiser,
      'compositing=', sc.render.use_compositing,
      'sequencer=', sc.render.use_sequencer, flush=True)
bpy.ops.wm.save_mainfile(filepath=path)
print('FIX_SAVED', path, flush=True)
