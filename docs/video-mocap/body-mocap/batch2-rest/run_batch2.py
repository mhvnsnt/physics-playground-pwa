#!/usr/bin/env python3
"""BACKFILL BATCH 2 — body-region mocap for the rest of Group A (numeric order).

Sequential, one video at a time. Resumable: a video whose
v<tag>_body_regions.csv + summary already exist AND whose pose CSV was not
changed by a retrack in this run is skipped (notes update + log still done).
Per-video JSON lines go to batch2_log.jsonl; INDEX-UPDATE entries accumulate
in index_update_entries.json.

Env for MediaPipe calls (per BODY-CHANNELS-SPEC):
  LD_LIBRARY_PATH=~/workspace/video-mocap/lib ~/workspace/video-mocap/venv/bin/python
"""
import csv, glob, json, os, re, shutil, subprocess, sys

HOME = os.path.expanduser("~")
VM = os.path.join(HOME, "workspace", "video-mocap")
BM = os.path.join(HOME, "workspace", "body-mocap")
OUT = os.path.join(BM, "batch2-rest")
QUEUE_JSON = os.path.join(OUT, "queue.json")
MASTER = os.path.join(HOME, "workspace", "mocap-library", "MASTER-INDEX.json")
INVENTORY = os.path.join(BM, "inventory.json")
VENV_PY = os.path.join(VM, "venv", "bin", "python")
ENV = dict(os.environ, LD_LIBRARY_PATH=os.path.join(VM, "lib"))
SEG_SRC = os.path.join(VM, "video462", "selfie_segmenter.tflite")

SKIP = {"video133": "Blender tutorial screen-recording (motion_type_derived=tutorial_screen in MASTER-INDEX); not body mocap",
        "masturhub-109026": "Not a videoNNN folder; no MASTER-INDEX entry; nonstandard layout (video.mp4/vpose.csv). Not in Group A."}

FACE_ONLY_POSE_MISSING = None  # resolved per video: no vNNN_pose.csv -> pose_only.py

def log_line(rec):
    with open(os.path.join(OUT, "batch2_log.jsonl"), "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec), flush=True)

def run(cmd, use_venv=False):
    exe = [VENV_PY] if use_venv else [sys.executable]
    p = subprocess.run(exe + cmd, capture_output=True, text=True,
                       env=ENV if use_venv else None)
    return p

def load_master():
    idx = {}
    try:
        for v in json.load(open(MASTER))["videos"]:
            idx[int(v["video"])] = v
    except Exception as e:
        print("master load failed:", e, flush=True)
    try:
        for v in json.load(open(INVENTORY)):
            idx.setdefault(int(v["video"]), v)
    except Exception as e:
        print("inventory load failed:", e, flush=True)
    return idx

def pick_video(d, num, tag):
    """Pick the first DECODABLE mp4. The vNNN.mp4 primary is AV1 on ~22 of
    the top-100 and this OpenCV build cannot decode AV1 (0 frames read);
    every such video has an h264 re-encode with the same frame count.
    Probe with cv2: open + read one frame."""
    import cv2
    cands = []
    for cand in (f"v{tag}.mp4", f"v{tag}-h264.mp4", f"v{tag}_h264.mp4",
                 f"v{num}.mp4", f"v{num:03d}.mp4"):
        if cand not in cands and os.path.exists(os.path.join(d, cand)):
            cands.append(cand)
    for f in sorted(os.listdir(d)):
        if f.endswith(".mp4") and "overlay" not in f and f not in cands:
            cands.append(f)
    tried = []
    for cand in cands:
        p = os.path.join(d, cand)
        cap = cv2.VideoCapture(p)
        ok, _ = cap.read()
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        cap.release()
        tried.append(f"{cand}:{'ok' if ok else 'UNREADABLE'}/{n}f")
        if ok:
            return cand, tried
    raise RuntimeError("no decodable mp4 in dir; tried: " + "; ".join(tried))

def csv_data_rows(path):
    if not os.path.exists(path):
        return 0
    with open(path, newline="") as f:
        return sum(1 for _ in f) - 1

def summarize(summary_path, n_frames):
    """Compact per-channel coverage + top peaks from a body_regions summary."""
    try:
        s = json.load(open(summary_path))
    except Exception:
        return {"error": "summary unreadable"}
    out = {"frames": s.get("frames", n_frames), "fps": s.get("fps")}
    chans = {}
    for sid, ss in s.get("segments", {}).items():
        for k, v in ss.items():
            if not isinstance(v, dict) or "coverage" not in v:
                continue
            c = chans.setdefault(k, {"coverage": 0.0, "amp_norm": 0.0,
                                     "freq_hz": None, "peak_disp_norm": 0.0,
                                     "peak_disp_frame": None, "bursts": 0})
            c["coverage"] = max(c["coverage"], v.get("coverage", 0))
            if v.get("peak_disp_norm", 0) > c["peak_disp_norm"]:
                c.update({"peak_disp_norm": v["peak_disp_norm"],
                          "peak_disp_frame": v.get("peak_disp_frame"),
                          "amp_norm": v.get("amp_norm"),
                          "freq_hz": v.get("freq_hz")})
            c["bursts"] += len(v.get("bursts", []))
    out["channels"] = chans
    return out

def main():
    os.makedirs(OUT, exist_ok=True)
    master = load_master()
    top = [{"video_folder": f"video{n:03d}", "rank": i + 1, "num": n}
           for i, n in enumerate(json.load(open(QUEUE_JSON))["queue"])]
    entries = []
    if os.path.exists(os.path.join(OUT, "index_update_entries.json")):
        entries = json.load(open(os.path.join(OUT, "index_update_entries.json")))
    done_nums = {e["number"] for e in entries}

    for e in top:
        folder = e["video_folder"]
        rank = e["rank"]
        num = None
        m = re.match(r"video(\d+)$", folder)
        if m:
            num = int(m.group(1))
        if folder in SKIP:
            if num in done_nums:
                print(f"rank {rank} {folder}: skip entry already recorded",
                      flush=True)
                continue
            rec = {"rank": rank, "folder": folder, "video": num,
                   "status": "SKIPPED", "reason": SKIP[folder]}
            log_line(rec)
            entries.append({"number": num, "folder": folder, "rank": rank,
                            "status": "SKIPPED", "reason": SKIP[folder]})
            continue
        if num in done_nums:
            print(f"rank {rank} video{num}: already in index entries, skip",
                  flush=True)
            continue
        d = os.path.join(VM, folder)
        rec = {"rank": rank, "folder": folder, "video": num}
        try:
            process_one(d, num, rank, master, rec, e.get("creator"))
        except Exception as ex:
            rec["status"] = "ERROR"
            rec["error"] = repr(ex)
            log_line(rec)
            entries.append({"number": num, "folder": folder, "rank": rank,
                            "status": "ERROR", "error": repr(ex)})
            continue
        entries.append({"number": num, "folder": folder, "rank": rank,
                        "status": rec.get("status", "DONE"),
                        "owner": rec.get("owner"),
                        "share_url": rec.get("share_url"),
                        "canonical_url": rec.get("canonical_url"),
                        "files_added": rec.get("files_added", []),
                        "coverage": rec.get("summary", {}).get("channels", {}),
                        "lockon": rec.get("lockon")})
        json.dump(entries, open(os.path.join(OUT, "index_update_entries.json"),
                                "w"), indent=1)
        done_nums.add(num)

    print("BATCH2 DRIVER FINISHED", flush=True)

def process_one(d, num, rank, master, rec, creator):
    # ---- resolve mp4 (first DECODABLE) + tag ----
    mp4s = [f for f in sorted(os.listdir(d))
            if f.endswith(".mp4") and "overlay" not in f]
    if not mp4s:
        raise RuntimeError("no mp4 in dir")
    m0 = re.match(r"v(\d+)", mp4s[0])
    tag0 = m0.group(1) if m0 else str(num)
    # tag from the standard pose stem when it exists, else from the mp4 stem
    tag = tag0
    for f in os.listdir(d):
        m = re.match(r"v(\d+)_pose\.csv$", f)
        if m:
            tag = m.group(1)
            break
    mp4, tried = pick_video(d, num, tag)
    rec.update({"mp4": mp4, "tag": tag, "video_tried": tried})

    pose_csv = f"v{tag}_pose.csv"
    pose_path = os.path.join(d, pose_csv)

    # ---- pose CSV: vNNN_pose.csv else vpose.csv (original tracker output)
    # copied to the standard name, else pose_only.py. A pose file with no
    # data rows is a failure, never a pass (video331 lesson: pose_only on an
    # AV1-undecodable mp4 wrote a 2-byte empty csv).
    pose_source = "existing"
    if not os.path.exists(pose_path) or csv_data_rows(pose_path) < 30:
        vpose = os.path.join(d, "vpose.csv")
        if os.path.exists(vpose) and csv_data_rows(vpose) >= 30:
            shutil.copy2(vpose, pose_path)
            pose_source = ("vpose.csv copied to %s (original tracker pose, "
                           "%d rows; not re-tracked)" % (pose_csv, csv_data_rows(vpose)))
            vface = os.path.join(d, "vface_mesh.csv")
            face_std = os.path.join(d, f"v{tag}_face_mesh.csv")
            if os.path.exists(vface) and not os.path.exists(face_std):
                shutil.copy2(vface, face_std)
                pose_source += "; vface_mesh.csv copied to standard name for lock-on"
            # same standard-name copies for the other generic tracker files,
            # so a retrack_opening merge has targets for every channel
            for generic, std in (("vhands.csv", f"v{tag}_hands.csv"),
                                 ("vface_blendshapes.csv", f"v{tag}_face_blendshapes.csv"),
                                 ("veyes_lips.csv", f"v{tag}_eyes_lips.csv")):
                gp, sp = os.path.join(d, generic), os.path.join(d, std)
                if os.path.exists(gp) and not os.path.exists(sp):
                    shutil.copy2(gp, sp)
        else:
            p = run([os.path.join(BM, "pose_only.py"), "--video-dir", d,
                     "--video", mp4, "--tag", tag], use_venv=True)
            if p.returncode != 0 or csv_data_rows(pose_path) < 30:
                raise RuntimeError(f"pose_only failed/empty: {p.stdout[-500:]} {p.stderr[-500:]}")
            pose_source = "pose_only.py (fresh v%s_pose.csv from %s)" % (tag, mp4)
    rec["pose_csv"] = pose_csv
    rec["pose_source"] = pose_source
    rec["pose_rows"] = csv_data_rows(pose_path)

    # ---- segmenter ----
    seg = os.path.join(d, "selfie_segmenter.tflite")
    if not os.path.exists(seg):
        shutil.copy2(SEG_SRC, seg)
        rec["segmenter"] = "copied from video462"
    else:
        rec["segmenter"] = "dir's own"

    # ---- lock-on check. NOTE (batch1 fix, video099): lockon_check derives
    # its tag from the DIR basename ("099"), while the files use the mp4/pose
    # stem tag ("99"). Use the symlink dir whenever the basename tag differs
    # from the file tag, not only when the file is missing.
    lockon = None
    dir_tag = os.path.basename(os.path.normpath(d)).replace("video", "")
    if dir_tag == tag and os.path.exists(os.path.join(d, f"v{tag}_pose.csv")):
        p = run([os.path.join(BM, "lockon_check.py"), "--video-dir", d])
        lockon = json.loads(p.stdout)
    else:
        # check through a temp dir NAMED video<tag> full of symlinks, so the
        # basename-derived tag matches the v<tag>_* file stems.
        tmp = os.path.join(OUT, "tmp_lockon", f"video{tag}")
        os.makedirs(tmp, exist_ok=True)
        for f in os.listdir(d):
            if f.startswith(f"v{tag}_"):
                link = os.path.join(tmp, f)
                if not os.path.lexists(link):
                    os.symlink(os.path.join(d, f), link)
        p = run([os.path.join(BM, "lockon_check.py"), "--video-dir", tmp])
        lockon = json.loads(p.stdout)
        lockon["note"] = "checked via symlinked temp dir (dir tag != file tag)"

    # ---- retrack if flagged ----
    retracked = False
    if lockon.get("flagged"):
        for t in ("face_landmarker.task", "hand_landmarker.task"):
            if not os.path.exists(os.path.join(d, t)):
                src = os.path.join(VM, "video301", t)
                if os.path.exists(src):
                    shutil.copy2(src, os.path.join(d, t))
        p = run([os.path.join(BM, "retrack_opening.py"), "--video-dir", d,
                 "--video", mp4], use_venv=True)
        if p.returncode != 0:
            rec["retrack_error"] = (p.stdout[-800:] + p.stderr[-800:])
        else:
            retracked = True
            try:
                rec["retrack_report"] = json.loads(p.stdout)
            except Exception:
                rec["retrack_report"] = {"raw": p.stdout[-800:]}
        p2 = run([os.path.join(BM, "lockon_check.py"), "--video-dir", d])
        try:
            rec["lockon_after_retrack"] = json.loads(p2.stdout)
        except Exception:
            rec["lockon_after_retrack"] = {"raw": p2.stdout[-500:]}
    rec["retracked"] = retracked

    # ---- body_regions --overlay (skip if already done and pose untouched) ----
    csv_path = os.path.join(d, f"v{tag}_body_regions.csv")
    sum_path = os.path.join(d, f"v{tag}_body_regions_summary.json")
    overlay_path = os.path.join(d, f"v{tag}_body_regions_overlay.mp4")
    already = (os.path.exists(csv_path) and os.path.exists(sum_path)
               and csv_data_rows(csv_path) > 0)
    if already and not retracked:
        rec["body_regions"] = "already done (existing csv+summary kept)"
    else:
        p = run([os.path.join(BM, "body_regions.py"), "--video-dir", d,
                 "--video", mp4, "--pose-csv", pose_csv,
                 "--segmenter", seg, "--tag", tag, "--overlay"], use_venv=True)
        if p.returncode != 0 or csv_data_rows(csv_path) < 1:
            raise RuntimeError(f"body_regions failed/empty: {p.stdout[-800:]} {p.stderr[-800:]}")
        rec["body_regions"] = "ran --overlay"
    # frame count from csv
    with open(csv_path, newline="") as f:
        n_frames = sum(1 for _ in csv.DictReader(f))
    rec["frames"] = n_frames
    rec["summary"] = summarize(sum_path, n_frames)
    files_added = [f"v{tag}_body_regions.csv", f"v{tag}_body_regions_summary.json"]
    if os.path.exists(overlay_path):
        files_added.append(f"v{tag}_body_regions_overlay.mp4")
    if pose_source.startswith("pose_only"):
        files_added.append(pose_csv)
    if retracked:
        files_added.append(f"v{tag}_lockon_report.json")
    rec["files_added"] = files_added

    # ---- motion notes update ----
    notes_files = sorted(glob.glob(os.path.join(d, "*motion_notes.json")))
    if notes_files:
        nf = notes_files[0]
        notes = json.load(open(nf))
        notes["body_regions"] = json.load(open(sum_path))
        json.dump(notes, open(nf, "w"), indent=1)
        rec["motion_notes"] = os.path.basename(nf) + " updated (body_regions key added)"
    else:
        rec["motion_notes"] = "NONE — no notes file in dir; summary JSON is the record"

    # ---- master/index info ----
    mi = master.get(num, {}) if num is not None else {}
    rec["owner"] = mi.get("owner") or creator
    rec["share_url"] = mi.get("share_url")
    rec["canonical_url"] = mi.get("canonical_url")
    rec["status"] = "DONE"
    log_line(rec)

if __name__ == "__main__":
    main()
