#!/bin/bash
# run_tests.sh — syntax + behaviour tests for the optimization wiring.
# No Blender, no network, no GPU needed. Exits non-zero on any failure.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FAIL=0
check() { if [ "$1" -eq 0 ]; then echo "PASS: $2"; else echo "FAIL: $2"; FAIL=1; fi; }

for f in "$ROOT"/scripts/*.py "$ROOT"/gpu/*.py; do
  python3 -m py_compile "$f" 2>/dev/null; check $? "py_compile $(basename "$f")"
done
for f in "$ROOT"/scripts/*.sh; do bash -n "$f" 2>/dev/null; check $? "bash -n $(basename "$f")"; done
node --check "$ROOT/scripts/senses_actuators.js" 2>/dev/null; check $? "node --check senses_actuators.js"
node -e "const s=require('$ROOT/scripts/senses_actuators.js'); const c=s.classifyTouch({time:0,x:0,y:0},{time:100,x:5,y:5}); if(c!=='tap') process.exit(1); if(s.buzz(15)!==false) process.exit(1);" 2>/dev/null; check $? "senses_actuators tap + silent no-op buzz (node, no navigator)"

# Blender-queue lock: second holder must NOT run in parallel (waits, then
# we release; here we prove mutual exclusion with a short holder).
LOCK="$ROOT/tests/.locktest"; LOG="$ROOT/tests/.locktest.log"; rm -f "$LOCK" "$LOG"
( exec 9>"$LOCK"; flock 9; sleep 3 ) &
sleep 0.5
START=$(date +%s)
bash "$ROOT/scripts/blender_queue.sh" "$LOCK" "$LOG" true
ELAPSED=$(( $(date +%s) - START ))
[ "$ELAPSED" -ge 2 ]; check $? "blender_queue waits for lock (took ${ELAPSED}s)"
grep -q "lock acquired" "$LOG"; check $? "blender_queue logs lock acquisition"
rm -f "$LOCK" "$LOG"

# Atomic index: stale-snapshot clobber is refused for duplicate ids, and
# a new entry lands with correct arithmetic via temp+replace.
IDX="$ROOT/tests/.indextest.json"; ENTRY="$ROOT/tests/.entrytest.json"
printf '{"entries": [{"id": 1, "status": "tracked"}]}' > "$IDX"
printf '{"id": 2, "status": "failed"}' > "$ENTRY"
python3 "$ROOT/scripts/index_atomic.py" --index "$IDX" --entry "$ENTRY" >/dev/null 2>&1; check $? "index_atomic adds entry"
python3 "$ROOT/scripts/index_atomic.py" --index "$IDX" --entry "$ENTRY" >/dev/null 2>&1; [ $? -eq 2 ]; check $? "index_atomic refuses duplicate id"
python3 -c "import json; d=json.load(open('$IDX')); assert len(d['entries'])==2" 2>/dev/null; check $? "index_atomic arithmetic (2 entries)"
rm -f "$IDX" "$ENTRY"

# Split/verify round-trip on a small file.
SPLITDIR="$ROOT/tests/.splittest"; rm -rf "$SPLITDIR"; mkdir -p "$SPLITDIR"
printf 'hello-optimization' > "$SPLITDIR/small.bin"
python3 "$ROOT/scripts/split_piece.py" --split "$SPLITDIR/small.bin" --outdir "$SPLITDIR/out" --piece-mb 0.00001 >/dev/null 2>&1; check $? "split_piece splits"
python3 "$ROOT/scripts/split_piece.py" --verify "$SPLITDIR/out/small.bin.manifest.json" "$SPLITDIR/small.bin" >/dev/null 2>&1; check $? "split_piece verify matches original hash"
rm -rf "$SPLITDIR"

# Scene detection: ffmpeg path on a 1s generated clip (no cuts expected).
ffmpeg -v error -f lavfi -i color=c=black:s=64x64:d=1 -pix_fmt yuv420p "$ROOT/tests/.scenetest.mp4" 2>/dev/null
python3 "$ROOT/scripts/scene_split.py" --video "$ROOT/tests/.scenetest.mp4" --method ffmpeg 2>/dev/null | grep -q '"segments": 1'; check $? "scene_split ffmpeg path (1 segment on flat clip)"
rm -f "$ROOT/tests/.scenetest.mp4"

# push_chunk dry-run refuses oversize (simulated by a sparse 101 MB file).
BIG="$ROOT/tests/.bigtest.bin"; truncate -s 101M "$BIG" 2>/dev/null
bash "$ROOT/scripts/push_chunk.sh" /tmp "test" "$BIG" --dry-run >/dev/null 2>&1; [ $? -eq 2 ]; check $? "push_chunk refuses >100MB file"
rm -f "$BIG"

# GPU probe runs locally and honestly reports no GPU on this VM.
python3 "$ROOT/gpu/kaggle_gpu_check.py" 2>/dev/null | grep -q '"cuda_available": false'; check $? "kaggle_gpu_check reports no GPU locally (honest)"

echo "----"
if [ "$FAIL" -eq 0 ]; then echo "ALL TESTS PASSED"; else echo "SOME TESTS FAILED"; fi
exit $FAIL
