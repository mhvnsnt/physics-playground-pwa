#!/usr/bin/env python3
# Print stored render/Cycles settings of a blend (no render).
import bpy, sys
path = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.open_mainfile(filepath=path)
sc = bpy.context.scene
print('PROBE engine=', sc.render.engine, 'device=', sc.cycles.device,
      'denoiser=', sc.cycles.denoiser,
      'use_denoising=', sc.cycles.use_denoising, flush=True)
print('PROBE scenes=', [s.name for s in bpy.data.scenes], flush=True)
print('PROBE_DONE', flush=True)
