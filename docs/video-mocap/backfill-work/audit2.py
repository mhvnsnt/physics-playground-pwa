import json, os, glob, csv, re
base=os.path.expanduser("~/workspace/video-mocap")
fm=os.path.join(base,"face-mocap")
idx=json.load(open(os.path.expanduser("~/workspace/mocap-library/MASTER-INDEX.json")))
videos=idx["videos"]
def find(patterns):
    for p in patterns:
        fs=sorted(glob.glob(p))
        if fs: return fs[0]
    return ""
def rows(path):
    if not path: return -1
    with open(path) as f: return sum(1 for _ in f)-1
def detected(path, col="detected"):
    # count rows where a detected-ish column is 1/True
    if not path: return -1
    try:
        with open(path) as f:
            r=csv.DictReader(f)
            if not r.fieldnames: return -1
            # find detected column
            cand=[c for c in r.fieldnames if "detect" in c.lower() or c.lower() in ("pose_detected","face_detected")]
            if not cand: return -1
            c=cand[0]; n=0; tot=0
            for row in r:
                tot+=1
                if str(row[c]).strip() in ("1","True","true","1.0"): n+=1
            return f"{n}/{tot}"
    except Exception as e:
        return f"ERR"
out=[]
for v in videos:
    try: num=int(v.get("video") or v.get("number"))
    except: continue
    if num>142 or str(v.get("status","")).upper().startswith("FAIL"): continue
    mp4=find([os.path.join(base,f"v{num}-*.mp4"), os.path.join(base,f"v{num:02d}-*.mp4"), os.path.join(base,f"v{num:03d}*.mp4"), os.path.join(base,f"video{num:03d}","v*.mp4")])
    mp4=[m for m in [mp4] if m and "h264" not in m]
    pose=find([os.path.join(base,f"v{num}-*_pose.csv"), os.path.join(base,f"v{num:02d}-*_pose.csv"), os.path.join(base,f"v{num:03d}*_pose.csv"), os.path.join(base,f"video{num:03d}","*pose*.csv")])
    summ=find([os.path.join(fm,f"v{num:03d}_*summary.json"), os.path.join(fm,f"v{num}_*summary.json")])
    s={}
    if summ:
        try: s=json.load(open(summ))
        except: s={}
    frows={}
    for kind in ["face","eye","lip","hands","bodyparams"]:
        f=find([os.path.join(fm,f"v{num:03d}_*{kind}.csv"), os.path.join(fm,f"v{num}_*{kind}.csv"), os.path.join(base,f"video{num:03d}",f"*{kind}*.csv")])
        frows[kind]=rows(f) if f else -1
    # face csv detected coverage: face file has 'detected' col? check quickly via summary fields
    out.append({"num":num,"mp4":os.path.basename(mp4[0]) if mp4 else "NONE","pose_rows":rows(pose) if pose else -1,
        "face":frows["face"],"eye":frows["eye"],"lip":frows["lip"],"hands":frows["hands"],"bodyparams":frows["bodyparams"],
        "summary":s})
    print(num, out[-1]["mp4"], "pose",out[-1]["pose_rows"],"face",frows["face"],"hands",frows["hands"], "summ_keys", list(s.keys())[:8], "face_detect", s.get("face_detect_rate"), "pose_detect", s.get("pose_detect_rate"), "hand", s.get("hand_detect_rate"))
json.dump(out, open(os.path.expanduser("~/workspace/backfill-work/audit2.json"),"w"), indent=1)
