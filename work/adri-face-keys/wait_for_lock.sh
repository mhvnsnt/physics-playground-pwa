#!/bin/bash
# Wait for my turn on the Blender lock, then claim it for the Adri probe.
# My turn = HOLDER.txt reads FREE + no Blender running + the Daldri side-view
# still is done (its PNG exists) OR the lock has sat FREE for 30 min with no
# side-view PNG and no Blender (side-view job stalled — take the lock and say
# so in the report). Also requires >=900 MB RAM available.
# Prints GO when the lock is claimed, TIMEOUT after ~6 h.
LOCKDIR="$HOME/workspace/BLENDER-LOCK"
HOLDER="$LOCKDIR/HOLDER.txt"
SIDE_PNG="$HOME/workspace/daldri-work/textured-showcase/daldri_fullbody_side_noclothes.png"
FREE_SINCE=0
for i in $(seq 1 360); do
  if ! pgrep -x blender >/dev/null 2>&1; then
    if grep -qi "^FREE" "$HOLDER" 2>/dev/null; then
      AVAIL=$(free -m | awk '/^Mem:/ {print $7}')
      if [ "$AVAIL" -lt 900 ]; then
        echo "iter $i: lock FREE, no blender, but RAM only ${AVAIL} MB (need >=900). Waiting."
      elif [ -f "$SIDE_PNG" ]; then
        echo "GO: lock FREE, no blender, RAM ${AVAIL} MB, side-view PNG exists."
        printf 'HELD — adri-face-keys probe (agent) since %s. Adri face-keys probe + cycle render. Release to FREE when done.\n' "$(date '+%Y-%m-%d ~%H:%M %Z')" > "$HOLDER"
        head -1 "$HOLDER"
        exit 0
      else
        NOW=$(date +%s)
        if [ "$FREE_SINCE" -eq 0 ]; then FREE_SINCE=$NOW; fi
        ELAPSED=$((NOW - FREE_SINCE))
        if [ "$ELAPSED" -ge 1800 ]; then
          echo "GO (stale side view): lock FREE for ${ELAPSED}s, no blender, RAM ${AVAIL} MB, still no side-view PNG — side-view job has stalled, taking the lock."
          printf 'HELD — adri-face-keys probe (agent) since %s. Adri face-keys probe + cycle render. (Side-view PNG still missing after 30 min FREE — side view stalled.) Release to FREE when done.\n' "$(date '+%Y-%m-%d ~%H:%M %Z')" > "$HOLDER"
          head -1 "$HOLDER"
          exit 0
        fi
        echo "iter $i: lock FREE, no blender, RAM ${AVAIL} MB, but no side-view PNG yet (FREE for ${ELAPSED}s; side view goes first). Waiting."
      fi
    else
      FREE_SINCE=0
      echo "iter $i: HOLDER still says: $(head -1 "$HOLDER" 2>/dev/null)"
    fi
  else
    FREE_SINCE=0
    echo "iter $i: blender still running: $(pgrep -x blender | tr '\n' ' ')"
  fi
  sleep 60
done
echo "TIMEOUT after ~6 h."
pgrep -x blender; free -m | head -2; head -2 "$HOLDER"
exit 1
