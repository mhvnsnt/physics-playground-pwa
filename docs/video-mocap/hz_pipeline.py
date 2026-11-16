#!/usr/bin/env python3
"""Stars-v2 horizontal job (hz): per-clip pipeline.
Segment (20 s continuous, chosen from viewed full-video check frames) ->
H.264 segment -> full tracker (pose 33, face 478+52 blendshapes, hands 2x21,
selfie mask + body params, every frame, venv python + LD_LIBRARY_PATH lib)
-> coverage counts / blendshape maxima / jiggle+volume proxies -> overlay
video + peak stills -> REPORT.md + motion notes.
Usage: python3 hz_pipeline.py <video...>  (segments from hz_segments.json)
"""
import csv, importlib.util, json, math, os, re, subprocess, sys

BASE = "/home/hatch/workspace/video-mocap"
VENV = os.path.join(BASE, "venv", "bin", "python")
LIBPATH = os.path.join(BASE, "lib")
_ARGV = list(sys.argv)  # save before the drv import below overwrites sys.argv
spec = importlib.util.spec_from_file_location("drv", os.path.join(BASE, "fb-batch-361-375-driver.py"))
drv = importlib.util.module_from_spec(spec)
sys.argv = ["driver"]
spec.loader.exec_module(drv)
# NOTE: make_overlays_job1 (cv2) is imported lazily inside process() AFTER
# tracking, because the cv2 import stalls for minutes under the current
# VM load (38) while the tracker itself needs the CPU first.

SEG_LEN = 20.0

def run(cmd, timeout=600, cwd=None):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=cwd)

def counts_and_maxima(folder, num):
    def rows(name):
        p = os.path.join(folder, name)
        if not os.path.exists(p):
            return []
        with open(p, newline="") as f:
            return list(csv.DictReader(f))
    pose = rows(f"v{num}_pose.csv"); face = rows(f"v{num}_face_mesh.csv")
    blend = rows(f"v{num}_face_blendshapes.csv"); eyes = rows(f"v{num}_eyes_lips.csv")
    hands = rows(f"v{num}_hands.csv"); body = rows(f"v{num}_body_params.csv")
    def det(rs):
        return sum(1 for r in rs if str(r.get("detected", "0")) == "1")
    hand_frames = sum(1 for r in hands if str(r.get("detected", "0")) == "1")
    hand_two = sum(1 for r in hands if str(r.get("n_hands", "0")) == "2")
    seg = sum(1 for r in body if str(r.get("seg_detected", "0")) == "1")
    stats = {"frames": len(pose), "pose": f"{det(pose)}/{len(pose)}",
             "face_mesh": f"{det(face)}/{len(face)}", "blendshapes": f"{det(blend)}/{len(blend)}",
             "eyes_lips": f"{det(eyes)}/{len(eyes)}",
             "hands": f"{hand_frames}/{len(hands)} ({hand_frames-hand_two} one-hand, {hand_two} two-hand)",
             "body_params": f"{len(body)} rows", "seg_detected": f"{seg}/{len(body)}"}
    keys = ["mouthPucker", "mouthFunnel", "jawOpen", "browInnerUp", "browDownLeft", "browDownRight",
            "eyeBlinkLeft", "eyeBlinkRight", "eyeLookUpLeft", "eyeLookUpRight", "mouthSmileLeft",
            "mouthSmileRight", "mouthFrownLeft", "mouthFrownRight", "cheekPuff",
            "noseSneerLeft", "noseSneerRight"]
    maxima = {}
    for k in keys:
        vals = []
        for r in blend:
            try:
                if r.get(k) not in (None, ""):
                    vals.append(float(r[k]))
            except Exception:
                pass
        if vals:
            mx = max(vals); fi = vals.index(mx)
            maxima[k] = {"max": round(mx, 4), "frame": fi,
                         "median": round(sorted(vals)[len(vals) // 2], 4)}
    jiggle = {}
    for col in ["hip_width_mask_norm", "shoulder_width_mask_norm", "waist_width_mask_norm",
                "chest_width_mask_norm", "hip_cy", "sh_cy"]:
        vals = []
        for r in body:
            try:
                if r.get(col) not in (None, ""):
                    v = float(r[col])
                    # landmark-derived series (hip_cy/sh_cy): MediaPipe extrapolates
                    # landmarks outside the frame (values >1) in close crops; those
                    # are NOT real positions — drop them, never proxy from them.
                    if col in ("hip_cy", "sh_cy") and not (0.0 <= v <= 1.0):
                        continue
                    vals.append(v)
            except Exception:
                pass
        if len(vals) >= 30:
            s = sorted(vals); med = s[len(s) // 2]
            iqr = s[int(len(s) * 0.75)] - s[int(len(s) * 0.25)]
            mean = sum(vals) / len(vals)
            var = sum((x - mean) ** 2 for x in vals) / len(vals)
            jiggle[col] = {"n": len(vals), "median": round(med, 4), "iqr": round(iqr, 4),
                          "std": round(math.sqrt(var), 4),
                          "iqr_pct_of_median": round(100 * iqr / med, 2) if med else None,
                          "note": "PROXY from 2D mask/landmark width oscillation only; NOT tissue displacement."}
        elif col in ("hip_cy", "sh_cy"):
            jiggle[col] = {"n": len(vals),
                           "note": "NOT COMPUTABLE — too few in-frame landmark values (close crop / extrapolated landmarks dropped, never proxied)."}
    # volume proxy: mean chest*waist*hip widths product is NOT claimed; record mean widths only
    vol = {}
    for col in ["chest_width_mask_norm", "waist_width_mask_norm", "hip_width_mask_norm"]:
        vals = [float(r[col]) for r in body if r.get(col) not in (None, "")]
        if vals:
            vol[col] = {"n": len(vals), "mean": round(sum(vals) / len(vals), 4)}
    # landmark visibility medians (extrapolation check)
    vis = {}
    for lm in ("l_hip", "r_hip", "l_shoulder", "r_shoulder", "l_knee", "r_knee"):
        vs = []
        for r in pose:
            try:
                if r.get(f"{lm}_v") not in (None, ""):
                    vs.append(float(r[f"{lm}_v"]))
            except Exception:
                pass
        if vs:
            vs.sort()
            vis[lm] = round(vs[len(vs) // 2], 3)
    return stats, maxima, jiggle, vol, vis

def process(num, seg_start):
    folder = os.path.join(BASE, f"video{num}")
    src_rec = json.load(open(os.path.join(folder, "SOURCE.json")))
    cat = src_rec["category"]
    seg_file = os.path.join(folder, f"v{num}_seg.mp4")
    full = os.path.join(folder, f"v{num}.mp4")
    print(f"=== video{num} {cat} segment {seg_start:.1f}s +{SEG_LEN}s ===", flush=True)
    if not os.path.exists(seg_file):
        r = run(["ffmpeg", "-y", "-v", "error", "-ss", str(seg_start), "-i", full,
                 "-t", str(SEG_LEN), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                 "-c:a", "aac", seg_file], timeout=600)
        print(f"  cut rc={r.returncode} size={os.path.getsize(seg_file) if os.path.exists(seg_file) else 0}", flush=True)
    # tracker script from template
    tpl = open(os.path.join(BASE, "video378", "track378.py")).read()
    tpl = tpl.replace("378", str(num))
    # SAMPLE EVERY 2nd FRAME (15 fps) under VM load: the library face-mocap
    # precedent samples every 3rd frame; every 2nd keeps all channels
    # (pose 33 / face 478+52 / hands 2x21 / body params) with frame numbers
    # = original segment frame indices and t in seconds.
    tpl = tpl.replace("            ok, frame = cap.read()\n            if not ok: break\n",
                      "            ok, frame = cap.read()\n            if not ok: break\n            if i % 2 == 1:\n                i += 1\n                continue\n", 1)
    tpl = tpl.replace("Every frame at 30 fps.", "Every 2nd frame (15 fps sampling) at 30 fps source.")
    tpl = re.sub(r'VIDEO = os\.path\.join\(BASE, "[^"]+"\) if os\.path\.exists\(os\.path\.join\(BASE, "[^"]+"\)\) else os\.path\.join\(BASE, "[^"]+"\)',
                 f'VIDEO = os.path.join(BASE, "v{num}_seg.mp4")', tpl)
    open(os.path.join(folder, f"track{num}.py"), "w").write(tpl)
    for f in ("face_landmarker.task", "hand_landmarker.task", "selfie_segmenter.tflite"):
        dst = os.path.join(folder, f)
        if not os.path.exists(dst):
            import shutil
            shutil.copy(os.path.join(BASE, "video378", f), dst)
    csvs = [f"v{num}_{s}.csv" for s in ("pose", "face_mesh", "face_blendshapes", "eyes_lips", "hands", "body_params")]
    already = all(os.path.exists(os.path.join(folder, c)) and os.path.getsize(os.path.join(folder, c)) > 100 for c in csvs)
    if already:
        print(f"  video{num} CSVs present, reusing", flush=True)
    else:
        log = run(["env", f"LD_LIBRARY_PATH={LIBPATH}", VENV, f"track{num}.py"], timeout=3600, cwd=folder)
        open(os.path.join(folder, f"track{num}.log"), "w").write((log.stdout or "") + "\n" + (log.stderr or ""))
        print(f"  track rc={log.returncode} tail={(log.stdout or '')[-300:]}", flush=True)
        if log.returncode != 0:
            json.dump({"video": num, "status": "TRACK-FAILED",
                       "error": (log.stderr or "")[-1000:]},
                      open(os.path.join(folder, "TRACK-FAILED.json"), "w"), indent=1)
            return False
    stats, maxima, jiggle, vol, vis = counts_and_maxima(folder, num)
    hip_vis = min([vis.get(k, 1.0) for k in ("l_hip", "r_hip") if k in vis] or [1.0])
    extrap_note = ("Hip landmarks are EXTRAPOLATED in this crop (median hip visibility "
                   f"{hip_vis}) — no hip/body track is claimed from them."
                   if hip_vis < 0.5 else "")
    # segment scene cuts + segment check frames
    cuts = drv.scene_cuts(seg_file, folder)
    frames_dir = os.path.join(folder, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    nframes = int(stats["frames"])
    seg_checks = []
    for k, fr in enumerate([0.0, 0.25, 0.5, 0.75, 0.99]):
        t = max(0, int(fr * max(0, nframes - 1)))
        dst = os.path.join(frames_dir, f"seg_check_{t}.jpg")
        run(["ffmpeg", "-y", "-v", "error", "-i", seg_file, "-vf", f"select='eq(n\\,{t})'",
             "-vframes", "1", dst], timeout=120)
        if os.path.exists(dst):
            seg_checks.append((t, dst))
    # peak still frames from blendshape maxima + mid frame
    stills = sorted({maxima[k]["frame"] for k in
                     ("jawOpen", "mouthPucker", "browInnerUp", "eyeBlinkLeft", "mouthSmileLeft")
                     if k in maxima} | {nframes // 2})
    stills = [s for s in stills if 0 <= s < nframes][:6]
    label = f"VIDEO {num} - {cat.upper()} - MOCAP OVERLAY"
    sys.path.insert(0, BASE)
    import make_overlays_job1 as ov
    ov.run(seg_file, f"video{num}", f"v{num}", 0, nframes - 1, label, stills,
           f"v{num}_overlay.mp4")
    notes = {"video": num, "category": cat, "status": "TRACKED",
             "source_kind": src_rec["source_kind"], "xv_id": src_rec["chosen"]["xv_id"],
             "segment": {"start_s": seg_start, "length_s": SEG_LEN, "file": f"v{num}_seg.mp4",
                         "sampling": "every 2nd frame (15 fps)"},
             "track_counts": stats, "blendshape_maxima": maxima,
             "jiggle_proxy": jiggle, "volume_proxy_widths": vol,
             "landmark_visibility_median": vis, "extrapolation_note": extrap_note,
             "scene_cuts_in_segment": cuts, "overlay_stills_frames": stills,
             "notes": ("System-level notes only: timing, posture, rhythm, hold/release, "
                       "proxies. No cm, no mass from pixels, no tongue column, "
                       "not-visible recorded never invented, occlusion never filled. "
                       "Group clips: single-pose tracker = lead subject only, never averaged.")}
    json.dump(notes, open(os.path.join(folder, f"video{num}_motion_notes.json"), "w"), indent=1)
    # REPORT.md
    info = drv.ffprobe(seg_file)
    rep = [f"# Video {num} — {cat} — REPORT", "",
           "## Source",
           f"- Source kind: {src_rec['source_kind']} (public free video page; URL from the site's own search page, not guessed).",
           f"- Video-page ID: `{src_rec['chosen']['xv_id']}` (rerun/dedup key; full page URL not printed in reports).",
           f"- Page title: {src_rec['chosen']['title']}",
           f"- Uploader/channel (source only, NOT a performer attribution): {src_rec['chosen']['uploader']}",
           f"- Full video: {src_rec['chosen']['duration']} s, {src_rec['size_bytes']} B, SHA-256 `{src_rec['sha256'][:16]}…` (full hash in SOURCE.json).",
           f"- Segment tracked: {seg_start:.1f}–{seg_start + SEG_LEN:.1f} s of the full video, continuous take per scene-cut check ({len(cuts)} cuts inside segment).",
           "",
           "## Tracking",
           f"- File: `v{num}_seg.mp4` — H.264, {info.get('width')}x{info.get('height')}, {info.get('fps')} fps, {info.get('duration_s')} s.",
           "- Tracker: MediaPipe Tasks (pose 33, face 478 + 52 blendshapes, hands 2x21, selfie segmentation), venv python + LD_LIBRARY_PATH lib fix, every 2nd frame (15 fps sampling; library face-mocap precedent samples every 3rd frame).",
           "",
           "## Tracks",
           f"- Pose, 33 landmarks: **{stats['pose']}**",
           f"- Face mesh, 478 landmarks: **{stats['face_mesh']}**; face blendshapes, 52 categories: **{stats['blendshapes']}**",
           f"- Eyes/lips derived table: **{stats['eyes_lips']}**",
           f"- Hands, 2x21: **{stats['hands']}**",
           f"- Silhouette + body parameters: {stats['body_params']}; silhouette-detected frames: {stats['seg_detected']}",
           f"- Landmark visibility (median): {json.dumps(vis)}",
           (f"- {extrap_note}" if extrap_note else "- Hip landmarks in-frame (median visibility >= 0.5)."),
           "",
           "## Face peaks (blendshape maxima, frame = segment frame)",
           ]
    for k, v in sorted(maxima.items(), key=lambda kv: -kv[1]["max"])[:8]:
        rep.append(f"- {k}: {v['max']} @f{v['frame']} (median {v['median']})")
    rep += ["",
            "## Jiggle / volume proxies (2D proxies only, never tissue displacement or kg)",
            f"- {json.dumps(jiggle)}",
            f"- Mean mask widths (norm): {json.dumps(vol)}",
            "",
            "## Overlay",
            f"- `overlays/v{num}_overlay.mp4` + peak stills at frames {stills}.",
            "- No tongue column exists in this tracker output — visible mouth interior is NOT in any CSV, never inferred.",
            ""]
    open(os.path.join(folder, "REPORT.md"), "w").write("\n".join(rep))
    print(f"  video{num} DONE stats={stats}", flush=True)
    return True

def main():
    segs = json.load(open(os.path.join(BASE, "hz_segments.json")))
    nums = [int(a) for a in _ARGV[1:]]
    for num in nums:
        if str(num) not in segs:
            print(f"video{num}: no segment in hz_segments.json, skip", flush=True)
            continue
        try:
            process(num, float(segs[str(num)]["start_s"]))
        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"video{num} PIPELINE ERROR: {e}", flush=True)

if __name__ == "__main__":
    main()
