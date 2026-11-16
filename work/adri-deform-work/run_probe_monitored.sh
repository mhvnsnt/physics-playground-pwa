#!/bin/bash
# One MONITORED probe-frame render (f84): sample the Blender PID's RSS
# every 2 s so the kill point is measured, not guessed. Single frame only.
cd /home/hatch/workspace/adri-deform-work
: > probe_rss.log
env -u LD_LIBRARY_PATH /home/hatch/workspace/blender/blender-5.2.0-linux-x64/blender \
  -b -t 2 -noaudio --python render_v3.py -- \
  /home/hatch/workspace/adri-deform-work/adri_deform_work5.blend \
  /home/hatch/workspace/adri-deform-work/probe_work5 84 \
  > probe_work5_f84b.log 2>&1 &
BPID=$!
echo "$(date '+%F %T') render_pid=$BPID" >> probe_rss.log
while kill -0 $BPID 2>/dev/null; do
  RSS=$(awk '/^VmRSS:/{print $2}' /proc/$BPID/status 2>/dev/null)
  AVAIL=$(free -m | awk '/^Mem:/{print $7}')
  echo "$(date '+%F %T') rss_kB=${RSS:-gone} avail_MB=$AVAIL" >> probe_rss.log
  sleep 2
done
wait $BPID
RC=$?
echo "$(date '+%F %T') RENDER-EXIT=$RC" >> probe_rss.log
echo MONITORED-RENDER-EXIT=$RC
