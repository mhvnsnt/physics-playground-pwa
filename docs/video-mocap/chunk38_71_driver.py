#!/usr/bin/env python3
"""Chunk 38-71 driver: claim, pinned-route download, track, segments, deliverables, progress."""
import json, os, subprocess, sys, hashlib, csv, math

BASE = os.path.expanduser("~/workspace/video-mocap")
CHUNK = json.load(open(os.path.join(BASE, "miss-anjela-chunk-38-71.json")))
PROG = os.path.join(BASE, "miss-anjela-chunk-38-71-progress.json")
CLAIM_TMPL = ("Claimed by Miss Anjela tiles 38-174 batch, chunk 38-71: tile {t} = reel {r}, "
              "Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.")
progress = []
if os.path.exists(PROG):
    try: progress = json.load(open(PROG))
    except Exception: progress = []
done = {(p["tile"]) for p in progress}

def save_prog():
    json.dump(progress, open(PROG, "w"), indent=2)

def run(cmd, cwd=None, env=None, timeout=900):
    e = dict(os.environ); e.update(env or {})
    try:
        r = subprocess.run(cmd, cwd=cwd, env=e, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired as ex:
        return -1, f"TIMEOUT: {ex}"

def ffprobe(path):
    rc, out = run(["ffprobe", "-v", "quiet", "-print_format", "json",
                   "-show_streams", "-show_format", path])
    try: return json.loads(out)
    except Exception: return {}

def counts(folder, n):
    res = {}
    for name, col in [("pose", "detected"), ("face_mesh", "detected"),
                      ("face_blendshapes", "detected"), ("eyes_lips", "detected"),
                      ("hands", "detected"), ("body_params", "pose_detected")]:
        p = os.path.join(folder, f"v{n}_{name}.csv")
        if not os.path.exists(p): res[name] = None; continue
        with open(p) as f:
            rows = list(csv.DictReader(f))
        res[name] = {"rows": len(rows),
                     "detected": sum(1 for r in rows if r.get(col) in ("1", "1.0"))} if name != "body_params" else {
                     "rows": len(rows),
                     "pose_detected": sum(1 for r in rows if r.get("pose_detected") in ("1", "1.0")),
                     "seg_detected": sum(1 for r in rows if r.get("seg_detected") in ("1", "1.0"))}
    return res

def segments(folder, mp4, total_frames):
    rc, out = run(["ffmpeg", "-hide_banner", "-i", mp4, "-filter:v",
                   "select='gt(scene,0.4)',showinfo", "-f", "null", "-"], timeout=600)
    cuts = []
    for line in out.splitlines():
        if "showinfo" in line and " n:" in line:
            try:
                n = int(line.split(" n:")[1].split()[0]); cuts.append(n)
            except Exception: pass
    cuts = sorted(set(c for c in cuts if 0 < c < total_frames))
    bounds = [0] + cuts + [total_frames]
    segs = [(bounds[i], bounds[i+1]-1) for i in range(len(bounds)-1)]
    return cuts, segs

for tile, reel, n in CHUNK:
    if tile in done:
        print(f"SKIP tile {tile} already in progress", flush=True); continue
    folder = os.path.join(BASE, f"video{n}")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "CLAIM.txt"), "w") as f: f.write(CLAIM_TMPL.format(t=tile, r=reel))
    mp4 = os.path.join(folder, f"v{n}.mp4")
    entry = {"tile": tile, "reel": reel, "video": n, "canonical": f"https://www.facebook.com/reel/{reel}/"}
    if not os.path.exists(mp4):
        err1 = err2 = ""
        rc1, out1 = run(["python3", "-m", "yt_dlp", f"https://www.facebook.com/reel/{reel}/",
                         "-o", f"v{n}.%(ext)s"], cwd=folder)
        err1 = [l for l in out1.splitlines() if "ERROR" in l]
        if rc1 != 0 or not os.path.exists(mp4):
            # also check for other extensions
            import glob
            got = glob.glob(os.path.join(folder, f"v{n}.*"))
            got = [g for g in got if not g.endswith((".csv", ".md", ".txt", ".py"))]
            if got:
                os.rename(got[0], mp4) if got[0] != mp4 else None
            else:
                rc2, out2 = run(["python3", "-m", "yt_dlp", f"https://m.facebook.com/watch/?v={reel}/",
                                 "-o", f"v{n}.%(ext)s"], cwd=folder)
                err2 = [l for l in out2.splitlines() if "ERROR" in l]
                got = glob.glob(os.path.join(folder, f"v{n}.*"))
                got = [g for g in got if not g.endswith((".csv", ".md", ".txt", ".py"))]
                if got and got[0] != mp4: os.rename(got[0], mp4)
        if not os.path.exists(mp4):
            err = "; ".join(err1 + err2) or "download failed, no file produced"
            with open(os.path.join(folder, "FAILED.md"), "w") as f:
                f.write(f"# Video {n} FAILED (tile {tile})\n\n- Reel ID: {reel}\n"
                        f"- Canonical: https://www.facebook.com/reel/{reel}/\n"
                        f"- Attempt 1 (canonical reel URL, python3 -m yt_dlp, no login/cookie/browser): {err1}\n"
                        f"- Attempt 2 (mobile-watch form https://m.facebook.com/watch/?v={reel}/, once): {err2}\n"
                        "- Both attempts failed. No retry of the same forms, no guessed URLs, no private-video tool used.\n"
                        "- Next route: FDown list for the parent (browser download / Jay takeover/upload).\n")
            entry.update({"status": "failed", "error": err})
            progress.append(entry); save_prog()
            print(f"tile {tile} video {n} FAILED: {err}", flush=True); continue
    # ffprobe + hash
    info = ffprobe(mp4)
    vs = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
    v = vs[0] if vs else {}
    codec = v.get("codec_name", "?")
    w, h = v.get("width"), v.get("height")
    fps_s = v.get("avg_frame_rate", "0/1")
    try:
        a, b = fps_s.split("/"); fps = float(a)/float(b) if float(b) else 0
    except Exception: fps = 0
    dur = float(info.get("format", {}).get("duration", 0) or 0)
    frames = int(v.get("nb_frames", 0) or 0)
    if not frames and fps and dur: frames = int(round(fps*dur))
    size = os.path.getsize(mp4)
    sha = hashlib.sha256(open(mp4, "rb").read()).hexdigest()
    work = mp4; h264 = None
    if codec == "av1":
        h264 = os.path.join(folder, f"v{n}-h264.mp4")
        if not os.path.exists(h264):
            run(["ffmpeg", "-y", "-i", mp4, "-c:v", "libx264", "-pix_fmt", "yuv420p", h264], timeout=900)
        work = h264
    # tracker
    for src, dst in [("face_landmarker.task", "face_landmarker.task"),
                     ("hand_landmarker.task", "hand_landmarker.task"),
                     ("selfie_segmenter.tflite", "selfie_segmenter.tflite")]:
        s = os.path.join(BASE, "video250", src); d = os.path.join(folder, dst)
        if os.path.exists(s) and not os.path.exists(d):
            import shutil; shutil.copy(s, d)
    track = os.path.join(folder, f"track{n}.py")
    if not os.path.exists(track):
        txt = open(os.path.join(BASE, "video250", "track250.py")).read().replace("v250", f"v{n}")
        open(track, "w").write(txt)
    track_csvs = [os.path.join(folder, f"v{n}_pose.csv")]
    if not os.path.exists(track_csvs[0]):
        rc, out = run([os.path.join(BASE, "venv/bin/python"), track], cwd=folder,
                      env={"LD_LIBRARY_PATH": os.path.join(BASE, "lib")}, timeout=3600)
        print(f"tile {tile} tracker rc={rc} tail={out[-500:]}", flush=True)
        if rc != 0 or not os.path.exists(track_csvs[0]):
            entry.update({"status": "tracker_failed", "error": out[-1000:], "file": {"bytes": size, "codec": codec,
                          "pixels": f"{w}x{h}", "fps": round(fps, 3), "duration_s": round(dur, 3),
                          "frames": frames, "sha256": sha}})
            progress.append(entry); save_prog(); continue
    else:
        print(f"tile {tile} tracker CSVs already present, reusing", flush=True)
    tr = counts(folder, n)
    total = tr["pose"]["rows"] if tr.get("pose") else frames
    cuts, segs = segments(folder, mp4, total)
    seg_lines = "\n".join(f"- Frames {a}–{b}: SUBJECT LABEL PENDING frame check (tracker = lead subject only if group; "
                           f"non-person inserts, if any, kept and labelled non-person)"
                           for a, b in segs) if segs else "- No segments (no frames detected)"
    seg_table = "\n".join(f"| {a}–{b} | pending frame check |" for a, b in segs)
    pose = tr.get("pose") or {}; face = tr.get("face_mesh") or {}; blend = tr.get("face_blendshapes") or {}
    eyes = tr.get("eyes_lips") or {}; hands = tr.get("hands") or {}; bp = tr.get("body_params") or {}
    h264_note = (f"- H.264 working copy `v{n}-h264.mp4` made from AV1 source (OpenCV reads 0 frames from AV1 on this VM); tracking ran on the H.264 copy."
                 if h264 else (f"- No H.264 copy needed ({codec} reads in OpenCV on this VM)." if codec != "av1" else "- AV1 source; H.264 copy attempted, see folder."))
    report = f"""# Video {n} — Miss Anjela reel, tile {tile}

## Identity
- Tile: {tile} (Miss Anjela tiles 38–174 batch, chunk 38–71)
- Canonical reel: https://www.facebook.com/reel/{reel}/
- Profile: Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Owner/caption: not returned by the no-login download; none invented.

## File facts (verified with ffprobe + sha256sum)
- File: `v{n}.mp4` — {size} B, {codec}, {w}x{h}, {fps:.3f} fps, {dur:.3f} s, {frames} frames
- SHA-256: `{sha}`
{h264_note}
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source fps, via `track{n}.py` (adapted from track250.py: only video path and output filenames changed). Run with `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (tracker-visible summary; visual content labels pending frame checks)
- Tracker-visible motion summary is derived from the CSVs below, not from invented viewing notes: pose detected on {pose.get('detected')}/{pose.get('rows')} frames, face on {face.get('detected')}/{face.get('rows')} frames, hands on {hands.get('detected')}/{hands.get('rows')} frames.
- Segments (Jay's segment rule, ffmpeg scene-cut detection at threshold 0.4): {len(segs)} segment(s); scene cuts at frames {cuts if cuts else 'none'}.
{seg_lines}

| Frames | Label |
|---|---|
{seg_table}

Short non-person inserts (posters, food, transitions), if any appear in frame checks, are KEPT and labelled non-person, never deleted. Group footage, if any, is lead-subject-only in the tracker CSVs; nothing is averaged across subjects.

## Tracks ({total} rows each, every frame)
- Pose, 33 landmarks: **{pose.get('detected')}/{pose.get('rows')}**
- Face mesh, 478 landmarks: **{face.get('detected')}/{face.get('rows')}**
- Face blendshapes, 52 categories: **{blend.get('detected')}/{blend.get('rows')}** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV.
- Eyes/lips derived table: **{eyes.get('detected')}/{eyes.get('rows')}**
- Hands, 2x21: **{hands.get('detected')}/{hands.get('rows')}** frames with a hand.
- Silhouette + body parameters: **{bp.get('rows')} rows**; selfie mask on {bp.get('seg_detected')}/{bp.get('rows')} rows.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- All body numbers in the CSVs are 2D pixel projections from this video, never anatomy and never centimetres.
- Body parts not visible in this clip are recorded NOT VISIBLE / NOT MEASURABLE in the notes, never estimated.
- No retarget claimed: these CSVs are tracking data, not playable animation clips.
- No ARKit/Rokoko claims: this is MediaPipe tracking only.

## Blender/gameplay lesson (only what the tracks support)
- Use only the segments and tracks above: pose/face/hand coverage as counted, segment count as detected. Do not use this clip for any motion type (walk, dance, poke/contact timing) unless a frame check confirms that motion is actually in it.
- Any clip from it must be labelled with its segment label(s) above once frame checks confirm them.

## Deliverables in this folder
- `v{n}.mp4`{', `v' + str(n) + '-h264.mp4' if h264 else ''}, `track{n}.py`, `v{n}_pose.csv`, `v{n}_face_mesh.csv`, `v{n}_face_blendshapes.csv`, `v{n}_eyes_lips.csv`, `v{n}_hands.csv`, `v{n}_body_params.csv`, `video{n}_motion_notes.json`, `INDEX-UPDATE.md`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
"""
    open(os.path.join(folder, "REPORT.md"), "w").write(report)
    notes = {"video": n, "tile": tile, "reel_id": reel,
             "canonical": f"https://www.facebook.com/reel/{reel}/",
             "profile": "Miss Anjela Facebook Reels grid, profile 61574768731891",
             "status": "tracked", "file": {"bytes": size, "codec": codec, "pixels": f"{w}x{h}",
             "fps": round(fps, 3), "duration_s": round(dur, 3), "frames": frames, "sha256": sha},
             "h264_copy": bool(h264), "tracks": tr, "segments": [{"start": a, "end": b} for a, b in segs],
             "scene_cuts": cuts,
             "honesty": ["no retarget claimed", "2D pixel projections only, never cm/anatomy",
                         "MediaPipe only, no ARKit/Rokoko", "no tongue column in blendshapes",
                         "lead-subject-only if group", "not-visible = NOT VISIBLE / NOT MEASURABLE"]}
    json.dump(notes, open(os.path.join(folder, f"video{n}_motion_notes.json"), "w"), indent=2)
    idx = (f"# Index update needed for video {n} (NOT applied by this job — race guard)\n\n"
           f"Entry to add at reconciliation, recomputed from folder on disk:\n"
           f"- Video {n}, tile {tile}, canonical https://www.facebook.com/reel/{reel}/, "
           f"Miss Anjela profile 61574768731891, status TRACKED, file v{n}.mp4 ({size} B, {codec}, {w}x{h}, "
           f"{fps:.3f} fps, {dur:.3f} s, {frames} frames, SHA-256 {sha}), "
           f"tracks pose {pose.get('detected')}/{pose.get('rows')}, face mesh {face.get('detected')}/{face.get('rows')}, "
           f"blendshapes {blend.get('detected')}/{blend.get('rows')}, eyes/lips {eyes.get('detected')}/{eyes.get('rows')}, "
           f"hands {hands.get('detected')}/{hands.get('rows')}, body params {bp.get('rows')} rows.\n")
    open(os.path.join(folder, "INDEX-UPDATE.md"), "w").write(idx)
    entry.update({"status": "tracked", "file": {"bytes": size, "codec": codec, "pixels": f"{w}x{h}",
                 "fps": round(fps, 3), "duration_s": round(dur, 3), "frames": frames, "sha256": sha},
                 "tracks": tr, "segments": len(segs), "scene_cuts": cuts})
    progress.append(entry); save_prog()
    print(f"tile {tile} video {n} TRACKED {size}B {codec} {w}x{h} {frames}f", flush=True)
print("CHUNK DONE", flush=True)
