#!/usr/bin/env bash
# launch_tiles.sh — 8 shard workers over the FULL 391-frame list (pass6
# skips tongueOut<=0.02 frames itself when frames_wanted is None... the
# shard path passes frames_wanted=None so cands = all 391 and each shard
# solves its tongue frames). Requires the w-set to be finished/gone.
W=~/workspace/_mouth-tongue-physics-20261109/work
cd $W
mkdir -p probes
for k in 0 1 2 3 4 5 6 7; do
  if pgrep -f "pass6_cache_t$k" > /dev/null; then echo "tile $k already running"; continue; fi
  PASS6_SHARD=8/$k PASS6_OWN=t PASS6_TONGUE_ONLY=1 PASS6_WARM_SHARD=1 nohup python3 src2/pass6.py render_data_physics.json \
    probes/rebuilt_t$k.json probes/pass6_cache_t$k.json \
    > probes/pass6_t$k.log 2>&1 &
  disown
  echo "launched tile $k pid $!"
done
