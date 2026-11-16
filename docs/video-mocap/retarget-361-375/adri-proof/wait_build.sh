#!/bin/bash
# Wait for a free Blender slot (same rules as adri-deform wait_slot_deform.sh:
# no blender process, no BLENDER-LOCK markers, MemAvailable > 3 GB, 2x free),
# then build the fixed-model v369 job GLB and verify it parses.
LOG=~/workspace/video-mocap/retarget-361-375/adri-proof/wait_build.log
: > "$LOG"
FREE=0
for i in $(seq 1 90); do
  B=$(pgrep -x blender | tr '\n' ' ')
  M=$(ls ~/workspace/BLENDER-LOCK/ 2>/dev/null | tr '\n' ' ')
  A=$(awk '/MemAvailable/{print $2}' /proc/meminfo)
  if [ -z "$B" ] && [ -z "$M" ] && [ "$A" -gt 3000000 ]; then
    FREE=$((FREE+1))
    echo "$(date '+%H:%M:%S') FREE $FREE/2 avail=${A}kB" | tee -a "$LOG"
    [ "$FREE" -ge 2 ] && break
  else
    FREE=0
    echo "$(date '+%H:%M:%S') BUSY b=[$B] lock=[$M] avail=${A}kB" | tee -a "$LOG"
  fi
  sleep 60
done
if [ "$FREE" -lt 2 ]; then echo TIMEOUT | tee -a "$LOG"; exit 1; fi
echo "SLOT_FREE $(date '+%H:%M:%S')" | tee -a "$LOG"
BL=~/workspace/blender/blender-5.2.0-linux-x64/blender
"$BL" -b --python ~/workspace/video-mocap/retarget-361-375/adri-proof/build_fixed_v369.py >> "$LOG" 2>&1
echo "BUILD rc=$?" | tee -a "$LOG"
python3 - << 'PY' | tee -a "$LOG"
import json, struct, os
p='/home/hatch/workspace/video-mocap/retarget-361-375/adri-proof/adri_v369_fixed.glb'
print('exists:', os.path.exists(p), 'size:', os.path.getsize(p) if os.path.exists(p) else '-')
with open(p,'rb') as f:
    f.read(12); clen,ctype=struct.unpack('<II',f.read(8)); js=json.loads(f.read(clen))
print('meshes:', [m.get('name') for m in js.get('meshes',[])])
print('animations:', [a.get('name') for a in js.get('animations',[])])
print('skins:', [(len(s['joints'])) for s in js.get('skins',[])])
PY
echo DONE | tee -a "$LOG"
