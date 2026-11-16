#!/usr/bin/env python3
# Inspect the baked v301 action structure + key counts + sample values.
import bpy, sys
path = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.open_mainfile(filepath=path)
for a in bpy.data.actions:
    print('PROBE_ACTION', a.name, 'layers=', len(getattr(a, 'layers', [])), flush=True)
    for li, layer in enumerate(getattr(a, 'layers', [])):
        print('  LAYER', li, 'strips=', len(layer.strips), flush=True)
        for si, strip in enumerate(layer.strips):
            print('  STRIP', si, 'type=', strip.type, flush=True)
            cb = getattr(strip, 'channelbag', None)
            if callable(cb):
                try:
                    cb = cb()
                except Exception as e:
                    print('    channelbag() FAIL', e, flush=True)
                    continue
            if cb is None:
                print('    channelbag=None', flush=True)
                continue
            print('    fcurves=', len(cb.fcurves), flush=True)
            # sample: first body bone + first face bone fcurves
            shown = 0
            for fc in cb.fcurves:
                if shown >= 6:
                    break
                if 'upper_arm' in fc.data_path or 'thigh' in fc.data_path or 'brow' in fc.data_path.lower() or 'mouth' in fc.data_path.lower():
                    pts = [(round(k.co.x, 1), round(k.co.y, 3)) for k in fc.keyframe_points[:4]]
                    print('    FC', fc.data_path, 'keys=', len(fc.keyframe_points), 'first_pts=', pts, flush=True)
                    shown += 1
    # totals via slots
    print('  slots=', len(getattr(a, 'slots', [])), flush=True)
print('PROBE_DONE', flush=True)
