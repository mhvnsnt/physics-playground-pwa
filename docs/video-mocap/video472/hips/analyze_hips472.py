#!/usr/bin/env python3
"""Deep hips/thighs track for video 472 — same method as the 469 deep track
(analyze_hips.py), adapted: front view only, NO buttocks visible anywhere,
single 316-frame segment. Reads existing pose/body-params/body-regions CSVs.
Pixels + normalised only, never cm, never tissue displacement.
Run with the venv python."""
import csv, json, math
import numpy as np

D = "/home/hatch/workspace/video-mocap/video472"
W, H = 720, 1280
FPS = 30.0

def load_csv(path):
    return list(csv.DictReader(open(path)))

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

def fft_peak(x, fps=FPS, lo=0.5, hi=12.0):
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
    finite = ~np.isnan(x_px)
    if finite.sum() < 10:
        return {"n": int(finite.sum()), "measurable": False}
    resid = x_norm - rolling_median(x_norm)
    scale = px_scale if px_scale is not None else (W if "x" in name or "width" in name else H)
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
    pose = load_csv(f"{D}/v472_pose.csv")
    bp = load_csv(f"{D}/v472_body_params.csv")
    br = load_csv(f"{D}/v472_body_regions.csv")
    frames = np.array([int(r["frame"]) for r in pose])
    det = np.array([r["detected"] == "1" for r in pose])

    # ---- visibility verification (from the data, not assumed) ----
    buttock_visible = col(br, "buttock_visible")
    bp_butt_view = [r.get("buttock_view", "") for r in bp]
    bp_lobes_txt = sorted(set(r.get("buttock_lobes_visible", "") for r in bp))
    bp_crack = sorted(set(r.get("buttock_crack_line_present", "") for r in bp))
    vis = {
        "buttock_visible_body_regions_frames": int(np.nansum(buttock_visible)),
        "buttock_view_body_params_unique_text": sorted(set(bp_butt_view)),
        "buttock_lobes_visible_body_params_unique_text": bp_lobes_txt,
        "buttock_crack_line_present_values": bp_crack,
        "view_body_regions": sorted(set(r.get("view", "") for r in br)),
        "pose_detected": int(det.sum()),
        "frames": int(len(frames)),
    }

    lhx, lhy = col(pose, "l_hip_x"), col(pose, "l_hip_y")
    rhx, rhy = col(pose, "r_hip_x"), col(pose, "r_hip_y")
    lkx, lky = col(pose, "l_knee_x"), col(pose, "l_knee_y")
    rkx, rky = col(pose, "r_knee_x"), col(pose, "r_knee_y")
    lax, lay = col(pose, "l_ankle_x"), col(pose, "l_ankle_y")
    rax, ray = col(pose, "r_ankle_x"), col(pose, "r_ankle_y")
    lshx, rshx = col(pose, "l_shoulder_x"), col(pose, "r_shoulder_x")

    hcx = (lhx + rhx) / 2
    hcy = (lhy + rhy) / 2
    hip_w = (rhx - lhx) * W
    # thigh segment length (hip->knee) per side, px — leg bend/extension proxy
    thigh_L = np.sqrt(((lkx - lhx) * W) ** 2 + ((lky - lhy) * H) ** 2)
    thigh_R = np.sqrt(((rkx - rhx) * W) ** 2 + ((rky - rhy) * H) ** 2)
    # knee-to-ankle (shin) length per side
    shin_L = np.sqrt(((lax - lkx) * W) ** 2 + ((lay - lky) * H) ** 2)
    shin_R = np.sqrt(((rax - rkx) * W) ** 2 + ((ray - rky) * H) ** 2)

    # hip-centre velocity
    vel = np.full(len(frames), np.nan)
    ok = det & ~np.isnan(hcx) & ~np.isnan(hcy)
    dx = np.diff(np.where(ok, hcx, np.nan)) * W
    dy = np.diff(np.where(ok, hcy, np.nan)) * H
    vel[1:] = np.sqrt(dx ** 2 + dy ** 2)

    # silhouette widths from body_params (selfie segmenter)
    hip_w_mask = col(bp, "hip_width_mask_px")
    hip_w_mask_n = col(bp, "hip_width_mask_norm")
    waist_w_mask = col(bp, "waist_width_mask_px")
    chest_w_mask = col(bp, "chest_width_mask_px")
    thigh_w_mask = col(bp, "thigh_width_mask_px")
    thigh_w_L = col(bp, "thigh_width_L_px")
    thigh_w_R = col(bp, "thigh_width_R_px")
    thigh_gap = col(bp, "thigh_gap_px")
    calf_w_mask = col(bp, "calf_width_mask_px")

    report = {
        "video": 472,
        "fps": FPS, "frame_w_px": W, "frame_h_px": H,
        "method": "pose landmarks (MediaPipe 33) + selfie-segmenter silhouette widths "
                  "from v472_body_params.csv + region centres from v472_body_regions.csv; "
                  "jiggle proxy = 15-frame rolling-median detrend residual SD (same as "
                  "body_regions.py); bursts: standard |resid|>2*amp >=8f AND fine "
                  "|resid|>1*amp >=4f; FFT 0.5-12 Hz on mean-removed series; "
                  "pixels + normalised only, never cm, never tissue displacement.",
        "visibility_verified": vis,
        "limits": [
            "BUTTOCKS NOT VISIBLE in any frame: front view only (view=front 316/316), "
            "buttock_visible=0/316 in body_regions, buttock_view has no back value in "
            "body_params. No buttock channel is measured; nothing is invented for it.",
            "Face mesh 0/316 (tracker miss: motion blur + dim light + face turned/down). "
            "No face data in this report.",
            "Breasts/mons/hips are CLOTHED silhouette proxies (patterned romper + dark "
            "tights), never bare anatomy under clothing.",
            "Jiggle proxy is a 2D landmark/silhouette residual, never tissue displacement "
            "and never cm. thigh_gap_px is a 2D silhouette gap proxy, not a body measurement.",
        ],
        "whole_clip_f0_315": {
            "n": int(len(frames)), "pose_detected": int(det.sum()),
            "hip_centre_x": chan_stats("hip_cx", hcx * W, hcx),
            "hip_centre_y": chan_stats("hip_cy", hcy * H, hcy),
            "hip_width_landmark_px": chan_stats("hip_w", hip_w, hip_w / W),
            "hip_L_x": chan_stats("hip_Lx", lhx * W, lhx),
            "hip_R_x": chan_stats("hip_Rx", rhx * W, rhx),
            "hip_L_y": chan_stats("hip_Ly", lhy * H, lhy),
            "hip_R_y": chan_stats("hip_Ry", rhy * H, rhy),
            "knee_L_x": chan_stats("knee_Lx", lkx * W, lkx),
            "knee_R_x": chan_stats("knee_Rx", rkx * W, rkx),
            "knee_L_y": chan_stats("knee_Ly", lky * H, lky),
            "knee_R_y": chan_stats("knee_Ry", rky * H, rky),
            "ankle_L_x": chan_stats("ankle_Lx", lax * W, lax),
            "ankle_R_x": chan_stats("ankle_Rx", rax * W, rax),
            "ankle_L_y": chan_stats("ankle_Ly", lay * H, lay),
            "ankle_R_y": chan_stats("ankle_Ry", ray * H, ray),
            "thigh_len_L_px": chan_stats("thigh_L", thigh_L, thigh_L / H),
            "thigh_len_R_px": chan_stats("thigh_R", thigh_R, thigh_R / H),
            "shin_len_L_px": chan_stats("shin_L", shin_L, shin_L / H),
            "shin_len_R_px": chan_stats("shin_R", shin_R, shin_R / H),
            "hip_width_silhouette_px": chan_stats("hip_w_mask", hip_w_mask, hip_w_mask_n),
            "waist_width_silhouette_px": chan_stats("waist_w_mask", waist_w_mask, waist_w_mask / W),
            "chest_width_silhouette_px": chan_stats("chest_w_mask", chest_w_mask, chest_w_mask / W),
            "thigh_width_silhouette_px": chan_stats("thigh_w_mask", thigh_w_mask, thigh_w_mask / W),
            "thigh_width_L_px": chan_stats("thigh_w_L", thigh_w_L, thigh_w_L / W),
            "thigh_width_R_px": chan_stats("thigh_w_R", thigh_w_R, thigh_w_R / W),
            "thigh_gap_px": chan_stats("thigh_gap", thigh_gap, thigh_gap / W),
            "calf_width_silhouette_px": chan_stats("calf_w_mask", calf_w_mask, calf_w_mask / W),
            "hip_centre_speed_px_per_frame_median": round(float(np.nanmedian(vel)), 2),
            "hip_centre_speed_px_per_frame_max": round(float(np.nanmax(vel)), 2),
            "hip_centre_speed_px_per_s_median": round(float(np.nanmedian(vel) * FPS), 1),
        },
    }

    # shake windows: local extrema of hip_cy (vertical bounce) and hip_cx (sway),
    # 5-frame smoothed, |dev| > 5 px from the clip mean
    def extrema(series, thresh=5.0):
        x = series - np.nanmean(series)
        xs = np.convolve(np.where(np.isnan(x), 0.0, x), np.ones(5) / 5, mode="same")
        peaks = []
        for i in range(2, len(xs) - 2):
            if xs[i] > xs[i - 1] and xs[i] >= xs[i + 1] and xs[i] > thresh:
                peaks.append(i)
            if xs[i] < xs[i - 1] and xs[i] <= xs[i + 1] and xs[i] < -thresh:
                peaks.append(i)
        return sorted(peaks)

    hcy_px = hcy * H
    hcx_px = hcx * W
    bounce_ext = extrema(hcy_px)
    sway_ext = extrema(hcx_px)
    report["bounce"] = {
        "hip_cy_vertical_extrema_frames_smooth5_gt5px": bounce_ext,
        "n_bounce_half_cycles": len(bounce_ext) - 1 if bounce_ext else 0,
        "hip_cx_sway_extrema_frames_smooth5_gt5px": sway_ext,
        "n_sway_half_cycles": len(sway_ext) - 1 if sway_ext else 0,
    }

    # per-frame series for the overlay graph
    per_frame = {
        "frame": frames.tolist(),
        "hip_cx_px": (hcx * W).tolist(),
        "hip_cy_px": (hcy * H).tolist(),
        "hip_Lx_px": (lhx * W).tolist(), "hip_Rx_px": (rhx * W).tolist(),
        "hip_width_px": hip_w.tolist(),
        "hip_width_silhouette_px": [None if np.isnan(v) else float(v) for v in hip_w_mask],
        "thigh_gap_px": [None if np.isnan(v) else float(v) for v in thigh_gap],
        "thigh_width_L_px": [None if np.isnan(v) else float(v) for v in thigh_w_L],
        "thigh_width_R_px": [None if np.isnan(v) else float(v) for v in thigh_w_R],
        "knee_Lx_px": (lkx * W).tolist(), "knee_Rx_px": (rkx * W).tolist(),
        "knee_Ly_px": (lky * H).tolist(), "knee_Ry_px": (rky * H).tolist(),
        "ankle_Lx_px": (lax * W).tolist(), "ankle_Rx_px": (rax * W).tolist(),
        "speed_px_per_frame": [None if np.isnan(v) else float(v) for v in vel],
    }

    import os
    os.makedirs(f"{D}/hips", exist_ok=True)
    json.dump(report, open(f"{D}/hips/v472_hips_report.json", "w"), indent=1)
    json.dump(per_frame, open(f"{D}/hips/v472_hips_perframe.json", "w"), indent=1)
    print(json.dumps(report, indent=1))

if __name__ == "__main__":
    main()
