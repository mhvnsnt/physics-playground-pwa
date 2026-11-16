#!/bin/bash
# Worker A3 (adri-deform render): wait for a free Blender slot, claim it.
# Free = pgrep -x blender empty AND ~/workspace/BLENDER-LOCK/ empty
#        AND MemAvailable > 3 GB. Two consecutive free checks (60 s apart).
# On claim: writes BLENDER-LOCK/adri-deform-render (pid) + SLOT-CLAIMED, exits 0.
# One short line per check in wait_render_a3.log. Never kills anything.
W=/home/hatch/workspace/adri-deform-work
LOCKDIR=/home/hatch/workspace/BLENDER-LOCK
LOG=$W/wait_render_a3.log
mkdir -p "$LOCKDIR"
: > "$LOG"
free_check() {
  pgrep -x blender >/dev/null 2>&1 && return 1
  [ -n "$(ls -A "$LOCKDIR" 2>/dev/null)" ] && return 1
  AVAIL=$(awk '/^MemAvailable:/{print $2}' /proc/meminfo)
  [ "$AVAIL" -gt 3000000 ] || return 1
  return 0
}
CONSEC=0
N=0
while true; do
  N=$((N+1))
  AVAIL_MB=$(awk '/^MemAvailable:/{printf "%d", $2/1024}' /proc/meminfo)
  if free_check; then
    CONSEC=$((CONSEC+1))
    echo "$(date '+%F %T') check=$N FREE consec=$CONSEC avail=${AVAIL_MB}MB" >> "$LOG"
  else
    CONSEC=0
    BL=$(pgrep -x blender 2>/dev/null | tr '\n' ',' )
    LK=$(ls -A "$LOCKDIR" 2>/dev/null | tr '\n' ',')
    echo "$(date '+%F %T') check=$N BUSY blender=[${BL}] lock=[${LK}] avail=${AVAIL_MB}MB" >> "$LOG"
  fi
  if [ "$CONSEC" -ge 2 ]; then
    echo "$$" > "$LOCKDIR/adri-deform-render"
    sleep 1
    GOT=$(cat "$LOCKDIR/adri-deform-render" 2>/dev/null)
    if [ "$GOT" = "$$" ]; then
      echo "$(date '+%F %T') SLOT-CLAIMED pid=$$ avail=${AVAIL_MB}MB" >> "$LOG"
      echo "SLOT-CLAIMED pid=$$ avail=${AVAIL_MB}MB" > "$W/SLOT-CLAIMED"
      exit 0
    else
      echo "$(date '+%F %T') CLAIM-LOST got=$GOT want=$$" >> "$LOG"
      exit 3
    fi
  fi
  sleep 60
done
