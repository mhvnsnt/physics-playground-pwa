#!/bin/bash
# Lane 10 motion batch: one Blender job at a time, Cycles CPU, motion samples 8.
# Each step renders frames, then encodes a labelled mp4 (ffmpeg drawtext).
# Labels are short so they fit 480px; full caveats live in LANE10-REPORT.md.
export LD_LIBRARY_PATH=~/workspace/blender/blender-5.2.0-linux-x64/lib:$LD_LIBRARY_PATH
B=~/workspace/blender/blender-5.2.0-linux-x64/blender
R=~/workspace/lane10-work/blender_render.py
W=~/workspace/lane10-work
FONT=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
vid() { # $1 frames_dir $2 pattern $3 fps $4 out $5 label $6 label2(optional)
  local D="$1" P="$2" F="$3" O="$4" L="$5" L2="$6"
  local VF="drawtext=fontfile=$FONT:text='$L':fontcolor=white:fontsize=20:box=1:boxcolor=black@0.5:boxborderw=8:x=10:y=10"
  if [ -n "$L2" ]; then
    VF="$VF,drawtext=fontfile=$FONT:text='$L2':fontcolor=white:fontsize=16:box=1:boxcolor=black@0.5:boxborderw=8:x=10:y=38"
  fi
  ffmpeg -y -v error -framerate "$F" -pattern_type glob -i "$D/*.png" -vf "$VF,format=yuv420p" -c:v libx264 -pix_fmt yuv420p "$O"
  echo "VIDEO $O"; ffprobe -v error -show_entries format=duration -show_entries stream=width,height -of default=noprint_wrappers=1 "$O"
}
still_label() { # $1 in.png $2 out.png $3 label
  ffmpeg -y -v error -i "$1" -vf "drawtext=fontfile=$FONT:text='$3':fontcolor=white:fontsize=28:box=1:boxcolor=black@0.5:boxborderw=10:x=10:y=10,format=yuv420p" "$2" && echo "LABELLED $2"
}
run_motion() { # $1 name $2 input $3 action $4 bonemap $5 clip_step
  echo "=== MOTION $1 ==="
  $B -b --python $R -- "$2" "$W/renders/$1_motion" "$3" motion "$4" front "${5:-1}" > "$W/renders/$1_motion.log" 2>&1
  echo "exit=$?"; grep -E 'BBOX|ARMATURES|CLIP|MOTION|Error|Traceback' "$W/renders/$1_motion.log" | head -6
  ls "$W/renders/$1_motion/"*.png 2>/dev/null | wc -l
}
# 1. Ryusan boxing (clip, step 2 -> 36 frames, 12 fps = 3.0 s)
run_motion ryusan $W/audit/ryusan_copy.glb CMU135_04_boxing EMPTY 2
vid $W/renders/ryusan_motion "f%04d.png" 12 $W/renders/ryusan_motion.mp4 "Ryusan - boxing RETARGETED" "Blender import misassembled - see report"
# 2. Pond authored walk (31 frames, 10 fps)
run_motion pond $W/audit/pond_copy.glb EMPTY $W/bonemaps/wh52.json
vid $W/renders/pond_motion "f%04d.png" 10 $W/renders/pond_motion.mp4 "Pond - AUTHORED walk"
still_label $W/renders/pond_still/pass1.png $W/renders/pond_demo.png "Pond - demo proof"
# 3. Madelyn authored walk (31 frames, 10 fps)
run_motion madelyn $W/audit/madelyn_copy.glb EMPTY $W/bonemaps/madelyn.json
vid $W/renders/madelyn_motion "f%04d.png" 10 $W/renders/madelyn_motion.mp4 "Madelyn - AUTHORED walk"
still_label $W/renders/madelyn_still/pass1.png $W/renders/madelyn_demo.png "Madelyn - demo proof"
# 4. Chatur authored walk
run_motion chatur $W/audit/chatur_copy.glb EMPTY $W/bonemaps/wh52.json
vid $W/renders/chatur_motion "f%04d.png" 10 $W/renders/chatur_motion.mp4 "Chatur - AUTHORED walk"
# 5. Megami authored walk
run_motion megami $W/audit/megami_copy.glb EMPTY $W/bonemaps/wh52.json
vid $W/renders/megami_motion "f%04d.png" 10 $W/renders/megami_motion.mp4 "Megami - AUTHORED walk"
# 6. Menajerii authored geometry check (labelled untextured, NOT Pass 2)
run_motion menajerii $W/audit/menajerii_copy.glb EMPTY $W/bonemaps/wh52.json
vid $W/renders/menajerii_motion "f%04d.png" 10 $W/renders/menajerii_motion.mp4 "Menajerii - AUTHORED geometry check" "UNTEXTOURED - not Pass 2"
# 7. Rahkasa authored walk
run_motion rahkasa $W/audit/rahkasa_copy.blend EMPTY $W/bonemaps/rahkasa.json
vid $W/renders/rahkasa_motion "f%04d.png" 10 $W/renders/rahkasa_motion.mp4 "Rahkasa - AUTHORED walk"
echo "BATCH DONE"
ls $W/renders/*.mp4
