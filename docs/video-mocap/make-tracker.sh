#!/bin/bash
# usage: make-tracker.sh NNN  — generates videoNNN/trackNNN.py from the video168 template
N=$1
D=~/workspace/video-mocap/video$N
mkdir -p "$D/frames"
sed "s/v168/v$N/g; s/Video 168/Video $N/" ~/workspace/video-mocap/video168/track168.py > "$D/track$N.py"
cp ~/workspace/video-mocap/video168/face_landmarker.task ~/workspace/video-mocap/video168/hand_landmarker.task ~/workspace/video-mocap/video168/selfie_segmenter.tflite "$D/"
echo "made $D/track$N.py"
