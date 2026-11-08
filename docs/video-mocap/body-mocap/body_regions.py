#!/usr/bin/env python3
"""Body-region mocap backfill: segmentation-only pass.

Reads an existing video + its pose CSV, runs the selfie segmenter, and computes
the BODY-CHANNELS-SPEC v1.0 per-frame channels (breast L/R, buttock L/R, hip L/R,
mons, cleavage, chest centre, hip sway, torso lean) plus per-segment oscillation
summaries (15-frame rolling-median detrend, residual SD amplitude, dominant FFT
0.5-12 Hz — the library's existing jiggle-proxy method).

2D video only. Pixels / normalised units only, never cm. Not-visible is recorded,
never invented. Silhouette proxies only — clothed or bare as shown, never bare
anatomy under clothing.

Usage:
  LD_LIBRARY_PATH=~/workspace/video-mocap/lib \
  ~/workspace/video-mocap/venv/bin/python body_regions.py \
    --video-dir ~/workspace/video-mocap/video462 \
    --video v462.mp4 --pose-csv v462_pose.csv \
    --segmenter ~/workspace/video-mocap/video462/selfie_segmenter.tflite
"""
import argparse, csv, json, math, os, sys
import numpy as np

def rolling_median(x, w=15):
    """Centred rolling median; x is a float array with NaN for missing."""
    n = len(x)
    out = np.full(n, np.nan)
    half = w // 2
    for i in range(n):
        lo = max(0, i - half); hi = min(n, i + half + 1)
        win = x[lo:hi]
        win = win[~np.isnan(win)]
        if len(win) >= 5:
            out[i] = np.median(win)
    return out

def osc_stats(series, fps):
    """series: float array with NaN for not-visible. Returns dict or None."""
    idx = np.where(~np.isnan(series))[0]
    if len(idx) < 30:
        return None
    # longest visible run
    runs, start, prev = [], idx[0], idx[0]
    for j in idx[1:]:
        if j == prev + 1:
            prev = j
        else:
            runs.append((start, prev)); start, prev = j, j
    runs.append((start, prev))
    s0, s1 = max(runs, key=lambda r: r[1] - r[0])
    seg = series[s0:s1 + 1].astype(float)
    if len(seg) < 30:
        return None
    med = rolling_median(seg, 15)
    resid = seg - med
    resid = resid[~np.isnan(resid)]
    if len(resid) < 30:
        return None
    amp = float(np.std(resid))
    # FFT dominant frequency 0.5-12 Hz
    r = resid - resid.mean()
    win = np.hanning(len(r))
    spec = np.abs(np.fft.rfft(r * win))
    freqs = np.fft.rfftfreq(len(r), d=1.0 / fps)
    band = (freqs >= 0.5) & (freqs <= 12.0)
    if not band.any() or spec[band].max() <= 0:
        freq = None
    else:
        freq = float(freqs[band][int(np.argmax(spec[band]))])
    # bursts: |resid| > 2*amp sustained >= 8 frames
    bursts = []
    if amp > 0:
        above = np.abs(resid) > 2 * amp
        i = 0
        while i < len(above):
            if above[i]:
                j = i
                while j < len(above) and above[j]:
                    j += 1
                if j - i >= 8:
                    k = i + int(np.argmax(np.abs(resid[i:j])))
                    bursts.append({"start_frame": int(s0 + i), "peak_frame": int(s0 + k),
                                   "amp_norm": round(float(abs(resid[k])), 4), "len_frames": int(j - i)})
                i = j
            else:
                i += 1
    k = int(np.argmax(np.abs(resid)))
    return {
        "n_visible": int(len(idx)),
        "amp_norm": round(amp, 4),
        "freq_hz": freq,
        "bursts": bursts[:10],
        "peak_disp_frame": int(s0 + k),
        "peak_disp_norm": round(float(abs(resid[k])), 4),
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video-dir", required=True)
    ap.add_argument("--video", required=True)
    ap.add_argument("--pose-csv", required=True)
    ap.add_argument("--segmenter", required=True)
    ap.add_argument("--segments", default=None)
    ap.add_argument("--tag", default=None, help="video number string, e.g. 462")
    ap.add_argument("--overlay", action="store_true", help="also render verification overlay")
    args = ap.parse_args()

    import cv2
    import mediapipe as mp
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision as mp_vision

    base = args.video_dir
    tag = args.tag or os.path.basename(base).replace("video", "")
    pose_path = os.path.join(base, args.pose_csv)
    video_path = os.path.join(base, args.video)

    with open(pose_path, newline="") as f:
        pose_rows = list(csv.DictReader(f))
    pose_by_frame = {}
    for r in pose_rows:
        try:
            pose_by_frame[int(r["frame"])] = r
        except (KeyError, ValueError):
            continue

    segments = None
    seg_path = args.segments or os.path.join(base, "segments.json")
    if os.path.exists(seg_path):
        try:
            sj = json.load(open(seg_path))
            segments = sj.get("segments") if isinstance(sj, dict) else sj
        except Exception:
            segments = None

    def seg_of(frame):
        if not segments:
            return 0
        for s in segments:
            if isinstance(s, dict) and s.get("start_frame", 0) <= frame <= s.get("end_frame", 10 ** 9):
                return s.get("id", s.get("segment", 0))
        return 0

    def F(r, name, default=None):
        try:
            v = r.get(name)
            return float(v) if v not in (None, "") else default
        except (TypeError, ValueError):
            return default

    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    n_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)

    seg_opts = mp_vision.ImageSegmenterOptions(
        base_options=mp_python.BaseOptions(model_asset_path=args.segmenter),
        running_mode=mp_vision.RunningMode.VIDEO,
        output_category_mask=False, output_confidence_masks=True)
    out_rows = []
    overlay_writer = None
    if args.overlay:
        overlay_path = os.path.join(base, f"v{tag}_body_regions_overlay.mp4")
        overlay_writer = cv2.VideoWriter(overlay_path, cv2.VideoWriter_fourcc(*"mp4v"),
                                         fps, (W, H))

    with mp_vision.ImageSegmenter.create_from_options(seg_opts) as seg:
        i = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            ts_ms = int(i / fps * 1000)
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB,
                              data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            sr = seg.segment_for_video(mp_img, ts_ms)
            mask = None
            if sr.confidence_masks:
                try:
                    m = sr.confidence_masks[0].numpy_view()
                    mask = (np.asarray(m) > 0.5)
                    if mask.shape != (H, W):
                        mask = cv2.resize(mask.astype(np.uint8), (W, H)).astype(bool)
                except Exception:
                    mask = None
            pr = pose_by_frame.get(i, {})
            detected = F(pr, "detected", 0)
            seg_ok = 1 if (mask is not None and mask.sum() > 1000) else 0

            row = {"frame": i, "t": round(i / fps, 3), "segment": seg_of(i),
                   "pose_detected": int(detected) if detected is not None else 0,
                   "seg_detected": seg_ok, "view": "unknown"}
            # landmark helpers (normalised -> px)
            def P(name):
                x, y, v = F(pr, f"{name}_x"), F(pr, f"{name}_y"), F(pr, f"{name}_v", 1.0)
                if x is None or y is None:
                    return None
                return (x * W, y * H, v if v is not None else 1.0)
            ls, rs = P("l_shoulder"), P("r_shoulder")
            lh, rh = P("l_hip"), P("r_hip")
            lk, rk = P("l_knee"), P("r_knee")
            nose = P("nose")
            for k in ("hip_cx", "hip_cy", "torso_lean_deg", "shoulder_width_pose_norm",
                      "hip_width_pose_norm"):
                v = F(pr, k)
                row[k] = round(v, 4) if v is not None else ""

            view = "unknown"
            if ls and rs and lh and rh and ls[2] >= 0.5 and rs[2] >= 0.5:
                sh_w = abs(ls[0] - rs[0]); hip_w = abs(lh[0] - rh[0])
                if nose and nose[2] >= 0.5 and sh_w >= 0.6 * max(hip_w, 1):
                    view = "front"
                elif nose is None or nose[2] < 0.5:
                    view = "back"
                else:
                    view = "side"
            elif (ls and rs and (ls[2] < 0.5) != (rs[2] < 0.5)):
                view = "side"
            row["view"] = view

            # band geometry
            bands = {}
            if ls and rs and lh and rh:
                sh_y = (ls[1] + rs[1]) / 2; hip_y = (lh[1] + rh[1]) / 2
                sh_x = (ls[0] + rs[0]) / 2; hip_x = (lh[0] + rh[0]) / 2
                torso = hip_y - sh_y
                if torso > 20:
                    bands["chest"] = (int(sh_y + 0.35 * torso), int(sh_y + 0.65 * torso), sh_x, hip_x, sh_y, hip_y)
                    bands["hip"] = (int(hip_y - 0.08 * torso), int(hip_y + 0.08 * torso), sh_x, hip_x, sh_y, hip_y)
                    if lk and rk:
                        knee_y = (lk[1] + rk[1]) / 2
                        bands["mons"] = (int(hip_y), int(hip_y + 0.25 * (knee_y - hip_y)), sh_x, hip_x, sh_y, hip_y)

            def band_stats(band, mid_x_at):
                """Return per-side centroid/width for a mask band.
                band: (y0, y1, sh_x, hip_x, sh_y, hip_y); mid_x_at(y) -> midline x.
                PERF FIX 2026-11-05 batch1: the midline is linear in y, so compute
                it vectorised over the band pixels instead of calling the
                per-pixel closure once per mask pixel (~80k Python calls/frame
                -> ~0.9 s/frame). Same formula as midline(), same values."""
                y0, y1 = max(0, band[0]), min(H, band[1])
                if y1 <= y0 or mask is None:
                    return None
                sub = mask[y0:y1]
                ys, xs = np.where(sub)
                if len(xs) < 50:
                    return None
                _, _, sh_x, hip_x, sh_y, hip_y = band
                if hip_y == sh_y:
                    mids = np.full(len(xs), (sh_x + hip_x) / 2.0)
                else:
                    mids = sh_x + ((ys + y0) - sh_y) / (hip_y - sh_y) * (hip_x - sh_x)
                left = xs < mids; right = ~left
                out = {}
                for side, sel in (("L", left), ("R", right)):
                    if sel.sum() < 25:
                        out[side] = None
                    else:
                        out[side] = (float(xs[sel].mean()), float((ys[sel] + y0).mean()),
                                     int(xs[sel].max() - xs[sel].min()))
                return out

            def midline(band):
                _, _, sh_x, hip_x, sh_y, hip_y = band
                def at(y):
                    if hip_y == sh_y:
                        return (sh_x + hip_x) / 2
                    a = (y - sh_y) / (hip_y - sh_y)
                    return sh_x + a * (hip_x - sh_x)
                return at

            # chest / breasts / cleavage
            for k in ("chest_cx", "chest_cy", "breast_L_cx", "breast_L_cy", "breast_R_cx",
                      "breast_R_cy", "breast_L_w_px", "breast_R_w_px", "cleavage_gap_px",
                      "breast_visible"):
                row[k] = "" if k != "breast_visible" else 0
            if "chest" in bands and seg_ok and view in ("front", "side"):
                st = band_stats(bands["chest"], midline(bands["chest"]))
                if st:
                    ys_c, xs_c = [], []
                    for side in ("L", "R"):
                        if st[side]:
                            xs_c.append(st[side][0]); ys_c.append(st[side][1])
                            row[f"breast_{side}_cx"] = round(st[side][0] / W, 4)
                            row[f"breast_{side}_cy"] = round(st[side][1] / H, 4)
                            row[f"breast_{side}_w_px"] = st[side][2]
                    if xs_c:
                        row["chest_cx"] = round(float(np.mean(xs_c)) / W, 4)
                        row["chest_cy"] = round(float(np.mean(ys_c)) / H, 4)
                        row["breast_visible"] = 1
                    # cleavage: intervals on the band-centre row straddling midline
                    yc = (bands["chest"][0] + bands["chest"][1]) // 2
                    if 0 <= yc < H:
                        xs = np.flatnonzero(mask[yc])
                        if len(xs) >= 10:
                            ivs, s0, pv = [], xs[0], xs[0]
                            for x in xs[1:]:
                                if x - pv > 3:
                                    ivs.append((int(s0), int(pv))); s0 = x
                                pv = x
                            ivs.append((int(s0), int(pv)))
                            ivs = [iv for iv in ivs if iv[1] - iv[0] >= 8]
                            mid = midline(bands["chest"])(yc)
                            for a, b in zip(ivs, ivs[1:]):
                                if a[1] < mid < b[0] and (b[0] - a[1]) > 3:
                                    row["cleavage_gap_px"] = int(b[0] - a[1])
                                    row["cleavage_visible"] = 1
                                    break
            row.setdefault("cleavage_visible", 0)

            # hip band: buttocks (back/side-rear) or hips (front/side)
            for k in ("buttock_L_cx", "buttock_L_cy", "buttock_R_cx", "buttock_R_cy",
                      "buttock_L_w_px", "buttock_R_w_px", "buttock_visible",
                      "hip_L_cx", "hip_L_cy", "hip_R_cx", "hip_R_cy", "hip_visible"):
                row[k] = "" if not k.endswith("_visible") else 0
            if "hip" in bands and seg_ok and view in ("front", "back", "side"):
                st = band_stats(bands["hip"], midline(bands["hip"]))
                if st:
                    is_butt = (view == "back") or (view == "side" and row.get("hip_cx") not in ("", None)
                               and bands["hip"][3] > bands["hip"][2])
                    # side-rear: hip midline x behind shoulder midline x is unreliable in
                    # 2D; use view==back for buttocks, side goes to hip halves + flag.
                    prefix = "buttock" if view == "back" else "hip"
                    got = False
                    for side in ("L", "R"):
                        if st[side]:
                            row[f"{prefix}_{side}_cx"] = round(st[side][0] / W, 4)
                            row[f"{prefix}_{side}_cy"] = round(st[side][1] / H, 4)
                            row[f"{prefix}_{side}_w_px"] = st[side][2]
                            got = True
                    row[f"{prefix}_visible"] = 1 if got else 0

            # mons band: front view only
            for k in ("mons_cx", "mons_cy", "mons_w_px", "mons_visible"):
                row[k] = "" if k != "mons_visible" else 0
            if "mons" in bands and seg_ok and view == "front":
                y0, y1 = max(0, bands["mons"][0]), min(H, bands["mons"][1])
                if y1 > y0:
                    sub = mask[y0:y1]
                    ys, xs = np.where(sub)
                    if len(xs) >= 50:
                        row["mons_cx"] = round(float(xs.mean()) / W, 4)
                        row["mons_cy"] = round(float(ys.mean() + y0) / H, 4)
                        row["mons_w_px"] = int(xs.max() - xs.min())
                        row["mons_visible"] = 1

            out_rows.append(row)

            if overlay_writer is not None:
                vis = frame.copy()
                def band_box(band, color):
                    # clip the box to the body's mask extent in this band —
                    # never draw a full-width box (it misreads as a measurement)
                    y0, y1 = max(0, band[0]), min(H, band[1])
                    if mask is not None and y1 > y0:
                        sub = mask[y0:y1]
                        ys, xs = np.where(sub)
                        if len(xs) >= 10:
                            cv2.rectangle(vis, (int(xs.min()), y0), (int(xs.max()), y1), color, 2)
                            return
                    cv2.rectangle(vis, (0, y0), (W - 1, y1), color, 2)
                if "chest" in bands:
                    band_box(bands["chest"], (0, 255, 0))
                if "hip" in bands:
                    band_box(bands["hip"], (255, 0, 0))
                if "mons" in bands and row["mons_visible"]:
                    band_box(bands["mons"], (255, 0, 255))
                def dot(xn, yn, color):
                    if xn not in ("", None) and yn not in ("", None):
                        cv2.circle(vis, (int(float(xn) * W), int(float(yn) * H)), 6, color, -1)
                dot(row.get("breast_L_cx"), row.get("breast_L_cy"), (0, 255, 0))
                dot(row.get("breast_R_cx"), row.get("breast_R_cy"), (0, 255, 0))
                dot(row.get("buttock_L_cx"), row.get("buttock_L_cy"), (255, 0, 0))
                dot(row.get("buttock_R_cx"), row.get("buttock_R_cy"), (255, 0, 0))
                dot(row.get("hip_L_cx"), row.get("hip_L_cy"), (255, 165, 0))
                dot(row.get("hip_R_cx"), row.get("hip_R_cy"), (255, 165, 0))
                dot(row.get("mons_cx"), row.get("mons_cy"), (255, 0, 255))
                cv2.putText(vis, f"f{i} view={view} seg={row['segment']}", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
                overlay_writer.write(vis)
            i += 1
            if i % 300 == 0:
                print(f"frame {i}/{n_frames}", flush=True)
    cap.release()
    if overlay_writer is not None:
        overlay_writer.release()

    csv_path = os.path.join(base, f"v{tag}_body_regions.csv")
    keys = []
    for r in out_rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(csv_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader(); w.writerows(out_rows)

    # per-segment oscillation summaries
    series_names = ["breast_L_cy", "breast_R_cy", "breast_L_cx", "breast_R_cx",
                    "buttock_L_cy", "buttock_R_cy", "hip_L_cy", "hip_R_cy",
                    "mons_cy", "hip_cy", "chest_cy", "hip_cx"]
    seg_ids = sorted({r["segment"] for r in out_rows})
    summary = {"video": tag, "method": "15-frame rolling-median detrend; amp_norm = residual SD; "
               "freq_hz = dominant FFT 0.5-12 Hz; runs >=30 visible frames. Oscillation PROXY "
               "only — never tissue displacement, never cm.", "fps": fps, "frames": len(out_rows),
               "segments": {}}
    for sid in seg_ids:
        idxs = [j for j, r in enumerate(out_rows) if r["segment"] == sid]
        ssum = {"n_frames": len(idxs)}
        for name in series_names:
            arr = np.array([float(out_rows[j][name]) if out_rows[j].get(name) not in ("", None)
                            else np.nan for j in idxs], dtype=float)
            st = osc_stats(arr, fps)
            if st:
                ssum[name] = st
                vis_n = int((~np.isnan(arr)).sum())
                ssum[name]["coverage"] = round(vis_n / max(len(idxs), 1), 3)
                # shape means over visible frames
                vis = arr[~np.isnan(arr)]
                ssum[name]["mean_norm"] = round(float(vis.mean()), 4)
        summary["segments"][str(sid)] = ssum
    sum_path = os.path.join(base, f"v{tag}_body_regions_summary.json")
    json.dump(summary, open(sum_path, "w"), indent=1)
    print(json.dumps({"video": tag, "frames": len(out_rows), "csv": csv_path, "summary": sum_path}))

if __name__ == "__main__":
    main()
