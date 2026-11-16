#!/bin/bash
# kimiko-v151-fix slot runner — ONE Blender at a time.
# Usage: ./wait_free.sh <tag> <command...>
#   Waits (script-file poller, never inline pgrep) for a genuinely free slot:
#   no blender process AND no BLENDER-LOCK dir. Then claims the lock with
#   a marker, verifies the claim by read-back, runs the command, releases.
#   NEVER falls through to a Blender launch without holding the lock.
#   Deadline: 3h from start, then exits 2 (re-run later).
set -u
TAG="${1:?tag}"; shift
LOCK=/home/hatch/workspace/BLENDER-LOCK
MARKER="$LOCK/kimiko-v151-fix.$TAG"
DEADLINE=$(( $(date +%s) + 10800 ))
echo "[$TAG] waiting for a free Blender slot (deadline +3h)..."
while :; do
  NOW=$(date +%s)
  [ "$NOW" -gt "$DEADLINE" ] && { echo "[$TAG] DEADLINE — slot never freed"; exit 2; }
  if ! pgrep -x blender >/dev/null 2>&1 && [ ! -d "$LOCK" ]; then
    break
  fi
  sleep 60
done
# claim (mkdir is atomic)
if ! mkdir "$LOCK" 2>/dev/null; then echo "[$TAG] lock race lost"; exit 2; fi
echo "$$ $TAG $(date -u +%H:%M:%S)" > "$MARKER" || { rmdir "$LOCK"; echo "[$TAG] marker write failed"; exit 2; }
# read-back verify
if [ ! -f "$MARKER" ]; then rmdir "$LOCK"; echo "[$TAG] claim verify failed"; exit 2; fi
echo "[$TAG] lock claimed, running: $*"
"$@"
RC=$?
rm -f "$MARKER"
rmdir "$LOCK" 2>/dev/null || echo "[$TAG] WARNING: lock dir not empty on release (foreign marker?)"
echo "[$TAG] done rc=$RC, lock released"
exit $RC
