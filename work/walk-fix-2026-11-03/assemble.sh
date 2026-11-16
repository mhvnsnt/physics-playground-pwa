#!/bin/bash
# Assemble a walk video from frames/fNNN.png, looped x3, 30fps, 480x480
set -e
D="$1"; OUT="$2"
ffmpeg -y -v error -framerate 30 -i "$D/f%03d.png" -vf "loop=loop=2:size=33:start=0,format=yuv420p" -c:v libx264 "$OUT"
echo "WROTE $OUT"
