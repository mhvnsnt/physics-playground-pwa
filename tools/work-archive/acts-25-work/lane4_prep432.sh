#!/bin/bash
# Lane 4 — video 432 prep: scene split + 15 s sample frames (run AFTER a tracker frees CPU).
# Outputs stay inside video432/ (survives a VM reboot; /tmp does not).
set -u
D=/home/hatch/workspace/video-mocap/video432
cd "$D"
# Scene cuts (ffmpeg scene 0.4, same threshold as 428/429/431)
ffmpeg -nostdin -v info -i v432.mp4 -vf "select='gt(scene,0.4)',showinfo" -f null - 2> scenecuts_raw.txt
python3 - "$D" <<'PY'
import json, re, sys
d = sys.argv[1]
cuts = []
for line in open(f"{d}/scenecuts_raw.txt"):
    m = re.search(r"showinfo.* n:\s*(\d+).* pts_time:([\d.]+)", line)
    if m:
        cuts.append(int(m.group(1)))
# showinfo n is the output frame index of the selected frame, not source frame.
# Recompute source frames from pts_time * fps (30).
cuts_t = []
for line in open(f"{d}/scenecuts_raw.txt"):
    m = re.search(r"pts_time:([\d.]+)", line)
    if m:
        cuts_t.append(round(float(m.group(1)) * 30))
cuts_t = sorted(set(cuts_t))
fps = 30.0; frames = 18653
segs = []; prev = 0
for c in cuts_t + [frames]:
    segs.append({"start_frame": prev, "end_frame": c - 1, "label": "UNLABELLED",
                 "start_s": round(prev / fps, 3), "end_s": round((c - 1) / fps, 3)})
    prev = c
json.dump({"file": "video432/v432.mp4", "fps": fps, "frames": frames, "threshold": 0.4,
           "cuts_frames": cuts_t, "segments": segs}, open(f"{d}/scenecuts.json", "w"), indent=2)
print("cuts:", cuts_t, "segments:", len(segs))
PY
# Sample frames every 15 s into frames/ (s15_NNN.jpg), matching 429/431 pattern
mkdir -p frames
ffmpeg -nostdin -y -v error -i v432.mp4 -vf "fps=1/15" frames/s15_%03d.jpg
ls frames | wc -l
echo "432 prep done"
