#!/bin/bash
# Lane 10 re-export check: import each served GLB in Blender 5.2, export a fresh
# GLB (no compression), then re-parse the export's animation JSON and compare
# against the source GLB's animation. Run AFTER the motion batch (one Blender
# job at a time).
export LD_LIBRARY_PATH=~/workspace/blender/blender-5.2.0-linux-x64/lib:$LD_LIBRARY_PATH
B=~/workspace/blender/blender-5.2.0-linux-x64/blender
W=~/workspace/lane10-work
for name in ryusan tobi; do
  echo "=== REEXPORT $name ==="
  $B -b --python $W/blender_reexport.py -- $W/audit/${name}_copy.glb $W/renders/${name}_reexport.glb > $W/renders/${name}_reexport.log 2>&1
  echo "exit=$?"; grep -E 'EXPORTED|Error|Traceback' $W/renders/${name}_reexport.log | head -5
  ls -la $W/renders/${name}_reexport.glb
done
python3 $W/glb_audit.py $W/renders/ryusan_reexport.glb $W/renders/tobi_reexport.glb > $W/renders/reexport_audit.txt 2>&1
python3 - <<'PY'
import json, re
txt = open('/home/hatch/workspace/lane10-work/renders/reexport_audit.txt').read()
# Print only animation summaries from the re-export audit
for m in re.finditer(r'"name": "(CMU[^"]*)",\s*"channels": (\d+)', txt):
    print('REEXPORT ANIM', m.group(1), 'channels', m.group(2))
for m in re.finditer(r'"in_min": \[\s*([0-9.\-]+)\s*\],\s*"in_max": \[\s*([0-9.\-]+)\s*\]', txt):
    pass
print('--- first/last time ranges per re-export (from detail) ---')
# simpler: parse each file directly
import struct
for name in ['ryusan', 'tobi']:
    data = open(f'/home/hatch/workspace/lane10-work/renders/{name}_reexport.glb','rb').read()
    clen, _ = struct.unpack('<II', data[12:20])
    j = json.loads(data[20:20+clen])
    for a in j.get('animations', []):
        acc = j['accessors']
        tmin = min(acc[s['input']].get('min', [0])[0] for s in a['samplers'])
        tmax = max(acc[s['input']].get('max', [0])[0] for s in a['samplers'])
        print(name, a.get('name'), 'channels', len(a['channels']), 'time', tmin, '..', tmax)
PY
echo "REEXPORT BATCH DONE"
