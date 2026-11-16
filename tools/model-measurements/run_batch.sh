#!/bin/bash
cd ~/workspace/model-measurements-work
python3 - << 'PY'
import json, subprocess, os, re
srcs=json.load(open("sources.json"))
for e in srcs:
    slug=re.sub(r'[^a-z0-9]+','-',e["label"].lower()).strip('-')
    out=f"results/{slug}.json"
    if os.path.exists(out) and os.path.getsize(out)>100:
        try:
            if "error" not in json.load(open(out)): 
                print(f"SKIP {e['label']}"); continue
        except: pass
    print(f"RUN {e['label']}", flush=True)
    try:
        r=subprocess.run(["timeout","240","/home/hatch/workspace/blender/blender-5.2.0-linux-x64/blender","-b","--python","measure8.py","--",e["source"],out,e["label"]], capture_output=True, text=True, timeout=260)
        ok=os.path.exists(out)
        print(f"  -> {'OK' if ok else 'NO_OUTPUT'} rc={r.returncode}", flush=True)
    except Exception as ex:
        print(f"  -> FAIL {ex}", flush=True)
print("BATCH_DONE")
PY
