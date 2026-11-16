#!/usr/bin/env python3
"""Build repo landing docs for videos 15-58 (+ 1-14 retarget reuse) from measured files only.
Outputs: ~/workspace/video-15-58-push/docs/video-motion-study-15-58.md + .json
Also updates local motion-notes.json entries with retarget_glb / retarget_frames / demo_mp4.
Nothing here invents motion: motion text comes from motion-notes.json (stats-derived)."""
import json, os
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.expanduser("~/workspace/video-15-58-push")
os.makedirs(os.path.join(OUT, "docs"), exist_ok=True)
os.makedirs(os.path.join(OUT, "tools", "video-mocap"), exist_ok=True)

notes = json.load(open(os.path.join(BASE, "motion-notes.json")))
ret_log = json.load(open(os.path.join(BASE, "retarget", "retarget_log.json")))
parse_log = json.load(open(os.path.join(BASE, "retarget", "parse_log.json")))
demo_log = json.load(open(os.path.join(BASE, "demos", "demo_log.json")))
b15 = json.load(open(os.path.join(BASE, "batch15_34_results.json")))
b35 = json.load(open(os.path.join(BASE, "batch35_58_results.json")))
results = {e["video"]: e for e in b15 + b35}

ret_by = {}
for e in ret_log:
    ret_by[(e["video"], e["model"])] = e
parse_by = {p["file"]: p for p in parse_log}
demo_by = {d["stem"]: d for d in demo_log if d.get("mp4")}
demo_by["v01-kiriko"] = {"stem": "v01-kiriko", "frames": 12, "mp4": os.path.join(BASE, "demos", "v01-kiriko-demo.mp4"),
                         "mp4_bytes": os.path.getsize(os.path.join(BASE, "demos", "v01-kiriko-demo.mp4"))}

# update local motion-notes with retarget/demo pointers (local file only, not pushed here)
for v in notes["videos"]:
    n = v["n"]
    rk = ret_by.get((n, "kiriko"))
    if rk:
        v["retarget_kiriko_glb"] = f"retarget/v{n:02d}-kiriko-retarget.glb"
        v["retarget_kiriko_frames"] = rk.get("frames_keyed")
        v["retarget_kiriko_bytes"] = rk.get("size_bytes")
    d = demo_by.get(f"v{n:02d}-kiriko")
    if d:
        v["demo_kiriko_mp4"] = f"demos/v{n:02d}-kiriko-demo.mp4"
        v["demo_kiriko_frames"] = d.get("frames")
json.dump(notes, open(os.path.join(BASE, "motion-notes.json"), "w"), indent=1)

def fmt_bytes(b):
    if b is None: return "—"
    return f"{b:,} B ({b/1048576:.2f} MiB)"

rows = []
for n in range(15, 59):
    r = results.get(n)
    note = next((v for v in notes["videos"] if v["n"] == n), {})
    if r is None:
        rows.append({"n": n, "status": "missing_from_results"})
        continue
    row = {"n": n, "share": r["share"], "canonical": r.get("canonical"),
           "owner": r.get("owner"), "caption": r.get("caption") or "",
           "status": r["status"], "error": r.get("error"),
           "duration_s": r.get("duration_s"), "size_bytes": r.get("size_bytes"),
           "resolution": f"{r.get('width')}x{r.get('height')}" if r.get("width") else None,
           "fps": None, "codec": r.get("codec"), "pose_csv": r.get("pose_csv"),
           "pose_stats": r.get("pose_stats"), "motion": note.get("motion")}
    rf = r.get("r_frame_rate") or ""
    try:
        a, b = rf.split("/"); row["fps"] = round(int(a)/int(b)) if int(b) else None
    except Exception:
        row["fps"] = None
    rk = ret_by.get((n, "kiriko"))
    if rk:
        p = parse_by.get(f"v{n:02d}-kiriko-retarget.glb", {})
        row["retarget"] = {"glb": f"retarget/v{n:02d}-kiriko-retarget.glb",
                           "action": rk.get("action"), "frames_keyed": rk.get("frames_keyed"),
                           "size_bytes": rk.get("size_bytes"),
                           "animations": p.get("animations"), "skins": p.get("skins"),
                           "image_count": p.get("image_count"), "material_count": p.get("material_count")}
        d = demo_by.get(f"v{n:02d}-kiriko")
        if d:
            row["demo"] = {"mp4": f"demos/v{n:02d}-kiriko-demo.mp4", "frames": d.get("frames"),
                           "mp4_bytes": d.get("mp4_bytes"), "engine": "BLENDER_WORKBENCH",
                           "note": "Workbench clay preview, front camera (minus-Y), 12 frames at 6 fps, 2 s. NOT textured."}
    rows.append(row)

tracked = [r for r in rows if r["status"] == "downloaded_tracked"]
failed = [r for r in rows if r["status"] == "download_failed"]

lines = []
lines.append("# Video Physics Motion Study — videos 15–58 (+ 1–14 retarget reuse)")
lines.append("")
lines.append("Same study as videos 1–14: download with the Physique Lab Video Downloader "
             "(yt-dlp 2026.10.26 + ffmpeg 8.1.2, public reels only, no gate bypass), "
             "transcode AV1/vp9 originals to H.264, track with MediaPipe PoseLandmarker Full "
             "at ~15 fps, then retarget the pose CSV to a model via the 21-job universal bone map "
             "(rotations for all bones, location only for root/hip, baked, labelled RETARGETED).")
lines.append("")
lines.append(f"Counts, videos 15–58 (44 unique: 20 in 15–34, 24 in 35–58 after de-duplication): "
             f"{len(tracked)} downloaded + tracked, {len(failed)} failed. "
             f"Kiriko retargets baked for all {len(tracked)} tracked videos in 15–58, plus all 8 tracked "
             f"videos from 1–14 reused (27 Kiriko clips total). Lae'zel + Adri clips baked for reference "
             f"videos 1, 2, 5 only (6 clips). Total retarget GLBs: 33, all parsed, all local/device-only.")
lines.append("")
lines.append("## What these clips are — and are not")
lines.append("")
lines.append("- RETARGETED 2D-proxy clips, NOT embedded clips and NOT full 3D mocap. The source is a "
             "single-camera 2D pose track; spine/chest/neck/head rotate from torso lean, legs from "
             "segment angles, hips carry the only location. They show the rhythm, bounce and lean of "
             "the source — they do not reproduce exact 3D joint angles.")
lines.append("- Arm bones are NOT driven in these clips. The pose CSVs have no elbow/wrist columns "
             "(track.py's output key list drops them), so arm segment angles cannot be computed and "
             "the retarget script skips them silently. Arms stay near rest pose. A full-landmark "
             "re-track would be needed to drive arms; it has not been done.")
lines.append("- ARM-SWING WARNING (Jay's 2026-11-03 walk rejection): Jay rejected a walk for "
             "zombie-like arm motions and wants natural arm swing, arms opposite legs, relaxed "
             "elbows. These clips do NOT solve that — with arms undriven they must NOT be presented "
             "as sexy walks with natural arm swing. The real-mocap-walk retarget to Adri (separate "
             "job) is the route for that; these video clips are rhythm/bounce/lean references.")
lines.append("- Retarget log note: the Adri-retry run overwrote retarget_log.json with only its 2 "
             "entries; the log was rebuilt from parse_log.json (frames = animation time_max x 15, "
             "cross-checked against the earlier log: v02 189, v05 1138, v22 662).")
lines.append("- Skeleton joints do NOT measure soft-tissue jiggle in millimetres. Jiggle notes are "
             "hip-centre oscillation only; butt/thigh jiggle must be driven by Verlet/XPBD chains "
             "on retarget with Jay's preview, not read off the skeleton.")
lines.append("- Demos are Workbench clay previews (front camera, minus-Y, 12 frames, 6 fps, 2 s), "
             "NOT textured renders. They prove the clip moves; they do not show the textured model.")
lines.append("- GLB clips are LOCAL/DEVICE-ONLY (1.4 GB total). They are NOT in this repo push: the "
             "snapshot push accepts UTF-8 text only. Load a clip on a device through the served "
             "Original Viewer lab (device file import); the served build does not serve these clips.")
lines.append("- Lae'zel and Adri retarget GLBs also carry their source clips (Lae'zel Scene, Adri "
             "AUTHORED_idle_60). The RETARGETED action must be selected explicitly — a plain import "
             "activates the source clip first. Kiriko clips carry ONLY the RETARGETED action.")
lines.append("- Low-detection videos (22: 25.9% filtered, 28: 44.9%, 24: 45.7%) were filtered to "
             "in-frame rows before retarget, so their clips are shorter than the source videos "
             "(22: 662 frames = 44.1 s from a 170.2 s source; 28: 1207 frames = 80.5 s from 179.2 s). "
             "Single-pose tracking follows one person only; group videos are lead-dancer tracks.")
lines.append("- Video 56 was first recorded with 0 tracked frames because its H.264 transcode was "
             "truncated (missing moov atom) when an earlier run was interrupted. It was re-transcoded "
             "from the intact original and re-tracked: 889 sampled, 100.0% detected. The 0-frame "
             "entry was corrected, not kept.")
lines.append("")
lines.append("## Per-video 15–58")
lines.append("")
lines.append("| # | Owner | Dur / size / res / fps | Pose sampled / detected | Retarget (Kiriko) | Demo |")
lines.append("|---|---|---|---|---|---|")
for r in rows:
    if r["status"] == "downloaded_tracked":
        s = r["pose_stats"] or {}
        rt = r.get("retarget") or {}
        dm = r.get("demo") or {}
        lines.append(f"| {r['n']} | {r['owner']} | {r['duration_s']} s / {fmt_bytes(r['size_bytes'])} / "
                     f"{r['resolution']} / {r['fps']} fps | {s.get('sampled_total')} / {s.get('detected_pct_filtered')}% | "
                     f"{rt.get('frames_keyed')} frames, {fmt_bytes(rt.get('size_bytes'))}, "
                     f"{rt.get('action')} | {dm.get('frames')} frames, {fmt_bytes(dm.get('mp4_bytes'))} |")
    else:
        lines.append(f"| {r['n']} | — | FAILED | — | NOT retargeted | — |")
lines.append("")
lines.append("## Failed downloads 15–58 (exact errors, no clip claimed)")
lines.append("")
for r in failed:
    lines.append(f"- **{r['n']}** {r['share']} → {r.get('canonical') or 'no canonical resolved'}: `{r.get('error','').strip()}`")
lines.append("")
lines.append("## 1–14 retarget reuse")
lines.append("")
lines.append("| Video | Kiriko frames | Lae'zel frames | Adri frames |")
lines.append("|---|---|---|---|")
for n in [1, 2, 3, 4, 5, 9, 10, 14]:
    k = ret_by.get((n, "kiriko"), {}).get("frames_keyed")
    l = ret_by.get((n, "laezel"), {}).get("frames_keyed", "—")
    a = ret_by.get((n, "adri"), {}).get("frames_keyed", "—")
    lines.append(f"| {n} | {k} | {l} | {a} |")
lines.append("")
lines.append("Lae'zel/Adri for other videos are NOT claimed — the validation subset was 1, 2, 5 only. "
             "Adri v01/v02 first failed with rc −9 (process killed, RAM contention with other Blender "
             "jobs running); both succeeded on retry once the contention cleared.")
lines.append("")
lines.append("## Still not done")
lines.append("")
lines.append("- Real phone test in Jay's hand (deployable build first, per sequence). Served build "
             "check is a headed-browser job for the parent: open the served Physique Lab, Original "
             "Viewer lab, import a device retarget GLB, confirm the RETARGETED action plays and the "
             "camera/poke controls respond. Headless screenshots are NOT accepted as proof (Jay's "
             "2026-11-03 headed-browser rule).")
lines.append("- No deployed URL is claimed here. Vercel dashboard import is the pending route "
             "(MCP create-git-project failed 403 on team scope; do not retry unchanged).")
lines.append("- Failed videos (25 in 15–58) need a user-uploaded file or a live-browser download; "
             "they are not retargeted and no homework list beyond this line is given.")
lines.append("- Arm driving needs a full-landmark re-track (elbow/wrist columns in track.py output).")
lines.append("- Per-character jiggle tuning + Jay's preview confirmation per clip.")
lines.append("- The 5 unique new video links recorded 2026-11-03 (shares 1E2pryQGJg, 1LufuqBzKZ, "
             "1Fx1QPPjnD, 1H9gYJQc7c, 1HZYTF72M8 sent twice) are NOT in this batch; they await a "
             "parent steer, not silently added.")
lines.append("")
lines.append("## Files (local only unless pushed here)")
lines.append("")
lines.append("- `~/workspace/video-mocap/motion-notes.json` — full notes, videos 1–58 (this job appended 15–58).")
lines.append("- `~/workspace/video-mocap/batch15_34_results.json`, `batch35_58_results.json` — download/track records.")
lines.append("- `~/workspace/video-mocap/retarget/*.glb` — 33 clips, device-only.")
lines.append("- `~/workspace/video-mocap/retarget/retarget_log.json`, `parse_log.json` — bake + parse records.")
lines.append("- `~/workspace/video-mocap/demos/*-demo.mp4` — 33 Workbench demos, 2 s / 12 frames each.")
lines.append("- `tools/video-mocap/*.py` in this push — retarget.py, retarget_batch.py, demo_batch.py, "
             "render_demo.py, parse_retarget.py, append_notes_15_58.py, batch56_58.py, check_action3.py.")
lines.append("")
md = "\n".join(lines)
open(os.path.join(OUT, "docs", "video-motion-study-15-58.md"), "w").write(md)
data = {"schema": "physique-lab.video-motion-study-15-58/1",
        "counts": {"total_unique_15_58": 44, "tracked": len(tracked), "failed": len(failed),
                   "kiriko_clips_total": 27, "laezel_clips": 3, "adri_clips": 3, "retarget_glbs_total": 33,
                   "demos_total": 33},
        "videos": rows,
        "retarget_1_14": {str(n): {"kiriko_frames": ret_by.get((n, "kiriko"), {}).get("frames_keyed"),
                                   "laezel_frames": ret_by.get((n, "laezel"), {}).get("frames_keyed"),
                                   "adri_frames": ret_by.get((n, "adri"), {}).get("frames_keyed")}
                          for n in [1, 2, 3, 4, 5, 9, 10, 14]},
        "caveats": ["2D-proxy retarget, not full 3D mocap", "arms not driven (no elbow/wrist CSV columns)",
                    "hip-centre oscillation only, not tissue displacement in mm",
                    "Workbench clay demos, not textured", "GLBs device-only, not served",
                    "Lae'zel/Adri GLBs also carry source clips; select RETARGETED explicitly"]}
json.dump(data, open(os.path.join(OUT, "docs", "video-motion-study-15-58.json"), "w"), indent=1)
print(f"wrote md {len(md)} chars, rows tracked={len(tracked)} failed={len(failed)}")
# copy scripts into staging
import shutil
for f in ["retarget.py", "retarget_batch.py", "demo_batch.py", "render_demo.py", "parse_retarget.py",
          "append_notes_15_58.py", "batch56_58.py", "check_action3.py"]:
    shutil.copy(os.path.join(BASE, f), os.path.join(OUT, "tools", "video-mocap", f))
print("staged files:")
for root, _, files in os.walk(OUT):
    for fn in files:
        p = os.path.join(root, fn)
        print(" ", os.path.relpath(p, OUT), os.path.getsize(p))
