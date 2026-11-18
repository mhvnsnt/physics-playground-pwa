#!/bin/bash
# Re-retarget all 8 Stream C walk GLBs with --frame hybrid (successor #11).
# Deletes the defective world-frame GLBs (superseded; release holds copies,
# coordinator decides release disposition) and rebuilds in place, then
# re-measures (relative + absolute-pose). Log: work/reretarget-hybrid.log
cd ~/workspace/_owner-fixes-20261117/stream-c || exit 1
MC=repo-files/docs/build-a-bitch/tools/mocap-cleanup
KIRIKO=repo-files/examples/kiriko/Kiriko.glb
MEGAMI=repo-files/examples/megami/Megami.glb
exec > >(tee -a work/reretarget-hybrid.log) 2>&1
echo "=== hybrid re-retarget $(date) ==="
# quat-continuity fix for the two early sources that lack _q files
for c in walk3_subject2 walk4_subject1; do
  [ -f work/${c}_src_q.glb ] || python3 fix_quat_continuity.py work/${c}_src.glb work/${c}_src_q.glb 2>&1 | tail -2
done
retarget_one() { # $1=src_clip $2=out_name $3=target_glb $4=out_glb
  python3 $MC/retarget_noamp.py work/${1}_src_q.glb ${1} ${3} ${4} --fps 24 --name ${2} --frame hybrid 2>&1 | tail -1
  sha256sum ${4}
}
measure_one() { # $1=src_clip $2=anim $3=glb $4=target $5=tag
  python3 measure_retarget.py work/${1}_src_q.glb ${1} ${3} ${2} > work/measure/${5}.txt 2>&1
  grep -H "MAX RESIDUAL\|gait FFT\|WORST median" work/measure/${5}.txt
  python3 measure_absolute_pose.py ${3} ${2} ${4} > work/measure/${5}_abspose.txt 2>&1
  echo "ABSPOSE ${5}: $(grep ABSOLUTE-POSE work/measure/${5}_abspose.txt | tail -1)"
}
for spec in "walk3_subject4 LAFAN1_walk3_subject4 walk3_subject4" "walk3_subject1 LAFAN1_walk3_subject1 walk3_subject1" "walk3_subject2 LAFAN1_walk3s2 walk3s2" "walk4_subject1 LAFAN1_walk4s1 walk4s1"; do
  set -- $spec; SRC=$1; ANIM=$2; TAG=$3
  echo "--- $SRC ($ANIM) ---"
  rm -f work/${ANIM}_Kiriko.glb work/${ANIM}_Megami.glb
  retarget_one $SRC $ANIM $KIRIKO work/${ANIM}_Kiriko.glb
  retarget_one $SRC $ANIM $MEGAMI work/${ANIM}_Megami.glb
  measure_one $SRC $ANIM work/${ANIM}_Kiriko.glb $KIRIKO ${TAG}_Kiriko
  measure_one $SRC $ANIM work/${ANIM}_Megami.glb $MEGAMI ${TAG}_Megami
done
echo "=== hybrid re-retarget DONE $(date) ==="
