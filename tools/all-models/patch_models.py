import json, re
man=json.load(open("/home/hatch/workspace/push-all-models/content/on-disk-models.json"))
entries=[]
for m in man["menu_wired"]:
    entries.append({
      "name": m["name"],
      "kind": "glb",
      "file": m["phone_glb"],
      "source": "device-only",
      "local": True,
      "deviceOnly": True,
      "license": m.get("licence",""),
      "profile": None,
      "notes": f"On-disk collection, private. Phone GLB {m['phone_glb']} ({m['phone_glb_size']} bytes) generated locally in Blender 5.2, NOT in the repo — load it from this device. Rig: {m['rig']}. Polys: {m['polys']}. Moving: {m['moving']}. Physics: defaults only, per-character profile NOT auto-applied — Jay confirms in preview."
    })
# models.json
p="/home/hatch/workspace/push-all-models/content/models.json"
t=open(p).read()
assert t.rstrip().endswith("}\n") or t.rstrip().endswith("}")
# insert before final "  ]\n}"
idx=t.rfind("  ]\n}")
assert idx>0
add=",\n" + ",\n".join("    "+json.dumps(e, indent=2).replace("\n","\n    ") for e in entries)
t2=t[:idx] + add + "\n" + t[idx:]
open(p,"w").write(t2)
# models-data.js : same, but ends "  ]\n};"
p2="/home/hatch/workspace/push-all-models/content/models-data.js"
t=open(p2).read(); idx=t.rfind("  ]\n};"); assert idx>0
t2=t[:idx] + add + "\n" + t[idx:]; open(p2,"w").write(t2)
# model-viewer.js patch: intercept deviceOnly in selectModel, before terabox check
p3="/home/hatch/workspace/push-all-models/model-viewer.js"
t=open(p3).read()
old="""  if (entry.source === 'terabox') {"""
new="""  if (entry.deviceOnly) { /* on-disk collection: phone GLB is local only, not in the repo — never fetch a missing repo path */
    if (viewerHead) viewerHead.textContent = entry.name + ' — load ' + entry.file + ' from this device';
    mtoast(entry.name + ': load ' + entry.file + ' from this device (not in the repo)');
    loadEl.classList.add('is-hidden');
    return;
  }
  if (entry.source === 'terabox') {"""
assert old in t; t=t.replace(old,new,1); open(p3,"w").write(t)
print("patched", len(entries))
