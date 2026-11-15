#!/bin/bash
# Wait for a genuinely quiet window, then run fix_v2.py once.
for i in $(seq 1 80); do
  if ! pgrep -x blender >/dev/null; then
    avail=$(awk '/MemAvailable/{print $2}' /proc/meminfo)
    echo "SLOT_CHECK try=$i avail=${avail}KB $(date +%H:%M:%S)"
    if [ "$avail" -gt 3000000 ]; then
      echo "SLOT_FREE avail=${avail}KB try=$i $(date +%H:%M:%S)"
      env -u LD_LIBRARY_PATH ~/workspace/blender/blender-5.2.0-linux-x64/blender -b -t 1 -noaudio --python ~/workspace/adri-deform-work/fix_v2.py > ~/workspace/adri-deform-work/fix2.log 2>&1
      echo "BLENDER_EXIT:$?"
      grep -E "IMG_INVENTORY|PROP_MODS|PINRING|BAKE_DONE|DISP|FIX_DONE|Traceback|AssertionError|Error" ~/workspace/adri-deform-work/fix2.log | grep -v "Unable to pack" | tail -25
      cat ~/workspace/adri-deform-work/MEASURE3.json 2>/dev/null
      ls -lh ~/workspace/adri-deform-work/adri_deform_work3.blend 2>/dev/null
      exit 0
    fi
  fi
  sleep 30
done
echo STILL_BUSY_AFTER_40MIN
