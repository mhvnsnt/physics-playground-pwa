#!/bin/bash
# blender_queue.sh — ONE Blender at a time, enforced by a file lock.
# Usage: blender_queue.sh <lockfile> <logfile> <command...>
# Waits up to 60 minutes for a competing Blender job, then runs the command
# under an exclusive flock. If the lock is still held after 60 min, it aborts
# rather than running in parallel (parallel Blender = OOM on this 7.7 GB VM).
# Industry-standard mechanism: flock(1) from util-linux, no hand-rolled PID files.
set -u
LOCKFILE="${1:?lockfile required}"; LOGFILE="${2:?logfile required}"; shift 2
[ "$#" -ge 1 ] || { echo "usage: blender_queue.sh <lockfile> <logfile> <command...>" >&2; exit 2; }
exec 9>"$LOCKFILE"
if ! flock -w 3600 9; then
  echo "ABORT: Blender lock $LOCKFILE still held after 60 min — not running in parallel" | tee -a "$LOGFILE" >&2
  exit 3
fi
echo "=== blender_queue: lock acquired $(date -u +%FT%TZ) ===" >> "$LOGFILE"
"$@" >> "$LOGFILE" 2>&1
STATUS=$?
echo "=== blender_queue: command exited $STATUS $(date -u +%FT%TZ) ===" >> "$LOGFILE"
flock -u 9
exit $STATUS
