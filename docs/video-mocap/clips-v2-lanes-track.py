#!/usr/bin/env python3
"""Stars v2 lanes — tracking + post-processing runner.
Usage: python3 clips-v2-lanes-track.py 407 408 ...
For each PREPPED video: run the venv tracker (LD_LIBRARY_PATH libEGL fix),
then csv_counts / scene cuts / check frames / overlay video + peak stills /
REPORT.md / motion notes. Updates clips-v2-lanes-summary.json.
Run up to 3 copies in parallel with disjoint numbers (4 CPUs, ~2 fps each).
"""
import importlib.util, json, os, subprocess, sys

BASE = "/home/hatch/workspace/video-mocap"
SPEC = importlib.util.spec_from_file_location("drv", os.path.join(BASE, "fb-batch-361-375-driver.py"))
DRV = importlib.util.module_from_spec(SPEC)
ARGS = sys.argv[1:]  # save before the import shim below touches argv
sys.argv = ["driver"]
SPEC.loader.exec_module(DRV)
run = DRV.run
SUMMARY = os.path.join(BASE, "clips-v2-lanes-summary.json")
VENV = os.path.join(BASE, "venv", "bin", "python")
LIBPATH = os.path.join(BASE, "lib")

def load_summary():
    return json.load(open(SUMMARY)) if os.path.exists(SUMMARY) else []

def save_summary(rows):
    # re-read fresh and merge by video number: the sourcing driver may append
    # entries concurrently; never clobber them with a stale in-memory copy.
    fresh = load_summary()
    by_num = {r["video"]: r for r in fresh}
    for r in rows:
        by_num[r["video"]] = r
    merged = [by_num[k] for k in sorted(by_num)]
    with open(SUMMARY, "w") as f:
        json.dump(merged, f, indent=2)

def peak_frames(maxima, nframes):
    """Up to 4 distinct frames from blendshape maxima (face peaks first)."""
    picks = []
    for k in ["jawOpen", "mouthPucker", "mouthFunnel", "eyeBlinkLeft", "eyeBlinkRight",
              "mouthSmileLeft", "cheekPuff", "browInnerUp"]:
        v = (maxima or {}).get(k)
        if v and v.get("max", 0) >= 0.3 and v.get("frame") not in picks:
            picks.append(v["frame"])
        if len(picks) >= 3:
            break
    mid = nframes // 2
    if mid not in picks:
        picks.append(mid)
    return sorted(p for p in picks if 0 <= p < nframes)[:4]

def main():
    nums = [int(x) for x in ARGS]
    rows = load_summary()
    by_num = {r["video"]: r for r in rows}
    for num in nums:
        entry = by_num.get(num)
        if not entry:
            print(f"video{num} not in summary, skipping", flush=True)
            continue
        folder = os.path.join(BASE, f"video{num}")
        csvs = ["vpose.csv", "vface_mesh.csv", "vface_blendshapes.csv", "veyes_lips.csv",
                "vhands.csv", "vbody_params.csv"]
        have = all(os.path.exists(os.path.join(folder, c)) and os.path.getsize(os.path.join(folder, c)) > 100 for c in csvs)
        if entry.get("status") == "TRACKED" and have:
            print(f"video{num} already TRACKED, skipping", flush=True)
            continue
        if not have:
            print(f"=== tracking video{num} source={entry.get('tracking_source')} ===", flush=True)
            log = run(["env", f"LD_LIBRARY_PATH={LIBPATH}", VENV, f"track{num}.py"],
                      timeout=7200, cwd=folder)
            with open(os.path.join(folder, f"track{num}.log"), "w") as f:
                f.write((log.stdout or "") + "\n" + (log.stderr or ""))
            if log.returncode != 0:
                entry["status"] = "DOWNLOADED_NOT_TRACKED"
                entry["track_error"] = (log.stderr or "")[-1000:]
                save_summary(rows)
                print(f"video{num} tracker FAILED rc={log.returncode}", flush=True)
                continue
        else:
            print(f"video{num} CSVs already present, reusing", flush=True)
        stats, maxima, jiggle = DRV.csv_counts(folder)
        tracking_src = entry.get("tracking_source") or entry.get("mp4")
        cuts = DRV.scene_cuts(os.path.join(folder, tracking_src), folder)
        frames = DRV.extract_frames(os.path.join(folder, tracking_src), folder, stats["frames"])
        entry["status"] = "TRACKED"
        entry["track_counts"] = stats
        entry["blendshape_maxima"] = maxima
        entry["jiggle_proxy"] = jiggle
        entry["scene_cuts_frames"] = cuts
        entry["check_frames"] = [t for t, _ in frames]
        # overlay video + peak stills
        stills = peak_frames(maxima, stats["frames"])
        entry["peak_still_frames"] = stills
        ov = run(["python3", os.path.join(BASE, "clips-v2-lanes-overlay.py"),
                  str(num), ",".join(str(s) for s in stills)], timeout=1800, cwd=folder)
        entry["overlay_log"] = (ov.stdout or "")[-800:] + (ov.stderr or "")[-400:]
        # motion notes (content/segment labels filled after contact-sheet review)
        notes = {"video": num, "lane": entry.get("lane"),
                 "source_kind": entry.get("source_kind"), "viewkey": entry.get("viewkey"),
                 "download": {"file": entry.get("mp4"), "sha256": entry.get("sha256"),
                              "codec": entry.get("codec"), "width": entry.get("width"),
                              "height": entry.get("height"), "fps": entry.get("fps"),
                              "duration_s": entry.get("duration_s"),
                              "nominal_frames": entry.get("nominal_frames")},
                 "tracking_source": tracking_src, "excerpt": entry.get("excerpt"),
                 "track_counts": stats, "blendshape_maxima": maxima, "jiggle_proxy": jiggle,
                 "scene_cuts_frames": cuts, "peak_still_frames": stills,
                 "segments": "PENDING contact-sheet review — scene cuts listed, content/group labels not yet assigned, never guessed.",
                 "tongue": "No tongue column in tracker output. Any visible tongue is reference only, never tracked.",
                 "status": "TRACKED"}
        with open(os.path.join(folder, f"video{num}_motion_notes.json"), "w") as f:
            json.dump(notes, f, indent=2)
        with open(os.path.join(folder, "REPORT.md"), "w") as f:
            f.write(f"# Video {num} — REPORT (draft, contact-sheet review pending)\n\n## Lane\n- {entry.get('lane')}\n\n## Source\n- Public free video, Pornhub verified-uploader library. Viewkey recorded in the index-update reconciliation file (no video link in this report).\n\n## Download (pinned route)\n- File: `{entry.get('mp4')}` — {entry.get('size_bytes')} B, {entry.get('codec')}, {entry.get('width')}x{entry.get('height')}, {entry.get('fps')} fps, {entry.get('duration_s')} s, SHA-256 `{entry.get('sha256')}`.\n- Tracking source: `{tracking_src}`" + (f" — 60 s excerpt {entry.get('excerpt')}" if entry.get("excerpt") else " (whole clip)") + f"\n\n## Tracks (every frame, {stats['frames']} rows)\n- Pose, 33 landmarks: **{stats['pose']}/{stats['frames']}**\n- Face mesh, 478 landmarks: **{stats['face_mesh']}/{stats['frames']}**\n- Face blendshapes, 52 categories: **{stats['blendshapes']}/{stats['frames']}** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.\n- Eyes/lips derived table: **{stats['eyes_lips']}/{stats['frames']}**\n- Hands, 2x21: **{stats['hands']}/{stats['frames']}** ({stats['hands_one']} one-hand, {stats['hands_two']} two-hand frames)\n- Silhouette + body parameters: **{stats['body_rows']} rows**, selfie mask detected {stats['seg_detected']} frames.\n\n## Scene cuts (ffmpeg, gt(scene,0.35))\n- Cut frames: {cuts if cuts else 'none — one continuous take under this threshold'}\n- Segments under the segment rule (every cut its own motion; group = lead-subject-only, never averaged) are assigned after contact-sheet review — not guessed here.\n\n## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)\n")
            for k, v in maxima.items():
                f.write(f"- {k}: max {v['max']} @ frame {v['frame']}, median {v['median']}\n")
            f.write(f"\n## Jiggle proxy (labelled proxy only, never true tissue movement)\n- Mask-width oscillation (median / IQR / std, normalised units, never cm):\n")
            if jiggle:
                for k, v in jiggle.items():
                    f.write(f"- {k}: n={v['n']}, median {v['median']}, IQR {v['iqr']} ({v['iqr_pct_of_median']}% of median), std {v['std']}\n")
            else:
                f.write("- NOT MEASURED: fewer than 30 mask-width rows.\n")
            f.write("\n## Overlay\n- Overlay video + peak stills in `overlays/` (peak frames: " + ", ".join(str(s) for s in stills) + ").\n\n## Limits\n- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.\n- Content, gender/group, and segment labels: PENDING contact-sheet review.\n")
        save_summary(rows)
        print(f"video{num} TRACKED frames={stats['frames']} pose={stats['pose']} face={stats['face_mesh']} hands={stats['hands']}", flush=True)
    print("TRACKING DONE", flush=True)

if __name__ == "__main__":
    main()
