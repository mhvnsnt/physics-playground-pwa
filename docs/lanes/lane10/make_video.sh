#!/bin/bash
# make_video.sh <frames_dir> <pattern f%04d.png> <fps> <out.mp4> <label>
# Label is burned in top-left with a semi-transparent box (ffmpeg drawtext).
DIR="$1"; PAT="$2"; FPS="$3"; OUT="$4"; LABEL="$5"
FONT=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
[ -f "$FONT" ] || FONT=/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf
ffmpeg -y -v error -framerate "$FPS" -i "$DIR/$PAT" -vf "drawtext=fontfile=$FONT:text='$LABEL':fontcolor=white:fontsize=22:box=1:boxcolor=black@0.5:boxborderw=8:x=10:y=10,format=yuv420p" -c:v libx264 -pix_fmt yuv420p "$OUT" && echo "VIDEO $OUT" && ffprobe -v error -show_entries format=duration -show_entries stream=width,height,r_frame_rate -of default=noprint_wrappers=1 "$OUT"
