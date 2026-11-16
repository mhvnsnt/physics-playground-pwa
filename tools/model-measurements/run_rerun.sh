#!/bin/bash
cd ~/workspace/model-measurements-work
python3 - << 'PY'
import json, subprocess, os, re
srcs=json.load(open("rerun.json"))
for e in srcs:
    slug=re.sub(r'[^a-z0-9]+','-',e["label"].lower()).strip('-')
    out=f"results/{slug}.json"
    print(f"RUN {e['label']}", flush=True)
    try:
        r=subprocess.run(["timeout","600","/home/hatch/workspace/blender/blender-5.2.0-linux-x64/blender","-b","--python","measure10.py","--",e["source"],out,e["label"]], capture_output=True, text=True, timeout=620)
        print(f"  -> {'OK' if os.path.exists(out) else 'NO_OUTPUT'} rc={r.returncode}", flush=True)
    except Exception as ex:
        print(f"  -> FAIL {ex}", flush=True)
print("RERUN_DONE")
PY
