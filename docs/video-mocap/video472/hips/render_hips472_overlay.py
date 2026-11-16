#!/usr/bin/env python3
"""Render the hips overlay for video 472: full clip f0-315, front view only.
Draws hip points + hip-centre trail, thigh/shin lines, and a bottom graph
panel with hip bounce + hip-width + thigh-width curves, shake window f218-233
highlighted, labels in plain words with the measured numbers.
Run with the venv python. Output: overlays/v472_hips_overlay.mp4 + 5 stills."""
import csv, json, subprocess
import numpy as np
import cv2

D = "/home/hatch/workspace/video-mocap/video472"
W, H = 720, 1280
FPS = 30
F0, F1 = 0, 315
PANEL_H = 260
N = F1 - F0 + 1

def load_pose():
    rows = list(csv.DictReader(open(f"{D}/v472_pose.csv")))
    d = {}
    for r in rows:
        f = int(r["frame"])
        if F0 <= f <= F1:
            d[f] = r
    return d

def pt(r, name):
    x, y = r.get(name + "_x", ""), r.get(name + "_y", "")
    if x in ("", None) or y in ("", None):
        return None
    return (int(float(x) * W), int(float(y) * H))

def main():
    pose = load_pose()
    pf = json.load(open(f"{D}/hips/v472_hips_perframe.json"))
    idx = {f: i for i, f in enumerate(pf["frame"])}

    # Graph series, mean-removed, full clip
    hcy = np.array(pf["hip_cy_px"], dtype=float)
    hcy_d = hcy - np.nanmean(hcy)
    hws = np.array([v if v is not None else np.nan for v in pf["hip_width_silhouette_px"]], dtype=float)
    hws_d = hws - np.nanmean(hws)
    tws = np.array([v if v is not None else np.nan for v in pf["thigh_width_L_px"]], dtype=float)
    # thigh width silhouette is not in per-frame json; use thigh gap instead (n=316)
    tg = np.array([v if v is not None else np.nan for v in pf["thigh_gap_px"]], dtype=float)
    tg_d = tg - np.nanmean(tg)

    SHAKE = (218, 233)  # biggest shake window, measured (hip_L_y standard burst + hip_cy fine burst peak f220)
    stills_want = {25, 78, 157, 220, 311}
    stills = {}

    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
           f"{D}/overlays/v472_hips_overlay.mp4"]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    cap = cv2.VideoCapture(f"{D}/v472.mp4")
    cap.set(cv2.CAP_PROP_POS_FRAMES, F0)

    for f in range(F0, F1 + 1):
        ok, img = cap.read()
        if not ok:
            break
        r = pose.get(f)
        if r and r.get("detected") == "1":
            lh, rh = pt(r, "l_hip"), pt(r, "r_hip")
            lk, rk = pt(r, "l_knee"), pt(r, "r_knee")
            la, ra = pt(r, "l_ankle"), pt(r, "r_ankle")
            ls, rs = pt(r, "l_shoulder"), pt(r, "r_shoulder")
            if lh and rh:
                cv2.line(img, lh, rh, (0, 255, 255), 4)  # hip line
                hc = ((lh[0] + rh[0]) // 2, (lh[1] + rh[1]) // 2)
                cv2.circle(img, hc, 10, (0, 0, 255), -1)  # hip centre
                cv2.circle(img, hc, 16, (0, 0, 255), 2)
            for p, c in ((lh, (0, 255, 255)), (rh, (0, 255, 255)),
                         (lk, (255, 200, 0)), (rk, (255, 200, 0)),
                         (la, (255, 200, 0)), (ra, (255, 200, 0))):
                if p:
                    cv2.circle(img, p, 8, c, -1)
            for a, b in ((lh, lk), (rh, rk), (lk, la), (rk, ra), (ls, lh), (rs, rh)):
                if a and b:
                    cv2.line(img, a, b, (255, 200, 0), 3)
            # hip-centre trail (last 30 frames)
            trail = []
            for pf_ in range(max(F0, f - 29), f + 1):
                rr = pose.get(pf_)
                if rr and rr.get("detected") == "1" and rr.get("l_hip_x") and rr.get("r_hip_x"):
                    trail.append(((int((float(rr["l_hip_x"]) + float(rr["r_hip_x"])) / 2 * W)),
                                  (int((float(rr["l_hip_y"]) + float(rr["r_hip_y"])) / 2 * H))))
            for i in range(1, len(trail)):
                cv2.line(img, trail[i - 1], trail[i], (0, 0, 255), 3)
        # ---- top labels ----
        cv2.rectangle(img, (0, 10), (W, 120), (0, 0, 0), -1)
        cv2.putText(img, "FRONT VIEW - buttocks NOT visible", (16, 55),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)
        cv2.putText(img, f"f{f}  hips + thighs tracked", (16, 100),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2, cv2.LINE_AA)
        # ---- bottom graph panel ----
        py0 = H - PANEL_H
        overlay = img.copy()
        cv2.rectangle(overlay, (0, py0), (W, H), (0, 0, 0), -1)
        img = cv2.addWeighted(overlay, 0.55, img, 0.45, 0)
        gy0, gy1 = py0 + 45, H - 62
        gx0, gx1 = 30, W - 30
        mid = (gy0 + gy1) // 2
        cv2.line(img, (gx0, mid), (gx1, mid), (120, 120, 120), 2)
        # shake window shading f218-233
        sx0 = gx0 + int(SHAKE[0] / (N - 1) * (gx1 - gx0))
        sx1 = gx0 + int(SHAKE[1] / (N - 1) * (gx1 - gx0))
        cv2.rectangle(img, (sx0, gy0), (sx1, gy1), (60, 60, 60), -1)
        cv2.putText(img, "HIP BOUNCE (yellow)  +  HIP WIDTH (pink)  +  THIGH GAP (blue)",
                    (gx0, py0 + 32), cv2.FONT_HERSHEY_SIMPLEX, 0.62,
                    (0, 255, 255), 1, cv2.LINE_AA)

        def curve(vals, scale, color):
            pts = []
            for j, v in enumerate(vals):
                if np.isnan(v):
                    continue
                x = gx0 + int(j / (N - 1) * (gx1 - gx0))
                y = int(mid - v / scale * ((gy1 - gy0) / 2))
                y = max(gy0, min(gy1, y))
                pts.append((x, y))
            for i in range(1, len(pts)):
                cv2.line(img, pts[i - 1], pts[i], color, 2)
        curve(hcy_d, 30.0, (0, 255, 255))     # hip bounce, +-30 px scale
        curve(hws_d, 70.0, (255, 0, 255))     # hip width, +-70 px scale
        curve(tg_d, 20.0, (255, 180, 0))      # thigh gap, +-20 px scale
        # cursor
        cx = gx0 + int(f / (N - 1) * (gx1 - gx0))
        cv2.line(img, (cx, gy0), (cx, gy1), (255, 255, 255), 2)
        # labels with measured numbers
        cv2.putText(img, "BOUNCE: ~1 a sec, 58 px tall",
                    (gx0, H - 38), cv2.FONT_HERSHEY_SIMPLEX, 0.62,
                    (255, 255, 255), 1, cv2.LINE_AA)
        cv2.putText(img, "FAST WOBBLE: hips+thighs ~2.8x a sec  |  BIGGEST SHAKE f218-233",
                    (gx0, H - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.62,
                    (255, 255, 255), 1, cv2.LINE_AA)
        if f in stills_want:
            stills[f] = img.copy()
        proc.stdin.write(img.tobytes())
    cap.release()
    proc.stdin.close()
    proc.wait()
    for f, im in stills.items():
        cv2.imwrite(f"{D}/overlays/v472_hips_still_f{f}.png", im)
    print("render done rc=", proc.returncode, "stills:", sorted(stills))

if __name__ == "__main__":
    main()
