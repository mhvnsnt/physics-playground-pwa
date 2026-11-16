#!/usr/bin/env python3
"""Measure every tracked video against the mocap_motion_validation skill.
Reads survey.json + probe_raw.txt. Writes audit_metrics.json.
Uses the venv python (numpy 1.26.4). Read-only on source data.
"""
import json, os, re, csv, math
import numpy as np

VM = "/home/hatch/workspace/video-mocap"
AUD = "/home/hatch/workspace/video-mocap-audit"
SURVEY = os.path.join(AUD, "survey.json")
PROBE = os.path.join(AUD, "probe_raw.txt")
OUT = os.path.join(AUD, "audit_metrics.json")

POSE_NAMES = ["nose", "l_eye_in", "l_eye", "l_eye_out", "r_eye_in", "r_eye",
    "r_eye_out", "l_ear", "r_ear", "l_mouth", "r_mouth", "l_shoulder",
    "r_shoulder", "l_elbow", "r_elbow", "l_wrist", "r_wrist", "l_pinky",
    "r_pinky", "l_index", "r_index", "l_thumb", "r_thumb", "l_hip", "r_hip",
    "l_knee", "r_knee", "l_ankle", "r_ankle", "l_heel", "r_heel", "l_foot", "r_foot"]
GROUPS = {
    "face": ["nose", "l_eye_in", "l_eye", "l_eye_out", "r_eye_in", "r_eye",
             "r_eye_out", "l_ear", "r_ear", "l_mouth", "r_mouth"],
    "arm": ["l_shoulder", "r_shoulder", "l_elbow", "r_elbow", "l_wrist",
            "r_wrist", "l_pinky", "r_pinky", "l_index", "r_index", "l_thumb", "r_thumb"],
    "torso": ["l_hip", "r_hip"],
    "leg": ["l_knee", "r_knee", "l_ankle", "r_ankle", "l_heel", "r_heel", "l_foot", "r_foot"],
}

SLUG_MAP = {"spine-stretch-tasha": 1, "hip-glute-front-makyia": 2,
            "mocap-jiggle-calypso": 3, "group-dance-step": 4, "hip-openers-aida": 5}
BAD_MP4 = ("_source_", "_seg", "-excerpt", "TRUNCATED", "UNVERIFIED", ".temp")

def load_probe():
    """Map video number -> probe of THE CLIP mp4.
    Preference: vNNN.mp4, then vNNN_h264/-h264.mp4, then other vNNN-prefixed
    files. NEVER a _source_/_seg/-excerpt/TRUNCATED/UNVERIFIED/.temp file:
    those are different-length cuts and corrupt the frame-count denominator
    (video 399: a 625 s source file made pose coverage read 0.11 instead of 1.0).
    Deterministic: no dependence on parallel-probe line order."""
    from collections import defaultdict
    cands = defaultdict(list)
    for line in open(PROBE):
        line = line.rstrip("\n")
        if "\t" not in line:
            continue
        path, js = line.split("\t", 1)
        try:
            d = json.loads(js)
        except Exception:
            continue
        num = None
        m = re.search(r"video(\d+)", path)
        if m:
            num = int(m.group(1))
        else:
            m2 = re.match(r".*/v(\d+)[-_.]", path)
            if m2:
                num = int(m2.group(1))
            else:
                base = os.path.basename(path)
                for slug, vnum in SLUG_MAP.items():
                    if base.startswith(slug):
                        num = vnum
                        break
        if num is None:
            continue
        cands[num].append((path, d))
    per_video = {}
    for num, lst in cands.items():
        n3 = f"{num:03d}"
        def rank(item):
            base = os.path.basename(item[0])
            if base in (f"v{num}.mp4", f"v{n3}.mp4"):
                return 0
            if base in (f"v{num}_h264.mp4", f"v{num}-h264.mp4",
                        f"v{n3}_h264.mp4", f"v{n3}-h264.mp4"):
                return 1
            if any(b in base for b in BAD_MP4):
                return 9
            if re.match(rf"v({num}|{n3})[-_.]", base):
                return 2
            return 3
        lst.sort(key=rank)
        per_video[num] = lst[0][1]
    return per_video

def read_pose_csv(path):
    """Return (frames np int, detected np int, coords dict name -> (x,y) np float arrays,
    vis dict name -> v np float arrays or None)."""
    with open(path, newline="") as f:
        r = csv.DictReader(f)
        fields = r.fieldnames or []
        rows = list(r)
    if not rows:
        return None
    frame = np.array([int(float(x["frame"])) for x in rows], dtype=int)
    det = np.array([1 if str(x.get("detected", "0")) == "1" else 0 for x in rows], dtype=int)
    coords = {}
    vis = {}
    for name in POSE_NAMES:
        xc, yc = f"{name}_x", f"{name}_y"
        if xc in fields and yc in fields:
            xs = np.array([float(x[xc]) if x[xc] not in ("", None) else np.nan for x in rows])
            ys = np.array([float(x[yc]) if x[yc] not in ("", None) else np.nan for x in rows])
            coords[name] = (xs, ys)
            vc = f"{name}_v"
            if vc in fields:
                vs = np.array([float(x[vc]) if x[vc] not in ("", None) else np.nan for x in rows])
                vis[name] = vs
            else:
                vis[name] = None
    return frame, det, coords, vis

def region_counts(path):
    """Count visible flags in a body_regions CSV."""
    out = {}
    try:
        with open(path, newline="") as f:
            r = csv.DictReader(f)
            fields = r.fieldnames or []
            cols = [c for c in fields if c.endswith("_visible")]
            counts = {c: 0 for c in cols}
            n = 0
            for row in r:
                n += 1
                for c in cols:
                    v = str(row.get(c, "")).strip()
                    if v in ("1", "1.0", "TRUE", "True", "true"):
                        counts[c] += 1
            out = {"rows": n, "visible": counts}
    except Exception as e:
        out = {"error": str(e)}
    return out

def main():
    survey = json.load(open(SURVEY))
    probe = load_probe()
    results = {}
    all_nums = sorted(set(
        [int(k) for k in survey["index"].keys()]
        + [int(k) for k in survey["folders"].keys()]
        + [int(k) for k in survey["flat_pose_csv"].keys()]
    ))
    for num in all_nums:
        idx = survey["index"].get(str(num), {})
        fol = survey["folders"].get(str(num), {})
        rec = {"video": num, "index_status": idx.get("status"),
               "owner": idx.get("owner"), "motion": idx.get("motion"),
               "has_retarget": idx.get("has_retarget"),
               "retarget_models": idx.get("retarget_models", [])}
        # --- dims / frames ---
        pr = probe.get(num)
        W = H = fps = frames = None
        if pr:
            W, H, fps, frames = pr.get("w"), pr.get("h"), pr.get("fps"), pr.get("frames")
        if not W and idx.get("batch_w"):
            W, H = idx.get("batch_w"), idx.get("batch_h")
        rec.update({"W": W, "H": H, "fps": fps, "frames_probe": frames})
        # --- pose csv location ---
        pose_path = None
        pose_src = None
        files = fol.get("files", {})
        if isinstance(files.get("pose"), dict):
            pose_path = os.path.join(VM, fol["folder"], files["pose"]["file"])
            pose_src = "folder"
        elif str(num) in survey["flat_pose_csv"]:
            pose_path = os.path.join(VM, survey["flat_pose_csv"][str(num)])
            pose_src = "flat"
        rec["pose_csv"] = os.path.basename(pose_path) if pose_path else None
        rec["pose_src"] = pose_src
        rec["has_mp4"] = bool(fol.get("has_mp4")) or str(num) in survey.get("flat_mp4", {})
        rec["overlays"] = fol.get("overlays", [])
        rec["has_report"] = bool(files.get("REPORT.md"))
        rec["has_failed"] = bool(files.get("FAILED.md"))
        rec["has_correction"] = bool(files.get("CORRECTION.md"))
        rec["has_index_update"] = bool(files.get("INDEX-UPDATE.md"))
        # --- coverage from survey (folder csvs) ---
        cov = {}
        for kind in ["pose", "face_mesh", "face_blendshapes", "eyes_lips", "hands", "body_params", "body_regions"]:
            info = files.get(kind)
            if isinstance(info, dict):
                cov[kind] = {"rows": info.get("rows"), "detected": info.get("detected")}
        rec["coverage_files"] = cov
        # --- pose metrics ---
        if pose_path and os.path.exists(pose_path):
            try:
                frame, det, coords, vis = read_pose_csv(pose_path)
            except Exception as e:
                rec["pose_metrics_error"] = str(e)
                frame = det = coords = vis = None
            if frame is not None:
                n = len(frame)
                rec["pose_rows"] = n
                rec["pose_detected"] = int(det.sum())
                gaps_all = np.diff(frame).astype(float)
                gaps_all = gaps_all[gaps_all > 0]
                gap_med = float(np.median(gaps_all)) if len(gaps_all) else 1.0
                # lock-on: detected rows inside the FIRST SECOND of video
                # (frame < 30 at 30 fps). For 15 fps sampled CSVs (gap 2) that is
                # 15 rows, not 30 — the fraction is what matters.
                first_sec = frame < 30
                rec["lockon_first30"] = int(det[first_sec].sum())
                rec["lockon_first30_n"] = int(first_sec.sum())
                rec["lockon_frac"] = (round(float(det[first_sec].sum() / first_sec.sum()), 4)
                                      if first_sec.sum() else None)
                total = frames or n
                rec["total_frames"] = total
                # Coverage must count SAMPLED rows at their real rate: a gap-2 CSV
                # covers 2 video frames per row. Without the gap factor a fully
                # tracked 15 fps CSV reads as 0.50 coverage (videos 1-5 bug).
                rec["pose_cov"] = (round(min(1.0, int(det.sum()) * gap_med / total), 4)
                                   if total else None)
                # face / hands coverage (same gap correction)
                for kind, key in [("face_mesh", "face_cov"), ("hands", "hands_cov")]:
                    info = cov.get(kind)
                    if info and info.get("rows"):
                        rec[key] = (round(min(1.0, (info.get("detected") or 0) * gap_med / total), 4)
                                    if total else None)
                    elif pose_src == "flat":
                        rec[key] = "not_tracked"
                    else:
                        rec[key] = None
                # --- visibility medians: is the body actually visible, or is the pose
                # row extrapolated from a face close-up? ---
                body_vis = []
                face_vis = []
                for name, v in vis.items():
                    if v is None:
                        continue
                    vv = v[det == 1]
                    vv = vv[np.isfinite(vv)]
                    if len(vv) == 0:
                        continue
                    if name in GROUPS["face"]:
                        face_vis.append(float(np.median(vv)))
                    else:
                        body_vis.append(float(np.median(vv)))
                rec["body_vis_med"] = round(float(np.median(body_vis)), 3) if body_vis else None
                rec["face_vis_med"] = round(float(np.median(face_vis)), 3) if face_vis else None
                # --- jumps: consecutive ROWS, per-frame rate (gap-aware for sampled CSVs),
                # visibility-gated (>=0.5) where _v exists ---
                if W and H:
                    scale = np.array([W, H], dtype=float)
                else:
                    scale = np.array([1000.0, 1000.0], dtype=float)
                    rec["px_estimated_nominal_1000"] = True
                gaps = np.diff(frame).astype(float)
                gaps[gaps <= 0] = 1.0
                rec["frame_gap_median"] = float(np.median(gaps)) if len(gaps) else None
                has_vis = any(v is not None for v in vis.values())
                rec["has_visibility"] = has_vis
                consec = (det[:-1] == 1) & (det[1:] == 1)
                all_d = []
                body_d = []
                group_med = {}
                vis_excluded = 0
                vis_total = 0
                for gname, members in GROUPS.items():
                    gd = []
                    for name in members:
                        if name not in coords:
                            continue
                        xs, ys = coords[name]
                        dx = np.diff(xs) * scale[0] / gaps
                        dy = np.diff(ys) * scale[1] / gaps
                        d = np.hypot(dx, dy)
                        ok = consec & np.isfinite(d)
                        v = vis.get(name)
                        if v is not None:
                            vok = (v[:-1] >= 0.5) & (v[1:] >= 0.5)
                            vis_total += int(ok.sum())
                            vis_excluded += int((ok & ~vok).sum())
                            ok = ok & vok
                        gd.append(d[ok])
                        all_d.append(d[ok])
                        if gname in ("arm", "torso", "leg"):
                            body_d.append(d[ok])
                    if gd:
                        g = np.concatenate(gd)
                        group_med[gname] = round(float(np.median(g)), 2) if len(g) else None
                    else:
                        group_med[gname] = None
                rec["vis_excluded_pct"] = round(100.0 * vis_excluded / vis_total, 2) if vis_total else None
                def jump_stats(d, prefix):
                    if d is None or len(d) == 0:
                        rec[prefix + "_note"] = "no usable jump pairs"
                        return
                    med = float(np.median(d))
                    rec[prefix + "_med_px"] = round(med, 2)
                    rec[prefix + "_p90_px"] = round(float(np.percentile(d, 90)), 2)
                    rec[prefix + "_p99_px"] = round(float(np.percentile(d, 99)), 2)
                    rec[prefix + "_max_px"] = round(float(np.max(d)), 2)
                    rec[prefix + "_n"] = int(len(d))
                    # teleport threshold: 5% of frame height (resolution-independent),
                    # plus the 100 px absolute reference
                    h = H or 1920.0
                    t_rel = 0.05 * h
                    for label, t in (("rel5pctH", t_rel), ("abs100", 100.0)):
                        c = int((d > t).sum())
                        rec[f"{prefix}_tele_{label}"] = c
                        rec[f"{prefix}_tele_{label}_pct"] = round(100.0 * c / len(d), 3)
                    rec[prefix + "_tele_thresh_px"] = round(t_rel, 1)
                if all_d:
                    jump_stats(np.concatenate(all_d), "jump")
                if body_d:
                    jump_stats(np.concatenate(body_d), "jump_body")
                # --- frame-median teleport metric: per frame, the MEDIAN body-landmark
                # displacement. A whole-skeleton jump shows here; one fast limb does not. ---
                body_names = [n for g in ("arm", "torso", "leg") for n in GROUPS[g]]
                fm = []
                for i in range(len(frame) - 1):
                    if det[i] != 1 or det[i + 1] != 1:
                        continue
                    gap = float(frame[i + 1] - frame[i]) or 1.0
                    ds = []
                    for name in body_names:
                        if name not in coords:
                            continue
                        xs, ys = coords[name]
                        if not (np.isfinite(xs[i]) and np.isfinite(xs[i + 1])
                                and np.isfinite(ys[i]) and np.isfinite(ys[i + 1])):
                            continue
                        v = vis.get(name)
                        if v is not None and not (v[i] >= 0.5 and v[i + 1] >= 0.5):
                            continue
                        ds.append(float(np.hypot((xs[i + 1] - xs[i]) * scale[0],
                                                 (ys[i + 1] - ys[i]) * scale[1]) / gap))
                    if len(ds) >= 3:
                        fm.append(float(np.median(ds)))
                if fm:
                    fm = np.array(fm)
                    rec["frame_med_jump_med_px"] = round(float(np.median(fm)), 2)
                    rec["frame_med_jump_p99_px"] = round(float(np.percentile(fm, 99)), 2)
                    rec["frame_med_jump_max_px"] = round(float(np.max(fm)), 2)
                    h = H or 1920.0
                    for label, t in (("rel5pctH", 0.05 * h), ("abs100", 100.0)):
                        c = int((fm > t).sum())
                        rec[f"frame_tele_{label}"] = c
                        rec[f"frame_tele_{label}_pct"] = round(100.0 * c / len(fm), 3)
                    rec["frame_tele_thresh_px"] = round(0.05 * h, 1)
                rec["group_jump_med_px"] = group_med
                # --- arm angles, per arm (each arm needs only its own shoulder+elbow visible) ---
                if all(k in coords for k in ("l_shoulder", "l_elbow", "r_shoulder", "r_elbow")):
                    def arm_angle(sx, sy, ex, ey):
                        dx = (ex - sx) * scale[0]
                        dy = (ey - sy) * scale[1]
                        return np.degrees(np.arctan2(np.abs(dx), dy))
                    la = arm_angle(coords["l_shoulder"][0], coords["l_shoulder"][1],
                                   coords["l_elbow"][0], coords["l_elbow"][1])
                    ra = arm_angle(coords["r_shoulder"][0], coords["r_shoulder"][1],
                                   coords["r_elbow"][0], coords["r_elbow"][1])
                    def arm_ok(side):
                        s, e = ("l_shoulder", "l_elbow") if side == "l" else ("r_shoulder", "r_elbow")
                        ok = (det == 1)
                        for nm in (s, e):
                            v = vis.get(nm)
                            if v is not None:
                                ok = ok & (v >= 0.5)
                        return ok
                    okl = arm_ok("l") & np.isfinite(la)
                    okr = arm_ok("r") & np.isfinite(ra)
                    both = okl & okr
                    either = okl | okr
                    if either.sum():
                        per_frame = np.where(both, (la + ra) / 2, np.where(okl, la, ra))
                        rec["arm_angle_med"] = round(float(np.median(per_frame[either])), 1)
                        rec["arm_angle_p90"] = round(float(np.percentile(per_frame[either], 90)), 1)
                        rec["arm_frames_measured"] = int(either.sum())
                    if both.sum():
                        bover = (la > 60) & (ra > 60) & both
                        rec["arm_frac_both_over60"] = round(float(bover.sum() / both.sum()), 4)
                        best = cur = 0
                        for b in bover:
                            cur = cur + 1 if b else 0
                            best = max(best, cur)
                        f = fps or 30.0
                        gap = rec.get("frame_gap_median") or 1.0
                        rec["arm_longest_both_over60_s"] = round(best * gap / f, 2)
                else:
                    rec["arm_angle"] = "no_elbows_in_csv"
                # --- body regions ---
                br = files.get("body_regions")
                if isinstance(br, dict):
                    rec["body_regions"] = region_counts(os.path.join(VM, fol["folder"], br["file"]))
                # --- motion notes bed/blanket keywords ---
                notes_path = os.path.join(VM, fol.get("folder", ""), f"video{num:03d}_motion_notes.json") if fol.get("folder") else None
                rec["darkgap_candidate"] = None
                if notes_path and os.path.exists(notes_path):
                    try:
                        txt = open(notes_path, errors="ignore").read().lower()
                        rec["darkgap_candidate"] = any(k in txt for k in
                            ["bed", "blanket", "pillow", "mattress", "couch", "lying"])
                    except Exception:
                        pass
        else:
            rec["pose_rows"] = None
            rec["total_frames"] = frames
            for kind, key in [("face_mesh", "face_cov"), ("hands", "hands_cov")]:
                info = cov.get(kind)
                rec[key] = None
        results[num] = rec
        if num % 50 == 0:
            print("measured up to", num, flush=True)
    json.dump(results, open(OUT, "w"), indent=1, default=str)
    print("wrote", OUT, "videos:", len(results))

if __name__ == "__main__":
    main()
