#!/usr/bin/env bash
# monitor.sh — the finisher's shepherd loop. Waits for the w-phase to end
# (all 7 w-processes exited), launches the 8 tiles, relaunches any dead
# tile/gaze/cheek until all outputs exist, then runs the finish chain.
W=~/workspace/_mouth-tongue-physics-20261109/work
cd $W
log() { echo "[monitor $(date -u +%H:%M:%S)] $*" >> fin/monitor.log; }
log "monitor start"
# Phase 1: wait for w-phase processes to exit naturally
while pgrep -f "pass6_cache_w[0-9]" > /dev/null || pgrep -f "render_data_rebuilt6.json probes/pass6_cache.json" > /dev/null; do
  sleep 60
done
log "w-phase done; launching tiles"
bash fin/launch_tiles.sh >> fin/monitor.log 2>&1
# Phase 2: shepherd tiles + gaze + cheek to completion
while true; do
  st=$(python3 - << 'PY'
import json, os, glob
seen = set()
for f in glob.glob('probes/pass6_cache*.json'):
    try: seen |= set(int(k) for k in json.load(open(f)))
    except Exception: pass
print(len(seen), os.path.exists('probes/gaze_report.json'),
      os.path.exists('probes/cheek_report.json'))
PY
)
  log "state: $st"
  set -- $st
  if [ "$1" -ge 158 ] && [ "$2" = "True" ] && [ "$3" = "True" ]; then break; fi
  bash fin/launch_tiles.sh >> fin/monitor.log 2>&1
  bash fin/guardian.sh >> fin/monitor.log 2>&1
  sleep 120
done
log "all solver outputs present; running finish chain"
bash fin/after_assembly.sh >> fin/monitor.log 2>&1
bash fin/extend_wait.sh >> fin/monitor.log 2>&1
log "FINISH CHAIN DONE"
