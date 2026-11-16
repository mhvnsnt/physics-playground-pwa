#!/bin/bash
# Tight slot watcher: poll every 10s (max ~25 min). Launch fix the instant
# no Blender runs AND MemAvailable > 3.5 GB.
for i in $(seq 1 150); do
  if ! pgrep -x blender >/dev/null; then
    avail=$(awk '/MemAvailable/{print $2}' /proc/meminfo)
    echo "SLOT_FREE avail=${avail}KB try=$i $(date +%H:%M:%S)"
    if [ "$avail" -gt 3500000 ]; then
      env -u LD_LIBRARY_PATH ~/workspace/blender/blender-5.2.0-linux-x64/blender -b -t 1 -noaudio --python ~/workspace/adri-deform-work/fix_v1.py > ~/workspace/adri-deform-work/fix.log 2>&1
      echo "BLENDER_EXIT:$?"
      grep -E "REPOINTED|PROP_MODS|PINRING|BAKE_DONE|DISP|FIX_DONE|bake: frame|Error|Traceback|AssertionError|Killed" ~/workspace/adri-deform-work/fix.log | head -40
      cat ~/workspace/adri-deform-work/MEASURE3.json 2>/dev/null
      exit 0
    fi
  fi
  sleep 10
done
echo STILL_BUSY_OR_LOW_RAM
