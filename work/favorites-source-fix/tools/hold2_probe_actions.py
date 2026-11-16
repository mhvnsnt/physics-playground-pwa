#!/usr/bin/env python3
# Fixed action probe (Blender 5.2 layered actions: channelbag is a callable).
import bpy, json, sys
def action_fcurves(a):
    try:
        return len(a.fcurves)
    except AttributeError:
        pass
    n = 0
    for layer in getattr(a, 'layers', []):
        for strip in layer.strips:
            cb = getattr(strip, 'channelbag', None)
            if cb is None:
                continue
            if callable(cb):
                try:
                    cb = cb()
                except Exception:
                    continue
            if cb is None:
                continue
            try:
                n += len(cb.fcurves)
            except Exception:
                continue
    return n
def action_range(a):
    try:
        return [round(v, 1) for v in a.frame_range]
    except Exception:
        return [0.0, 0.0]
out = {}
for path in sys.argv[sys.argv.index('--') + 1:]:
    bpy.ops.wm.open_mainfile(filepath=path)
    out[path] = [{'name': a.name, 'fcurves': action_fcurves(a),
                  'range': action_range(a)} for a in bpy.data.actions]
print('ACTIONS_PROBE', json.dumps(out))
