#!/bin/bash
# one-line status check
B=$(pgrep -x blender | tr '\n' ' ')
M=$(ls ~/workspace/BLENDER-LOCK/ 2>/dev/null | tr '\n' ' ')
MEM=$(free -m | awk '/^Mem:/ {print $7}')
echo "blender=[$B] lock=[$M] memAvail=${MEM}MB"
