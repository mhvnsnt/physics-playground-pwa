#!/usr/bin/env python3
"""Library-wide segment sweep, driven ONLY by MASTER-INDEX.json (no find/scan).
For each TRACKED entry, resolve the mp4 from bounded candidates; run the
ffmpeg scene detector (scene_split.py); record cuts/segments or UNRESOLVED.
Writes progress JSON incrementally so a partial run is still honest.
Skips videos already segment-split in this job (163,164,166,171,250,211,213,214,215,216,217,218).
"""
import json, os, subprocess, sys
BASE='/home/hatch/workspace/video-mocap'
IDX='/home/hatch/workspace/mocap-library/MASTER-INDEX.json'
OUT='/home/hatch/workspace/video-mocap/segment-split-coverage-2026-11-05.json'
DONE={163,164,166,171,250,211,213,214,215,216,217,218}
d=json.load(open(IDX))
out={}
if os.path.exists(OUT):
    try: out=json.load(open(OUT))
    except Exception: out={}
for v in d['videos']:
    if not isinstance(v,dict) or v.get('status')!='TRACKED': continue
    n=v.get('video')
    if n in DONE:
        out[str(n)]={"status":"ALREADY_SPLIT_THIS_JOB","source":"video folder segments.json"}
        continue
    if str(n) in out and out[str(n)].get('status') in ('SPLIT','UNRESOLVED','ALREADY_SPLIT_THIS_JOB'):
        continue
    cands=[]
    mp4=v.get('mp4') or ''
    if isinstance(mp4,dict): mp4=mp4.get('file','') or ''
    if not isinstance(mp4,str): mp4=''
    if mp4:
        cands.append(os.path.join(BASE,mp4))
        cands.append(os.path.join(BASE,f"video{n}",os.path.basename(mp4)))
    if isinstance(n,int):
        cands.append(os.path.join(BASE,f"video{n}",f"v{n}.mp4"))
        cands.append(os.path.join(BASE,f"video{n:03d}",f"v{n:03d}.mp4"))
        cands.append(os.path.join(BASE,f"video{n}",f"v{n:03d}.mp4"))
    vf=v.get('video_file') or ''
    if isinstance(vf,dict): vf=vf.get('file','') or ''
    if isinstance(vf,str) and vf: cands.append(os.path.join(BASE,vf))
    path=None
    for c in cands:
        if c and os.path.isfile(c): path=c; break
    if not path:
        out[str(n)]={"status":"UNRESOLVED","candidates_tried":cands}
    else:
        tmp=f"/tmp/sweep_seg_{n}.json"
        r=subprocess.run(["python3",os.path.join(BASE,"scene_split.py"),path,tmp],capture_output=True,text=True)
        if r.returncode==0 and os.path.isfile(tmp):
            s=json.load(open(tmp))
            out[str(n)]={"status":"SPLIT","file":path,"fps":s['fps'],"frames":s['frames'],"cuts_frames":s['cuts_frames'],"segments":s['segments']}
        else:
            out[str(n)]={"status":"ERROR","file":path,"error":(r.stderr or r.stdout)[-500:]}
    json.dump(out,open(OUT,'w'),indent=2)
    print(n, out[str(n)]['status'], flush=True)
print("DONE", len(out))
