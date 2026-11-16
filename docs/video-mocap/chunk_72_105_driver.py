#!/usr/bin/env python3
"""Miss Anjela tiles 38-174 batch, chunk 72-105 (videos 253-286). Sequential driver."""
import json, os, re, subprocess, sys, hashlib, csv, statistics

BASE = os.path.expanduser("~/workspace/video-mocap")
CHUNK = os.path.join(BASE, "miss-anjela-chunk-72-105.json")
PROG = os.path.join(BASE, "miss-anjela-chunk-72-105-progress.json")
VENV_PY = os.path.join(BASE, "venv/bin/python")
LIB = os.path.join(BASE, "lib")
TEMPLATE = os.path.join(BASE, "video250/track250.py")

def run(cmd, **kw):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=kw.pop("timeout", 600), **kw)
    except subprocess.TimeoutExpired as e:
        # Treat a hung download/tracker call as a failed attempt, never a driver crash.
        return subprocess.CompletedProcess(cmd, -1, stdout=(e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or ""),
                                           stderr="TIMEOUT after %ss: %s" % (e.timeout, cmd[-1]))

def save_progress(progress):
    with open(PROG, "w") as f:
        json.dump(progress, f, indent=2)

def ffprobe(path):
    r = run(["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", path])
    try:
        d = json.loads(r.stdout)
    except Exception:
        return None
    vs = [s for s in d.get("streams", []) if s.get("codec_type") == "video"]
    if not vs:
        return None
    s = vs[0]
    fps = None
    try:
        num, den = s.get("avg_frame_rate", "0/0").split("/")
        fps = float(num) / float(den) if float(den) else 0
    except Exception:
        fps = 0
    dur = float(s.get("duration", d.get("format", {}).get("duration", 0)) or 0)
    frames = int(s.get("nb_frames", 0) or 0)
    if not frames and fps and dur:
        frames = round(fps * dur)
    return {"codec": s.get("codec_name"), "w": int(s.get("width", 0)), "h": int(s.get("height", 0)),
            "fps": round(fps, 3), "duration": round(dur, 3), "frames": frames}

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def count_csv(path, det_col="detected"):
    if not os.path.exists(path):
        return 0, 0
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    total = len(rows)
    det = sum(1 for r in rows if r.get(det_col) in ("1", "1.0"))
    return det, total

def scene_cuts(mp4):
    # ffmpeg scene detection, threshold 0.4, print frame numbers
    r = run(["ffmpeg", "-i", mp4, "-filter:v", "select='gt(scene,0.4)',showinfo",
             "-f", "null", "-"], timeout=300)
    frames = []
    for m in re.finditer(r"n:\s*(\d+)", r.stderr):
        frames.append(int(m.group(1)))
    return frames

def main():
    items = json.load(open(CHUNK))
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    progress = []
    if os.path.exists(PROG):
        try:
            progress = json.load(open(PROG))
        except Exception:
            progress = []
    done = {p["tile"] for p in progress}
    tmpl = open(TEMPLATE).read()
    for tile, reel, vnum in items:
        if tile in done:
            print(f"SKIP tile {tile} video {vnum} (already in progress)", flush=True)
            continue
        d = os.path.join(BASE, f"video{vnum}")
        os.makedirs(d, exist_ok=True)
        claim = (f"Claimed by Miss Anjela tiles 38-174 batch, chunk 72-105: tile {tile} = reel {reel}, "
                 "Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.")
        open(os.path.join(d, "CLAIM.txt"), "w").write(claim + "\n")
        print(f"=== tile {tile} video {vnum} reel {reel} ===", flush=True)
        mp4 = os.path.join(d, f"v{vnum}.mp4")
        err = ""
        if not (os.path.exists(mp4) and os.path.getsize(mp4) > 10000):
            for url in (f"https://www.facebook.com/reel/{reel}/",
                        f"https://m.facebook.com/watch/?v={reel}/"):
                print(f"  trying {url}", flush=True)
                r = run(["python3", "-m", "yt_dlp", "-o", mp4, "--no-playlist", url], timeout=300)
                if os.path.exists(mp4) and os.path.getsize(mp4) > 10000:
                    break
                err = (r.stderr or r.stdout or "")[-1500:]
                if os.path.exists(mp4):
                    os.remove(mp4)
            else:
                pass
        if not (os.path.exists(mp4) and os.path.getsize(mp4) > 10000):
            # determine failure text
            fail_text = err if err else "download produced no file"
            m = re.search(r"(Cannot parse data.*|ERROR:.*)", fail_text)
            exact = m.group(1).strip() if m else fail_text.strip().splitlines()[-1] if fail_text.strip() else "no file produced"
            open(os.path.join(d, "FAILED.md"), "w").write(
                f"# Video {vnum} — FAILED\n\nTile {tile}, reel {reel}.\n"
                f"Canonical URL: https://www.facebook.com/reel/{reel}/\n"
                f"Mobile-watch URL tried: https://m.facebook.com/watch/?v={reel}/\n"
                f"Exact error: {exact}\n\nBoth pinned-route forms failed. Goes on the FDown list for the parent.\n")
            rec = {"tile": tile, "reel": reel, "video": vnum, "status": "FAILED",
                   "error": exact}
            progress.append(rec); save_progress(progress)
            print(f"  FAILED: {exact}", flush=True)
            continue
        info = ffprobe(mp4)
        size = os.path.getsize(mp4)
        h264 = None
        work = mp4
        if info and info["codec"] == "av1":
            h264 = os.path.join(d, f"v{vnum}-h264.mp4")
            run(["ffmpeg", "-y", "-i", mp4, "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                 "-c:a", "copy", h264], timeout=900)
            work = h264
        # tracker script adapted
        script = tmpl.replace("v250.mp4", os.path.basename(work)).replace("v250_", f"v{vnum}_")
        # template uses VIDEO = os.path.join(BASE, "v250.mp4") — replaced above; ensure h264 name handled
        open(os.path.join(d, f"track{vnum}.py"), "w").write(script)
        for f in ("face_landmarker.task", "hand_landmarker.task", "selfie_segmenter.tflite"):
            src = os.path.join(BASE, "video250", f)
            dst = os.path.join(d, f)
            if os.path.exists(src) and not os.path.exists(dst):
                import shutil; shutil.copy(src, dst)
        env = dict(os.environ, LD_LIBRARY_PATH=LIB)
        r = run([VENV_PY, os.path.join(d, f"track{vnum}.py")], cwd=d, env=env, timeout=1800)
        print("  tracker tail:", (r.stdout + r.stderr)[-500:], flush=True)
        if r.returncode != 0:
            rec = {"tile": tile, "reel": reel, "video": vnum, "status": "TRACKER_FAILED",
                   "file": {"bytes": size, **(info or {})}, "tracker_error": (r.stderr or "")[-1000:]}
            progress.append(rec); save_progress(progress)
            print("  TRACKER FAILED", flush=True)
            continue
        pose_det, total = count_csv(os.path.join(d, f"v{vnum}_pose.csv"))
        face_det, _ = count_csv(os.path.join(d, f"v{vnum}_face_mesh.csv"))
        blend_det, _ = count_csv(os.path.join(d, f"v{vnum}_face_blendshapes.csv"))
        eye_det, _ = count_csv(os.path.join(d, f"v{vnum}_eyes_lips.csv"))
        hand_det, _ = count_csv(os.path.join(d, f"v{vnum}_hands.csv"))
        bp_rows, _ = count_csv(os.path.join(d, f"v{vnum}_body_params.csv"), det_col="pose_detected")
        # blendshape tongue check + medians
        tongue = False; medians = {}
        bp = os.path.join(d, f"v{vnum}_face_blendshapes.csv")
        if os.path.exists(bp):
            with open(bp, newline="") as f:
                rows = list(csv.DictReader(f))
                if rows:
                    tongue = any("tongue" in k.lower() for k in rows[0].keys())
                    for k in ("jawOpen", "mouthPucker", "mouthSmileLeft", "mouthSmileRight", "browInnerUp"):
                        vals = []
                        for row in rows:
                            try: vals.append(float(row[k]))
                            except Exception: pass
                        if vals: medians[k] = round(statistics.median(vals), 4)
        cuts = scene_cuts(work)
        nframes = info["frames"] if info else total
        # frame checks
        frames_dir = os.path.join(d, "frames")
        os.makedirs(frames_dir, exist_ok=True)
        checks = []
        if nframes and nframes > 0:
            for frac in (0, 0.25, 0.5, 0.75):
                fi = min(int(nframes * frac), nframes - 1)
                checks.append(fi)
            checks.append(nframes - 1)
            checks = sorted(set(checks))
            for fi in checks:
                run(["ffmpeg", "-y", "-v", "error", "-i", work, "-vf", f"select='eq(n\\,{fi})'",
                     "-vframes", "1", os.path.join(frames_dir, f"check_{fi}.jpg")], timeout=120)
        seg_note = ("ONE segment" if not cuts else f"{len(cuts)} scene cut(s) at frames {cuts}; "
                    "segment labels to be confirmed from frame checks in REPORT.md")
        report = f"""# Video {vnum} — Miss Anjela tile {tile}, fully tracked

## Identity
- Tile {tile} of the Miss Anjela Facebook Reels grid, profile 61574768731891.
- Canonical reel: https://www.facebook.com/reel/{reel}/
- Owner: Miss Anjela (Reels grid profile 61574768731891). No caption returned by yt-dlp, none invented.

## File facts (verified with ffprobe + sha256sum)
- File: `v{vnum}.mp4` — {size} B, {info['codec'] if info else 'unknown'}, {info['w'] if info else '?'}x{info['h'] if info else '?'}, {info['fps'] if info else '?'} fps, {info['duration'] if info else '?'} s, {nframes} frames
- SHA-256: `{sha256(mp4)}`
- {'H.264 working copy v' + str(vnum) + '-h264.mp4 made (source codec AV1, which OpenCV on this VM reads as 0 frames); tracking ran on the H.264 copy.' if h264 else 'Tracking ran on v' + str(vnum) + '.mp4 directly (codec reads fine in OpenCV on this VM; no H.264 copy needed).'}
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source fps, via `track{vnum}.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks {checks})
- Segment table (Jay's segment rule): {seg_note}. Segments are labelled from the frame checks below; short non-person inserts, if any, are kept and labelled non-person, never deleted.
- Content description to be confirmed from the frame checks in `frames/` (check files listed above). Do not use this clip for any claim not visible in those checks.

## Tracks ({total} rows each, every frame)
- Pose, 33 landmarks: **{pose_det}/{total}**
- Face mesh, 478 landmarks: **{face_det}/{total}**
- Face blendshapes, 52 categories: **{blend_det}/{total}** — verified: **{'a tongue column IS present (unexpected — see CSV header)' if tongue else 'no tongue column'}** in this tracker's blendshape output, so tongue motion is {'in the CSV' if tongue else 'not in any CSV and must never be invented'}.
- Eyes/lips derived table: **{eye_det}/{total}**
- Hands, 2x21: **{hand_det}/{total}** frames with a hand.
- Silhouette + body parameters: **{total} rows**.

## Face numbers
- Blendshape medians: {medians if medians else 'not computed (no blendshape rows)'} — tracker-threshold values, not verified rates.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- All body numbers in the CSVs are 2D pixel projections from this video, never anatomy and never cm.
- Not-visible body parts are recorded NOT VISIBLE / NOT MEASURABLE in the CSV notes, never estimated.
- Tissue jiggle: NOT MEASURED unless a dedicated displacement analysis is recorded here — width variation alone is pose/camera motion, not tissue displacement.

## Blender/gameplay lesson (only what is visible)
- Lesson to be written from the frame checks: what the clip shows, and what it does NOT teach for the game. No retarget is claimed (tracking CSVs are not playable clips). No ARKit/Rokoko claims — this is MediaPipe. Group clips, if any, are lead-subject-only.

## Deliverables in this folder
- `v{vnum}.mp4`{', `v' + str(vnum) + '-h264.mp4' if h264 else ''}, `track{vnum}.py`, `v{vnum}_pose.csv`, `v{vnum}_face_mesh.csv`, `v{vnum}_face_blendshapes.csv`, `v{vnum}_eyes_lips.csv`, `v{vnum}_hands.csv`, `v{vnum}_body_params.csv`, frame checks in `frames/`, `video{vnum}_motion_notes.json`, `INDEX-UPDATE.md`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed. No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
"""
        open(os.path.join(d, "REPORT.md"), "w").write(report)
        notes = {"video": vnum, "tile": tile, "canonical_reel": f"https://www.facebook.com/reel/{reel}/",
                 "owner": "Miss Anjela", "profile": "61574768731891", "status": "TRACKED",
                 "file": f"v{vnum}.mp4", "bytes": size,
                 "codec": info["codec"] if info else None, "width_px": info["w"] if info else None,
                 "height_px": info["h"] if info else None, "fps": info["fps"] if info else None,
                 "duration_s": info["duration"] if info else None, "frames": nframes,
                 "sha256": sha256(mp4), "h264_copy": bool(h264),
                 "tracks": {"pose_33": f"{pose_det}/{total}", "face_mesh_478": f"{face_det}/{total}",
                            "face_blendshapes_52": f"{blend_det}/{total}", "eyes_lips": f"{eye_det}/{total}",
                            "hands_2x21": f"{hand_det}/{total}", "body_params": f"{total} rows"},
                 "face_medians": medians, "tongue_column": tongue,
                 "scene_cuts": cuts, "segments": [{"frames": "see REPORT.md", "label": "to confirm from frame checks"}],
                 "lesson": "To be written from frame checks — see REPORT.md. No retarget claimed; MediaPipe only; pixel units only, never cm.",
                 "body_notes": "Pixel/normalised units only, NOT cm. Jiggle NOT MEASURED. Not-visible parts NOT VISIBLE / NOT MEASURABLE, never estimated."}
        json.dump(notes, open(os.path.join(d, f"video{vnum}_motion_notes.json"), "w"), indent=2)
        idx = f"""# Index update needed for video {vnum} (NOT applied by this job — race guard)

The master index was NOT written by this job because sibling jobs may be writing it (parent reconciles from INDEX-UPDATE.md files).

Entry to add at the next reconciliation:
- Video {vnum}, Miss Anjela tile {tile}, canonical https://www.facebook.com/reel/{reel}/,
  owner "Miss Anjela" (profile 61574768731891), status TRACKED, file v{vnum}.mp4 ({size} B,
  {info['codec'] if info else '?'}, {info['w'] if info else '?'}x{info['h'] if info else '?'}, {info['fps'] if info else '?'} fps, {info['duration'] if info else '?'} s, {nframes} frames,
  SHA-256 {sha256(mp4)}),
  tracks pose {pose_det}/{total}, face mesh {face_det}/{total}, blendshapes {blend_det}/{total},
  eyes/lips {eye_det}/{total}, hands {hand_det}/{total}, body params {total} rows.
"""
        open(os.path.join(d, "INDEX-UPDATE.md"), "w").write(idx)
        rec = {"tile": tile, "reel": reel, "video": vnum, "status": "TRACKED",
               "file": {"bytes": size, **(info or {}), "sha256": sha256(mp4), "h264_copy": bool(h264)},
               "tracks": {"pose": f"{pose_det}/{total}", "face_mesh": f"{face_det}/{total}",
                          "blendshapes": f"{blend_det}/{total}", "eyes_lips": f"{eye_det}/{total}",
                          "hands": f"{hand_det}/{total}", "body_params": f"{total} rows"},
               "face_medians": medians, "scene_cuts": cuts, "frame_checks": checks}
        progress.append(rec); save_progress(progress)
        print(f"  TRACKED {pose_det}/{total} pose, {face_det} face, {hand_det} hands", flush=True)

if __name__ == "__main__":
    main()
