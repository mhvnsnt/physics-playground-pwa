import os, subprocess, json, glob, re, sys
base=os.path.expanduser("~/workspace/video-mocap")
outpath=os.path.expanduser("~/workspace/fullstack-wiring/orientation_audit.jsonl")
done=set()
if os.path.exists(outpath):
    for line in open(outpath):
        try: done.add(json.loads(line)["video"])
        except: pass
out=open(outpath,"a")
for d in sorted(glob.glob(base+"/video[0-9]*")):
    name=os.path.basename(d)
    if name in done: continue
    cands=[f for f in glob.glob(d+"/*.mp4") if "h264" not in f and "overlay" not in f.lower() and "TRUNCATED" not in f]
    if not cands: cands=glob.glob(d+"/*.mp4")
    if not cands:
        out.write(json.dumps({"video":name,"error":"no mp4"})+"\n"); out.flush(); continue
    cands.sort(key=lambda p: (0 if re.search(r'v\d+\.mp4$',p) else 1, p))
    f=cands[0]
    try:
        r=subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","json",f],capture_output=True,text=True,timeout=8)
        j=json.loads(r.stdout); s=j["streams"][0] if j.get("streams") else {}
        w,h=s.get("width"),s.get("height")
        if w and h:
            orient="portrait" if h>w else ("landscape" if w>h else "square")
            out.write(json.dumps({"video":name,"file":os.path.basename(f),"w":w,"h":h,"orient":orient})+"\n")
        else:
            out.write(json.dumps({"video":name,"file":os.path.basename(f),"error":"no stream"})+"\n")
    except Exception as e:
        out.write(json.dumps({"video":name,"file":os.path.basename(f),"error":str(e)[:80]})+"\n")
    out.flush()
out.close()
print("DONE")
