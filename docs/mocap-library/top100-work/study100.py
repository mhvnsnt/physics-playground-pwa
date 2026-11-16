#!/usr/bin/env python3
"""Top-100 Step 2 rebuild (after /tmp wipe). Staged only.
Reuses sidecars already on disk (vNNN_face_peaks.json, vNNN_jiggle_volume.json,
vNNN_segments.json); computes missing ones for ranks 85-100 only.
Light CSV pass per clip for counts/eyes/body/pose-derived values.
Partial results saved persistently after each rank.
"""
import csv, json, math, os, re, subprocess
from pathlib import Path
import numpy as np

BASE = Path.home() / "workspace"
VM = BASE / "video-mocap"
OUT = BASE / "top100-work"
PARTIAL = OUT / "top100-study-partial.json"
top = json.load(open(OUT / "top100.json"))["top100"]

def folder(vf): return VM / vf

def pick_csv(f, *pats, exclude=("ckpt", "_c1", "_c2", "_c3", "_c4")):
    cands = []
    for pat in pats: cands += list(f.glob(pat))
    cands = [p for p in cands if not any(e in p.name for e in exclude)]
    return sorted(cands, key=lambda p: len(p.name))[0] if cands else None

def read_cols(path, wanted):
    if path is None: return {}, np.array([], dtype=int)
    if not wanted:
        det = []
        with open(path) as fh:
            next(fh)
            for line in fh:
                try: det.append(int(float(line.split(",", 3)[2])))
                except Exception: det.append(0)
        return {}, np.array(det, dtype=int)
    with open(path, newline="") as fh:
        rdr = csv.reader(fh); header = next(rdr)
        idx = {c: header.index(c) for c in wanted if c in header}
        det_i = header.index("detected") if "detected" in header else 1
        data = {c: [] for c in idx}; det = []
        for row in rdr:
            if len(row) <= det_i: continue
            try: det.append(int(float(row[det_i])))
            except Exception: det.append(0)
            for c, i in idx.items():
                try: data[c].append(float(row[i]) if row[i] != "" else np.nan)
                except Exception: data[c].append(np.nan)
    return {c: np.array(v, dtype=float) for c, v in data.items()}, np.array(det, dtype=int)

def med(a):
    a = a[~np.isnan(a)]
    return float(np.median(a)) if len(a) else None

def detrend_resid(x, fps):
    x = np.asarray(x, dtype=float); x = x[~np.isnan(x)]
    if len(x) < 30: return None, None
    w = 15
    try:
        from numpy.lib.stride_tricks import sliding_window_view
        pad = np.pad(x, (w // 2, w // 2), mode="edge")
        md = np.median(sliding_window_view(pad, w), axis=1)
    except Exception:
        k = np.ones(w) / w
        md = np.convolve(np.pad(x, (w // 2, w // 2), mode="edge"), k, mode="valid")
    resid = x - md[:len(x)]
    sd = float(np.std(resid))
    try:
        spec = np.abs(np.fft.rfft(resid - resid.mean()))
        freqs = np.fft.rfftfreq(len(resid), d=1.0 / fps)
        m = (freqs >= 0.5) & (freqs <= 12.0)
        f = float(freqs[m][int(np.argmax(spec[m]))]) if m.sum() > 1 else None
    except Exception: f = None
    return sd, f

def scene_cuts(src):
    try:
        p = subprocess.run(["ffmpeg", "-i", str(src), "-vf", "select='gt(scene,0.35)',showinfo",
                            "-f", "null", "-"], capture_output=True, text=True, timeout=600)
        log = (p.stderr or "") + (p.stdout or "")
        frames = []
        for line in log.splitlines():
            if "showinfo" in line:
                m = re.search(r"\bn:\s*(\d+)", line)
                if m: frames.append(int(m.group(1)))
        return frames[1:] if frames else []
    except Exception:
        return None

FACE_MAP = [
    ("F3 lip pucker", "mouthPucker", 0.5), ("F4 lip funnel", "mouthFunnel", 0.5),
    ("F5 lip suck/roll-press", "mouthRollLower", 0.5), ("F5 lip suck/roll-press", "mouthPressLeft", 0.5),
    ("F6 jaw drop", "jawOpen", 0.3), ("F7 jaw stretch wide", "jawOpen", 0.7),
    ("F11 eye roll up", "eyeLookUpLeft", 0.5), ("F12 blink/squeeze", "eyeBlinkLeft", 0.5),
    ("F12 blink/squeeze", "eyeSquintLeft", 0.5), ("F13 eye wide", "eyeWideLeft", 0.5),
    ("F14 brow raise", "browInnerUp", 0.5), ("F15 brow lower (rare)", "browDownLeft", 0.3),
    ("F18 lips part", "jawOpen", 0.05), ("F19 smile/grin", "mouthSmileLeft", 0.5),
    ("F19 smile/grin", "mouthSmileRight", 0.5), ("F20 frown", "mouthFrownLeft", 0.5),
    ("C3 grin/laugh", "mouthSmileLeft", 0.5), ("C4 gaze-up", "eyeLookUpLeft", 0.5),
    ("G6 lip part held", "jawOpen", 0.05), ("G8 lip suck sustained", "mouthRollLower", 0.5),
    ("G12 eye roll slow", "eyeLookUpLeft", 0.5), ("G13 eye roll sustained", "eyeLookUpLeft", 0.5),
    ("G14 brow raised pleading", "browInnerUp", 0.9), ("G15 brow lowered/furrowed", "browDownLeft", 0.3),
]
DEAD = ["cheekPuff", "noseSneerLeft", "noseSneerRight", "cheekSquintLeft", "cheekSquintRight"]

def compute_maxima(blend_p):
    maxima = {}
    with open(blend_p, newline="") as fh:
        rdr = csv.reader(fh); hdr = next(rdr)
        chans = [c for c in hdr if c not in ("frame", "t", "detected") and not c.startswith("_")]
        idx = {c: hdr.index(c) for c in chans}
        vals = {c: [] for c in chans}
        for row in rdr:
            for c, i in idx.items():
                try: vals[c].append(float(row[i]) if i < len(row) and row[i] != "" else 0.0)
                except Exception: vals[c].append(0.0)
    for c, v in vals.items():
        a = np.array(v)
        maxima[c] = {"max": round(float(a.max()), 4), "frame": int(int(a.argmax())),
                     "median": round(float(np.median(a)), 4)}
    return maxima

def compute_jiggle(f, fps, pose_p, body_p):
    P, pdet = read_cols(pose_p, ["l_hip_x","l_hip_y","l_hip_v","r_hip_x","r_hip_y","r_hip_v",
                                 "l_shoulder_y","l_shoulder_v","r_shoulder_y","r_shoulder_v"])
    hip_vis = med(P["l_hip_v"][pdet == 1]) if "l_hip_v" in P else None
    sh_vis = med(P["l_shoulder_v"][pdet == 1]) if "l_shoulder_v" in P else None
    jprox = {}
    def add_proxy(name, series, vis_ok=True):
        if series is None or len(series) < 30:
            jprox[name] = {"note": "NOT MEASURABLE — fewer than 30 usable rows."}; return
        sd, fr = detrend_resid(np.asarray(series, dtype=float), fps)
        if sd is None:
            jprox[name] = {"note": "NOT MEASURABLE — fewer than 30 usable rows."}; return
        if not vis_ok:
            jprox[name] = {"note": "EXTRAPOLATED landmarks only (median visibility < 0.5) — NOT a usable jiggle track."}; return
        jprox[name] = {"n": int(len(series)), "amp_norm": round(sd, 4), "freq_hz": round(fr, 4) if fr else None}
    if P:
        detm = pdet == 1
        add_proxy("hips_vertical", ((P["l_hip_y"]+P["r_hip_y"])/2)[detm] if "l_hip_y" in P else None, vis_ok=(hip_vis is None or hip_vis >= 0.5))
        add_proxy("hips_horizontal", ((P["l_hip_x"]+P["r_hip_x"])/2)[detm] if "l_hip_x" in P else None, vis_ok=(hip_vis is None or hip_vis >= 0.5))
        add_proxy("shoulders_vertical", ((P["l_shoulder_y"]+P["r_shoulder_y"])/2)[detm] if "l_shoulder_y" in P else None, vis_ok=(sh_vis is None or sh_vis >= 0.5))
    vol = {"mean": None, "std": None, "n_frames": 0, "note": "RELATIVE index from 2D mask widths only; NOT litres/cm/kg."}
    if body_p is not None:
        B2, _ = read_cols(body_p, ["shoulder_width_mask_norm","hip_width_mask_norm","waist_width_mask_norm","chest_width_mask_norm","seg_detected"])
        segm = B2.get("seg_detected")
        for col, name in (("hip_width_mask_norm","hip_width"),("waist_width_mask_norm","waist_width"),("chest_width_mask_norm","chest_width")):
            if col in B2:
                v = B2[col]
                if segm is not None and len(segm)==len(v): v = v[segm==1]
                v = v[~np.isnan(v)]
                add_proxy(name, v, vis_ok=True)
        cols = [c for c in ("hip_width_mask_norm","waist_width_mask_norm","chest_width_mask_norm","shoulder_width_mask_norm") if c in B2]
        if cols:
            arrs = []
            for c in cols:
                v = B2[c]
                if segm is not None and len(segm)==len(v): v = v[segm==1]
                arrs.append(v)
            m = np.nanmean(np.vstack(arrs), axis=0); m = m[~np.isnan(m)]
            if len(m) >= 30: vol = {"mean": round(float(m.mean()),5), "std": round(float(m.std()),5), "n_frames": int(len(m)), "note": "RELATIVE index from 2D mask widths only; NOT litres/cm/kg."}
    return jprox, vol

results = []
if PARTIAL.exists():
    try: results = json.load(open(PARTIAL))
    except Exception: results = []
done = {r["rank"] for r in results}

for e in top:
    if e["rank"] in done:
        print(f"rank {e['rank']} {e['video_folder']} SKIPPED", flush=True); continue
    vf = e["video_folder"]; f = folder(vf); rank = e["rank"]
    num = re.sub(r"\D", "", vf) or "109026"
    stem = "v" + num if vf != "masturhub-109026" else "v"
    mn = None; mn_name = None
    for p in f.glob("*motion_notes.json"):
        try: mn = json.load(open(p)); mn_name = p.name; break
        except Exception: pass
    fps = 30.0
    if mn:
        try:
            cand = mn.get("fps")
            if cand is None and isinstance(mn.get("download"), dict): cand = mn["download"].get("fps")
            fps = float(cand) if cand is not None else 30.0
        except Exception: fps = 30.0
    if not (0 < fps < 120): fps = 30.0
    dur = e.get("duration_s"); nframes = e["total_frames"]
    pose_p = pick_csv(f, "*pose.csv"); face_p = pick_csv(f, "*face_mesh.csv")
    hands_p = pick_csv(f, "*hands.csv"); blend_p = pick_csv(f, "*blendshape*.csv")
    eyes_p = pick_csv(f, "*eyes_lips.csv"); body_p = pick_csv(f, "*body_params.csv")
    # --- face peaks: sidecar or compute
    fp_path = f / f"{stem}_face_peaks.json"; fp_written = False
    if fp_path.exists():
        fp_doc = json.load(open(fp_path)); maxima = fp_doc["channels"]; dead_reads = fp_doc.get("dead_channels_read", {})
    else:
        maxima = compute_maxima(blend_p) if blend_p is not None else {}
        dead_reads = {c: (maxima.get(c) or {}).get("max") for c in DEAD if c in maxima}
        json.dump({"video": vf, "method": "max/frame/median per ARKit-52 channel from the blendshape CSV (all rows; undetected rows read 0). No tongue column exists in tracker output.",
                   "channels": maxima, "dead_channels_read": dead_reads,
                   "note": "cheekPuff/noseSneer/cheekSquint read ~0.0 = dead tracker channels, not a real zero reading; F1/F2/F16/F17 stay OWED."},
                  open(fp_path, "w"), indent=1); fp_written = True
    covered = []
    for entry, ch, th in FACE_MAP:
        m = maxima.get(ch)
        if m and m["max"] >= th: covered.append({"entry": entry, "channel": ch, "peak": m["max"], "frame": m["frame"]})
    best = {}
    for c in covered:
        if c["entry"] not in best or c["peak"] > best[c["entry"]]["peak"]: best[c["entry"]] = c
    covered = sorted(best.values(), key=lambda c: -c["peak"])
    pucker = (maxima.get("mouthPucker") or {}).get("max", 0)
    brow = (maxima.get("browInnerUp") or {}).get("max", 0)
    jaw = (maxima.get("jawOpen") or {}).get("max", 0)
    smile = max((maxima.get("mouthSmileLeft") or {}).get("max", 0), (maxima.get("mouthSmileRight") or {}).get("max", 0))
    squint = max((maxima.get("eyeSquintLeft") or {}).get("max", 0), (maxima.get("eyeSquintRight") or {}).get("max", 0))
    lookup = max((maxima.get("eyeLookUpLeft") or {}).get("max", 0), (maxima.get("eyeLookUpRight") or {}).get("max", 0))
    if pucker >= 0.5 and brow >= 0.7:
        covered.append({"entry": "C2 pout", "channel": "mouthPucker+browInnerUp", "peak": pucker, "frame": (maxima.get("mouthPucker") or {}).get("frame")})
    if smile >= 0.5 and jaw >= 0.5 and squint >= 0.5:
        covered.append({"entry": "C3 grin/laugh", "channel": "mouthSmile+jawOpen+eyeSquint", "peak": smile, "frame": (maxima.get("mouthSmileLeft") or {}).get("frame")})
    lookup_sust = None
    if blend_p is not None and maxima.get("eyeLookUpLeft"):
        try:
            with open(blend_p) as fh:
                hdr = next(fh).rstrip("\n").split(",")
                li, di = hdr.index("eyeLookUpLeft"), hdr.index("detected")
                tot = hi = 0
                for line in fh:
                    parts = line.split(",")
                    if len(parts) > max(li, di) and parts[di].strip() == "1":
                        tot += 1
                        try:
                            if float(parts[li] or 0) > 0.5: hi += 1
                        except Exception: pass
            lookup_sust = round(hi / tot, 3) if tot else 0.0
        except Exception: pass
    # --- jiggle/volume: sidecar or compute
    jv_path = f / f"{stem}_jiggle_volume.json"; jv_written = False
    if jv_path.exists():
        jv_doc = json.load(open(jv_path)); jprox = jv_doc["jiggle_proxies"]; vol = jv_doc["volume_proxy"]
    else:
        jprox, vol = compute_jiggle(f, fps, pose_p, body_p)
        json.dump({"video": vf.replace("video","").replace("masturhub-","masturhub-"), "fps": round(fps,2),
                   "method": "15-frame rolling-median detrend of the series; amp_norm = residual SD (normalised units); freq_hz = dominant FFT frequency 0.5-12 Hz. Detrended oscillation proxy ONLY — never true tissue movement, never cm/kg.",
                   "jiggle_proxies": jprox, "volume_proxy": vol,
                   "mass_proxy": {"note": "volume_proxy x assumed density = relative index ONLY; never reported as kg.",
                                  "density_assumption": "uniform density assumed; no true mass measured from 2D video."}},
                  open(jv_path, "w"), indent=1); jv_written = True
    # --- counts (light pass)
    pose_cols = ["nose_x","nose_y","nose_z","l_hip_x","l_hip_y","l_hip_z","l_hip_v","r_hip_x","r_hip_y",
                 "r_hip_z","r_hip_v","l_shoulder_x","l_shoulder_y","l_shoulder_v","r_shoulder_x",
                 "r_shoulder_y","r_shoulder_v","l_knee_y","r_knee_y","l_wrist_x","l_wrist_y",
                 "r_wrist_x","r_wrist_y"]
    P, pdet = read_cols(pose_p, pose_cols)
    _, fdet = read_cols(face_p, [])
    _, hdet = read_cols(hands_p, [])
    def det_rate(d, n): return (int((d == 1).sum()), n, round(float((d == 1).mean()) * 100, 2)) if len(d) else (0, n, 0.0)
    pose_c = det_rate(pdet, nframes); face_c = det_rate(fdet, nframes); hands_c = det_rate(hdet, nframes)
    # --- eyes/lips
    eyes = {}
    if eyes_p is not None:
        E, edet = read_cols(eyes_p, ["eye_open_l","eye_open_r","gaze_dx_l","gaze_dy_l","jaw_open",
                                     "mouth_open_ratio","smile_l","smile_r","lip_pucker_ratio",
                                     "eyeBlinkLeft","eyeBlinkRight"])
        for c, a in E.items():
            if c in ("eyeBlinkLeft","eyeBlinkRight"):
                m = a[edet == 1] if len(edet) == len(a) else a
                eyes[c + "_median"] = round(float(np.nanmedian(m)), 4) if len(m[~np.isnan(m)]) else None
                s = (m > 0.5).astype(int)
                eyes[c + "_episodes"] = int(((np.diff(s) == 1)).sum()) if len(s) > 1 else 0
            else: eyes[c + "_median"] = med(a)
        if dur: eyes["blink_rate_per_min"] = round(eyes.get("eyeBlinkLeft_episodes", 0) / dur * 60, 2)
    # --- body params
    body = {}
    if body_p is not None:
        B, bdet = read_cols(body_p, ["seg_detected","shoulder_width_mask_norm","hip_width_mask_norm",
                                     "waist_width_mask_norm","chest_width_mask_norm","hip_cx","hip_cy"])
        body["seg_detected"] = int((bdet == 1).sum()) if "seg_detected" in B else None
        for c in ("shoulder_width_mask_norm","hip_width_mask_norm","waist_width_mask_norm","chest_width_mask_norm"):
            if c in B: body[c + "_median"] = med(B[c])
    # --- pose-derived
    pose_derived = {}
    if P:
        detm = pdet == 1
        def series(a, b):
            if a in P and b in P:
                s = (P[a] + P[b]) / 2
                return s[detm] if len(detm) == len(s) else s
            return np.array([])
        hip_cx, hip_cy = series("l_hip_x","r_hip_x"), series("l_hip_y","r_hip_y")
        nose_y = P["nose_y"][detm] if "nose_y" in P else np.array([])
        pose_derived["hip_cx_med"] = med(hip_cx); pose_derived["hip_cy_med"] = med(hip_cy)
        pose_derived["hip_cx_range_p5_p95"] = [round(float(x),3) for x in np.nanpercentile(hip_cx,[5,95])] if len(hip_cx) else None
        pose_derived["hip_cy_range_p5_p95"] = [round(float(x),3) for x in np.nanpercentile(hip_cy,[5,95])] if len(hip_cy) else None
        sd, fr = detrend_resid(hip_cy, fps); pose_derived["hip_vertical_rhythm"] = {"resid_sd_norm": round(sd,4) if sd is not None else None, "dominant_freq_hz": round(fr,2) if fr else None}
        sd2, fr2 = detrend_resid(hip_cx, fps); pose_derived["hip_horizontal_rhythm"] = {"resid_sd_norm": round(sd2,4) if sd2 is not None else None, "dominant_freq_hz": round(fr2,2) if fr2 else None}
        sd3, fr3 = detrend_resid(nose_y, fps); pose_derived["head_bob_B1"] = {"resid_sd_norm": round(sd3,4) if sd3 is not None else None, "dominant_freq_hz": round(fr3,2) if fr3 else None}
        if "nose_z" in P:
            nz = P["nose_z"][detm]; pose_derived["nose_z_p5_p95"] = [round(float(x),3) for x in np.nanpercentile(nz,[5,95])] if len(nz) else None
        if "l_hip_z" in P and "r_hip_z" in P:
            hz = ((P["l_hip_z"]+P["r_hip_z"])/2)[detm]; pose_derived["hip_z_p5_p95"] = [round(float(x),3) for x in np.nanpercentile(hz,[5,95])] if len(hz) else None
        if "l_knee_y" in P and len(hip_cy):
            ky = np.nanmedian(np.concatenate([P["l_knee_y"][detm], P["r_knee_y"][detm]])) if "r_knee_y" in P else np.nanmedian(P["l_knee_y"][detm])
            pose_derived["knee_y_med"] = round(float(ky),3) if ky==ky else None
            pose_derived["kneeling_like"] = bool(pose_derived["hip_cy_med"] is not None and pose_derived["hip_cy_med"] > 0.62 and pose_derived["knee_y_med"] is not None and pose_derived["knee_y_med"] > pose_derived["hip_cy_med"])
        if "l_shoulder_x" in P and len(hip_cx):
            sh_cx = ((P["l_shoulder_x"]+P["r_shoulder_x"])/2)[detm]
            sh_cy2 = ((P["l_shoulder_y"]+P["r_shoulder_y"])/2)[detm]
            dx = sh_cx - hip_cx[:len(sh_cx)]; dy = hip_cy[:len(sh_cx)] - sh_cy2
            ang = np.degrees(np.arctan2(dx, np.abs(dy) + 1e-9))
            pose_derived["torso_angle_deg_p5_p95"] = [round(float(x),1) for x in np.nanpercentile(ang,[5,95])]
        if "nose_x" in P and "l_wrist_x" in P:
            nx, ny = P["nose_x"][detm], P["nose_y"][detm]
            d = np.minimum(np.hypot(P["l_wrist_x"][detm]-nx, P["l_wrist_y"][detm]-ny),
                           np.hypot(P["r_wrist_x"][detm]-nx, P["r_wrist_y"][detm]-ny))
            pose_derived["hands_near_face_frac"] = round(float((d < 0.25).mean()), 3) if len(d) else None
        for k in ("l_hip_v","r_hip_v","l_shoulder_v","r_shoulder_v"):
            if k in P: pose_derived[k + "_median"] = med(P[k][detm])
    # --- segments
    seg_status = "existing_in_motion_notes" if (mn and (mn.get("segments") is not None or mn.get("scene_cuts_frames") is not None or mn.get("scene_cut_frames_gt0.4") is not None)) else "missing"
    cuts = None; sg_written = False; sg_path = f / f"{stem}_segments.json"
    if seg_status == "missing" and sg_path.exists():
        seg_status = "sidecar_from_this_pass"
        try: cuts = json.load(open(sg_path)).get("cuts")
        except Exception: cuts = []
    elif seg_status == "missing":
        mp4s = [p for p in f.glob("*.mp4")]
        src = None
        for pref in (f"{stem}-h264.mp4", f"{stem}_h264.mp4", f"{stem}.mp4", "video.mp4", "v109026-h264.mp4"):
            if (f / pref).exists(): src = f / pref; break
        if src is None and mp4s: src = sorted(mp4s)[0]
        if src is not None: cuts = scene_cuts(src)
        if cuts is not None:
            bounds = [0] + cuts + [nframes]
            segs = [{"start_frame": int(bounds[i]), "end_frame": int(bounds[i+1]-1),
                     "label": "one continuous take (no cuts under gt(scene,0.35))" if len(bounds)==2 else "cut segment — content label pending contact-sheet review, never guessed"}
                    for i in range(len(bounds)-1)]
            json.dump({"video": vf, "method": "ffmpeg scene detection gt(scene,0.35) on tracked mp4; first detected frame excluded as clip start",
                       "cuts": cuts, "segments": segs,
                       "rule": "every cut is its own motion; male/female/group split per segment; short openings and non-person cutaways kept and labelled, never deleted"},
                      open(sg_path, "w"), indent=1); sg_written = True
    # --- REPORT content + keywords
    report_txt = ""
    rp = f / "REPORT.md"
    if rp.exists():
        try: report_txt = rp.read_text(errors="ignore")
        except Exception: pass
    content_snip = ""
    m = re.search(r"## Content.*?(?=\n## |\Z)", report_txt, re.S)
    if m: content_snip = re.sub(r"\s+", " ", m.group(0))[:500]
    elif report_txt: content_snip = re.sub(r"\s+", " ", report_txt)[:400]
    low = (content_snip + " " + (e.get("content") or "")).lower()
    kw = [k for k in ("danc","pos","sway","stretch","arch","kneel","squat","gym","yoga","hip","twerk","bite","chew","kiss","lick","lemon","straw","pole","mirror","talk") if k in low]
    is_group = ("group" in low) or ("two women" in low)
    nonperson = ("non-person" in low) or ("title card" in low) or ("mannequin" in low) or ("product cutaway" in low)
    # --- retarget
    pr, fr_ = pose_c[2]/100, face_c[2]/100
    blockers = []
    if is_group: blockers.append("group — lead-subject-only track")
    if cuts: blockers.append(f"multi-segment ({len(cuts)} cuts) — retarget per segment, never across cuts")
    if nonperson: blockers.append("contains non-person insert — exclude that segment")
    if fr_ < 0.1: blockers.append("face ~0 — body retarget only, face must come from another clip")
    if pr < 0.5: blockers.append("pose <0.5 — body retarget partial")
    if fr_ >= 0.3 and pr >= 0.5: fit = "Adri first (thick/bounce/hip/body); original Kiriko for the face/lean-posing layer"
    elif fr_ >= 0.5: fit = "Original Kiriko first for the face layer; Adri for body where pose allows"
    else: fit = "Adri first (body-only); face layer from another clip"
    if lookup >= 0.8 or pucker >= 0.9: fit += "; face peaks here are catalog reference-grade"
    retarget = fit + ("; limits: " + "; ".join(blockers) if blockers else "; no blocker in the record")
    disc = []
    if pose_c[0] != e["pose_detected"]: disc.append(f"pose {pose_c[0]}!={e['pose_detected']}")
    if face_c[0] != e["face_detected"]: disc.append(f"face {face_c[0]}!={e['face_detected']}")
    if hands_c[0] != e["hands_detected"]: disc.append(f"hands {hands_c[0]}!={e['hands_detected']}")
    files = sorted(p.name for p in f.iterdir()) if f.is_dir() else []
    mp4_name = next((x for x in files if x.endswith(".mp4") and "-h264" not in x and "_h264" not in x), next((x for x in files if x.endswith(".mp4")), None))
    mp4_size = (f / mp4_name).stat().st_size if mp4_name else None
    results.append({"rank": rank, "folder": vf, "score": e["score"], "frames": nframes, "duration_s": dur,
                    "fps": round(fps,2), "creator_step1": e["creator"], "creator_mn": (mn or {}).get("owner"),
                    "reel_step1": e.get("reel_id"),
                    "reel_mn": (mn or {}).get("reel_id") or (mn or {}).get("canonical_reel") or ((mn or {}).get("download") or {}).get("reel_id") if isinstance((mn or {}).get("download"), dict) else (mn or {}).get("reel_id"),
                    "counts_verified": {"pose": pose_c, "face": face_c, "hands": hands_c, "discrepancies_vs_step1": disc},
                    "motion_notes": mn_name, "mn_has_jiggle_key": bool(mn and any("jiggle" in k for k in mn)),
                    "mn_has_segments": bool(mn and mn.get("segments") is not None),
                    "face_peaks": maxima, "face_covered": covered, "dead_reads": dead_reads,
                    "lookup_sustained_frac": lookup_sust, "eyes_lips": eyes, "body": body,
                    "pose_derived": pose_derived, "jiggle_proxies": jprox, "volume_proxy": vol,
                    "segments_status": seg_status, "cuts_new": cuts,
                    "content_snip": content_snip, "keywords": kw, "is_group": is_group, "nonperson": nonperson,
                    "retarget": retarget, "mp4_name": mp4_name, "mp4_size": mp4_size, "files": files,
                    "sidecars": {"face_peaks_written": fp_written, "jiggle_volume_written": jv_written, "segments_written": sg_written,
                                 "face_peaks_file": fp_path.name, "jiggle_volume_file": jv_path.name, "segments_file": sg_path.name}})
    json.dump(results, open(PARTIAL, "w"), indent=1)
    print(f"rank {rank} {vf} pose{pose_c} face{face_c} hands{hands_c} covered={len(covered)} cuts={cuts} sidecars fp={fp_written} jv={jv_written} sg={sg_written} disc={disc}", flush=True)

json.dump(results, open(OUT / "top100-study-raw.json", "w"), indent=1)
print("DONE", len(results))
