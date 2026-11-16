#!/usr/bin/env python3
"""Shard worker: scene-split a given list of video numbers, write own shard JSON.
Usage: sweep_shard.py <shard_out.json> <num> [<num> ...]"""
import json, os, subprocess, sys
BASE='/home/hatch/workspace/video-mocap'
IDX='/home/hatch/workspace/mocap-library/MASTER-INDEX.json'
out_path, nums = sys.argv[1], [int(x) for x in sys.argv[2:]]
d=json.load(open(IDX))
by={v['video']:v for v in d['videos'] if isinstance(v,dict) and isinstance(v.get('video'),int)}
out={}
if os.path.exists(out_path):
    try: out=json.load(open(out_path))
    except Exception: out={}
for n in nums:
    if str(n) in out: continue
    v=by.get(n)
    if v is None or v.get('status')!='TRACKED':
        out[str(n)]={"status":"SKIPPED_NOT_TRACKED"}; continue
    cands=[]
    mp4=v.get('mp4') or ''
    if isinstance(mp4,dict): mp4=mp4.get('file','') or ''
    if not isinstance(mp4,str): mp4=''
    if mp4:
        cands.append(os.path.join(BASE,mp4)); cands.append(os.path.join(BASE,f"video{n}",os.path.basename(mp4)))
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
    json.dump(out,open(out_path,'w'),indent=2)
    print(n, out[str(n)]['status'], flush=True)
print("SHARD DONE", out_path, len(out))
