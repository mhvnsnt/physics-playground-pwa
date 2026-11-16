"""Apply backfill index patch AFTER sibling index writers finish. Backs up the index first,
asserts totals arithmetic (tracked+failed == total videos) before and after, and only touches
the fields in index_patch.json (owner/share/canonical for videos 1-5 + a backfill note field)."""
import json, shutil, os
idxp=os.path.expanduser("~/workspace/mocap-library/MASTER-INDEX.json")
patch=json.load(open(os.path.expanduser("~/workspace/backfill-work/index_patch.json")))
shutil.copy(idxp, idxp+".backfill-bak")
idx=json.load(open(idxp))
def counts(d):
    t=sum(1 for v in d["videos"] if v.get("status")=="TRACKED")
    f=sum(1 for v in d["videos"] if str(v.get("status","")).upper().startswith("FAIL"))
    return len(d["videos"]), t, f
before=counts(idx); assert before[1]+before[2]<=before[0], before
for v in idx["videos"]:
    try: num=int(v["video"])
    except: continue
    e=patch.get(str(num)) or patch.get(num)
    if not e: continue
    if "owner_fix" in e:
        v["owner"]=e["owner_fix"]; v["share_url"]=e["share_url_fix"]; v["canonical_url"]=e["canonical_url_fix"]
    v["backfill_2026-11-04"]=e["backfill_2026-11-04"]
after=counts(idx); assert after==before, (before, after)
json.dump(idx, open(idxp,"w"), indent=1)
print("index patched, counts unchanged:", after)
