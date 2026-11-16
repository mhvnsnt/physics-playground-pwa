#!/usr/bin/env python3
"""Recover-track pass for FDown-recovered videos 362, 363, 365, 367, 371, 375.
Files already copied to videoNNN/vNNN.mp4 (verified SHA vs browser download).
Reuses csv_counts/scene_cuts/extract_frames/ffprobe/sha256 from
fb-batch-361-375-driver.py (main guarded). Tracker: established venv
(numpy 1.26.4) + LD_LIBRARY_PATH=video-mocap/lib (libEGL.so.1).
Writes a SEPARATE summary file; never touches the original 361-375
summary or the master index. Private only, nothing pushed."""
import importlib.util, json, os, sys
spec = importlib.util.spec_from_file_location("drv", "/home/hatch/workspace/video-mocap/fb-batch-361-375-driver.py")
drv = importlib.util.module_from_spec(spec)
sys.argv = ["driver"]
spec.loader.exec_module(drv)
BASE = drv.BASE
VENV = os.path.join(BASE, "venv", "bin", "python")
LIBPATH = os.path.join(BASE, "lib")
OUT = os.path.join(BASE, "fb-batch-362-375-recovered-summary.json")

VIDEOS = [
    (362, "https://www.facebook.com/share/r/14sn4whtRVP/", "https://www.facebook.com/reel/1633995028468906/", "1633995028468906", "FDown.vn public link box, share link worked, highest DIRECT MP4 (720P HD label; actual pixels from ffprobe below, never the label). 1080P was Render-only, not counted."),
    (363, "https://www.facebook.com/share/r/1JCPbsn782/", "https://www.facebook.com/reel/915484651531130/", "915484651531130", "FDown.vn public link box, share link worked, highest DIRECT MP4 (720P HD label; actual pixels from ffprobe below). 1080P was Render-only, not counted."),
    (365, "https://www.facebook.com/share/v/14vnLatrUf2/", "https://www.facebook.com/steve.yell.1/videos/127354398202548/", "127354398202548", "FDown.vn public link box: share link gave 'This is a private video. Please use the Private Video Downloader tool' — that tool was NOT used. Canonical user-video link https://www.facebook.com/steve.yell.1/videos/127354398202548/ in the same public box succeeded, highest DIRECT MP4. NOT a reel. No private-video bypass claimed."),
    (367, "https://www.facebook.com/share/r/1ETRcTJCHA/", "https://www.facebook.com/reel/1605145504690598/", "1605145504690598", "FDown.vn public link box, share link worked, highest DIRECT MP4 (720P HD label; actual pixels from ffprobe below). 1080P was Render-only, not counted."),
    (371, "https://www.facebook.com/share/r/1EjGa16P4Q/", "https://www.facebook.com/reel/961645320106160/", "961645320106160", "FDown.vn public link box, share link worked, highest DIRECT MP4 (720P HD label; actual pixels from ffprobe below). 1080P was Render-only, not counted."),
    (375, "https://www.facebook.com/reel/1800611914686298/", "https://www.facebook.com/reel/1800611914686298/", "1800611914686298", "FDown.vn public link box, reel link worked, highest DIRECT MP4 (720P HD label; actual pixels from ffprobe below). 1080P was Render-only, not counted."),
]

def main():
    rows = []
    for num, share, canonical, reel_id, recovery_note in VIDEOS:
        folder = os.path.join(BASE, f"video{num}")
        src_name = f"v{num}.mp4"
        src = os.path.join(folder, src_name)
        failed_orig = ""
        fp = os.path.join(folder, "FAILED.md")
        if os.path.exists(fp):
            failed_orig = open(fp).read()
        info = drv.ffprobe(src)
        entry = {"video": num, "share_url": share, "canonical_url": canonical, "reel_id": reel_id,
                 "mp4": src_name, "size_bytes": info["size_bytes"] or os.path.getsize(src),
                 "sha256": drv.sha256(src),
                 "codec": info["codec"], "width": info["width"], "height": info["height"],
                 "fps": info["fps"], "duration_s": info["duration_s"],
                 "nominal_frames": info["nominal_frames"], "tracking_source": src_name,
                 "recovery": recovery_note, "status": None}
        print(f"=== tracking video{num} {src_name} {info['width']}x{info['height']} {info['fps']}fps ===", flush=True)
        log = drv.run(["env", f"LD_LIBRARY_PATH={LIBPATH}", VENV, f"track{num}.py"], timeout=3600, cwd=folder)
        with open(os.path.join(folder, f"track{num}.log"), "w") as f:
            f.write((log.stdout or "") + "\n" + (log.stderr or ""))
        if log.returncode != 0:
            entry["status"] = "DOWNLOADED_NOT_TRACKED"
            entry["track_error"] = (log.stderr or "")[-1000:]
            rows.append(entry)
            print(f"video{num} tracker FAILED rc={log.returncode}", flush=True)
            continue
        stats, maxima, jiggle = drv.csv_counts(folder)
        cuts = drv.scene_cuts(src, folder)
        frames = drv.extract_frames(src, folder, stats["frames"])
        entry["status"] = "TRACKED"
        entry["track_counts"] = stats
        entry["blendshape_maxima"] = maxima
        entry["jiggle_proxy"] = jiggle
        entry["scene_cuts_frames"] = cuts
        entry["check_frames"] = [t for t, _ in frames]
        notes = {"video": num, "share_url": share, "canonical_url": canonical, "reel_id": reel_id,
                 "download": {"file": src_name, "sha256": entry["sha256"], "codec": info["codec"],
                              "width": info["width"], "height": info["height"], "fps": info["fps"],
                              "duration_s": info["duration_s"], "nominal_frames": info["nominal_frames"],
                              "recovery": recovery_note},
                 "track_counts": stats, "blendshape_maxima": maxima, "jiggle_proxy": jiggle,
                 "scene_cuts_frames": cuts,
                 "segments": "PENDING contact-sheet review — scene cuts listed, content/gender labels not yet assigned, never guessed.",
                 "tongue": "No tongue column in tracker output. Any visible tongue is reference only, never tracked.",
                 "status": "TRACKED"}
        with open(os.path.join(folder, f"video{num}_motion_notes.json"), "w") as f:
            json.dump(notes, f, indent=2)
        with open(os.path.join(folder, "REPORT.md"), "w") as f:
            f.write(f"# Video {num} — REPORT (draft, contact-sheet review pending)\n\n## Source\n- Share (verbatim): {share}\n- Canonical: {canonical}\n- Reel/user-video ID: {reel_id}\n\n## Recovery (FDown browser route, after pinned yt-dlp route failed)\n- {recovery_note}\n- File: `{src_name}` — {entry['size_bytes']} B, {info['codec']}, {info['width']}x{info['height']}, {info['fps']} fps, {info['duration_s']} s, SHA-256 `{entry['sha256']}`.\n- Tracking source: `{src_name}` (original is H.264, tracked directly)\n- Tracker: isolated venv (numpy 1.26.4) + libEGL path — system python3 numpy 2.5.4 breaks mediapipe via system matplotlib; system python left untouched.\n\n## Tracks (every frame, {stats['frames']} rows read, {info['nominal_frames']} nominal)\n- Pose, 33 landmarks: **{stats['pose']}/{stats['frames']}**\n- Face mesh, 478 landmarks: **{stats['face_mesh']}/{stats['frames']}**\n- Face blendshapes, 52 categories: **{stats['blendshapes']}/{stats['frames']}** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.\n- Eyes/lips derived table: **{stats['eyes_lips']}/{stats['frames']}**\n- Hands, 2x21: **{stats['hands']}/{stats['frames']}** ({stats['hands_one']} one-hand, {stats['hands_two']} two-hand frames)\n- Silhouette + body parameters: **{stats['body_rows']} rows**, selfie mask detected {stats['seg_detected']} frames.\n\n## Scene cuts (ffmpeg, gt(scene,0.35))\n- Cut frames: {cuts if cuts else 'none — one continuous take under this threshold'}\n- Segments under the segment rule (every cut its own motion; male/female/group split; short openings and non-person cutaways kept and labelled) are assigned after contact-sheet review — not guessed here.\n\n## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)\n")
            for k, v in maxima.items():
                f.write(f"- {k}: max {v['max']} @ frame {v['frame']}, median {v['median']}\n")
            f.write("\n## Jiggle proxy (labelled proxy only, never true tissue movement)\n- Mask-width oscillation (median / IQR / std, normalised units, never cm):\n")
            if jiggle:
                for k, v in jiggle.items():
                    f.write(f"- {k}: n={v['n']}, median {v['median']}, IQR {v['iqr']} ({v['iqr_pct_of_median']}% of median), std {v['std']}\n")
            else:
                f.write("- NOT MEASURED: fewer than 30 mask-width rows.\n")
            f.write("\n## Limits\n- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.\n- Content, gender/group, and segment labels: PENDING contact-sheet review.\n")
        with open(os.path.join(folder, "RECOVERED.md"), "w") as f:
            f.write(f"# Video {num} — RECOVERED via FDown browser route\n\n## Recovery\n- {recovery_note}\n- File: `{src_name}` — {entry['size_bytes']} B, {info['codec']}, {info['width']}x{info['height']}, {info['fps']} fps, {info['duration_s']} s, SHA-256 `{entry['sha256']}`.\n- Tracked: {stats['frames']} frames read, pose {stats['pose']}, face {stats['face_mesh']}, hands {stats['hands']}.\n\n## Original pinned-route failure (preserved verbatim from FAILED.md)\n\n{failed_orig}\n")
        rows.append(entry)
        with open(OUT, "w") as f:
            json.dump(rows, f, indent=2)
        print(f"video{num} TRACKED frames={stats['frames']} pose={stats['pose']} face={stats['face_mesh']} hands={stats['hands']}", flush=True)
    with open(OUT, "w") as f:
        json.dump(rows, f, indent=2)
    print("RECOVER TRACK PASS DONE", flush=True)

if __name__ == "__main__":
    main()
