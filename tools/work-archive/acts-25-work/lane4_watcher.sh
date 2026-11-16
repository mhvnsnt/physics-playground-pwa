#!/bin/bash
# Lane 4 finisher watcher: chain 431 after 429, and run 432 prep after 428.
# Logs to ~/workspace/acts-25-work/lane4_watcher.log. Safe to re-run: it checks
# for existing CSVs / running processes before starting anything.
LOG=/home/hatch/workspace/acts-25-work/lane4_watcher.log
VM=/home/hatch/workspace/video-mocap
echo "$(date '+%F %T') watcher started pid $$" >> "$LOG"

running() { pgrep -f "^/home/hatch/workspace/video-mocap/venv/bin/python $1$" >/dev/null; }

# --- 429 -> 431 chain ---
while running "track429_win.py"; do sleep 60; done
sleep 5
if [ -s "$VM/video429/v429_pose.csv" ]; then
  echo "$(date '+%F %T') 429 DONE: $(wc -l < "$VM/video429/v429_pose.csv") pose rows" >> "$LOG"
else
  echo "$(date '+%F %T') 429 EXITED WITHOUT CSVs (crashed or killed); starting 431 anyway" >> "$LOG"
fi
if ! running "track431_win.py" && [ ! -s "$VM/video431/v431_pose.csv" ]; then
  cd "$VM/video431"
  nohup env LD_LIBRARY_PATH=/home/hatch/workspace/video-mocap/lib /home/hatch/workspace/video-mocap/venv/bin/python track431_win.py > track431_win.log 2>&1 &
  echo "$(date '+%F %T') 431 window tracker started pid $!" >> "$LOG"
fi

# --- 428 -> 432 prep chain ---
while running "track428.py"; do sleep 60; done
sleep 5
if [ -s "$VM/video428/v428_pose.csv" ]; then
  echo "$(date '+%F %T') 428 DONE: $(wc -l < "$VM/video428/v428_pose.csv") pose rows" >> "$LOG"
else
  echo "$(date '+%F %T') 428 EXITED WITHOUT CSVs (crashed or killed)" >> "$LOG"
fi
if [ ! -s "$VM/video432/scenecuts.json" ]; then
  echo "$(date '+%F %T') starting 432 prep" >> "$LOG"
  bash /home/hatch/workspace/acts-25-work/lane4_prep432.sh >> "$LOG" 2>&1
  echo "$(date '+%F %T') 432 prep finished" >> "$LOG"
fi
echo "$(date '+%F %T') watcher done" >> "$LOG"
