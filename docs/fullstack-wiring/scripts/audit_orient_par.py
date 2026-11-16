import os, subprocess, json, glob, re
from concurrent.futures import ThreadPoolExecutor
base=os.path.expanduser("~/workspace/video-mocap")
done=set()
for p in [os.path.expanduser("~/workspace/fullstack-wiring/orientation_audit.jsonl"), os.path.expanduser("~/workspace/fullstack-wiring/orientation_audit_par.jsonl")]:
    if os.path.exists(p):
        for line in open(p):
            try: done.add(json.loads(line)["video"])
            except: pass
jobs=[]
for d in sorted(glob.glob(base+"/video[0-9]*")):
    name=os.path.basename(d)
    if name in done: continue
    cands=[f for f in glob.glob(d+"/*.mp4") if "h264" not in f and "overlay" not in f.lower() and "TRUNCATED" not in f]
    if not cands: cands=glob.glob(d+"/*.mp4")
    if not cands: jobs.append((name,None)); continue
    cands.sort(key=lambda p: (0 if re.search(r'v\d+\.mp4$',p) else 1, p))
    jobs.append((name,cands[0]))
out=open(os.path.expanduser("~/workspace/fullstack-wiring/orientation_audit_par.jsonl"),"a")
def probe(job):
    name,f=job
    if f is None: return {"video":name,"error":"no mp4"}
    try:
        r=subprocess.run(["ffprobe","-v","error","-probesize","1000000","-analyzeduration","1000000","-select_streams","v:0","-show_entries","stream=width,height","-of","json",f],capture_output=True,text=True,timeout=10)
        j=json.loads(r.stdout); s=j["streams"][0] if j.get("streams") else {}
        w,h=s.get("width"),s.get("height")
        if w and h:
            orient="portrait" if h>w else ("landscape" if w>h else "square")
            return {"video":name,"file":os.path.basename(f),"w":w,"h":h,"orient":orient}
        return {"video":name,"file":os.path.basename(f),"error":"no stream"}
    except Exception as e:
        return {"video":name,"file":os.path.basename(f),"error":str(e)[:80]}
with ThreadPoolExecutor(max_workers=4) as ex:
    for res in ex.map(probe, jobs):
        out.write(json.dumps(res)+"\n"); out.flush()
out.close(); print("PAR DONE", len(jobs))
