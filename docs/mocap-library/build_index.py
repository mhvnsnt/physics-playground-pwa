#!/usr/bin/env python3
"""MASTER INDEX builder v1.0 — mocap library.
Reads batch results, tracked.json, face summaries, failed list evidence,
probes mp4s, parses retarget GLB headers, hashes mp4s + retarget GLBs.
Writes MASTER-INDEX.json + per-video rows. Rerunnable: same inputs -> same index.
"""
import json, glob, os, hashlib, struct, subprocess, re, csv

VM = "/home/hatch/workspace/video-mocap"
OUT = "/home/hatch/workspace/mocap-library"
os.makedirs(OUT, exist_ok=True)

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def probe(p):
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,codec_name,r_frame_rate,avg_frame_rate,nb_frames",
            "-show_entries", "format=duration,size", "-of", "json", p],
            capture_output=True, text=True, timeout=60)
        j = json.loads(r.stdout)
        s = (j.get("streams") or [{}])[0]
        f = j.get("format", {})
        fps = s.get("r_frame_rate") or s.get("avg_frame_rate")
        if fps and "/" in fps:
            a, b = fps.split("/"); fps = round(int(a) / int(b), 3) if int(b) else None
        return {"duration_s": float(f["duration"]) if f.get("duration") else None,
                "size_bytes": int(f["size"]) if f.get("size") else os.path.getsize(p),
                "width": s.get("width"), "height": s.get("height"),
                "codec": s.get("codec_name"), "fps": fps,
                "nb_frames": int(s["nb_frames"]) if s.get("nb_frames") else None}
    except Exception as e:
        return {"probe_error": str(e), "size_bytes": os.path.getsize(p)}

def glb_anim(p):
    with open(p, "rb") as f:
        magic, ver, length = struct.unpack("<III", f.read(12))
        clen, ctype = struct.unpack("<II", f.read(8))
        j = json.loads(f.read(clen))
    acc = j.get("accessors", [])
    anims = []
    for a in j.get("animations", []):
        kfs = 0
        for s in a.get("samplers", []):
            ai = s.get("input")
            if ai is not None and ai < len(acc):
                kfs = max(kfs, acc[ai].get("count", 0))
        anims.append({"name": a.get("name"), "channels": len(a.get("channels", [])),
                      "samplers": len(a.get("samplers", [])), "max_keyframes": kfs})
    return {"meshes": len(j.get("meshes", [])), "skins": len(j.get("skins", [])),
            "animations": anims}

def csv_rows(p):
    try:
        with open(p, newline="") as f:
            return sum(1 for _ in f) - 1
    except Exception:
        return None

# --- gather batch results ---
results = {}
for f in glob.glob(VM + "/batch*_results.json"):
    try:
        d = json.load(open(f))
        for x in d if isinstance(d, list) else []:
            results[int(x["video"])] = x
    except Exception as e:
        print("skip", f, e)
print("batch videos:", len(results))

tracked = json.load(open(VM + "/face-mocap/tracked.json"))
tracked_nums = sorted(int(t["video"]) for t in tracked)
print("tracked.json:", len(tracked_nums))

# face summaries
summaries = {}
for f in glob.glob(VM + "/face-mocap/*_summary.json"):
    try:
        summaries[os.path.basename(f)] = json.load(open(f))
    except Exception:
        pass

def find_face_summary(vnum):
    for name, s in summaries.items():
        if re.search(rf"v0*{vnum}[^0-9]", name) or name.startswith(f"v{vnum:03d}_"):
            return s
    return None

# motion type classifier (slug/caption keywords; marked derived)
def classify(caption, slug):
    t = ((caption or "") + " " + (slug or "")).lower()
    if "tutorial" in t or "blender" in t or "snorlax" in t or "pikachu" in t:
        return "tutorial_screen"
    if "lip" in t or "pms" in t:
        return "lip_face_closeup"
    if "dance" in t or "dancing" in t or "twerk" in t or "choreo" in t:
        return "dance"
    if "walk" in t:
        return "walk"
    if "stretch" in t or "mobility" in t or "flexib" in t or "spine" in t:
        return "stretch"
    if "hip" in t or "glute" in t or "jiggle" in t or "booty" in t or "butt" in t:
        return "hip_jiggle"
    if "yoga" in t or "pilates" in t or "workout" in t or "gym" in t or "fitness" in t:
        return "fitness"
    return "other_body"

videos = []
# 1-130 from batch results + tracked
for vnum in range(1, 131):
    r = results.get(vnum, {})
    status = r.get("status")
    mp4 = r.get("file")
    mp4_path = os.path.join(VM, mp4) if mp4 and os.path.exists(os.path.join(VM, mp4)) else None
    if not mp4_path:
        # glob fallback
        cands = sorted(glob.glob(VM + f"/v{vnum:02d}*.mp4") + glob.glob(VM + f"/v{vnum:03d}*.mp4"))
        cands = [c for c in cands if "-h264" not in c and "-pose" not in c]
        mp4_path = cands[0] if cands else None
    tracked_flag = vnum in tracked_nums
    entry = {"video": vnum, "share_url": r.get("share"), "canonical_url": r.get("canonical"),
             "owner": r.get("owner"), "caption": r.get("caption"),
             "status": "TRACKED" if tracked_flag else ("FAILED" if status == "download_failed" else "UNKNOWN"),
             "download_error": r.get("error") if status == "download_failed" else None,
             "motion_type_derived": classify(r.get("caption"), r.get("slug")),
             "mp4": os.path.basename(mp4_path) if mp4_path else None}
    if mp4_path:
        pr = probe(mp4_path)
        entry["video_file"] = pr
        entry["video_sha256"] = sha256(mp4_path)
        pose_csv = r.get("pose_csv")
        pc = os.path.join(VM, pose_csv) if pose_csv and os.path.exists(os.path.join(VM, pose_csv)) else None
        if not pc:
            cands = sorted(glob.glob(VM + f"/*{vnum:02d}*pose*.csv") + glob.glob(VM + f"/v{vnum:03d}*pose*.csv"))
            pc = cands[0] if cands else None
        entry["pose_csv"] = os.path.basename(pc) if pc else None
        entry["pose_rows"] = csv_rows(pc) if pc else None
        s = find_face_summary(vnum)
        if s:
            entry["face"] = {"sampled_frames": s.get("sampled_frames"), "face_detect_rate": s.get("face_detect_rate"),
                             "hands_any_rate": s.get("hands_any_rate"), "pose_detect_rate": s.get("pose_detect_rate")}
        prate = None
        if s: prate = s.get("pose_detect_rate")
        elif r.get("pose_stats"): prate = r["pose_stats"].get("detected_pct_filtered", 0) / 100.0 if r["pose_stats"].get("detected_pct_filtered") else None
        entry["pose_detect_rate"] = prate
        entry["quality_tier"] = ("A" if prate is not None and prate >= 0.9 else
                                 "B" if prate is not None and prate >= 0.5 else "C")
    # retarget clips
    clips = []
    for gp in sorted(glob.glob(VM + f"/retarget/v{vnum:02d}-*-retarget.glb") + glob.glob(VM + f"/retarget/v{vnum:03d}-*-retarget.glb")):
        m = re.search(r"v\d+-(\w+)-retarget\.glb", os.path.basename(gp))
        info = glb_anim(gp)
        clips.append({"model": m.group(1) if m else "?", "file": os.path.basename(gp),
                      "size_bytes": os.path.getsize(gp), "sha256": sha256(gp),
                      "meshes": info["meshes"], "skins": info["skins"], "animations": info["animations"]})
    entry["retarget_clips"] = clips
    videos.append(entry)
    print(f"v{vnum}: {entry['status']} clips={len(clips)}", flush=True)

# 131-134 from their folders/reports (metadata verified by the jobs that made them)
extra = {
 131: {"share_url": "https://www.facebook.com/share/r/1FHqwP7rjk/", "canonical_url": "https://www.facebook.com/reel/2062705517715882", "owner": "Barli Banks", "caption": "PMS Can't Stop The Lip Combo", "motion_type_derived": "lip_face_closeup"},
 132: {"share_url": "https://www.facebook.com/share/r/17q6ivRhgx/", "canonical_url": "https://www.facebook.com/reel/1115542341072794", "owner": "Charity Jacob Fitness", "caption": "Full body mobility and flexibility stretch", "motion_type_derived": "stretch"},
 133: {"share_url": "https://www.facebook.com/share/r/1FzTJZSCVe/", "canonical_url": "https://www.facebook.com/reel/1313908164140329", "owner": "Dylan Brooks", "caption": "Create a soft, jiggly belly for Snorlax using Cloth + Surface Deform in Blender", "motion_type_derived": "tutorial_screen"},
 134: {"share_url": "https://www.facebook.com/share/r/19gjY581Sx/", "canonical_url": "https://www.facebook.com/reel/1011406481986427", "owner": "Dylan Brooks", "caption": "Give Pikachu a soft, squishy belly using Cloth + Surface Deform in Blender", "motion_type_derived": "tutorial_screen"},
}
for vnum, meta in extra.items():
    d = os.path.join(VM, f"video{vnum}")
    mp4 = os.path.join(d, f"v{vnum}.mp4")
    entry = {"video": vnum, **meta, "status": "TRACKED", "mp4": f"v{vnum}.mp4"}
    if os.path.exists(mp4):
        entry["video_file"] = probe(mp4); entry["video_sha256"] = sha256(mp4)
        pc = os.path.join(d, f"v{vnum}_pose.csv")
        entry["pose_csv"] = f"v{vnum}_pose.csv"; entry["pose_rows"] = csv_rows(pc) if os.path.exists(pc) else None
    entry["retarget_clips"] = []
    entry["quality_tier"] = "METHOD_ONLY" if vnum >= 133 else "A"
    videos.append(entry)
    print(f"v{vnum}: TRACKED (extra)", flush=True)

index = {"pipeline": "mocap-library build_index.py v1.0",
         "built_from": "batch*_results.json, face-mocap/tracked.json, face summaries, video131-134 folders, retarget GLB headers",
         "notes": "Tracking CSVs are not playable clips. Retarget clips are 2D-plane proxy retargets (retarget.py) unless noted. Hashes are SHA-256 of files on disk at index time. Raw videos ~12GB total are NOT in git; index+hash+URL is the rerun key.",
         "videos": videos}
with open(os.path.join(OUT, "MASTER-INDEX.json"), "w") as f:
    json.dump(index, f, indent=1)
print("DONE videos:", len(videos))
