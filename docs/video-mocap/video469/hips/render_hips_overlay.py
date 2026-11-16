#!/usr/bin/env python3
"""Render the hips overlay for video 469: f0-716 (on-camera opening).
Draws hip points + hip-centre trail, thigh/shin lines, buttock-row width bar
(segment 0 only, back view), and a bottom graph panel with hip sway + labels.
Run with the venv python. Output: overlays/v469_hips_overlay.mp4 + 4 stills."""
import csv, json, subprocess
import numpy as np
import cv2

D = "/home/hatch/workspace/video-mocap/video469"
W, H = 1080, 1920
FPS = 30
F0, F1 = 0, 716
PANEL_H = 330

def load_pose():
    rows = list(csv.DictReader(open(f"{D}/v469_pose.csv")))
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
    pf = json.load(open(f"{D}/hips/v469_hips_seg0.csv.json"))["seg0"]
    seg0 = {pf["frame"][i]: i for i in range(len(pf["frame"]))}
    # Graph = the SHAKE WINDOW f0-130 only (the kitchen part after it has no shake;
    # its whole-body translations would blow the scale). Hip sway, mean-removed.
    gframes = [f for f in range(0, 131)]
    hcx_g = np.array([((float(pose[f]["l_hip_x"]) + float(pose[f]["r_hip_x"])) / 2 * W)
                      if pose[f]["l_hip_x"] and pose[f]["r_hip_x"] else np.nan for f in gframes])
    hcx_m = np.nanmean(hcx_g)
    hcx_d = hcx_g - hcx_m
    # buttock width deviation (magenta second line), seg0
    bw_g = np.array([pf["buttock_width_px"][seg0[f]] if f in seg0 else np.nan
                    for f in gframes], dtype=float)
    bw_m = np.nanmean(bw_g)
    bw_d = bw_g - bw_m
    # full-range hip centre for the trail/graph cursor context (not plotted)
    frames = sorted(pose.keys())

    stills_want = {25, 55, 70, 115}
    stills = {}

    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
           f"{D}/overlays/v469_hips_overlay.mp4"]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    cap = cv2.VideoCapture(f"{D}/v469.mp4")
    cap.set(cv2.CAP_PROP_POS_FRAMES, F0)

    for fi, f in enumerate(range(F0, F1 + 1)):
        ok, img = cap.read()
        if not ok:
            break
        r = pose.get(f)
        # ---- skeleton ----
        if r and r.get("detected") == "1":
            lh, rh = pt(r, "l_hip"), pt(r, "r_hip")
            lk, rk = pt(r, "l_knee"), pt(r, "r_knee")
            la, ra = pt(r, "l_ankle"), pt(r, "r_ankle")
            ls, rs = pt(r, "l_shoulder"), pt(r, "r_shoulder")
            if lh and rh:
                cv2.line(img, lh, rh, (0, 255, 255), 5)  # hip line
                hc = ((lh[0] + rh[0]) // 2, (lh[1] + rh[1]) // 2)
                cv2.circle(img, hc, 14, (0, 0, 255), -1)  # hip centre
                cv2.circle(img, hc, 22, (0, 0, 255), 3)
            for p, c in ((lh, (0, 255, 255)), (rh, (0, 255, 255)),
                         (lk, (255, 200, 0)), (rk, (255, 200, 0)),
                         (la, (255, 200, 0)), (ra, (255, 200, 0))):
                if p:
                    cv2.circle(img, p, 11, c, -1)
            for a, b in ((lh, lk), (rh, rk), (lk, la), (rk, ra), (ls, lh), (rs, rh)):
                if a and b:
                    cv2.line(img, a, b, (255, 200, 0), 4)
            # hip-centre trail (last 30 frames)
            trail = []
            for pf_ in range(max(F0, f - 29), f + 1):
                rr = pose.get(pf_)
                if rr and rr.get("detected") == "1" and rr.get("l_hip_x") and rr.get("r_hip_x"):
                    trail.append(((int((float(rr["l_hip_x"]) + float(rr["r_hip_x"])) / 2 * W)),
                                  (int((float(rr["l_hip_y"]) + float(rr["r_hip_y"])) / 2 * H))))
            for i in range(1, len(trail)):
                cv2.line(img, trail[i - 1], trail[i], (0, 0, 255), 4)
        # ---- buttock row (segment 0 only) ----
        if f in seg0:
            i = seg0[f]
            bw_v = pf["buttock_width_px"][i]
            sc = pf["shorts_centre_px"][i]
            if bw_v is not None and sc is not None:
                y = 1250
                x0 = int(sc - bw_v / 2); x1 = int(sc + bw_v / 2)
                cv2.line(img, (x0, y), (x1, y), (255, 0, 255), 6)
                cv2.circle(img, (x0, y), 12, (255, 0, 255), -1)
                cv2.circle(img, (x1, y), 12, (255, 0, 255), -1)
                cv2.putText(img, "BUTTOCKS", (x0, y - 18), cv2.FONT_HERSHEY_SIMPLEX,
                            1.1, (255, 0, 255), 3, cv2.LINE_AA)
            # ---- top labels (dark backing so white text reads over the bowl) ----
        cv2.rectangle(img, (0, 20), (W, 190), (0, 0, 0), -1)
        if f in seg0:
            cv2.putText(img, "BACK VIEW - shorts on camera", (30, 90),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 255, 255), 3, cv2.LINE_AA)
        elif f <= 716:
            cv2.putText(img, "FRONT VIEW - below the counter the tracker is guessing",
                        (30, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.95, (255, 255, 255), 3, cv2.LINE_AA)
        cv2.putText(img, f"f{f}", (30, 160), cv2.FONT_HERSHEY_SIMPLEX, 1.0,
                    (255, 255, 255), 3, cv2.LINE_AA)
        # ---- bottom graph panel ----
        py0 = H - PANEL_H
        overlay = img.copy()
        cv2.rectangle(overlay, (0, py0), (W, H), (0, 0, 0), -1)
        img = cv2.addWeighted(overlay, 0.55, img, 0.45, 0)
        gy0, gy1 = py0 + 60, H - 70
        gx0, gx1 = 40, W - 40
        mid = (gy0 + gy1) // 2
        cv2.line(img, (gx0, mid), (gx1, mid), (120, 120, 120), 2)
        if f <= 130:
            cv2.putText(img, "HIP SWAY f0-130 (side to side)  +  BUTTOCK WIDTH (pink)",
                        (gx0, py0 + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                        (0, 255, 255), 2, cv2.LINE_AA)
        else:
            cv2.putText(img, "SHAKE WINDOW DONE - she is cooking now",
                        (gx0, py0 + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                        (255, 255, 255), 2, cv2.LINE_AA)
        # hip sway curve (yellow, +-20 px scale) + buttock width (magenta, +-40 px)
        def curve(vals, scale, color):
            pts = []
            for j, v in enumerate(vals):
                if np.isnan(v):
                    continue
                x = gx0 + int(j / 130 * (gx1 - gx0))
                y = int(mid - v / scale * ((gy1 - gy0) / 2))
                y = max(gy0, min(gy1, y))
                pts.append((x, y))
            for i in range(1, len(pts)):
                cv2.line(img, pts[i - 1], pts[i], color, 3)
        curve(hcx_d, 20.0, (0, 255, 255))
        curve(bw_d, 40.0, (255, 0, 255))
        # cursor: moves across the shake window, parks at the right edge after f130
        cx = gx0 + int(min(f, 130) / 130 * (gx1 - gx0))
        cv2.line(img, (cx, gy0), (cx, gy1), (255, 255, 255), 3)
        # labels
        cv2.putText(img, "SHAKE: about 1 swing every 3 sec, 30 px wide",
                    (gx0, H - 40), cv2.FONT_HERSHEY_SIMPLEX, 0.95,
                    (255, 255, 255), 2, cv2.LINE_AA)
        cv2.putText(img, "FAST WOBBLE: shorts outline pulses ~3x a sec",
                    (gx0, H - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.95,
                    (255, 255, 255), 2, cv2.LINE_AA)
        if f in stills_want:
            stills[f] = img.copy()
        proc.stdin.write(img.tobytes())
    cap.release()
    proc.stdin.close()
    proc.wait()
    for f, im in stills.items():
        cv2.imwrite(f"{D}/overlays/v469_hips_still_f{f}.png", im)
    print("render done rc=", proc.returncode, "stills:", sorted(stills))

if __name__ == "__main__":
    main()
