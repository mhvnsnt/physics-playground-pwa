#!/usr/bin/env python3
"""Facebook batch 361-375 driver. Sequential, one video at a time.
Pinned route: share -> canonical reel -> yt-dlp (python3 -m yt_dlp).
If 'Cannot parse data' on share + reel + m.facebook watch forms, FAILED.md
with reel ID + exact error, no retry of same forms, no guessed URLs.
Tracking reuses video211's tracker (pose 33 + face 478 + 52 blendshapes +
eyes/lips + hands 2x21 + selfie mask body params), run unchanged except
video number / tracking-source filename. No tongue column exists in that
tracker: visible tongue is reference only, never written as tracked.
Private only, nothing pushed, no live file touched.
"""
import csv, hashlib, json, math, os, re, shutil, subprocess, sys
from collections import Counter

BASE = "/home/hatch/workspace/video-mocap"
LINKS = [
    (361, "https://www.facebook.com/share/r/19z4ToNdUR/"),
    (362, "https://www.facebook.com/share/r/14sn4whtRVP/"),
    (363, "https://www.facebook.com/share/r/1JCPbsn782/"),
    (364, "https://www.facebook.com/share/r/1DSMNRjxjt/"),
    (365, "https://www.facebook.com/share/v/14vnLatrUf2/"),
    (366, "https://www.facebook.com/share/r/1CJD3i25o6/"),
    (367, "https://www.facebook.com/share/r/1ETRcTJCHA/"),
    (368, "https://www.facebook.com/share/r/1CVbFBADy3/"),
    (369, "https://www.facebook.com/share/r/1DtpbERPqZ/"),
    (370, "https://www.facebook.com/share/r/14yohSiZr3u/"),
    (371, "https://www.facebook.com/share/r/1EjGa16P4Q/"),
    (372, "https://www.facebook.com/reel/4906840122883481?mibextid=9drbnH&s=yWDuG2&fs=e"),
    (373, "https://www.facebook.com/share/r/1CG2onGcaX/"),
    (374, "https://www.facebook.com/reel/1092520250427696?mibextid=9drbnH&s=yWDuG2&fs=e"),
    (375, "https://www.facebook.com/reel/1800611914686298?mibextid=9drbnH&s=yWDuG2&fs=e"),
]
SUMMARY = os.path.join(BASE, "fb-batch-361-375-summary.json")

def run(cmd, timeout=600, cwd=None):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=cwd)
    return p

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def ffprobe(path):
    p = run(["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=codec_name,width,height,avg_frame_rate,r_frame_rate",
             "-show_entries", "format=duration,size", "-of", "json", path])
    d = json.loads(p.stdout) if p.stdout.strip() else {}
    st = (d.get("streams") or [{}])[0]
    fmt = d.get("format", {})
    fps = 30.0
    try:
        num, den = st.get("avg_frame_rate", "30/1").split("/")
        fps = float(num) / float(den) if float(den) else 30.0
    except Exception:
        pass
    dur = float(fmt.get("duration", 0) or 0)
    return {"codec": st.get("codec_name"), "width": st.get("width"), "height": st.get("height"),
            "fps": fps, "duration_s": round(dur, 3), "size_bytes": int(fmt.get("size", 0) or 0),
            "nominal_frames": int(round(dur * fps)) if dur and fps else None}

def load_summary():
    if os.path.exists(SUMMARY):
        try:
            return json.load(open(SUMMARY))
        except Exception:
            return []
    return []

def save_summary(rows):
    with open(SUMMARY, "w") as f:
        json.dump(rows, f, indent=2)

def download_one(num, share):
    """Returns dict with status, reel_id, file, errors."""
    folder = os.path.join(BASE, f"video{num}")
    os.makedirs(folder, exist_ok=True)
    existing = [f for f in os.listdir(folder) if re.match(rf"v{num}\.(mp4|webm|mov)$", f)]
    if existing:
        # Pilot download in this session: share 19z4ToNdUR -> reel 1892207201939646, uploader Lilyy (yt-dlp metadata + redirect log, verified).
        reel = "1892207201939646" if num == 361 else None
        return {"status": "ALREADY_ON_DISK", "file": existing[0], "reel_id": reel, "errors": []}
    # Form 1: share link (yt-dlp follows redirect to reel, log shows reel id)
    attempts = []
    out = os.path.join(folder, f"v{num}.mp4")
    for label, url in [("share", share)]:
        p = run(["python3", "-m", "yt_dlp", "--no-playlist", "-f", "best[ext=mp4]/best",
                 "-o", out, url], timeout=300, cwd=folder)
        log = (p.stdout or "") + (p.stderr or "")
        m = re.search(r"/reel/(\d+)", log) or re.search(r"watch/\?v=(\d+)", log)
        reel = m.group(1) if m else None
        if p.returncode == 0 and os.path.exists(out) and os.path.getsize(out) > 0:
            return {"status": "DOWNLOADED", "file": os.path.basename(out), "reel_id": reel, "errors": attempts}
        attempts.append({"form": label, "url": url, "error": log.strip()[-800:]})
        # reel id may also be in the URL itself for /reel/ links
        if reel is None:
            m2 = re.search(r"/reel/(\d+)", share)
            reel = m2.group(1) if m2 else None
        if reel:
            for label2, url2 in [("reel", f"https://www.facebook.com/reel/{reel}/"),
                                 ("mfacebook", f"https://m.facebook.com/watch?v={reel}")]:
                p2 = run(["python3", "-m", "yt_dlp", "--no-playlist", "-f", "best[ext=mp4]/best",
                          "-o", out, url2], timeout=300, cwd=folder)
                log2 = (p2.stdout or "") + (p2.stderr or "")
                if p2.returncode == 0 and os.path.exists(out) and os.path.getsize(out) > 0:
                    return {"status": "DOWNLOADED", "file": os.path.basename(out), "reel_id": reel, "errors": attempts}
                attempts.append({"form": label2, "url": url2, "error": log2.strip()[-800:]})
        return {"status": "FAILED", "file": None, "reel_id": reel, "errors": attempts}
    return {"status": "FAILED", "file": None, "reel_id": None, "errors": attempts}

def scene_cuts(src, folder):
    """ffmpeg scene detection, returns list of frame numbers (first frame excluded)."""
    try:
        p = run(["ffmpeg", "-i", src, "-vf", "select='gt(scene,0.35)',showinfo", "-f", "null", "-"],
                timeout=300, cwd=folder)
        log = (p.stderr or "") + (p.stdout or "")
        frames = []
        for line in log.splitlines():
            if "showinfo" in line:
                m = re.search(r"\bn:\s*(\d+)", line)
                if m:
                    frames.append(int(m.group(1)))
        # first detected frame is the clip start, not a cut
        return frames[1:] if frames else []
    except Exception as e:
        return []

def extract_frames(src, folder, nframes):
    frames_dir = os.path.join(folder, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    fracs = [0.0, 0.25, 0.5, 0.75, 0.99] if nframes >= 5 else [0.0]
    out = []
    for k, fr in enumerate(fracs):
        t = max(0, int(fr * max(0, nframes - 1)))
        dst = os.path.join(frames_dir, f"check_{t}.jpg")
        run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vf", f"select='eq(n\\,{t})'",
             "-vframes", "1", dst], timeout=120, cwd=folder)
        if os.path.exists(dst):
            out.append((t, dst))
    # contact sheet via PIL
    try:
        from PIL import Image
        imgs = []
        for t, dst in out:
            im = Image.open(dst).convert("RGB")
            im.thumbnail((320, 320))
            imgs.append(im)
        if imgs:
            W = sum(im.width for im in imgs); H = max(im.height for im in imgs)
            sheet = Image.new("RGB", (W, H), (0, 0, 0))
            x = 0
            for im in imgs:
                sheet.paste(im, (x, 0)); x += im.width
            sheet.save(os.path.join(folder, "contact_sheet.jpg"), quality=85)
    except Exception as e:
        print(f"contact sheet failed: {e}", flush=True)
    return out

def csv_counts(folder):
    def rows(name):
        p = os.path.join(folder, name)
        if not os.path.exists(p):
            return []
        with open(p, newline="") as f:
            return list(csv.DictReader(f))
    pose = rows("vpose.csv"); face = rows("vface_mesh.csv"); blend = rows("vface_blendshapes.csv")
    eyes = rows("veyes_lips.csv"); hands = rows("vhands.csv"); body = rows("vbody_params.csv")
    def det(rs):
        return sum(1 for r in rs if str(r.get("detected", "0")) == "1")
    hand_frames = sum(1 for r in hands if str(r.get("detected", "0")) == "1")
    hand_two = sum(1 for r in hands if str(r.get("n_hands", "0")) == "2")
    hand_one = hand_frames - hand_two
    seg = sum(1 for r in body if str(r.get("seg_detected", "0")) == "1")
    stats = {"frames": len(pose), "pose": det(pose), "face_mesh": det(face), "blendshapes": det(blend),
             "eyes_lips": det(eyes), "hands": hand_frames, "hands_one": hand_one, "hands_two": hand_two,
             "body_rows": len(body), "seg_detected": seg}
    # blendshape maxima
    keys = ["mouthPucker", "mouthFunnel", "jawOpen", "browInnerUp", "browDownLeft", "browDownRight",
            "eyeBlinkLeft", "eyeBlinkRight", "eyeLookUpLeft", "eyeLookUpRight", "mouthSmileLeft", "mouthSmileRight",
            "mouthFrownLeft", "mouthFrownRight", "cheekPuff", "noseSneerLeft", "noseSneerRight"]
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
            maxima[k] = {"max": round(mx, 4), "frame": fi, "median": round(sorted(vals)[len(vals)//2], 4)}
    # jiggle proxy: mask-width oscillation, labelled proxy only
    jiggle = {}
    for col in ["hip_width_mask_norm", "shoulder_width_mask_norm", "waist_width_mask_norm", "chest_width_mask_norm"]:
        vals = []
        for r in body:
            try:
                if r.get(col) not in (None, ""):
                    vals.append(float(r[col]))
            except Exception:
                pass
        if len(vals) >= 30:
            s = sorted(vals); med = s[len(s)//2]
            iqr = s[int(len(s)*0.75)] - s[int(len(s)*0.25)]
            mean = sum(vals)/len(vals)
            var = sum((x-mean)**2 for x in vals)/len(vals)
            jiggle[col] = {"n": len(vals), "median": round(med, 4), "iqr": round(iqr, 4),
                           "std": round(math.sqrt(var), 4),
                           "iqr_pct_of_median": round(100*iqr/med, 2) if med else None}
    return stats, maxima, jiggle

def main():
    rows = load_summary()
    done = {r["video"] for r in rows}
    for num, share in LINKS:
        if num in done:
            print(f"video{num} already in summary, skipping", flush=True)
            continue
        folder = os.path.join(BASE, f"video{num}")
        os.makedirs(folder, exist_ok=True)
        print(f"=== video{num} {share} ===", flush=True)
        dl = download_one(num, share)
        entry = {"video": num, "share_url": share, "canonical_url": None, "status": None}
        if dl["status"] == "FAILED":
            entry["status"] = "FAILED"
            entry["reel_id"] = dl["reel_id"]
            entry["download_error"] = dl["errors"]
            with open(os.path.join(folder, "FAILED.md"), "w") as f:
                f.write(f"# Video {num} — FAILED (pinned route)\n\n- Share (verbatim): {share}\n- Reel ID: {dl['reel_id']}\n- Forms tried, in order: share, canonical reel, m.facebook.com/watch?v= (reel form only if an ID was recovered).\n- Exact errors:\n")
                for a in dl["errors"]:
                    f.write(f"\n## {a['form']} — {a['url']}\n```\n{a['error']}\n```\n")
                f.write("\nRemaining route: live-browser / FDown browser download (parent job). No private-video bypass, no guessed URL, same forms not retried.\n")
            rows.append(entry); save_summary(rows)
            print(f"video{num} FAILED reel={dl['reel_id']}", flush=True)
            continue
        src_name = dl["file"]
        src = os.path.join(folder, src_name)
        info = ffprobe(src)
        entry["canonical_url"] = f"https://www.facebook.com/reel/{dl['reel_id']}/" if dl["reel_id"] else None
        entry["reel_id"] = dl["reel_id"]
        entry["mp4"] = src_name
        entry["size_bytes"] = info["size_bytes"] or os.path.getsize(src)
        entry["sha256"] = sha256(src)
        entry.update({k: info[k] for k in ("codec", "width", "height", "fps", "duration_s", "nominal_frames")})
        # H.264 working copy if needed
        if info["codec"] != "h264":
            h264 = os.path.join(folder, f"v{num}-h264.mp4")
            run(["ffmpeg", "-y", "-v", "error", "-i", src, "-c:v", "libx264", "-pix_fmt", "yuv420p",
                 "-c:a", "aac", h264], timeout=600, cwd=folder)
            tracking_src = f"v{num}-h264.mp4" if os.path.exists(h264) else src_name
            entry["h264_copy"] = tracking_src
        else:
            tracking_src = src_name
            entry["h264_copy"] = None
        # task files + tracker
        for fn, srcf in [("pose_landmarker.task", os.path.join(BASE, "pose_landmarker.task")),
                         ("face_landmarker.task", os.path.join(BASE, "video211", "face_landmarker.task")),
                         ("hand_landmarker.task", os.path.join(BASE, "video211", "hand_landmarker.task")),
                         ("selfie_segmenter.tflite", os.path.join(BASE, "video211", "selfie_segmenter.tflite"))]:
            dst = os.path.join(folder, fn)
            if not os.path.exists(dst):
                shutil.copyfile(srcf, dst)
        tpl = open(os.path.join(BASE, "video211", "track211.py")).read()
        tpl = tpl.replace("Video 211", f"Video {num}").replace("v211-h264.mp4", tracking_src)
        with open(os.path.join(folder, f"track{num}.py"), "w") as f:
            f.write(tpl)
        log = run(["python3", f"track{num}.py"], timeout=3600, cwd=folder)
        with open(os.path.join(folder, f"track{num}.log"), "w") as f:
            f.write((log.stdout or "") + "\n" + (log.stderr or ""))
        if log.returncode != 0:
            entry["status"] = "DOWNLOADED_NOT_TRACKED"
            entry["track_error"] = (log.stderr or "")[-1000:]
            rows.append(entry); save_summary(rows)
            print(f"video{num} tracker failed rc={log.returncode}", flush=True)
            continue
        stats, maxima, jiggle = csv_counts(folder)
        cuts = scene_cuts(os.path.join(folder, tracking_src), folder)
        frames = extract_frames(os.path.join(folder, tracking_src), folder, stats["frames"])
        entry["status"] = "TRACKED"
        entry["track_counts"] = stats
        entry["blendshape_maxima"] = maxima
        entry["jiggle_proxy"] = jiggle
        entry["scene_cuts_frames"] = cuts
        entry["check_frames"] = [t for t, _ in frames]
        entry["tracking_source"] = tracking_src
        # motion notes + draft report (content label filled after contact-sheet review)
        notes = {"video": num, "share_url": share, "canonical_url": entry["canonical_url"],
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
            f.write(f"# Video {num} — REPORT (draft, contact-sheet review pending)\n\n## Source\n- Share (verbatim): {share}\n- Canonical reel: {entry['canonical_url']}\n\n## Download (pinned route)\n- File: `{src_name}` — {entry['size_bytes']} B, {info['codec']}, {info['width']}x{info['height']}, {info['fps']} fps, {info['duration_s']} s, SHA-256 `{entry['sha256']}`.\n- Tracking source: `{tracking_src}`" + (f" (H.264 working copy; original retained untouched)" if entry["h264_copy"] else " (original is H.264, tracked directly)") + f"\n\n## Tracks (every frame, {stats['frames']} rows)\n- Pose, 33 landmarks: **{stats['pose']}/{stats['frames']}**\n- Face mesh, 478 landmarks: **{stats['face_mesh']}/{stats['frames']}**\n- Face blendshapes, 52 categories: **{stats['blendshapes']}/{stats['frames']}** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.\n- Eyes/lips derived table: **{stats['eyes_lips']}/{stats['frames']}**\n- Hands, 2x21: **{stats['hands']}/{stats['frames']}** ({stats['hands_one']} one-hand, {stats['hands_two']} two-hand frames)\n- Silhouette + body parameters: **{stats['body_rows']} rows**, selfie mask detected {stats['seg_detected']} frames.\n\n## Scene cuts (ffmpeg, gt(scene,0.35))\n- Cut frames: {cuts if cuts else 'none — one continuous take under this threshold'}\n- Segments under the segment rule (every cut its own motion; male/female/group split; short openings and non-person cutaways kept and labelled) are assigned after contact-sheet review — not guessed here.\n\n## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)\n")
            for k, v in maxima.items():
                f.write(f"- {k}: max {v['max']} @ frame {v['frame']}, median {v['median']}\n")
            f.write(f"\n## Jiggle proxy (labelled proxy only, never true tissue movement)\n- Mask-width oscillation (median / IQR / std, normalised units, never cm):\n")
            if jiggle:
                for k, v in jiggle.items():
                    f.write(f"- {k}: n={v['n']}, median {v['median']}, IQR {v['iqr']} ({v['iqr_pct_of_median']}% of median), std {v['std']}\n")
            else:
                f.write("- NOT MEASURED: fewer than 30 mask-width rows.\n")
            f.write("\n## Limits\n- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.\n- Content, gender/group, and segment labels: PENDING contact-sheet review.\n")
        rows.append(entry); save_summary(rows)
        print(f"video{num} TRACKED frames={stats['frames']} pose={stats['pose']} face={stats['face_mesh']} hands={stats['hands']}", flush=True)
    print("BATCH DONE", flush=True)

if __name__ == "__main__":
    main()
