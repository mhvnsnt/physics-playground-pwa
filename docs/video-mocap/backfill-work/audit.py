import json, os, glob, csv, subprocess, re
base=os.path.expanduser("~/workspace/video-mocap")
fm=os.path.join(base,"face-mocap")
idx=json.load(open(os.path.expanduser("~/workspace/mocap-library/MASTER-INDEX.json")))
videos=idx.get("videos", idx if isinstance(idx,list) else [])
print("index entries:", len(videos))
def frames_of(mp4):
    try:
        out=subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=nb_frames,r_frame_rate,duration","-of","csv=p=0",mp4],timeout=30).decode().strip()
        return out
    except Exception as e:
        return f"ERR:{e}"
def csv_rows(path):
    try:
        with open(path) as f:
            r=list(csv.reader(f))
        return len(r)-1, (r[0] if r else [])
    except Exception as e:
        return -1, []
rows=[]
for v in videos:
    if isinstance(v,dict):
        num=v.get("number") or v.get("id") or v.get("video")
        status=v.get("status","")
    else:
        continue
    try: num=int(num)
    except: continue
    if num>142: continue
    if str(status).upper().startswith("FAIL"): 
        rows.append([num,status,"FAILED-SKIP","","","","","","",""])
        continue
    # mp4 candidates
    cands=glob.glob(os.path.join(base,f"v{num:03d}*.mp4"))+glob.glob(os.path.join(base,f"video{num:03d}","v*.mp4"))+glob.glob(os.path.join(base,f"video{num}","v*.mp4"))
    mp4=[c for c in cands if "h264" not in c and "h_264" not in c]
    src=mp4[0] if mp4 else (cands[0] if cands else "")
    nframes=frames_of(src) if src else "NO-MP4"
    # pose csv
    pcands=glob.glob(os.path.join(base,f"v{num:03d}*pose*.csv"))+glob.glob(os.path.join(base,f"video{num:03d}","*pose*.csv"))
    pose_rows,pose_hdr=csv_rows(pcands[0]) if pcands else (-1,[])
    # face-mocap files: pattern vNNN_*
    ffiles={}
    for kind in ["face","eye","lip","hands","bodyparams"]:
        fs=sorted(glob.glob(os.path.join(fm,f"v{num:03d}_*{kind}.csv"))+glob.glob(os.path.join(fm,f"v{num}_*{kind}.csv")))
        # also videoNNN folder csvs
        fs+=sorted(glob.glob(os.path.join(base,f"video{num:03d}",f"*{kind}*.csv")))
        if fs:
            n,_=csv_rows(fs[0]); ffiles[kind]=n
        else:
            ffiles[kind]=-1
    summ=glob.glob(os.path.join(fm,f"v{num:03d}_*summary.json"))
    report=glob.glob(os.path.join(base,f"video{num:03d}","REPORT.md"))
    rows.append([num,status,src,nframes,pose_rows,ffiles["face"],ffiles["eye"],ffiles["lip"],ffiles["hands"],ffiles["bodyparams"],bool(summ),bool(report)])
with open(os.path.expanduser("~/workspace/backfill-work/audit.csv"),"w",newline="") as f:
    w=csv.writer(f); w.writerow(["num","status","mp4","ffprobe","pose_rows","face_rows","eye_rows","lip_rows","hands_rows","bodyparams_rows","has_summary","has_report"])
    w.writerows(rows)
for r in rows: print(r)
