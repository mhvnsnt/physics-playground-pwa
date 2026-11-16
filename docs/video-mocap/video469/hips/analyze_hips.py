#!/usr/bin/env python3
"""Deep hips/ass/legs track for video 469 — segment 0 shake analysis + on-camera context.
Reads existing pose/body-params CSVs + measures the white-shorts silhouette directly
from frames. Pixels + normalised only, never cm. Run with the venv python."""
import csv, json, math
import numpy as np
import cv2

D = "/home/hatch/workspace/video-mocap/video469"
W, H = 1080, 1920
FPS = 30.0

def load_pose():
    rows = list(csv.DictReader(open(f"{D}/v469_pose.csv")))
    return rows

def col(rows, name):
    out = []
    for r in rows:
        v = r.get(name, "")
        out.append(float(v) if v not in ("", None) else np.nan)
    return np.array(out, dtype=float)

def rolling_median(x, w=15):
    n = len(x); out = np.full(n, np.nan); h = w // 2
    for i in range(n):
        lo, hi = max(0, i - h), min(n, i + h + 1)
        seg = x[lo:hi]
        seg = seg[~np.isnan(seg)]
        if len(seg):
            out[i] = np.median(seg)
    return out

def fft_peak(x, fps=FPS, lo=0.1, hi=12.0):
    x = x - np.nanmean(x)
    x = np.where(np.isnan(x), 0.0, x)
    spec = np.abs(np.fft.rfft(x * np.hanning(len(x))))
    freqs = np.fft.rfftfreq(len(x), 1 / fps)
    m = (freqs >= lo) & (freqs <= hi)
    if not m.any():
        return 0.0, 0.0
    i = int(np.argmax(spec[m]))
    return float(freqs[m][i]), float(spec[m][i])

def zero_crossings(x, smooth=3):
    if smooth > 1:
        k = np.ones(smooth) / smooth
        x = np.convolve(np.where(np.isnan(x), 0.0, x), k, mode="same")
    x = x - np.nanmean(x)
    s = np.sign(x)
    s[s == 0] = 1
    return int(np.sum(s[1:] != s[:-1]))

def bursts(resid, amp, mult, min_len):
    above = np.abs(resid) > mult * amp
    out, i, n = [], 0, len(above)
    while i < n:
        if above[i]:
            j = i
            while j < n and above[j]:
                j += 1
            if j - i >= min_len:
                k = i + int(np.argmax(np.abs(resid[i:j])))
                out.append({"start": int(i), "end": int(j - 1),
                            "peak": int(k), "amp_norm": round(float(abs(resid[k])), 4),
                            "len_frames": int(j - i)})
            i = j
        else:
            i += 1
    return out

def chan_stats(name, x_px, x_norm, fps=FPS, px_scale=None):
    """x_px: per-frame pixels; x_norm: per-frame normalised (0..1)."""
    finite = ~np.isnan(x_px)
    if finite.sum() < 10:
        return {"n": int(finite.sum()), "measurable": False}
    resid = x_norm - rolling_median(x_norm)
    scale = px_scale if px_scale is not None else (W if "x" in name else H)
    resid_px = resid * scale
    amp = float(np.nanstd(resid))
    amp_px = float(np.nanstd(resid_px))
    f, _ = fft_peak(np.where(np.isnan(x_norm), np.nanmean(x_norm), x_norm))
    return {
        "n": int(finite.sum()),
        "measurable": True,
        "mean_px": round(float(np.nanmean(x_px)), 1),
        "range_px": [round(float(np.nanmin(x_px)), 1), round(float(np.nanmax(x_px)), 1)],
        "peak_to_peak_px": round(float(np.nanmax(x_px) - np.nanmin(x_px)), 1),
        "peak_to_peak_norm": round(float(np.nanmax(x_norm) - np.nanmin(x_norm)), 4),
        "std_px": round(float(np.nanstd(x_px)), 1),
        "fft_dom_hz": round(f, 3),
        "zero_crossings": zero_crossings(x_norm),
        "jiggle_resid_sd_norm": round(amp, 4),
        "jiggle_resid_sd_px": round(amp_px, 2),
        "jiggle_peak_resid_px": round(float(np.nanmax(np.abs(resid_px))), 1),
        "bursts_standard_2x_8f": bursts(resid, amp, 2.0, 8),
        "bursts_fine_1x_4f": bursts(resid, amp, 1.0, 4),
    }

def main():
    rows = load_pose()
    frames = np.array([int(r["frame"]) for r in rows])
    det = np.array([r["detected"] == "1" for r in rows])

    lhx, lhy = col(rows, "l_hip_x"), col(rows, "l_hip_y")
    rhx, rhy = col(rows, "r_hip_x"), col(rows, "r_hip_y")
    lkx, lky = col(rows, "l_knee_x"), col(rows, "l_knee_y")
    rkx, rky = col(rows, "r_knee_x"), col(rows, "r_knee_y")
    lax, lay = col(rows, "l_ankle_x"), col(rows, "l_ankle_y")
    rax, ray = col(rows, "r_ankle_x"), col(rows, "r_ankle_y")
    lshx, rshx = col(rows, "l_shoulder_x"), col(rows, "r_shoulder_x")

    hcx = (lhx + rhx) / 2
    hcy = (lhy + rhy) / 2
    hip_w = (rhx - lhx) * W
    shoulder_w = (rshx - lshx) * W

    # per-frame hip-centre velocity (px/frame and px/s)
    vel = np.full(len(frames), np.nan)
    ok = det & ~np.isnan(hcx) & ~np.isnan(hcy)
    dx = np.diff(np.where(ok, hcx, np.nan)) * W
    dy = np.diff(np.where(ok, hcy, np.nan)) * H
    vel[1:] = np.sqrt(dx ** 2 + dy ** 2)

    report = {"video": 469, "fps": FPS, "frame_w_px": W, "frame_h_px": H,
              "method": "pose landmarks (MediaPipe 33) + white-shorts silhouette from frames; "
                        "jiggle proxy = 15-frame rolling-median detrend residual SD (same as body_regions.py); "
                        "bursts: standard |resid|>2*amp >=8f AND fine |resid|>1*amp >=4f; "
                        "FFT 0.5-12 Hz on mean-removed series; pixels + normalised only, never cm.",
              "segments": {}}

    segs = {"0_opening_back_view": (0, 130), "1_front_bowl": (131, 190),
            "2_slicing": (191, 269), "3_beef_up": (270, 310), "4_seasoning": (311, 594),
            "5_bowl_up": (595, 622), "6_slurry": (623, 716), "12_final_forkful": (1737, 1798)}
    per_frame = {}
    for sname, (a, b) in segs.items():
        m = (frames >= a) & (frames <= b)
        d = {
            "frames": [a, b], "n": int(m.sum()), "pose_detected": int((m & det).sum()),
            "hip_centre_x": chan_stats("hip_cx", hcx[m] * W, hcx[m]),
            "hip_centre_y": chan_stats("hip_cy", hcy[m] * H, hcy[m]),
            "hip_width_px": chan_stats("hip_w", hip_w[m], hip_w[m] / W),
            "hip_L_x": chan_stats("hip_Lx", lhx[m] * W, lhx[m]),
            "hip_R_x": chan_stats("hip_Rx", rhx[m] * W, rhx[m]),
            "knee_L_x": chan_stats("knee_Lx", lkx[m] * W, lkx[m]),
            "knee_R_x": chan_stats("knee_Rx", rkx[m] * W, rkx[m]),
            "ankle_L_x": chan_stats("ankle_Lx", lax[m] * W, lax[m]),
            "ankle_R_x": chan_stats("ankle_Rx", rax[m] * W, rax[m]),
            "hip_centre_speed_px_per_frame_median": round(float(np.nanmedian(vel[m])), 2),
            "hip_centre_speed_px_per_frame_max": round(float(np.nanmax(vel[m])), 2),
            "hip_centre_speed_px_per_s_median": round(float(np.nanmedian(vel[m]) * FPS), 1),
        }
        report["segments"][sname] = d
        if sname == "0_opening_back_view":
            per_frame["seg0"] = {
                "frame": frames[m].tolist(),
                "hip_cx_px": (hcx[m] * W).tolist(),
                "hip_cy_px": (hcy[m] * H).tolist(),
                "hip_Lx_px": (lhx[m] * W).tolist(), "hip_Rx_px": (rhx[m] * W).tolist(),
                "hip_width_px": hip_w[m].tolist(),
                "knee_Lx_px": (lkx[m] * W).tolist(), "knee_Rx_px": (rkx[m] * W).tolist(),
                "ankle_Lx_px": (lax[m] * W).tolist(), "ankle_Rx_px": (rax[m] * W).tolist(),
                "speed_px_per_frame": vel[m].tolist(),
            }

    # ---- white-shorts silhouette, segment 0 (back view) ----
    cap = cv2.VideoCapture(f"{D}/v469.mp4")
    shorts = {"frame": [], "shorts_left_px": [], "shorts_right_px": [],
              "shorts_width_px": [], "shorts_area_px": [], "shorts_centre_px": [],
              "buttock_row_y": 1250, "buttock_left_px": [], "buttock_right_px": [],
              "buttock_width_px": [], "waist_row_y": 1120,
              "waist_left_px": [], "waist_right_px": [], "waist_width_px": []}
    for f in range(0, 131):
        cap.set(cv2.CAP_PROP_POS_FRAMES, f)
        okf, img = cap.read()
        if not okf:
            for k in shorts:
                if isinstance(shorts[k], list):
                    shorts[k].append(None)
            continue
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        # white shorts: high value, low saturation.
        # ROI y=1045..1500, x=150..940: excludes the white picture frame (top-left,
        # ends y~1040) and the dustpan (bottom-right, x>940). The waistband fold
        # y~1050-1080 is shadowed (V<200) so no waist row there; use y=1120.
        mask = cv2.inRange(hsv, np.array([0, 0, 200]), np.array([180, 60, 255]))
        band = mask[1045:1500, 150:940]
        ys, xs = np.where(band > 0)
        shorts["frame"].append(f)
        if len(xs) == 0:
            for k in ("shorts_left_px", "shorts_right_px", "shorts_width_px",
                      "shorts_area_px", "shorts_centre_px", "buttock_left_px",
                      "buttock_right_px", "buttock_width_px", "waist_left_px",
                      "waist_right_px", "waist_width_px"):
                shorts[k].append(None)
            continue
        xs = xs + 150  # band x-offset back to full-frame coords
        shorts["shorts_left_px"].append(int(xs.min()))
        shorts["shorts_right_px"].append(int(xs.max()))
        shorts["shorts_width_px"].append(int(xs.max() - xs.min()))
        shorts["shorts_area_px"].append(int(len(xs)))
        shorts["shorts_centre_px"].append(float(xs.mean()))
        for row, lk, rk, wk in ((1250, "buttock_left_px", "buttock_right_px", "buttock_width_px"),
                                (1120, "waist_left_px", "waist_right_px", "waist_width_px")):
            r = mask[row, 150:940]
            cols = np.where(r > 0)[0] + 150
            if len(cols):
                shorts[lk].append(int(cols.min())); shorts[rk].append(int(cols.max()))
                shorts[wk].append(int(cols.max() - cols.min()))
            else:
                shorts[lk].append(None); shorts[rk].append(None); shorts[wk].append(None)
    cap.release()

    def farr(key):
        return np.array([np.nan if v is None else v for v in shorts[key]], dtype=float)

    sc = farr("shorts_centre_px"); sw = farr("shorts_width_px")
    sa = farr("shorts_area_px"); bw = farr("buttock_width_px")
    ww = farr("waist_width_px")
    report["shorts_silhouette_seg0"] = {
        "method": "HSV white mask (V>200, S<60), ROI y=1045..1500 x=150..940 (excludes picture frame top-left and dustpan bottom-right); buttock row y=1250, waist row y=1120 (y=1060 is a shadow gap in the waistband fold, no white pixels). "
                  "White bowl is at y<300, outside the ROI. Pixels + normalised only.",
        "n_frames": 131,
        "shorts_centre_x": chan_stats("shorts_cx", sc, sc / W),
        "shorts_width_px": chan_stats("shorts_w", sw, sw / W),
        "shorts_area_px": chan_stats("shorts_a", sa, sa / (W * H), px_scale=W * H),
        "buttock_row_width_px": chan_stats("buttock_w", bw, bw / W),
        "waist_row_width_px": chan_stats("waist_w", ww, ww / W),
    }
    per_frame["seg0"]["shorts_centre_px"] = [None if np.isnan(v) else float(v) for v in sc]
    per_frame["seg0"]["shorts_width_px"] = [None if np.isnan(v) else float(v) for v in sw]
    per_frame["seg0"]["shorts_area_px"] = [None if np.isnan(v) else float(v) for v in sa]
    per_frame["seg0"]["buttock_width_px"] = [None if np.isnan(v) else float(v) for v in bw]
    per_frame["seg0"]["waist_width_px"] = [None if np.isnan(v) else float(v) for v in ww]

    # shake windows: local extrema of hip_cx (smoothed) in seg 0
    x = hcx[:131] * W
    xs = np.convolve(x - np.nanmean(x), np.ones(5) / 5, mode="same")
    peaks = []
    for i in range(2, 129):
        if xs[i] > xs[i - 1] and xs[i] >= xs[i + 1] and xs[i] > 5:
            peaks.append(i)
        if xs[i] < xs[i - 1] and xs[i] <= xs[i + 1] and xs[i] < -5:
            peaks.append(i)
    report["opening_shake"] = {
        "hip_cx_extrema_frames_smooth5": sorted(peaks),
        "n_half_cycles": len(sorted(peaks)) - 1 if peaks else 0,
    }

    json.dump(report, open(f"{D}/hips/v469_hips_report.json", "w"), indent=1)
    json.dump(per_frame, open(f"{D}/hips/v469_hips_seg0.csv.json", "w"), indent=1)
    print(json.dumps(report, indent=1)[:12000])

if __name__ == "__main__":
    main()
