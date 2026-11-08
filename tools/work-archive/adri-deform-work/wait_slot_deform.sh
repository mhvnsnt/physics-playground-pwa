#!/bin/bash
# wait_slot_deform.sh — wait for a genuinely free Blender slot for the
# Adri deform fix (Worker A). One short line per check, sleep 60.
# Free = ALL of: no blender (exact-name pgrep) AND no markers in
# ~/workspace/BLENDER-LOCK/ AND no qhala-lane driver
# (render_153_chunks.sh) AND MemAvailable > 3 GB.
# Two consecutive free checks required. Exits 0 SLOT_FREE, 1 TIMEOUT.
# The driver-pattern string lives ONLY in this file, never on an invoking
# command line (phantom-driver bug: a shell whose cmdline contains the
# pattern would match its own pgrep -f).
LOG=~/workspace/adri-deform-work/wait_slot_deform.log
: > "$LOG"
FREE=0
for i in $(seq 1 300); do
  B=$(pgrep -x blender | tr '\n' ' ')
  D=$(pgrep -f render_153_chunks.sh | tr '\n' ' ')
  M=$(ls ~/workspace/BLENDER-LOCK/ 2>/dev/null | tr '\n' ' ')
  A=$(awk '/MemAvailable/{print $2}' /proc/meminfo)
  if [ -z "$B" ] && [ -z "$D" ] && [ -z "$M" ] && [ "$A" -gt 3000000 ]; then
    FREE=$((FREE+1))
    echo "$(date '+%H:%M:%S') FREE $FREE/2 avail=${A}kB" | tee -a "$LOG"
    if [ "$FREE" -ge 2 ]; then echo SLOT_FREE | tee -a "$LOG"; exit 0; fi
  else
    FREE=0
    echo "$(date '+%H:%M:%S') BUSY b=[$B] d=[$D] lock=[$M] avail=${A}kB" | tee -a "$LOG"
  fi
  sleep 60
done
echo TIMEOUT | tee -a "$LOG"
exit 1
