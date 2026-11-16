#!/usr/bin/env python3
"""Facebook + X batch 461-463 driver (4 links sent 2026-11-05 ~06:51 CST; link 3
/19dceSqwaQ/ already video 458 FAILED in the 7-link job — NOT re-run here).
Sequential, one video at a time.
Pinned route FB: share -> canonical reel -> yt-dlp (python3 -m yt_dlp).
Pinned route X: status URL -> yt-dlp, then gallery-dl (1.32.19, user install).
TLS note: this VM's egress proxy presents a self-signed cert chain, so plain
yt-dlp fails with SSL CERTIFICATE_VERIFY_FAILED on every facebook.com fetch;
--no-check-certificates is required on all yt-dlp calls here (transport flag
only, not a gate bypass).
If 'Cannot parse data' on share + reel + m.facebook watch forms, FAILED.md
with reel ID + exact error, no retry of same forms, no guessed URLs.
X: no sign-in, no cookies, no bypass. If yt-dlp + gallery-dl both fail,
FAILED.md with exact errors; browser route owed (parent job).
Tracking reuses video211's tracker (pose 33 + face 478 + 52 blendshapes +
eyes/lips + hands 2x21 + selfie mask body params), run with
~/workspace/video-mocap/venv/bin/python + LD_LIBRARY_PATH=~/workspace/video-mocap/lib
(system python3 numpy 2.5.4 breaks mediapipe; venv has numpy 1.26.4).
CSV names are v{num}_*.csv. No tongue column exists in that tracker:
visible tongue is reference only, never written as tracked.
Private only, nothing pushed, no live file touched. MASTER-INDEX.json NOT edited.
"""
import csv, hashlib, json, math, os, re, shutil, subprocess, sys
from collections import Counter

BASE = "/home/hatch/workspace/video-mocap"
BATCH = os.path.join(BASE, "batch-4-links-20261105")
LINKS = [
    # (num, share, resolved reel/status id, owner, kind)
    (461, "https://www.facebook.com/reel/1709689324159984?mibextid=9drbnH&s=yWDuG2&fs=e", "1709689324159984", "", "fb"),
    (462, "https://www.facebook.com/share/r/17pz8iVjN9/", "1110514021801528", "Neenahbtch", "fb"),
    (463, "https://x.com/bedras/status/2118032735096787387", "2118032735096787387", "bedras", "x"),
]
SUMMARY = os.path.join(BATCH, "fb-batch-461-463-summary.json")
LOG = os.path.join(BATCH, "fb-batch-461-463-driver.log")
VENV_PY = os.path.join(BASE, "venv", "bin", "python")
LIB = os.path.join(BASE, "lib")

def log(msg):
    print(msg, flush=True)
    with open(LOG, "a") as f:
        f.write(msg + "\n")

def run(cmd, timeout=600, cwd=None, env=None):
    e = dict(os.environ)
    if env:
        e.update(env)
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=cwd, env=e)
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

def download_one(num, share, reel, kind):
    """Returns dict with status, reel_id, file, errors.
    FB: share, canonical reel, m.facebook watch forms via yt-dlp.
    X: status URL via yt-dlp, then gallery-dl (no sign-in, no cookies, no bypass)."""
    folder = os.path.join(BASE, f"video{num}")
    os.makedirs(folder, exist_ok=True)
    out = os.path.join(folder, f"v{num}.mp4")
    attempts = []
    if kind == "x":
        p = run(["python3", "-m", "yt_dlp", "--no-playlist", "--no-check-certificates",
                 "-f", "best[ext=mp4]/best", "-o", out, share], timeout=300, cwd=folder)
        logtxt = (p.stdout or "") + (p.stderr or "")
        if p.returncode == 0 and os.path.exists(out) and os.path.getsize(out) > 0:
            return {"status": "DOWNLOADED", "file": os.path.basename(out), "reel_id": reel, "errors": attempts}
        attempts.append({"form": "ytdlp-status", "url": share, "error": logtxt.strip()[-800:]})
        gdl_dir = os.path.join(folder, "gdl")
        p = run(["python3", "-m", "gallery_dl", "--no-check-certificate", "-d", gdl_dir, share],
                timeout=300, cwd=folder)
        logtxt = (p.stdout or "") + (p.stderr or "")
        cands = []
        for root, _, files in os.walk(gdl_dir):
            for fn in files:
                if fn.lower().endswith((".mp4", ".mov", ".webm", ".mkv")):
                    cands.append(os.path.join(root, fn))
        if cands:
            best = max(cands, key=lambda pth: os.path.getsize(pth))
            shutil.copyfile(best, out)
            if os.path.exists(out) and os.path.getsize(out) > 0:
                return {"status": "DOWNLOADED", "file": os.path.basename(out), "reel_id": reel, "errors": attempts}
        attempts.append({"form": "gallerydl-status", "url": share, "error": logtxt.strip()[-800:]})
        return {"status": "FAILED", "file": None, "reel_id": reel, "errors": attempts}
    forms = [("share", share)]
    if reel:
        forms.append(("reel", f"https://www.facebook.com/reel/{reel}/"))
        forms.append(("mfacebook", f"https://m.facebook.com/watch?v={reel}"))
    for label, url in forms:
        p = run(["python3", "-m", "yt_dlp", "--no-playlist", "--no-check-certificates",
                 "-f", "best[ext=mp4]/best", "-o", out, url], timeout=300, cwd=folder)
        logtxt = (p.stdout or "") + (p.stderr or "")
        if p.returncode == 0 and os.path.exists(out) and os.path.getsize(out) > 0:
            return {"status": "DOWNLOADED", "file": os.path.basename(out), "reel_id": reel, "errors": attempts}
        attempts.append({"form": label, "url": url, "error": logtxt.strip()[-800:]})
    return {"status": "FAILED", "file": None, "reel_id": reel, "errors": attempts}

def scene_cuts(src, folder):
    try:
        p = run(["ffmpeg", "-i", src, "-vf", "select='gt(scene,0.35)',showinfo", "-f", "null", "-"],
                timeout=300, cwd=folder)
        logtxt = (p.stderr or "") + (p.stdout or "")
        frames = []
        for line in logtxt.splitlines():
            if "showinfo" in line:
                m = re.search(r"\bn:\s*(\d+)", line)
                if m:
                    frames.append(int(m.group(1)))
        return frames[1:] if frames else []
    except Exception:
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
        log(f"contact sheet failed: {e}")
    return out

def csv_counts(folder, num):
    def rows(name):
        p = os.path.join(folder, name)
        if not os.path.exists(p):
            return []
        with open(p, newline="") as f:
            return list(csv.DictReader(f))
    pose = rows(f"v{num}_pose.csv"); face = rows(f"v{num}_face_mesh.csv"); blend = rows(f"v{num}_face_blendshapes.csv")
    eyes = rows(f"v{num}_eyes_lips.csv"); hands = rows(f"v{num}_hands.csv"); body = rows(f"v{num}_body_params.csv")
    def det(rs):
        return sum(1 for r in rs if str(r.get("detected", "0")) == "1")
    hand_frames = sum(1 for r in hands if str(r.get("detected", "0")) == "1")
    hand_two = sum(1 for r in hands if str(r.get("n_hands", "0")) == "2")
    hand_one = hand_frames - hand_two
    seg = sum(1 for r in body if str(r.get("seg_detected", "0")) == "1")
    stats = {"frames": len(pose), "pose": det(pose), "face_mesh": det(face), "blendshapes": det(blend),
             "eyes_lips": det(eyes), "hands": hand_frames, "hands_one": hand_one, "hands_two": hand_two,
             "body_rows": len(body), "seg_detected": seg}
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
    os.makedirs(BATCH, exist_ok=True)
    rows = load_summary()
    done = {r["video"] for r in rows}
    for num, share, reel, owner, kind in LINKS:
        if num in done:
            log(f"video{num} already in summary, skipping")
            continue
        folder = os.path.join(BASE, f"video{num}")
        os.makedirs(folder, exist_ok=True)
        log(f"=== video{num} {share} reel/status={reel} owner={owner} kind={kind} ===")
        dl = download_one(num, share, reel, kind)
        entry = {"video": num, "share_url": share, "owner": owner, "reel_id": reel, "status": None, "kind": kind}
        if dl["status"] == "FAILED":
            entry["status"] = "FAILED"
            entry["download_error"] = dl["errors"]
            with open(os.path.join(folder, "FAILED.md"), "w") as f:
                f.write(f"# Video {num} — FAILED (pinned route)\n\n- Share (verbatim): {share}\n- Reel/Status ID: {reel}\n- Owner (from resolve): {owner or '(unknown)'}\n- Forms tried, in order: " + ("yt-dlp status, gallery-dl status." if kind == "x" else "share, canonical reel, m.facebook.com/watch?v=.") + "\n- Exact errors:\n")
                for a in dl["errors"]:
                    f.write(f"\n## {a['form']} — {a['url']}\n```\n{a['error']}\n```\n")
                f.write("\nRemaining route: live-browser / FDown browser download (parent job). No private-video bypass, no guessed URL, same forms not retried.\n" if kind == "fb" else "\nRemaining route: browser pass on the X post (parent job — account may be age-restricted/login-gated). No sign-in, no cookies, no bypass used here.\n")
            rows.append(entry); save_summary(rows)
            log(f"video{num} FAILED reel/status={reel}")
            continue
        src_name = dl["file"]
        src = os.path.join(folder, src_name)
        info = ffprobe(src)
        entry["canonical_url"] = (share if kind == "x"
                                  else f"https://www.facebook.com/reel/{reel}/")
        entry["mp4"] = src_name
        entry["size_bytes"] = info["size_bytes"] or os.path.getsize(src)
        entry["sha256"] = sha256(src)
        entry.update({k: info[k] for k in ("codec", "width", "height", "fps", "duration_s", "nominal_frames")})
        if info["codec"] != "h264":
            h264 = os.path.join(folder, f"v{num}-h264.mp4")
            run(["ffmpeg", "-y", "-v", "error", "-i", src, "-c:v", "libx264", "-pix_fmt", "yuv420p",
                 "-c:a", "aac", h264], timeout=600, cwd=folder)
            tracking_src = f"v{num}-h264.mp4" if os.path.exists(h264) else src_name
            entry["h264_copy"] = tracking_src
        else:
            tracking_src = src_name
            entry["h264_copy"] = None
        for fn, srcf in [("pose_landmarker.task", os.path.join(BASE, "pose_landmarker.task")),
                         ("face_landmarker.task", os.path.join(BASE, "video211", "face_landmarker.task")),
                         ("hand_landmarker.task", os.path.join(BASE, "video211", "hand_landmarker.task")),
                         ("selfie_segmenter.tflite", os.path.join(BASE, "video211", "selfie_segmenter.tflite"))]:
            dst = os.path.join(folder, fn)
            if not os.path.exists(dst):
                shutil.copyfile(srcf, dst)
        tpl = open(os.path.join(BASE, "video211", "track211.py")).read()
        tpl = tpl.replace("Video 211", f"Video {num}").replace("v211-h264.mp4", tracking_src)
        for old, new in [("vpose.csv", f"v{num}_pose.csv"), ("vface_mesh.csv", f"v{num}_face_mesh.csv"),
                         ("vface_blendshapes.csv", f"v{num}_face_blendshapes.csv"),
                         ("veyes_lips.csv", f"v{num}_eyes_lips.csv"), ("vhands.csv", f"v{num}_hands.csv"),
                         ("vbody_params.csv", f"v{num}_body_params.csv")]:
            tpl = tpl.replace(f'"{old}"', f'"{new}"')
        with open(os.path.join(folder, f"track{num}.py"), "w") as f:
            f.write(tpl)
        track_env = {"LD_LIBRARY_PATH": LIB}
        tlog = run([VENV_PY, f"track{num}.py"], timeout=3600, cwd=folder, env=track_env)
        with open(os.path.join(folder, f"track{num}.log"), "w") as f:
            f.write((tlog.stdout or "") + "\n" + (tlog.stderr or ""))
        if tlog.returncode != 0:
            entry["status"] = "DOWNLOADED_NOT_TRACKED"
            entry["track_error"] = (tlog.stderr or "")[-1000:]
            rows.append(entry); save_summary(rows)
            log(f"video{num} tracker failed rc={tlog.returncode}")
            continue
        stats, maxima, jiggle = csv_counts(folder, num)
        cuts = scene_cuts(os.path.join(folder, tracking_src), folder)
        frames = extract_frames(os.path.join(folder, tracking_src), folder, stats["frames"])
        entry["status"] = "TRACKED"
        entry["track_counts"] = stats
        entry["blendshape_maxima"] = maxima
        entry["jiggle_proxy"] = jiggle
        entry["scene_cuts_frames"] = cuts
        entry["check_frames"] = [t for t, _ in frames]
        entry["tracking_source"] = tracking_src
        notes = {"video": num, "share_url": share, "canonical_url": entry["canonical_url"],
                 "owner": owner,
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
        seg_list = []
        bounds = [0] + [c for c in cuts if 0 < c < stats["frames"]] + [stats["frames"]]
        for a, b in zip(bounds[:-1], bounds[1:]):
            seg_list.append({"start_frame": a, "end_frame": b - 1,
                             "label": "PENDING contact-sheet review",
                             "start_s": round(a / info["fps"], 3) if info["fps"] else 0,
                             "end_s": round((b - 1) / info["fps"], 3) if info["fps"] else 0})
        with open(os.path.join(folder, "segments.json"), "w") as f:
            json.dump({"file": os.path.join(folder, tracking_src), "fps": info["fps"],
                       "frames": stats["frames"], "threshold": 0.35, "cuts_frames": cuts,
                       "segments": seg_list,
                       "method": "ffmpeg scene detection, select='gt(scene,0.35)', cut frame from showinfo n:; labels pending contact-sheet review"}, f, indent=2)
        with open(os.path.join(folder, "REPORT.md"), "w") as f:
            f.write(f"# Video {num} — REPORT (draft, contact-sheet review pending)\n\n## Source\n- Share (verbatim): {share}\n- Canonical: {entry['canonical_url']}\n- Owner (yt-dlp resolve): {owner or '(unknown)'}\n\n## Download (pinned route)\n- File: `{src_name}` — {entry['size_bytes']} B, {info['codec']}, {info['width']}x{info['height']}, {info['fps']} fps, {info['duration_s']} s, SHA-256 `{entry['sha256']}`.\n- Tracking source: `{tracking_src}`" + (f" (H.264 working copy; original retained untouched)" if entry["h264_copy"] else " (original is H.264, tracked directly)") + f"\n\n## Tracks (every frame, {stats['frames']} rows)\n- Pose, 33 landmarks: **{stats['pose']}/{stats['frames']}**\n- Face mesh, 478 landmarks: **{stats['face_mesh']}/{stats['frames']}**\n- Face blendshapes, 52 categories: **{stats['blendshapes']}/{stats['frames']}** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.\n- Eyes/lips derived table: **{stats['eyes_lips']}/{stats['frames']}**\n- Hands, 2x21: **{stats['hands']}/{stats['frames']}** ({stats['hands_one']} one-hand, {stats['hands_two']} two-hand frames)\n- Silhouette + body parameters: **{stats['body_rows']} rows**, selfie mask detected {stats['seg_detected']} frames.\n\n## Scene cuts (ffmpeg, gt(scene,0.35))\n- Cut frames: {cuts if cuts else 'none — one continuous take under this threshold'}\n- Segments under the segment rule (every cut its own motion; male/female/group split; short openings and non-person cutaways kept and labelled) are assigned after contact-sheet review — not guessed here.\n\n## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)\n")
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
        log(f"video{num} TRACKED frames={stats['frames']} pose={stats['pose']} face={stats['face_mesh']} hands={stats['hands']}")
    log("BATCH DONE")

if __name__ == "__main__":
    main()
