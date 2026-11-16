#!/usr/bin/env python3
"""Track-only pass for fb batch 361-375, using the isolated venv tracker.
System python3 now has numpy 2.5.4, which breaks system matplotlib 3.6.3
imported by mediapipe (numpy.core.multiarray failed to import). The venv
at video-mocap/.tracker-venv pins numpy 1.26.4 and works; system python
is left untouched. Reuses csv_counts/scene_cuts/extract_frames logic from
the download driver by importing it as a module (its main() is guarded).
"""
import importlib.util, json, os, subprocess, sys
spec = importlib.util.spec_from_file_location("drv", "/home/hatch/workspace/video-mocap/fb-batch-361-375-driver.py")
drv = importlib.util.module_from_spec(spec)
sys.argv = ["driver"]
spec.loader.exec_module(drv)
BASE = drv.BASE
VENV = os.path.join(BASE, "venv", "bin", "python")  # established tracker venv, numpy 1.26.4
LIBPATH = os.path.join(BASE, "lib")  # holds libEGL.so.1; required after VM restart, else mediapipe fails to load
SUMMARY = drv.SUMMARY

def main():
    rows = drv.load_summary()
    by_video = {r["video"]: r for r in rows}
    for num in [361, 364, 366, 368, 369, 370, 372, 373, 374]:
        entry = by_video[num]
        if entry.get("status") == "TRACKED":
            print(f"video{num} already TRACKED, skipping", flush=True)
            continue
        folder = os.path.join(BASE, f"video{num}")
        src_name = entry["mp4"]
        src = os.path.join(folder, src_name)
        info = drv.ffprobe(src)
        if info["codec"] != "h264":
            h264 = os.path.join(folder, f"v{num}-h264.mp4")
            drv.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-c:v", "libx264", "-pix_fmt", "yuv420p",
                     "-c:a", "aac", h264], timeout=600, cwd=folder)
            tracking_src = f"v{num}-h264.mp4" if os.path.exists(h264) else src_name
        else:
            tracking_src = src_name
        entry["tracking_source"] = tracking_src
        entry["h264_copy"] = tracking_src if tracking_src != src_name else None
        entry.update({k: info[k] for k in ("codec", "width", "height", "fps", "duration_s", "nominal_frames")})
        entry["size_bytes"] = info["size_bytes"] or os.path.getsize(src)
        entry["sha256"] = drv.sha256(src)
        # tracker already exists from download driver; ensure tracking-source line is right
        tpl_path = os.path.join(folder, f"track{num}.py")
        tpl = open(tpl_path).read()
        import re
        tpl = re.sub(r'VIDEO = os\.path\.join\(BASE, "[^"]+"\)',
                     f'VIDEO = os.path.join(BASE, "{tracking_src}")', tpl)
        open(tpl_path, "w").write(tpl)
        print(f"=== tracking video{num} source={tracking_src} ===", flush=True)
        csvs = ["vpose.csv", "vface_mesh.csv", "vface_blendshapes.csv", "veyes_lips.csv", "vhands.csv", "vbody_params.csv"]
        already = all(os.path.exists(os.path.join(folder, c)) and os.path.getsize(os.path.join(folder, c)) > 100 for c in csvs)
        if already:
            print(f"video{num} CSVs already present, reusing (tracker run skipped)", flush=True)
            log = type("L", (), {"returncode": 0, "stdout": "reused existing CSVs", "stderr": ""})()
        else:
            log = drv.run(["env", f"LD_LIBRARY_PATH={LIBPATH}", VENV, f"track{num}.py"], timeout=3600, cwd=folder)
            with open(os.path.join(folder, f"track{num}.log"), "w") as f:
                f.write((log.stdout or "") + "\n" + (log.stderr or ""))
        if log.returncode != 0:
            entry["status"] = "DOWNLOADED_NOT_TRACKED"
            entry["track_error"] = (log.stderr or "")[-1000:]
            print(f"video{num} tracker FAILED rc={log.returncode}", flush=True)
            drv.save_summary(rows)
            continue
        stats, maxima, jiggle = drv.csv_counts(folder)
        cuts = drv.scene_cuts(os.path.join(folder, tracking_src), folder)
        frames = drv.extract_frames(os.path.join(folder, tracking_src), folder, stats["frames"])
        entry["status"] = "TRACKED"
        entry["track_counts"] = stats
        entry["blendshape_maxima"] = maxima
        entry["jiggle_proxy"] = jiggle
        entry["scene_cuts_frames"] = cuts
        entry["check_frames"] = [t for t, _ in frames]
        notes = {"video": num, "share_url": entry["share_url"], "canonical_url": entry.get("canonical_url"),
                 "download": {"file": src_name, "sha256": entry["sha256"], "codec": info["codec"],
                              "width": info["width"], "height": info["height"], "fps": info["fps"],
                              "duration_s": info["duration_s"], "nominal_frames": info["nominal_frames"]},
                 "track_counts": stats, "blendshape_maxima": maxima, "jiggle_proxy": jiggle,
                 "scene_cuts_frames": cuts,
                 "segments": "PENDING contact-sheet review — scene cuts listed, content/gender labels not yet assigned, never guessed.",
                 "tongue": "No tongue column in tracker output. Any visible tongue is reference only, never tracked.",
                 "status": "TRACKED"}
        with open(os.path.join(folder, f"video{num}_motion_notes.json"), "w") as f:
            json.dump(notes, f, indent=2)
        with open(os.path.join(folder, "REPORT.md"), "w") as f:
            f.write(f"# Video {num} — REPORT (draft, contact-sheet review pending)\n\n## Source\n- Share (verbatim): {entry['share_url']}\n- Canonical reel: {entry.get('canonical_url')}\n\n## Download (pinned route)\n- File: `{src_name}` — {entry['size_bytes']} B, {info['codec']}, {info['width']}x{info['height']}, {info['fps']} fps, {info['duration_s']} s, SHA-256 `{entry['sha256']}`.\n- Tracking source: `{tracking_src}`" + (f" (H.264 working copy; original retained untouched)" if entry["h264_copy"] else " (original is H.264, tracked directly)") + f"\n- Tracker: isolated venv (numpy 1.26.4) — system python3 numpy 2.5.4 breaks mediapipe via system matplotlib; system python left untouched.\n\n## Tracks (every frame, {stats['frames']} rows read, {info['nominal_frames']} nominal)\n- Pose, 33 landmarks: **{stats['pose']}/{stats['frames']}**\n- Face mesh, 478 landmarks: **{stats['face_mesh']}/{stats['frames']}**\n- Face blendshapes, 52 categories: **{stats['blendshapes']}/{stats['frames']}** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.\n- Eyes/lips derived table: **{stats['eyes_lips']}/{stats['frames']}**\n- Hands, 2x21: **{stats['hands']}/{stats['frames']}** ({stats['hands_one']} one-hand, {stats['hands_two']} two-hand frames)\n- Silhouette + body parameters: **{stats['body_rows']} rows**, selfie mask detected {stats['seg_detected']} frames.\n\n## Scene cuts (ffmpeg, gt(scene,0.35))\n- Cut frames: {cuts if cuts else 'none — one continuous take under this threshold'}\n- Segments under the segment rule (every cut its own motion; male/female/group split; short openings and non-person cutaways kept and labelled) are assigned after contact-sheet review — not guessed here.\n\n## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)\n")
            for k, v in maxima.items():
                f.write(f"- {k}: max {v['max']} @ frame {v['frame']}, median {v['median']}\n")
            f.write("\n## Jiggle proxy (labelled proxy only, never true tissue movement)\n- Mask-width oscillation (median / IQR / std, normalised units, never cm):\n")
            if jiggle:
                for k, v in jiggle.items():
                    f.write(f"- {k}: n={v['n']}, median {v['median']}, IQR {v['iqr']} ({v['iqr_pct_of_median']}% of median), std {v['std']}\n")
            else:
                f.write("- NOT MEASURED: fewer than 30 mask-width rows.\n")
            f.write("\n## Limits\n- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.\n- Content, gender/group, and segment labels: PENDING contact-sheet review.\n")
        drv.save_summary(rows)
        print(f"video{num} TRACKED frames={stats['frames']} pose={stats['pose']} face={stats['face_mesh']} hands={stats['hands']}", flush=True)
    print("TRACK PASS DONE", flush=True)

if __name__ == "__main__":
    main()
