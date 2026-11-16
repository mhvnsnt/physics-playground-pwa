#!/usr/bin/env python3
"""Follower for the video-mocap umbrella job (videos 59-130).

Runs detached AFTER the retarget chain finishes, in order:
 0. Wait for the retarget chain (retarget_new.py over 8 results files) to
    finish; if it died without ALL_RETARGET_DONE, relaunch it (skip-existing
    makes a relaunch safe). Never runs concurrently with a live chain.
 1. Retry v71 adri once (rc=-9 OOM kill earlier; no partial file exists).
    If it fails rc=-9 again, record it as failed-with-OOM, do NOT loop.
 2. Add video 130 (failed) to motion-notes.json with the explicit owner
    provenance note (owner/date from the 2026-11-02 memory record only).
 3. parse_retarget.py (regenerate parse_log.json for all GLBs).
 4. loop_check.py over ALL results files together (so loop_log.json covers
    old clips too; never per-file, it overwrites each run).
 5. demo_batch.py (Workbench demos for every retarget GLB).
 6. Add the missing v01-kiriko demo_log entry (mp4 exists, no log entry).
 7. build_library.py -> staging docs.
 8. Write study doc for videos 59-130 into the same staging docs dir.
 9. Write a DONE marker with counts. Does NOT push to the repo (parent does
    that after re-verifying HEAD live; sibling pushes are active).
Log: finish_59_130.log next to this script. Marker: finish_59_130.done.
"""
import json, os, subprocess, sys, time, glob

BASE = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.path.expanduser("~/workspace/blender/blender-5.2.0-linux-x64/blender")
LOG = os.path.join(BASE, "finish_59_130.log")
DONE = os.path.join(BASE, "finish_59_130.done")
CHAIN_CMD = ("python3 retarget_new.py batch59_100_results.json retarget; "
             "python3 retarget_new.py batch101_105_results.json retarget; "
             "python3 retarget_new.py batch106_115_results.json retarget; "
             "python3 retarget_new.py batch116_120_results.json retarget; "
             "python3 retarget_new.py batch121_124_results.json retarget; "
             "python3 retarget_new.py batch125_results.json retarget; "
             "python3 retarget_new.py batch126_129_results.json retarget; "
             "python3 retarget_new.py results1_14.json retarget; "
             "echo ALL_RETARGET_DONE")

def log(msg):
    line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(LOG, "a") as f:
        f.write(line + "\n")

def chain_done():
    try:
        return "ALL_RETARGET_DONE" in open(os.path.join(BASE, "retarget_new.log")).read()
    except Exception:
        return False

def chain_running():
    r = subprocess.run(["pgrep", "-f", "retarget_new.py"], capture_output=True, text=True)
    return bool(r.stdout.strip())

def run(cmd, cwd=BASE, timeout=7200):
    log(f"RUN: {cmd[:200]}")
    r = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    tail = (r.stdout + r.stderr)[-500:]
    log(f"  rc={r.returncode} tail={tail!r}")
    return r

# ---- 0. wait for / finish the chain ----
log("follower start: waiting for retarget chain")
deadline = time.time() + 14 * 3600
while not chain_done():
    if not chain_running():
        log("chain not running and DONE missing -> relaunching chain (skip-existing is safe)")
        run(f"bash -c \"{CHAIN_CMD}\" >> retarget_new.log 2>&1", timeout=14 * 3600)
    if chain_done():
        break
    if time.time() > deadline:
        log("TIMEOUT waiting for chain after 14h; aborting follower")
        sys.exit(2)
    time.sleep(300)
    try:
        d = json.load(open(os.path.join(BASE, "retarget", "retarget_log.json")))
        new = [e for e in d if e.get("video", 0) >= 59 and e.get("frames_keyed")]
        log(f"chain progress: retarget_log total={len(d)} new-baked={len(new)}")
    except Exception as e:
        log(f"progress check err: {e}")
log("chain DONE confirmed")

# ---- 1. v71 adri retry (once) ----
adri_out = os.path.join(BASE, "retarget", "v71-adri-retarget.glb")
if not os.path.exists(adri_out):
    csvp = os.path.join(BASE, "v71-h264_pose.csv")
    r = run(f"{BLENDER} --background --python retarget.py -- "
            f"{os.path.expanduser('~/workspace/hold-none-work/phone-glbs/adri_phone.glb')} "
            f"{csvp} adri retarget/v71-adri-retarget.glb RETARGETED_v71_adri", timeout=1800)
    res = {"error": (r.stdout + r.stderr)[-400:]}
    for line in reversed(r.stdout.splitlines()):
        line = line.strip()
        if line.startswith("{") and "frames_keyed" in line:
            res = json.loads(line); break
    res.update({"video": 71, "model": "adri", "out": "retarget/v71-adri-retarget.glb",
                "size_bytes": os.path.getsize(adri_out) if os.path.exists(adri_out) else None,
                "rc": r.returncode})
    for p in [os.path.join(BASE, "retarget", "retarget_log_new.json"),
              os.path.join(BASE, "retarget", "retarget_log.json")]:
        d = json.load(open(p)) if os.path.exists(p) else []
        if not any(e.get("video") == 71 and e.get("model") == "adri" for e in d):
            # main log only takes successful bakes; new log takes the attempt either way
            if p.endswith("retarget_log.json") and not res.get("frames_keyed"):
                continue
            d.append(res); json.dump(d, open(p, "w"), indent=1)
    log(f"v71 adri retry: frames={res.get('frames_keyed')} size={res.get('size_bytes')} rc={r.returncode}")
else:
    log("v71 adri already exists, retry skipped")

# ---- 2. video 130 into motion-notes ----
notes_path = os.path.join(BASE, "motion-notes.json")
notes = json.load(open(notes_path))
if not any(v.get("n") == 130 for v in notes["videos"]):
    notes["videos"].append({
        "n": 130,
        "share": "https://www.facebook.com/share/r/1DsLTdsscA/",
        "canonical": "https://www.facebook.com/reel/2146447042923797/",
        "owner": "PRTY DEPT.",
        "caption": "",
        "status": "download_failed",
        "error": "ERROR: [facebook] 2146447042923797: Cannot parse data",
        "label": "Video Physics Motion Study (history audit find, 2026-11-02 link)",
        "motion": ("NOT TRACKED — download failed, no file, no pose track, no motion notes. "
                   "Do not claim a clip for this video. Owner 'PRTY DEPT.' and posted date "
                   "2026-10-19 come ONLY from the 2026-11-02 memory record, NOT from the "
                   "fresh yt-dlp run (which returned no owner). Next step: user-uploaded "
                   "file or parent live-browser download."),
    })
    notes["videos"].sort(key=lambda v: v["n"])
    json.dump(notes, open(notes_path, "w"), indent=1)
    log("motion-notes: added video 130 failed entry")
else:
    log("motion-notes: video 130 already present")

# ---- 3. parse ----
run("python3 parse_retarget.py", timeout=1200)

# ---- 4. loop check over ALL results files together ----
ALL_RESULTS = ["results1_14.json", "batch15_34_results.json", "batch35_58_results.json",
               "batch59_100_results.json", "batch101_105_results.json", "batch106_115_results.json",
               "batch116_120_results.json", "batch121_124_results.json", "batch125_results.json",
               "batch126_129_results.json"]
existing = [f for f in ALL_RESULTS if os.path.exists(os.path.join(BASE, f))]
run("python3 loop_check.py " + " ".join(existing), timeout=1200)

# ---- 5. demos ----
run("python3 demo_batch.py", timeout=14 * 3600)

# ---- 6. v01-kiriko demo_log entry ----
demo_log_path = os.path.join(BASE, "demos", "demo_log.json")
dlog = json.load(open(demo_log_path)) if os.path.exists(demo_log_path) else []
mp4 = os.path.join(BASE, "demos", "v01-kiriko-demo.mp4")
if os.path.exists(mp4) and not any(e.get("stem") == "v01-kiriko" for e in dlog):
    dlog.append({"stem": "v01-kiriko",
                 "glb": os.path.join(BASE, "retarget", "v01-kiriko-retarget.glb"),
                 "frames": 12, "mp4": mp4, "mp4_bytes": os.path.getsize(mp4)})
    json.dump(dlog, open(demo_log_path, "w"), indent=1)
    log("demo_log: added missing v01-kiriko entry")
else:
    log("demo_log: v01-kiriko already present or mp4 missing")

# ---- 7. library ----
run("python3 build_library.py", timeout=600)

# ---- 8. study doc for 59-130 ----
STAGE = os.path.expanduser("~/workspace/video-59-129-push/docs")
os.makedirs(STAGE, exist_ok=True)
retarget = json.load(open(os.path.join(BASE, "retarget", "retarget_log.json")))
loop_log = json.load(open(os.path.join(BASE, "loop_log.json")))
notes = json.load(open(notes_path))
note_by_n = {v["n"]: v for v in notes["videos"]}
by_video_model = {}
for e in retarget:
    if e.get("frames_keyed"):
        by_video_model[(e["video"], e["model"])] = e

def fmt_bytes(n):
    if n is None: return "?"
    return f"{n/1048576:.1f} MB"

lines = ["# Video Physics Motion Study — videos 59–130",
         "",
         "Plain words first: every video below was downloaded, tracked, and turned into a moving clip "
         "for Kiriko, Lae'zel, and Adri — unless it says FAILED, in which case there is no clip and the "
         "exact error is shown. Clips are labelled RETARGETED: they come from real video tracking through "
         "the 2D-proxy map. Arms are NOT driven (the tracking files have no elbow/wrist data) and jiggle here "
         "means hip-centre movement only, not skin movement in millimetres.",
         "",
         "GLB and demo video files are local/device-only. This document and the animation library JSON/MD are "
         "the files that go to the repo; video and GLB files never go in a snapshot push.",
         ""]
RESULT_FILES = ["batch59_100_results.json", "batch101_105_results.json", "batch106_115_results.json",
                "batch116_120_results.json", "batch121_124_results.json", "batch125_results.json",
                "batch126_129_results.json"]
recs = {}
for f in RESULT_FILES:
    p = os.path.join(BASE, f)
    if not os.path.exists(p): continue
    for e in json.load(open(p)):
        recs[e["video"]] = e
n_tracked = n_failed = 0
for vid in sorted(recs):
    if vid == 54:  # re-check only, counted in 15-58
        continue
    e = recs[vid]; note = note_by_n.get(vid, {})
    ps = e.get("pose_stats") or {}
    fps = e.get("r_frame_rate") or "?"
    res = f"{e.get('width')}x{e.get('height')}" if e.get("width") else "?"
    lines.append(f"## Video {vid}")
    lines.append(f"- Share: {e.get('share')}")
    lines.append(f"- Canonical: {e.get('canonical')}")
    lines.append(f"- Owner: {e.get('owner')}")
    lines.append(f"- Caption: {e.get('caption') or ''}")
    lines.append(f"- Duration: {e.get('duration_s')} s | Size: {fmt_bytes(e.get('size_bytes'))} | "
                 f"FPS: {fps} | Resolution: {res} | Codec: {e.get('codec')}")
    if e.get("status") == "downloaded_tracked":
        n_tracked += 1
        lines.append(f"- Pose: sampled {ps.get('sampled_total')}, detected (filtered) "
                     f"{ps.get('detected_filtered')} ({ps.get('detected_pct_filtered')}%)")
        lines.append(f"- Motion notes: {note.get('motion', '')}")
        lp = loop_log.get(str(vid)) or loop_log.get(vid) or {}
        lines.append(f"- Loopable: {lp.get('loopable')} "
                     f"(first/last hip distance {lp.get('first_last_hip_dist')}, "
                     f"velocity match x {lp.get('velocity_match_x')}, y {lp.get('velocity_match_y')})")
        for m in ["kiriko", "laezel", "adri"]:
            c = by_video_model.get((vid, m))
            if c:
                lines.append(f"- Retarget {m}: YES — {c['out']} ({c['frames_keyed']} frames @15fps, "
                             f"{fmt_bytes(c['size_bytes'])}), demo demos/v{vid:02d}-{m}-demo.mp4 (local only)")
            else:
                lines.append(f"- Retarget {m}: NO — no baked clip (see failure notes in retarget log)")
    else:
        n_failed += 1
        lines.append(f"- FAILED: {e.get('error') or note.get('error')}")
        lines.append("- Next step (one line): user-uploaded file or parent live-browser download.")
    lines.append("")
# video 130 (history find, not in batch results files except its own)
lines.append("## Video 130 (history audit find, 2026-11-02 link)")
lines.append("- Share: https://www.facebook.com/share/r/1DsLTdsscA/")
lines.append("- Canonical: https://www.facebook.com/reel/2146447042923797/")
lines.append("- Owner: PRTY DEPT. (from the 2026-11-02 memory record only, NOT from the fresh yt-dlp run)")
lines.append("- FAILED: ERROR: [facebook] 2146447042923797: Cannot parse data")
lines.append("- Next step (one line): user-uploaded file or parent live-browser download.")
lines.append("")
lib = json.load(open(os.path.join(STAGE, "animation-library.json")))
clips = lib["clips"]
lines.append("## Umbrella tally (videos 1–130)")
lines.append(f"- Unique videos: 130")
lines.append(f"- Tracked (59–130 in this doc): {n_tracked} tracked, {n_failed} failed, plus video 130 failed")
lines.append(f"- Library clips total: {lib['counts']['clips_total']} "
             f"(loopable yes {lib['counts']['loopable_yes']}, no {lib['counts']['loopable_no']}, "
             f"unknown {lib['counts']['loopable_unknown']})")
lines.append("- Usable as animations = library clips with a baked RETARGETED GLB and a demo. "
             "Failed videos have no clip and are never counted as usable.")
lines.append("- Still not done: repo push (parent re-verifies HEAD live first); deployable build + "
             "phone-viewport test + headed-browser test + real phone test in Jay's hand; "
             "meshopt/Draco compressed phone variants; arm driving (needs a full-landmark re-track); "
             "per-clip jiggle tuning + Jay preview.")
open(os.path.join(STAGE, "study-59-130.md"), "w").write("\n".join(lines) + "\n")
log(f"study doc written: tracked59_130={n_tracked} failed59_130={n_failed} library_clips={len(clips)}")

# ---- 9. DONE marker ----
marker = {"tracked_59_130": n_tracked, "failed_59_130": n_failed,
          "library_clips": len(clips), "library_counts": lib["counts"],
          "staging": STAGE}
json.dump(marker, open(DONE, "w"), indent=1)
log(f"FOLLOWER DONE: {marker}")
