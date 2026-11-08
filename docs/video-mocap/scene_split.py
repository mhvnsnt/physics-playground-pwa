#!/usr/bin/env python3
"""ffmpeg scene-cut detection -> segment list (no hand-cutting).
Usage: scene_split.py <mp4> <out_json> [threshold]
Writes {"cuts_frames": [...], "segments": [{"start_frame","end_frame","label":"UNLABELLED"}]}
Threshold 0.4 (ffmpeg scene score). Segments are ranges between cuts.
Labelling (male/female/group/non-person) is filled from frame checks / REPORT,
never guessed here: label stays UNLABELLED until a human/frame-check labels it.
"""
import json, subprocess, sys, re
mp4, out = sys.argv[1], sys.argv[2]
thr = sys.argv[3] if len(sys.argv) > 3 else "0.4"
# fps + frame count via ffprobe
def probe(*args):
    r = subprocess.run(["ffprobe","-v","error"]+list(args)+[mp4], capture_output=True, text=True)
    return r.stdout.strip()
fps_s = probe("-select_streams","v:0","-show_entries","stream=r_frame_rate","-of","csv=p=0")
m = re.search(r"(\d+)/(\d+)", fps_s)
num, den = m.group(1), m.group(2)
fps = float(num)/float(den)
nb = probe("-select_streams","v:0","-show_entries","stream=nb_frames","-of","csv=p=0")
dur = probe("-show_entries","format=duration","-of","csv=p=0")
try: nframes = int(nb)
except Exception:
    try: nframes = int(round(float(dur)*fps))
    except Exception: nframes = 0
# scene detection: showinfo gives pts_time; use select filter with metadata print
cmd = ["ffmpeg","-i",mp4,"-vf",f"select='gt(scene,{thr})',showinfo","-f","null","-"]
r = subprocess.run(cmd, capture_output=True, text=True)
cuts = []
for line in r.stderr.splitlines():
    # showinfo n: is the OUTPUT stream count, not the source frame; pts_time is authoritative
    m = re.search(r"showinfo.* pts_time:(\S+)", line)
    if m:
        try: cuts.append(int(round(float(m.group(1)) * fps)))
        except Exception: pass
cuts = sorted(set(c for c in cuts if 0 < c < nframes))
bounds = [0]+cuts+[nframes]
segs = [{"start_frame": bounds[i], "end_frame": bounds[i+1]-1, "label": "UNLABELLED",
         "start_s": round(bounds[i]/fps,3), "end_s": round((bounds[i+1]-1)/fps,3)} for i in range(len(bounds)-1)]
json.dump({"file": mp4, "fps": fps, "frames": nframes, "threshold": float(thr),
           "cuts_frames": cuts, "segments": segs}, open(out,"w"), indent=2)
print(f"{mp4}: fps={fps} frames={nframes} cuts={cuts} segments={len(segs)}")
