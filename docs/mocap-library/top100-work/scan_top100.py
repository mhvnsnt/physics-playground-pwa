#!/usr/bin/env python3
"""Top-100 Step 1 scanner (staged only, read-only on video-mocap).

Counts ONLY the `detected` column (value 1) of pose / face_mesh / hands CSVs.
Never counts a CSV row total as detections. Layouts handled:
  - standard:  vNNN_pose.csv / vNNN_face_mesh.csv / vNNN_hands.csv
  - bare:      vpose.csv / vface_mesh.csv / vhands.csv (video211+, video361+, masturhub)
  - merged:    video030 / video033 base CSVs (q1-q4 are range parts of the same
               merged clip, NOT separate clips); video155 base CSVs (c1-c4b /
               _ckpt files are segment/checkpoint parts of the same clip)
  - loose:     top-level *_pose.csv with no videoNNN folder (early batch, pose
               only, sampled tracking) -> partial/UNKNOWN, never ranked
  - fallback:  motion-notes JSON `tracks` counts where a track CSV is missing
               (source recorded per track)
Creator: motion-notes `owner`, else REPORT.md Owner line, else batch/chunk
index entry for that video number. Never guessed from a filename. Values
containing 'unknown' / 'not returned' / None -> 'unknown' (uncapped group).
"""
import os, re, json, glob, subprocess, csv

BASE = os.path.expanduser("~/workspace/video-mocap")
OUT = os.path.expanduser("~/workspace/top100-work/scan_all.csv")
LOOSE_OUT = os.path.expanduser("~/workspace/top100-work/scan_loose.csv")


def count_csv(path):
    """Return (total_rows, detected_1) using grep/wc on the detected column."""
    if not os.path.exists(path):
        return None
    with open(path, "rb") as fh:
        header = fh.readline().decode("utf-8", "replace").strip()
    cols = header.split(",")
    if "detected" not in cols:
        return ("NO_DETECTED_COL", header)
    idx = cols.index("detected")
    if idx != 2:
        # Fall back to python counting for a non-standard column position.
        tot = det = 0
        with open(path, errors="replace") as fh:
            fh.readline()
            for line in fh:
                if not line.strip():
                    continue
                parts = line.split(",")
                tot += 1
                if len(parts) > idx and parts[idx].strip() == "1":
                    det += 1
        return (tot, det)
    wc = subprocess.run(["wc", "-l", path], capture_output=True, text=True).stdout.split()[0]
    total = int(wc) - 1  # minus header
    # lines: frame,t,1,  -> detected==1
    grep = subprocess.run(["grep", "-cE", r"^[^,]+,[^,]+,1,", path],
                          capture_output=True, text=True)
    det = int(grep.stdout.strip() or 0)
    return (total, det)


def track_files(folder):
    """Map track -> path for the canonical (whole-clip) CSV set in a folder."""
    files = os.listdir(folder)
    poses = sorted(f for f in files if f.endswith("pose.csv"))
    faces = sorted(f for f in files if f.endswith("face_mesh.csv"))
    hands = sorted(f for f in files if f.endswith("hands.csv"))

    def stem(f):
        if f.endswith("_pose.csv"):
            return f[:-len("_pose.csv")]
        if f.endswith("_face_mesh.csv"):
            return f[:-len("_face_mesh.csv")]
        if f.endswith("_hands.csv"):
            return f[:-len("_hands.csv")]
        if f.endswith("pose.csv"):
            return f[:-len("pose.csv")]
        if f.endswith("face_mesh.csv"):
            return f[:-len("face_mesh.csv")]
        if f.endswith("hands.csv"):
            return f[:-len("hands.csv")]
        return f

    def pick(cands, folder_name):
        if not cands:
            return None, []
        # Prefer the bare/base stem: vNNN (digits only) or 'v' (bare layout).
        base_re = re.compile(r"^v\d+$")
        for c in cands:
            if base_re.match(stem(c)) or stem(c) == "v":
                return c, [x for x in cands if x != c]
        # Else the largest file is not a safe proxy; take the shortest stem
        # (base) and record the rest as alternates.
        cands_sorted = sorted(cands, key=lambda c: (len(stem(c)), c))
        return cands_sorted[0], cands_sorted[1:]

    p, p_alt = pick(poses, folder)
    f_, f_alt = pick(faces, folder)
    h, h_alt = pick(hands, folder)
    return {"pose": p, "face": f_, "hands": h,
            "alts": sorted(set(p_alt + f_alt + h_alt))}


def load_motion_notes(folder):
    for f in os.listdir(folder):
        if f.endswith("_motion_notes.json"):
            try:
                return json.load(open(os.path.join(folder, f))), f
            except Exception:
                return None, f
    return None, ""


UNKNOWN_PATTERNS = ("unknown", "not returned", "none returned",
                      "not recorded", "no metadata", "no uploader",
                      "no caption recorded")


def clean_owner(v):
    if not v or not isinstance(v, str):
        return None
    v = re.sub(r"\*+", "", v).strip()
    if v.startswith("Miss Anjela"):
        return "Miss Anjela"
    low = v.lower()
    if any(p in low for p in UNKNOWN_PATTERNS):
        return None
    # Cut at caption / metadata separators and parenthetical notes
    v = re.split(r"\s+—\s+|\s+/\s+|\s+\(|;", v)[0].strip().rstrip(".,")
    if not v or any(p in v.lower() for p in UNKNOWN_PATTERNS):
        return None
    return v


def owner_from_notes(notes):
    if not notes:
        return None
    return clean_owner(notes.get("owner"))


def owner_from_report(folder):
    p = os.path.join(folder, "REPORT.md")
    if not os.path.exists(p):
        return None
    txt = open(p, errors="replace").read()
    # Anjela tiles: identity line names the grid page even when the Owner
    # line itself says "not returned".
    for line in txt.splitlines():
        if "Miss Anjela" in line and ("Tile" in line or "grid" in line):
            return "Miss Anjela"
    for line in txt.splitlines():
        m = re.search(r"Owner[^:]*:\s*(.+)", line)
        if m:
            v = clean_owner(m.group(1))
            if v:
                return v
    return None


def content_oneliner(folder, notes=None):
    p = os.path.join(folder, "REPORT.md")
    if os.path.exists(p):
        txt = open(p, errors="replace").read()
        m = re.search(r"## Content.*?\n(.*?)(?:\n## |\Z)", txt, re.S)
        if m:
            body = m.group(1).strip()
            for line in body.splitlines():
                line = re.sub(r"[*_`#]", "", line).strip()
                if len(line) > 20:
                    return line[:170]
    if isinstance(notes, dict):
        for k in ("content", "content_label"):
            v = notes.get(k)
            if isinstance(v, str) and len(v) > 20:
                return v[:170]
    return ""


def face_peak(notes):
    if not notes:
        return ""
    for key in ("expression_peaks", "blendshape_maxima"):
        peaks = notes.get(key)
        if isinstance(peaks, dict) and peaks:
            best = None
            for name, v in peaks.items():
                if isinstance(v, dict) and isinstance(v.get("max"), (int, float)):
                    if best is None or v["max"] > best[1]:
                        best = (name, v["max"], v.get("frame"))
                elif isinstance(v, (int, float)):
                    if best is None or v > best[1]:
                        best = (name, v, None)
            if best:
                return (f"{best[0]} {best[1]:.2f} @f{best[2]}" if best[2] is not None
                        else f"{best[0]} {best[1]:.2f}")
    peaks = notes.get("peaks")
    if isinstance(peaks, dict) and peaks:
        name, val = max(peaks.items(), key=lambda kv: kv[1] if isinstance(kv[1], (int, float)) else -1)
        if isinstance(val, (int, float)):
            return f"{name} {val:.2f}"
    return ""


def duration_from(folder, notes):
    if notes and isinstance(notes.get("duration_s"), (int, float)):
        return notes["duration_s"], "motion-notes"
    if isinstance(notes, dict) and isinstance(notes.get("download"), dict) \
            and isinstance(notes["download"].get("duration_s"), (int, float)):
        return notes["download"]["duration_s"], "motion-notes(download)"
    info = os.path.join(folder, "INFO.txt")
    if os.path.exists(info):
        m = re.search(r"duration=([0-9.]+)", open(info, errors="replace").read())
        if m:
            return float(m.group(1)), "INFO.txt"
    return None, ""


def reel_id_from(folder, notes):
    if isinstance(notes, dict):
        for k in ("reel_id", "reel", "canonical_url", "canonical"):
            v = notes.get(k)
            if v:
                m = re.search(r"(\d{10,})", str(v))
                if m:
                    return m.group(1)
    for fname in ("REPORT.md", "INFO.txt"):
        p = os.path.join(folder, fname)
        if os.path.exists(p):
            txt = open(p, errors="replace").read()
            m = re.search(r"reel[/ ](\d{10,})", txt)
            if m:
                return m.group(1)
    return ""


def batch_owners():
    owners = {}
    for pat in ["batch*_results.json", "results1_14.json",
                "fb-batch-*-summary.json", "fb-batch-*-recovered-summary.json"]:
        for p in glob.glob(os.path.join(BASE, pat)):
            try:
                data = json.load(open(p))
            except Exception:
                continue
            items = data if isinstance(data, list) else data.get("results", data.get("videos", []))
            if isinstance(data, dict) and "videos" not in data and "results" not in data:
                items = []
            for it in items if isinstance(items, list) else []:
                if not isinstance(it, dict):
                    continue
                v = it.get("video")
                o = it.get("owner")
                if v is not None and isinstance(o, str) and o.strip() \
                        and "unknown" not in o.lower() and "not returned" not in o.lower():
                    owners.setdefault(int(v), o.strip())
    # Miss Anjela chunk assignments: probe structure, keep only explicit owner fields
    for p in glob.glob(os.path.join(BASE, "miss-anjela-*.json")):
        try:
            data = json.load(open(p))
        except Exception:
            continue
        def walk(x):
            if isinstance(x, dict):
                v = x.get("video") or x.get("video_number")
                o = x.get("owner") or x.get("creator")
                if v is not None and isinstance(o, str) and o.strip():
                    try:
                        owners.setdefault(int(v), o.strip())
                    except Exception:
                        pass
                for val in x.values():
                    walk(val)
            elif isinstance(x, list):
                for val in x:
                    walk(val)
        walk(data)
    return owners


def main():
    bowners = batch_owners()
    folders = sorted(d for d in os.listdir(BASE)
                     if os.path.isdir(os.path.join(BASE, d)) and re.match(r"video\d+$", d))
    units = folders + (["masturhub-109026"] if os.path.isdir(os.path.join(BASE, "masturhub-109026")) else [])
    rows = []
    for unit in units:
        folder = os.path.join(BASE, unit)
        tf = track_files(folder)
        notes, notes_file = load_motion_notes(folder)
        tracks = notes.get("tracks", {}) if isinstance(notes, dict) else {}
        frames_field = notes.get("frames") if isinstance(notes, dict) else None
        rec = {"unit": unit, "folder": folder, "pose_file": tf["pose"] or "",
               "face_file": tf["face"] or "", "hands_file": tf["hands"] or "",
               "alts": ";".join(tf["alts"]),
               "notes_file": notes_file, "duration_s": "", "duration_src": ""}
        dur, dsrc = duration_from(folder, notes)
        if dur is not None:
            rec["duration_s"], rec["duration_src"] = dur, dsrc
        for track, key, notes_keys in [
                ("pose", "pose", ["pose"]),
                ("face", "face", ["face_mesh", "face"]),
                ("hands", "hands", ["hands_frames", "hands"])]:
            fn = tf[track]
            src = "csv"
            val = count_csv(os.path.join(folder, fn)) if fn else None
            if val is None or (isinstance(val, tuple) and val[0] == "NO_DETECTED_COL"):
                # Fall back to motion-notes detected counts
                got = None
                for nk in notes_keys:
                    if isinstance(tracks.get(nk), (int, float)):
                        got = int(tracks[nk]); break
                if got is not None and frames_field:
                    rec[f"{key}_total"] = int(frames_field)
                    rec[f"{key}_det"] = got
                    rec[f"{key}_src"] = "motion-notes"
                else:
                    rec[f"{key}_total"] = ""
                    rec[f"{key}_det"] = ""
                    rec[f"{key}_src"] = "missing" if fn is None else "no-detected-col"
                continue
            total, det = val
            rec[f"{key}_total"] = total
            rec[f"{key}_det"] = det
            rec[f"{key}_src"] = src
            # Discrepancy vs motion-notes (recorded, CSV kept as primary)
            for nk in notes_keys:
                if isinstance(tracks.get(nk), (int, float)) and int(tracks[nk]) != det:
                    rec[f"{key}_note"] = f"motion-notes={int(tracks[nk])} vs csv={det}"
                    break
        # Creator: notes > REPORT > batch/chunk index
        creator = owner_from_notes(notes) or owner_from_report(folder)
        if not creator:
            m = re.match(r"video(\d+)$", unit)
            if m and int(m.group(1)) in bowners:
                creator = bowners[int(m.group(1))]
        rec["creator"] = creator or "unknown"
        rec["creator_src"] = ("motion-notes" if owner_from_notes(notes)
                              else "REPORT" if owner_from_report(folder)
                              else "batch/chunk-index" if creator and creator != "unknown"
                              else "none")
        rec["reel_id"] = reel_id_from(folder, notes)
        rec["content"] = content_oneliner(folder, notes)
        rec["face_peak"] = face_peak(notes)
        # Score (only when all three tracks measured)
        try:
            pp = rec["pose_det"] / rec["pose_total"]
            fp = rec["face_det"] / rec["face_total"]
            hp = rec["hands_det"] / rec["hands_total"]
            rec["pose_pct"] = round(pp * 100, 2)
            rec["face_pct"] = round(fp * 100, 2)
            rec["hands_pct"] = round(hp * 100, 2)
            rec["score"] = round((pp + fp + hp) / 3 * 100, 2)
            rec["total_frames"] = rec["pose_total"]
        except Exception:
            rec["pose_pct"] = rec["face_pct"] = rec["hands_pct"] = rec["score"] = ""
            rec["total_frames"] = rec.get("pose_total", "")
        rows.append(rec)
        print(f"{unit}: pose={rec.get('pose_det')}/{rec.get('pose_total')} "
              f"face={rec.get('face_det')}/{rec.get('face_total')} "
              f"hands={rec.get('hands_det')}/{rec.get('hands_total')} "
              f"score={rec.get('score')} creator={rec['creator']}", flush=True)

    fields = ["unit", "pose_file", "face_file", "hands_file", "alts",
              "pose_total", "pose_det", "pose_src", "pose_note",
              "face_total", "face_det", "face_src", "face_note",
              "hands_total", "hands_det", "hands_src", "hands_note",
              "pose_pct", "face_pct", "hands_pct", "score", "total_frames",
              "duration_s", "duration_src", "creator", "creator_src",
              "content", "face_peak", "notes_file", "reel_id"]
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    print(f"WROTE {OUT} rows={len(rows)}")

    # Loose top-level clips (pose CSV only, no folder) — partial, never ranked
    loose = []
    seen_stems = set()
    for p in sorted(glob.glob(os.path.join(BASE, "*_pose.csv"))):
        stem = os.path.basename(p)[:-len("_pose.csv")]
        base_stem = stem[:-len("-h264")] if stem.endswith("-h264") else stem
        if base_stem in seen_stems:
            continue
        seen_stems.add(base_stem)
        # Prefer the -h264 file if present
        h264 = os.path.join(BASE, base_stem + "-h264_pose.csv")
        use = h264 if os.path.exists(h264) else p
        val = count_csv(use)
        tot, det = val if isinstance(val, tuple) and isinstance(val[0], int) else ("", "")
        # face-mocap sampled companions, if any
        fm = sorted(glob.glob(os.path.join(BASE, "face-mocap", "*" + base_stem + "*_summary.json")))
        fm_rates = ""
        if fm:
            try:
                s = json.load(open(fm[0]))
                fm_rates = (f"sampled face={s.get('face_detect_rate')} "
                            f"hands={s.get('hands_any_rate')} pose={s.get('pose_detect_rate')} "
                            f"sampled_frames={s.get('sampled_frames')}")
            except Exception:
                fm_rates = "summary unreadable"
        loose.append({"stem": base_stem, "pose_file": os.path.basename(use),
                      "pose_total": tot, "pose_det": det, "face_mocap_sampled": fm_rates})
    with open(LOOSE_OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["stem", "pose_file", "pose_total", "pose_det", "face_mocap_sampled"])
        w.writeheader()
        for r in loose:
            w.writerow(r)
    print(f"WROTE {LOOSE_OUT} rows={len(loose)}")


if __name__ == "__main__":
    main()
