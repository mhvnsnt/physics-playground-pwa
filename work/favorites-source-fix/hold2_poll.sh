#!/bin/bash
# HOLD 2 status poll — run from a script file so no command line carries
# pattern text (queue-bug fix 2026-11-05: phantom driver). Usage: ./hold2_poll.sh
# Contains no lane-driver pattern text; the running process's cmdline is just
# this script path. Deliberately tiny output.
WS=~/workspace
tail -3 "$WS/favorites-source-fix/hold2.log"
echo ---
pgrep -x blender; echo SLOT
ls "$WS/BLENDER-LOCK/"
ls "$WS/models-do-top15/qhala-lane/v153_frames/" | wc -l
date -u +%H:%M
