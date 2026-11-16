# Ann working-copy builder: open the source copy, scale every image >1024px
# down to 1024, save as a WORKING COPY (original untouched). This lowers peak
# render memory: the render run then never loads a 4096-px texture.
# Usage: blender -b --python blender_downscale.py -- <in.blend> <out.blend>
import bpy, sys, os
inp = sys.argv[sys.argv.index('--')+1]
outp = sys.argv[sys.argv.index('--')+2]
try:
    bpy.ops.wm.open_mainfile(filepath=inp)
except Exception as e:
    print('OPEN-ERROR (continuing):', e, flush=True)
n = 0
for im in bpy.data.images:
    try:
        if im.size[0] > 1024 or im.size[1] > 1024:
            print('SCALE', im.name, list(im.size), flush=True)
            im.scale(1024, 1024)
            n += 1
    except Exception as e:
        print('SCALE-FAIL', im.name, e, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=outp)
print('SAVED', outp, os.path.getsize(outp), 'images scaled:', n, flush=True)
