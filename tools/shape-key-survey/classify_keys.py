"""Classify shape keys from probe_results.json into face/eyes/body/clothing/
anatomy/animation/other. Prints a compact per-model summary + full face lists.
"""
import json, re

FACE_RE = re.compile(r"(smile|frown|blink|wink|jaw|lip|mouth|mouf|teef|brow|cheek|nose|tongue|kiss|pout|pucker|grin|sad|happy|angry|surpris|squint|face|chin|teeth|eyelid|gaze|look|talk|viseme|phoneme|expr|emotion|laugh|cry|shout|whistle|blow|suck|lick|bite|open.?mouth|close.?mouth|fhm|phm|\bhead\b)", re.I)
EYE_RE = re.compile(r"(iris|pupil|cornea|sclera|\beye\b|eyeball)", re.I)
BODY_RE = re.compile(r"(breast|boob|hip|waist|thigh|butt|glute|belly|stomach|chest|shoulder|arm|leg|foot|hand|finger|neck|back|torso|weight|muscle|fat|thin|tall|short|body|fbm|pbm|jcm|ctr|morph|shape|curve|bend|twist|stretch|fitness|voluptuous|scl|bodyshape|^cs_)", re.I)
CLOTH_RE = re.compile(r"(shirt|skirt|dress|bra|panties|stocking|shoe|boot|harness|glove|\btop\b|outfit|cloth|sleeve|collar|apron|underwear|lingerie|bikini|swimsuit|pants|shorts|jacket|coat|hat|cap)", re.I)
ANAT_RE = re.compile(r"(nipple|pussy|anus|clit|penis|vagina|areola|urethra|genital|labia|mons|cock|dick|vulva|gens|gen center)", re.I)
ANIM_RE = re.compile(r"(pose|action|anim|dance|walk|run|sit|stand|idle|gesture)", re.I)

def classify(mesh, name):
    n = name
    # Daz prefix rules first (most reliable signal in these files)
    if re.match(r"eJCM", n, re.I) or re.match(r"eCTR", n, re.I):
        return "face"          # expression joint-corrective / expression control
    if re.match(r"pJCM", n, re.I):
        return "body"          # pose joint-corrective
    if re.match(r"(FHM|PHM)", n, re.I):
        return "face"          # (partial) head morph
    if re.match(r"(FBM|PBM)", n, re.I):
        return "body"          # (partial) body morph
    if re.match(r"CTR", n, re.I):
        return "body"          # control morph (body)
    if re.match(r"APR_", n, re.I):
        return "anatomy"       # anatomy-preset morphs
    if ANAT_RE.search(n):
        return "anatomy"
    if EYE_RE.search(n) and ("eye" in mesh.lower() or "iris" in n.lower() or "pupil" in n.lower() or "cornea" in n.lower()):
        return "eyes"
    if FACE_RE.search(n):
        return "face"
    if CLOTH_RE.search(n):
        return "clothing"
    if BODY_RE.search(n):
        return "body"
    if ANIM_RE.search(n):
        return "animation"
    if EYE_RE.search(n):
        return "eyes"
    return "other"

results = json.load(open("/home/hatch/workspace/shape-key-survey/probe_results.json"))
for r in results:
    if "error" in r:
        print(f"\n### {r['model']} — ERROR: {r['error'][:200]}")
        continue
    print(f"\n### {r['model']} — {r['total_keys']} keys on {r['meshes_with_keys']} meshes, "
          f"{len(r['armatures'])} armatures, {r['actions']} actions, file {r['size_mb']} MB")
    cats = {"face": [], "eyes": [], "body": [], "clothing": [], "anatomy": [], "animation": [], "other": []}
    drivers = []
    for m in r["meshes"]:
        for k in m["keys"]:
            if k.lower() == "basis":
                continue
            cats[classify(m["mesh"], k)].append(f"{m['mesh']}:{k}")
        drivers.extend(m.get("drivers", []))
    for c in ["face", "eyes", "body", "clothing", "anatomy", "animation", "other"]:
        items = cats[c]
        print(f"  {c}: {len(items)}")
        if c in ("face", "eyes") and items:
            for it in items[:60]:
                print(f"      {it}")
            if len(items) > 60:
                print(f"      ... +{len(items)-60} more")
        elif items:
            for it in items[:12]:
                print(f"      {it}")
            if len(items) > 12:
                print(f"      ... +{len(items)-12} more")
    if drivers:
        print(f"  drivers on shape keys: {len(drivers)} e.g. {drivers[:5]}")
    for a in r["armatures"]:
        print(f"  armature {a['armature']}: {a['bones']} bones, {a['face_bones']} face bones")
    if r.get("action_names"):
        print(f"  actions: {r['action_names'][:12]}")
